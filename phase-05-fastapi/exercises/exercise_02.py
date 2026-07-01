"""
Exercise 02 — Role-Based Access Control with Dependency Injection

Goal: Implement a require_role("admin") dependency factory.

Key insight: In Express you'd write middleware like:
    const requireRole = (role) => (req, res, next) => {
      if (req.user.role !== role) return res.status(403).json(...)
      next()
    }

In FastAPI the pattern is a *dependency factory*:
    def require_role(role: str):
        def check(current_user = Depends(get_current_user)):
            if current_user.role != role:
                raise HTTPException(403, ...)
        return check

    @router.get("/admin", dependencies=[Depends(require_role("admin"))])

Run:  uvicorn exercise_02:app --reload
Docs: http://localhost:8000/docs
"""
from datetime import datetime, timedelta, timezone
from enum import Enum

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

SECRET_KEY = "exercise-secret-key"
ALGORITHM  = "HS256"

app = FastAPI(title="RBAC Exercise")
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2  = OAuth2PasswordBearer(tokenUrl="/login")


# ── Domain types ──────────────────────────────────────────────
class Role(str, Enum):
    user  = "user"
    admin = "admin"


class User(BaseModel):
    id: int
    username: str
    role: Role


class UserInDB(User):
    hashed_password: str


# ── Fake user store ───────────────────────────────────────────
USERS: dict[str, UserInDB] = {
    "alice": UserInDB(id=1, username="alice", role=Role.admin,
                      hashed_password=pwd_ctx.hash("admin123")),
    "bob":   UserInDB(id=2, username="bob",   role=Role.user,
                      hashed_password=pwd_ctx.hash("user123")),
}


# ── Auth helpers ──────────────────────────────────────────────
def create_token(user: UserInDB) -> str:
    payload = {
        "sub": user.username,
        "role": user.role.value,
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2)) -> User:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload["sub"]
        role: str     = payload["role"]
    except (JWTError, KeyError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token",
                            headers={"WWW-Authenticate": "Bearer"})
    db_user = USERS.get(username)
    if db_user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
    return User(id=db_user.id, username=db_user.username, role=Role(role))


# ── RBAC dependency factory ───────────────────────────────────
def require_role(role: str):
    """
    Returns a dependency that checks the JWT role claim.
    Usage:
        @app.get("/admin", dependencies=[Depends(require_role("admin"))])
    Or, to also inject the user:
        @app.get("/admin")
        def admin(user: User = Depends(require_role("admin"))): ...
    """
    def _check(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role.value != role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires role: {role}",
            )
        return current_user
    return _check


# ── Routes ────────────────────────────────────────────────────
@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = USERS.get(form.username)
    if user is None or not pwd_ctx.verify(form.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Bad credentials")
    return {"access_token": create_token(user), "token_type": "bearer"}


@app.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return current_user


@app.get("/dashboard")
def dashboard(current_user: User = Depends(get_current_user)):
    """Any logged-in user can see the dashboard."""
    return {"message": f"Welcome, {current_user.username}!", "role": current_user.role}


@app.delete("/users/{username}")
def delete_user(
    username: str,
    admin: User = Depends(require_role("admin")),
):
    """Only admins can delete users."""
    return {"message": f"User '{username}' deleted by admin '{admin.username}'"}


@app.get("/admin/stats")
def admin_stats(_: User = Depends(require_role("admin"))):
    """Only admins — inject user as _ if you don't need it."""
    return {"total_users": len(USERS), "active_sessions": 42}


# ── Assertions ────────────────────────────────────────────────
if __name__ == "__main__":
    from fastapi.testclient import TestClient
    client = TestClient(app)

    # Log in as alice (admin)
    r = client.post("/login", data={"username": "alice", "password": "admin123"})
    assert r.status_code == 200
    admin_headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

    # Log in as bob (user)
    r = client.post("/login", data={"username": "bob", "password": "user123"})
    user_headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

    # Admin can access admin routes
    assert client.get("/admin/stats", headers=admin_headers).status_code == 200
    assert client.delete("/users/someone", headers=admin_headers).status_code == 200

    # Regular user gets 403 on admin routes
    assert client.get("/admin/stats", headers=user_headers).status_code == 403
    assert client.delete("/users/someone", headers=user_headers).status_code == 403

    # Both can access /dashboard
    assert client.get("/dashboard", headers=admin_headers).status_code == 200
    assert client.get("/dashboard", headers=user_headers).status_code == 200

    # Unauthenticated gets 401
    assert client.get("/dashboard").status_code == 401

    print("All RBAC assertions passed!")
