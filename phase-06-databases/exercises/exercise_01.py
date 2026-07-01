"""
Exercise 01 — SQLAlchemy Query with Join, Filter, Pagination

Goal: Write a SQLAlchemy query that:
  1. JOINs users and tasks
  2. Filters by task status AND user is_active
  3. Paginates results
  4. Returns total count

JS comparison (Sequelize):
  Task.findAndCountAll({
    include: [{ model: User, where: { is_active: true } }],
    where: { status: 'todo' },
    offset: (page-1)*limit,
    limit,
  })

Run: python exercise_01.py
"""
from datetime import datetime, timezone
from sqlalchemy import create_engine, String, Integer, Boolean, DateTime, Text, ForeignKey, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session, sessionmaker, joinedload

engine = create_engine("sqlite:///:memory:", echo=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id:        Mapped[int]  = mapped_column(primary_key=True)
    username:  Mapped[str]  = mapped_column(String(50), unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    tasks:     Mapped[list["Task"]] = relationship("Task", back_populates="owner")


class Task(Base):
    __tablename__ = "tasks"
    id:       Mapped[int] = mapped_column(primary_key=True)
    title:    Mapped[str] = mapped_column(String(200))
    status:   Mapped[str] = mapped_column(String(20), default="todo")
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    owner:    Mapped["User"] = relationship("User", back_populates="tasks")


Base.metadata.create_all(engine)
SessionLocal = sessionmaker(bind=engine)


# ── Seed data ─────────────────────────────────────────────────
with Session(engine) as s:
    alice = User(username="alice", is_active=True)
    bob   = User(username="bob",   is_active=False)   # inactive user
    s.add_all([alice, bob])
    s.flush()

    tasks = [
        Task(title="Alice todo 1",  status="todo",        owner=alice),
        Task(title="Alice todo 2",  status="todo",        owner=alice),
        Task(title="Alice done",    status="done",        owner=alice),
        Task(title="Bob todo",      status="todo",        owner=bob),    # bob is inactive
    ]
    s.add_all(tasks)
    s.commit()


# ── YOUR TASK: write this function ────────────────────────────
def get_tasks_with_active_owners(
    db: Session,
    status: str = "todo",
    page: int = 1,
    limit: int = 10,
) -> tuple[list[dict], int]:
    """
    Return (tasks, total) where:
    - task.status == status
    - task.owner.is_active == True
    - paginated by page/limit
    - each result dict has: id, title, status, owner_username
    """
    # Base query with JOIN
    stmt = (
        select(Task)
        .join(Task.owner)                          # JOIN users ON tasks.owner_id = users.id
        .where(Task.status == status)              # filter by status
        .where(User.is_active == True)             # only active users
        .options(joinedload(Task.owner))           # eager load owner (avoid N+1)
    )

    # Count total (before pagination)
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.execute(count_stmt).scalar_one()

    # Apply pagination
    paginated = stmt.offset((page - 1) * limit).limit(limit)
    tasks = db.execute(paginated).unique().scalars().all()

    results = [
        {
            "id": t.id,
            "title": t.title,
            "status": t.status,
            "owner_username": t.owner.username,
        }
        for t in tasks
    ]
    return results, total


# ── Tests ─────────────────────────────────────────────────────
with Session(engine) as db:
    results, total = get_tasks_with_active_owners(db, status="todo")

    print(f"Found {total} todo tasks from active users:")
    for r in results:
        print(f"  {r}")

    # Should only show alice's todos (2), not bob's (bob is inactive)
    assert total == 2, f"Expected 2, got {total}"
    assert all(r["owner_username"] == "alice" for r in results)
    print("\nPagination test:")
    page1, total = get_tasks_with_active_owners(db, status="todo", page=1, limit=1)
    page2, _     = get_tasks_with_active_owners(db, status="todo", page=2, limit=1)
    assert len(page1) == 1
    assert len(page2) == 1
    assert page1[0]["id"] != page2[0]["id"]
    print(f"  Page 1: {page1[0]['title']}")
    print(f"  Page 2: {page2[0]['title']}")

print("\nAll assertions passed!")
