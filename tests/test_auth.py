from fastapi.testclient import TestClient


def test_register_login_and_read_profile(client: TestClient) -> None:
    register_response = client.post(
        "/auth/register",
        json={
            "username": "developer_one",
            "email": "developer@example.com",
            "password": "StrongPass123",
        },
    )
    assert register_response.status_code == 201
    assert register_response.json()["username"] == "developer_one"

    login_response = client.post(
        "/auth/token",
        data={
            "username": "developer_one",
            "password": "StrongPass123",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    profile_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert profile_response.status_code == 200
    assert profile_response.json()["email"] == "developer@example.com"


def test_duplicate_user_is_rejected(client: TestClient) -> None:
    payload = {
        "username": "same_user",
        "email": "same@example.com",
        "password": "StrongPass123",
    }
    assert client.post("/auth/register", json=payload).status_code == 201
    assert client.post("/auth/register", json=payload).status_code == 409
