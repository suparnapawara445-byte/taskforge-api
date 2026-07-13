import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import config
from app.main import app


@pytest.fixture()
def client(tmp_path):
    original_path = config.DB_PATH
    config.DB_PATH = str(tmp_path / "test_taskforge.db")

    with TestClient(app) as test_client:
        yield test_client

    config.DB_PATH = original_path


@pytest.fixture()
def auth_headers(client: TestClient) -> dict[str, str]:
    client.post(
        "/auth/register",
        json={
            "username": "suparna",
            "email": "suparna@example.com",
            "password": "StrongPass123",
        },
    )
    response = client.post(
        "/auth/token",
        data={
            "username": "suparna",
            "password": "StrongPass123",
        },
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
