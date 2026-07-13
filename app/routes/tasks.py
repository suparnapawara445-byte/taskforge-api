import sqlite3
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query, Response, status

from app.dependencies import CurrentUserDependency, DatabaseDependency
from app.routes.projects import find_owned_project
from app.schemas import TaskCreate, TaskPublic, TaskUpdate

router = APIRouter(tags=["Tasks"])


def find_owned_task(
    task_id: int,
    owner_id: int,
    db: sqlite3.Connection,
) -> sqlite3.Row:
    task = db.execute(
        """
        SELECT *
        FROM tasks
        WHERE id = ? AND owner_id = ?
        """,
        (task_id, owner_id),
    ).fetchone()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task


@router.post(
    "/projects/{project_id}/tasks",
    response_model=TaskPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    project_id: int,
    payload: TaskCreate,
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
) -> sqlite3.Row:
    find_owned_project(project_id, current_user["id"], db)
    now = datetime.now(timezone.utc).isoformat()
    cursor = db.execute(
        """
        INSERT INTO tasks (
            title, description, status, priority, due_date,
            project_id, owner_id, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.title.strip(),
            payload.description.strip(),
            payload.status,
            payload.priority,
            payload.due_date.isoformat() if payload.due_date else None,
            project_id,
            current_user["id"],
            now,
            now,
        ),
    )
    db.commit()
    task = find_owned_task(
        int(cursor.lastrowid),
        current_user["id"],
        db,
    )
    return dict(task)


@router.get(
    "/projects/{project_id}/tasks",
    response_model=list[TaskPublic],
)
def list_project_tasks(
    project_id: int,
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
    task_status: str | None = Query(default=None, alias="status"),
    priority: str | None = None,
) -> list[sqlite3.Row]:
    find_owned_project(project_id, current_user["id"], db)
    query = """
        SELECT *
        FROM tasks
        WHERE project_id = ? AND owner_id = ?
    """
    values: list[object] = [project_id, current_user["id"]]

    if task_status:
        query += " AND status = ?"
        values.append(task_status)
    if priority:
        query += " AND priority = ?"
        values.append(priority)

    query += " ORDER BY updated_at DESC"
    return [
        dict(row)
        for row in db.execute(query, values).fetchall()
    ]


@router.get("/tasks/{task_id}", response_model=TaskPublic)
def get_task(
    task_id: int,
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
) -> sqlite3.Row:
    return dict(
        find_owned_task(task_id, current_user["id"], db)
    )


@router.patch("/tasks/{task_id}", response_model=TaskPublic)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
) -> sqlite3.Row:
    find_owned_task(task_id, current_user["id"], db)
    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        return dict(
            find_owned_task(task_id, current_user["id"], db)
        )

    allowed_fields = {
        "title",
        "description",
        "status",
        "priority",
        "due_date",
    }
    assignments: list[str] = []
    values: list[object] = []

    for field, value in updates.items():
        if field not in allowed_fields:
            continue
        assignments.append(f"{field} = ?")
        if hasattr(value, "isoformat"):
            values.append(value.isoformat())
        elif isinstance(value, str):
            values.append(value.strip())
        else:
            values.append(value)

    assignments.append("updated_at = ?")
    values.append(datetime.now(timezone.utc).isoformat())
    values.extend([task_id, current_user["id"]])

    db.execute(
        f"""
        UPDATE tasks
        SET {", ".join(assignments)}
        WHERE id = ? AND owner_id = ?
        """,
        values,
    )
    db.commit()
    return dict(
        find_owned_task(task_id, current_user["id"], db)
    )


@router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_task(
    task_id: int,
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
) -> Response:
    find_owned_task(task_id, current_user["id"], db)
    db.execute(
        "DELETE FROM tasks WHERE id = ? AND owner_id = ?",
        (task_id, current_user["id"]),
    )
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
