import sqlite3
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query, Response, status

from app.dependencies import CurrentUserDependency, DatabaseDependency
from app.schemas import ProjectCreate, ProjectPublic, ProjectUpdate

router = APIRouter(prefix="/projects", tags=["Projects"])


def find_owned_project(
    project_id: int,
    owner_id: int,
    db: sqlite3.Connection,
) -> sqlite3.Row:
    project = db.execute(
        """
        SELECT *
        FROM projects
        WHERE id = ? AND owner_id = ?
        """,
        (project_id, owner_id),
    ).fetchone()
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    return project


@router.post(
    "",
    response_model=ProjectPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_project(
    payload: ProjectCreate,
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
) -> sqlite3.Row:
    now = datetime.now(timezone.utc).isoformat()
    cursor = db.execute(
        """
        INSERT INTO projects (
            name, description, status, owner_id, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            payload.name.strip(),
            payload.description.strip(),
            payload.status,
            current_user["id"],
            now,
            now,
        ),
    )
    db.commit()
    project = find_owned_project(
        int(cursor.lastrowid),
        current_user["id"],
        db,
    )
    return dict(project)


@router.get("", response_model=list[ProjectPublic])
def list_projects(
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    project_status: str | None = Query(default=None, alias="status"),
) -> list[sqlite3.Row]:
    if project_status:
        rows = db.execute(
            """
            SELECT *
            FROM projects
            WHERE owner_id = ? AND status = ?
            ORDER BY updated_at DESC
            LIMIT ? OFFSET ?
            """,
            (
                current_user["id"],
                project_status,
                limit,
                offset,
            ),
        ).fetchall()
    else:
        rows = db.execute(
            """
            SELECT *
            FROM projects
            WHERE owner_id = ?
            ORDER BY updated_at DESC
            LIMIT ? OFFSET ?
            """,
            (current_user["id"], limit, offset),
        ).fetchall()
    return [dict(row) for row in rows]


@router.get("/{project_id}", response_model=ProjectPublic)
def get_project(
    project_id: int,
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
) -> sqlite3.Row:
    return dict(
        find_owned_project(project_id, current_user["id"], db)
    )


@router.patch("/{project_id}", response_model=ProjectPublic)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
) -> sqlite3.Row:
    find_owned_project(project_id, current_user["id"], db)
    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        return dict(
            find_owned_project(project_id, current_user["id"], db)
        )

    allowed_fields = {"name", "description", "status"}
    assignments: list[str] = []
    values: list[object] = []

    for field, value in updates.items():
        if field in allowed_fields:
            assignments.append(f"{field} = ?")
            values.append(value.strip() if isinstance(value, str) else value)

    assignments.append("updated_at = ?")
    values.append(datetime.now(timezone.utc).isoformat())
    values.extend([project_id, current_user["id"]])

    db.execute(
        f"""
        UPDATE projects
        SET {", ".join(assignments)}
        WHERE id = ? AND owner_id = ?
        """,
        values,
    )
    db.commit()
    return dict(
        find_owned_project(project_id, current_user["id"], db)
    )


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_project(
    project_id: int,
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
) -> Response:
    find_owned_project(project_id, current_user["id"], db)
    db.execute(
        "DELETE FROM projects WHERE id = ? AND owner_id = ?",
        (project_id, current_user["id"]),
    )
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
