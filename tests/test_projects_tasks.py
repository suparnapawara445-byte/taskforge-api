from fastapi.testclient import TestClient


def test_complete_project_and_task_workflow(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    project_response = client.post(
        "/projects",
        headers=auth_headers,
        json={
            "name": "Portfolio Platform",
            "description": "Interview-level portfolio project",
            "status": "active",
        },
    )
    assert project_response.status_code == 201
    project_id = project_response.json()["id"]

    task_response = client.post(
        f"/projects/{project_id}/tasks",
        headers=auth_headers,
        json={
            "title": "Build authentication",
            "description": "Add JWT login and ownership checks",
            "priority": "high",
            "status": "in_progress",
        },
    )
    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    update_response = client.patch(
        f"/tasks/{task_id}",
        headers=auth_headers,
        json={"status": "done"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "done"

    stats_response = client.get(
        "/dashboard/stats",
        headers=auth_headers,
    )
    assert stats_response.status_code == 200
    assert stats_response.json()["total_projects"] == 1
    assert stats_response.json()["completed_tasks"] == 1

    delete_response = client.delete(
        f"/projects/{project_id}",
        headers=auth_headers,
    )
    assert delete_response.status_code == 204

    missing_task_response = client.get(
        f"/tasks/{task_id}",
        headers=auth_headers,
    )
    assert missing_task_response.status_code == 404


def test_user_cannot_access_another_users_project(
    client: TestClient,
    auth_headers: dict[str, str],
) -> None:
    project_response = client.post(
        "/projects",
        headers=auth_headers,
        json={
            "name": "Private Project",
            "description": "",
            "status": "planned",
        },
    )
    project_id = project_response.json()["id"]

    client.post(
        "/auth/register",
        json={
            "username": "second_user",
            "email": "second@example.com",
            "password": "StrongPass123",
        },
    )
    second_login = client.post(
        "/auth/token",
        data={
            "username": "second_user",
            "password": "StrongPass123",
        },
    )
    second_headers = {
        "Authorization": (
            f"Bearer {second_login.json()['access_token']}"
        )
    }

    response = client.get(
        f"/projects/{project_id}",
        headers=second_headers,
    )
    assert response.status_code == 404
