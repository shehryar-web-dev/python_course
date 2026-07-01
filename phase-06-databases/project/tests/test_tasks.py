"""Task CRUD tests — SQLAlchemy-backed."""


def test_create_task(client, auth_headers):
    r = client.post("/tasks/", json={"title": "Learn SQLAlchemy"}, headers=auth_headers)
    assert r.status_code == 201
    b = r.json()
    assert b["title"] == "Learn SQLAlchemy"
    assert b["status"] == "todo"
    assert b["priority"] == "medium"
    assert "id" in b


def test_create_unauthenticated(client):
    assert client.post("/tasks/", json={"title": "x"}).status_code == 401


def test_list_empty(client, auth_headers):
    r = client.get("/tasks/", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["total"] == 0


def test_list_with_data(client, auth_headers, seeded_tasks):
    r = client.get("/tasks/", headers=auth_headers)
    assert r.json()["total"] == 3
    assert len(r.json()["items"]) == 3


def test_list_filter_status(client, auth_headers, seeded_tasks):
    r = client.get("/tasks/?status=in_progress", headers=auth_headers)
    items = r.json()["items"]
    assert all(t["status"] == "in_progress" for t in items)
    assert len(items) == 1


def test_list_pagination(client, auth_headers, seeded_tasks):
    r = client.get("/tasks/?page=1&limit=2", headers=auth_headers)
    b = r.json()
    assert len(b["items"]) == 2
    assert b["total"] == 3

    r2 = client.get("/tasks/?page=2&limit=2", headers=auth_headers)
    assert len(r2.json()["items"]) == 1


def test_get_task(client, auth_headers, seeded_tasks):
    tid = seeded_tasks[0]["id"]
    r = client.get(f"/tasks/{tid}", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["id"] == tid


def test_get_not_found(client, auth_headers):
    assert client.get("/tasks/99999", headers=auth_headers).status_code == 404


def test_get_other_user_blocked(client, auth_headers, seeded_tasks):
    """Another user cannot see tasks they don't own."""
    tid = seeded_tasks[0]["id"]

    client.post("/auth/register", json={
        "username": "intruder", "email": "i@ex.com", "password": "secret999",
    })
    r = client.post("/auth/login", data={"username": "intruder", "password": "secret999"})
    headers2 = {"Authorization": f"Bearer {r.json()['access_token']}"}

    assert client.get(f"/tasks/{tid}", headers=headers2).status_code == 404


def test_update_task(client, auth_headers, seeded_tasks):
    tid = seeded_tasks[0]["id"]
    r = client.patch(f"/tasks/{tid}", json={"status": "done", "title": "DONE"}, headers=auth_headers)
    assert r.status_code == 200
    b = r.json()
    assert b["status"] == "done"
    assert b["title"] == "DONE"
    assert b["priority"] == seeded_tasks[0]["priority"]    # unchanged


def test_update_not_found(client, auth_headers):
    assert client.patch("/tasks/99999", json={"title": "x"}, headers=auth_headers).status_code == 404


def test_delete_task(client, auth_headers, seeded_tasks):
    tid = seeded_tasks[0]["id"]
    assert client.delete(f"/tasks/{tid}", headers=auth_headers).status_code == 204
    assert client.get(f"/tasks/{tid}", headers=auth_headers).status_code == 404


def test_delete_not_found(client, auth_headers):
    assert client.delete("/tasks/99999", headers=auth_headers).status_code == 404


def test_tasks_isolated_between_users(client, auth_headers, seeded_tasks):
    """User B's task list should be empty — they can't see user A's tasks."""
    client.post("/auth/register", json={
        "username": "userb", "email": "b@ex.com", "password": "secret999",
    })
    r = client.post("/auth/login", data={"username": "userb", "password": "secret999"})
    headers_b = {"Authorization": f"Bearer {r.json()['access_token']}"}

    r = client.get("/tasks/", headers=headers_b)
    assert r.json()["total"] == 0
