"""Shared fixtures — use an in-memory SQLite DB per test."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from taskapi.database import Base, get_db
from taskapi.main import app

TEST_DB_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
)
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(autouse=True)
def setup_tables():
    """Create all tables before each test, drop after."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client():
    """TestClient wired to the in-memory test DB."""
    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123",
    })
    r = client.post("/auth/login", data={
        "username": "testuser",
        "password": "secret123",
    })
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def seeded_tasks(client: TestClient, auth_headers: dict) -> list[dict]:
    payloads = [
        {"title": "Buy groceries", "priority": "low"},
        {"title": "Write tests", "status": "in_progress", "priority": "high"},
        {"title": "Deploy to prod", "status": "done"},
    ]
    return [
        client.post("/tasks/", json=p, headers=auth_headers).json()
        for p in payloads
    ]
