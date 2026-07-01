"""Tests for /tasks/ CRUD routes."""


def test_create_task(client, auth_headers):
    r = client.post("/tasks/", json={"title": "Learn FastAPI"}, headers=auth_headers)
    assert r.status_code == 201
    body = r.json()
    assert body["title"] == "Learn FastAPI"
    assert body["status"] == "todo"
    assert body["priority"] == "medium"
    assert "id" in body
    assert "owner_id" in body


def test_create_task_unauthenticated(client):
    r = client.post("/tasks/", json={"title": "Sneaky task"})
    assert r.status_code == 401


def test_list_tasks_empty(client, auth_headers):
    r = client.get("/tasks/", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 0
    assert body["items"] == []


def test_list_tasks_with_data(client, auth_headers, seeded_tasks):
    r = client.get("/tasks/", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 3
    assert len(body["items"]) == 3


def test_list_tasks_filter_by_status(client, auth_headers, seeded_tasks):
    r = client.get("/tasks/?status=in_progress", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 1
    assert body["items"][0]["status"] == "in_progress"


def test_list_tasks_pagination(client, auth_headers, seeded_tasks):
    r = client.get("/tasks/?page=1&limit=2", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert len(body["items"]) == 2
    assert body["total"] == 3
    assert body["limit"] == 2

    r2 = client.get("/tasks/?page=2&limit=2", headers=auth_headers)
    assert len(r2.json()["items"]) == 1


def test_get_task(client, auth_headers, seeded_tasks):
    task_id = seeded_tasks[0]["id"]
    r = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["id"] == task_id


def test_get_task_not_found(client, auth_headers):
    r = client.get("/tasks/99999", headers=auth_headers)
    assert r.status_code == 404


def test_get_task_other_user_cannot_access(client, auth_headers, seeded_tasks):
    task_id = seeded_tasks[0]["id"]

    # Register a second user and log in
    client.post("/auth/register", json={
        "username": "intruder",
        "email": "intruder@example.com",
        "password": "secret999",
    })
    r = client.post("/auth/login", data={"username": "intruder", "password": "secret999"})
    intruder_headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

    r = client.get(f"/tasks/{task_id}", headers=intruder_headers)
    assert r.status_code == 404  # not 403 — don't leak existence


def test_update_task(client, auth_headers, seeded_tasks):
    task_id = seeded_tasks[0]["id"]
    r = client.patch(
        f"/tasks/{task_id}",
        json={"status": "in_progress", "title": "Buy groceries (updated)"},
        headers=auth_headers,
    )
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "in_progress"
    assert body["title"] == "Buy groceries (updated)"
    assert body["priority"] == seeded_tasks[0]["priority"]  # unchanged


def test_update_task_not_found(client, auth_headers):
    r = client.patch("/tasks/99999", json={"title": "Ghost"}, headers=auth_headers)
    assert r.status_code == 404


def test_delete_task(client, auth_headers, seeded_tasks):
    task_id = seeded_tasks[0]["id"]
    r = client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert r.status_code == 204

    r2 = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert r2.status_code == 404


def test_delete_task_not_found(client, auth_headers):
    r = client.delete("/tasks/99999", headers=auth_headers)
    assert r.status_code == 404
