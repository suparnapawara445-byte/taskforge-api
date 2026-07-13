import sqlite3
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.dependencies import CurrentUserDependency, DatabaseDependency
from app.schemas import Token, UserPublic, UserRegister
from app.security import (
    create_access_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: UserRegister,
    db: DatabaseDependency,
) -> sqlite3.Row:
    now = datetime.now(UTC).isoformat()
    try:
        cursor = db.execute(
            """
            INSERT INTO users (username, email, password_hash, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                payload.username.strip(),
                payload.email.lower(),
                hash_password(payload.password),
                now,
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already exists",
        )from None

    user = db.execute(
        """
        SELECT id, username, email, created_at
        FROM users
        WHERE id = ?
        """,
        (cursor.lastrowid,),
    ).fetchone()
    return dict(user)


@router.post("/token", response_model=Token)
def login(
    db: DatabaseDependency,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    user = db.execute(
        """
        SELECT id, username, password_hash
        FROM users
        WHERE username = ?
        """,
        (form_data.username,),
    ).fetchone()

    if user is None or not verify_password(
        form_data.password,
        user["password_hash"],
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return Token(access_token=create_access_token(user["id"]))


@router.get("/me", response_model=UserPublic)
def read_me(current_user: CurrentUserDependency) -> dict[str, object]:
    return dict(current_user)
