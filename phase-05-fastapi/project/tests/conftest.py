"""Shared pytest fixtures for the Task API test suite."""
import pytest
from fastapi.testclient import TestClient

from taskapi.main import app
from taskapi.database import db


@pytest.fixture(autouse=True)
def reset_db():
    """Wipe the in-memory DB before every test — keeps tests independent."""
    db.reset()
    yield
    db.reset()


@pytest.fixture
def client():
    """Synchronous TestClient — no event loop needed for sync routes."""
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    """Register a user, log in, return Authorization header."""
    client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123",
    })
    resp = client.post("/auth/login", data={
        "username": "testuser",
        "password": "secret123",
    })
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def seeded_tasks(client: TestClient, auth_headers: dict[str, str]) -> list[dict]:
    """Create 3 tasks and return their JSON representations."""
    payloads = [
        {"title": "Buy groceries", "priority": "low"},
        {"title": "Write tests", "status": "in_progress", "priority": "high"},
        {"title": "Deploy to prod", "status": "done"},
    ]
    tasks = []
    for p in payloads:
        r = client.post("/tasks/", json=p, headers=auth_headers)
        assert r.status_code == 201
        tasks.append(r.json())
    return tasks
