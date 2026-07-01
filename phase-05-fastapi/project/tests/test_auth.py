"""Tests for /auth/register and /auth/login routes."""


def test_register_success(client):
    r = client.post("/auth/register", json={
        "username": "alice",
        "email": "alice@example.com",
        "password": "supersecret",
    })
    assert r.status_code == 201
    body = r.json()
    assert body["username"] == "alice"
    assert body["email"] == "alice@example.com"
    assert "id" in body
    assert "created_at" in body
    assert "hashed_password" not in body


def test_register_duplicate_username(client):
    payload = {"username": "bob", "email": "bob@example.com", "password": "secret123"}
    client.post("/auth/register", json=payload)
    r = client.post("/auth/register", json={**payload, "email": "bob2@example.com"})
    assert r.status_code == 400
    assert "Username" in r.json()["detail"]


def test_register_duplicate_email(client):
    payload = {"username": "carol", "email": "carol@example.com", "password": "secret123"}
    client.post("/auth/register", json=payload)
    r = client.post("/auth/register", json={**payload, "username": "carol2"})
    assert r.status_code == 400
    assert "Email" in r.json()["detail"]


def test_register_password_too_short(client):
    r = client.post("/auth/register", json={
        "username": "dave",
        "email": "dave@example.com",
        "password": "short",  # < 8 chars
    })
    assert r.status_code == 422


def test_register_invalid_username_chars(client):
    r = client.post("/auth/register", json={
        "username": "bad user!",
        "email": "bad@example.com",
        "password": "secret123",
    })
    assert r.status_code == 422


def test_login_success(client):
    client.post("/auth/register", json={
        "username": "eve",
        "email": "eve@example.com",
        "password": "secret123",
    })
    r = client.post("/auth/login", data={"username": "eve", "password": "secret123"})
    assert r.status_code == 200
    body = r.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post("/auth/register", json={
        "username": "frank",
        "email": "frank@example.com",
        "password": "correct123",
    })
    r = client.post("/auth/login", data={"username": "frank", "password": "wrongpass"})
    assert r.status_code == 401


def test_login_unknown_user(client):
    r = client.post("/auth/login", data={"username": "ghost", "password": "secret123"})
    assert r.status_code == 401


def test_get_me(client, auth_headers):
    r = client.get("/users/me", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["username"] == "testuser"


def test_get_me_unauthenticated(client):
    r = client.get("/users/me")
    assert r.status_code == 401
