"""SQLAlchemy ORM models — one class = one DB table."""
from datetime import datetime, timezone
from enum import Enum as PyEnum

from sqlalchemy import String, Integer, Boolean, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from taskapi.database import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


class TaskStatus(str, PyEnum):
    todo        = "todo"
    in_progress = "in_progress"
    done        = "done"


class Priority(str, PyEnum):
    low    = "low"
    medium = "medium"
    high   = "high"


class User(Base):
    __tablename__ = "users"

    id:              Mapped[int]      = mapped_column(Integer, primary_key=True)
    username:        Mapped[str]      = mapped_column(String(50), unique=True, nullable=False)
    email:           Mapped[str]      = mapped_column(String(100), unique=True, nullable=False)
    hashed_password: Mapped[str]      = mapped_column(String(200), nullable=False)
    is_active:       Mapped[bool]     = mapped_column(Boolean, default=True)
    created_at:      Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)

    tasks: Mapped[list["Task"]] = relationship(
        "Task", back_populates="owner", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"


class Task(Base):
    __tablename__ = "tasks"

    id:          Mapped[int]        = mapped_column(Integer, primary_key=True)
    title:       Mapped[str]        = mapped_column(String(200), nullable=False)
    description: Mapped[str]        = mapped_column(Text, default="")
    status:      Mapped[TaskStatus] = mapped_column(
        Enum(TaskStatus, name="taskstatus"), default=TaskStatus.todo
    )
    priority:    Mapped[Priority]   = mapped_column(
        Enum(Priority, name="priority"), default=Priority.medium
    )
    owner_id:    Mapped[int]        = mapped_column(ForeignKey("users.id"), nullable=False)
    created_at:  Mapped[datetime]   = mapped_column(DateTime(timezone=True), default=_now)
    updated_at:  Mapped[datetime]   = mapped_column(DateTime(timezone=True), default=_now,
                                                     onupdate=_now)

    owner: Mapped["User"] = relationship("User", back_populates="tasks")

    def __repr__(self) -> str:
        return f"<Task id={self.id} title={self.title!r} status={self.status}>"
