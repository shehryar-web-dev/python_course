# ============================================================
# PHASE 5 — LESSON 4: JWT Authentication
# ============================================================
# Install: uv add python-jose[cryptography] passlib[bcrypt]
#
# JS comparison: like jsonwebtoken + bcrypt in Node.js.
# The pattern is identical — Python libraries just have different names.
# ============================================================
from datetime import datetime, timedelta, timezone
from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

app = FastAPI(title="JWT Auth Demo")

# ── Config ────────────────────────────────────────────────────
# In production: load from environment variables!
SECRET_KEY = "change-this-in-production-use-256-bit-random-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# JS: bcrypt.hash(password, 12)
# PY: pwd_context.hash(password)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2PasswordBearer reads the token from Authorization: Bearer <token>
# tokenUrl is the endpoint that issues tokens (used in /docs UI)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# ── Fake database ─────────────────────────────────────────────
class UserInDB(BaseModel):
    id: int
    username: str
    email: str
    hashed_password: str
    is_active: bool = True
    role: str = "user"

USERS_DB: dict[str, UserInDB] = {
    "alice": UserInDB(
        id=1,
        username="alice",
        email="alice@example.com",
        hashed_password=pwd_context.hash("secret123"),
        role="admin",
    ),
    "bob": UserInDB(
        id=2,
        username="bob",
        email="bob@example.com",
        hashed_password=pwd_context.hash("mypassword"),
        role="user",
    ),
}


# ── Pydantic models ───────────────────────────────────────────
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class TokenData(BaseModel):
    username: str
    role: str

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: str


# ══════════════════════════════════════════════════════════════
# PASSWORD UTILITIES
# ══════════════════════════════════════════════════════════════

def verify_password(plain: str, hashed: str) -> bool:
    """bcrypt comparison — timing-safe."""
    # JS: await bcrypt.compare(plain, hashed)
    return pwd_context.verify(plain, hashed)

def hash_password(password: str) -> str:
    """Hash a password with bcrypt."""
    # JS: await bcrypt.hash(password, 12)
    return pwd_context.hash(password)


# ══════════════════════════════════════════════════════════════
# JWT UTILITIES
# ══════════════════════════════════════════════════════════════

def create_access_token(data: dict, expires_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES) -> str:
    """Create a signed JWT access token.

    JS equivalent:
        jwt.sign({ ...data, exp: Math.floor(Date.now()/1000) + 60*30 }, SECRET_KEY)
    """
    payload = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    payload["exp"] = expire
    payload["iat"] = datetime.now(timezone.utc)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> TokenData:
    """Decode and validate a JWT token.

    JS equivalent:
        jwt.verify(token, SECRET_KEY)
    """
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role", "user")
        if username is None:
            raise credentials_error
        return TokenData(username=username, role=role)
    except JWTError:
        raise credentials_error


# ══════════════════════════════════════════════════════════════
# DEPENDENCIES
# ══════════════════════════════════════════════════════════════

def get_current_user(token: str = Depends(oauth2_scheme)) -> UserInDB:
    """Decode JWT and return the current user from the DB."""
    token_data = decode_token(token)
    user = USERS_DB.get(token_data.username)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    return user

def require_admin(current_user: UserInDB = Depends(get_current_user)) -> UserInDB:
    """Extend get_current_user with role check."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return current_user

# Annotated shorthand — cleaner at the call site:
CurrentUser = Annotated[UserInDB, Depends(get_current_user)]
AdminUser   = Annotated[UserInDB, Depends(require_admin)]


# ══════════════════════════════════════════════════════════════
# AUTH ROUTES
# ══════════════════════════════════════════════════════════════

@app.post("/auth/login", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends()):
    """Authenticate and issue a JWT.

    OAuth2PasswordRequestForm reads: form body with username + password fields.
    In /docs: click "Authorize" button — this endpoint powers it.
    """
    user = USERS_DB.get(form.username)
    if user is None or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        data={"sub": user.username, "role": user.role}
    )
    return TokenResponse(
        access_token=token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )

@app.post("/auth/refresh", response_model=TokenResponse)
def refresh_token(current_user: CurrentUser):
    """Issue a new token for an authenticated user."""
    token = create_access_token(
        data={"sub": current_user.username, "role": current_user.role}
    )
    return TokenResponse(access_token=token, expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60)


# ══════════════════════════════════════════════════════════════
# PROTECTED ROUTES
# ══════════════════════════════════════════════════════════════

@app.get("/me", response_model=UserOut)
def get_me(current_user: CurrentUser):
    """Any authenticated user can access this."""
    return UserOut(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        role=current_user.role,
    )

@app.get("/admin/users", response_model=list[UserOut])
def list_all_users(admin: AdminUser):
    """Only admins can list all users."""
    return [
        UserOut(id=u.id, username=u.username, email=u.email, role=u.role)
        for u in USERS_DB.values()
    ]

@app.delete("/admin/users/{username}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(username: str, admin: AdminUser):
    """Only admins can delete users."""
    if username not in USERS_DB:
        raise HTTPException(status_code=404, detail="User not found")
    if username == admin.username:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    del USERS_DB[username]


# ══════════════════════════════════════════════════════════════
# HOW TO TEST:
# 1. Start: uvicorn 04_auth_jwt:app --reload
# 2. Open: http://localhost:8000/docs
# 3. Click "Authorize" → enter: alice / secret123
# 4. Try GET /me — returns Alice's profile
# 5. Try GET /admin/users — works (Alice is admin)
# 6. Authorize as bob / mypassword
# 7. Try GET /admin/users — 403 Forbidden
# ══════════════════════════════════════════════════════════════

# ── JWT Token Anatomy ─────────────────────────────────────────
"""
JWT = header.payload.signature

Header:  {"alg": "HS256", "typ": "JWT"}
Payload: {"sub": "alice", "role": "admin", "exp": 1234567890, "iat": ...}
Signature: HMAC-SHA256(base64(header) + "." + base64(payload), SECRET_KEY)

The server verifies the signature on every request.
No DB lookup needed — the token IS the session.
Stateless: any server instance can verify without shared session store.

Expiry: exp claim is checked automatically by python-jose.
Refresh: issue a new token before the old one expires.
Logout: client discards the token (no server-side invalidation unless
        you maintain a token blacklist in Redis).
"""
