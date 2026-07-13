from datetime import date

from fastapi import APIRouter

from app.dependencies import CurrentUserDependency, DatabaseDependency
from app.schemas import DashboardStats

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def dashboard_stats(
    db: DatabaseDependency,
    current_user: CurrentUserDependency,
) -> DashboardStats:
    owner_id = current_user["id"]

    project_counts = db.execute(
        """
        SELECT
            COUNT(*) AS total_projects,
            SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END)
                AS active_projects,
            SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END)
                AS completed_projects
        FROM projects
        WHERE owner_id = ?
        """,
        (owner_id,),
    ).fetchone()

    task_counts = db.execute(
        """
        SELECT
            COUNT(*) AS total_tasks,
            SUM(CASE WHEN status = 'done' THEN 1 ELSE 0 END)
                AS completed_tasks,
            SUM(
                CASE
                    WHEN due_date IS NOT NULL
                    AND due_date < ?
                    AND status != 'done'
                    THEN 1 ELSE 0
                END
            ) AS overdue_tasks
        FROM tasks
        WHERE owner_id = ?
        """,
        (date.today().isoformat(), owner_id),
    ).fetchone()

    return DashboardStats(
        total_projects=project_counts["total_projects"] or 0,
        active_projects=project_counts["active_projects"] or 0,
        completed_projects=project_counts["completed_projects"] or 0,
        total_tasks=task_counts["total_tasks"] or 0,
        completed_tasks=task_counts["completed_tasks"] or 0,
        overdue_tasks=task_counts["overdue_tasks"] or 0,
    )
