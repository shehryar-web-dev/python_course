"""Auth route tests — database-backed version."""


def test_register_success(client):
    r = client.post("/auth/register", json={
        "username": "alice",
        "email": "alice@example.com",
        "password": "supersecret",
    })
    assert r.status_code == 201
    body = r.json()
    assert body["username"] == "alice"
    assert "hashed_password" not in body
    assert "id" in body


def test_register_duplicate_username(client):
    p = {"username": "bob", "email": "bob@example.com", "password": "secret123"}
    client.post("/auth/register", json=p)
    r = client.post("/auth/register", json={**p, "email": "bob2@example.com"})
    assert r.status_code == 400


def test_register_duplicate_email(client):
    p = {"username": "carol", "email": "carol@example.com", "password": "secret123"}
    client.post("/auth/register", json=p)
    r = client.post("/auth/register", json={**p, "username": "carol2"})
    assert r.status_code == 400


def test_register_password_too_short(client):
    r = client.post("/auth/register", json={
        "username": "dave", "email": "dave@example.com", "password": "short",
    })
    assert r.status_code == 422


def test_login_success(client):
    client.post("/auth/register", json={
        "username": "eve", "email": "eve@example.com", "password": "secret123",
    })
    r = client.post("/auth/login", data={"username": "eve", "password": "secret123"})
    assert r.status_code == 200
    assert "access_token" in r.json()
    assert r.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post("/auth/register", json={
        "username": "frank", "email": "frank@example.com", "password": "correct123",
    })
    assert client.post("/auth/login", data={"username": "frank", "password": "wrong"}).status_code == 401


def test_login_unknown_user(client):
    assert client.post("/auth/login", data={"username": "ghost", "password": "x"}).status_code == 401


def test_get_me(client, auth_headers):
    r = client.get("/users/me", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["username"] == "testuser"


def test_get_me_unauthenticated(client):
    assert client.get("/users/me").status_code == 401
