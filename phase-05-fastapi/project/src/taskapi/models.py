"""Pydantic models — request/response schemas."""
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, EmailStr, Field


class TaskStatus(str, Enum):
    todo        = "todo"
    in_progress = "in_progress"
    done        = "done"

class Priority(str, Enum):
    low    = "low"
    medium = "medium"
    high   = "high"


# ── Auth models ───────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── User models ───────────────────────────────────────────────
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=30, pattern=r"^[a-zA-Z0-9_]+$")
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

class UserInDB(UserOut):
    hashed_password: str


# ── Task models ───────────────────────────────────────────────
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    status: TaskStatus = TaskStatus.todo
    priority: Priority = Priority.medium

class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    status: TaskStatus | None = None
    priority: Priority | None = None

class TaskOut(BaseModel):
    id: int
    title: str
    description: str
    status: TaskStatus
    priority: Priority
    owner_id: int
    created_at: datetime
    updated_at: datetime

class TaskInDB(TaskOut):
    pass


# ── List response (pagination envelope) ──────────────────────
class PaginatedTasks(BaseModel):
    total: int
    page: int
    limit: int
    items: list[TaskOut]
