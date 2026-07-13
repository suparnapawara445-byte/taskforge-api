import sqlite3
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.database import get_db
from app.security import TokenDependency, decode_access_token

DatabaseDependency = Annotated[sqlite3.Connection, Depends(get_db)]


def get_current_user(
    token: TokenDependency,
    db: DatabaseDependency,
) -> sqlite3.Row:
    user_id = decode_access_token(token)
    user = db.execute(
        """
        SELECT id, username, email, created_at
        FROM users
        WHERE id = ?
        """,
        (user_id,),
    ).fetchone()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


CurrentUserDependency = Annotated[
    sqlite3.Row,
    Depends(get_current_user),
]
