"""
Phase 6 — Lesson 2: SQLAlchemy ORM

The ORM maps Python classes → database tables.
Each class instance = one row. Relationships let you do user.posts.

JS comparison:
  SQLAlchemy ORM ≈ Sequelize models / Prisma client
  Session        ≈ a unit of work (like Sequelize's transaction/managed scope)
"""
from datetime import datetime, timezone
from sqlalchemy import (
    String, Integer, ForeignKey, Boolean, DateTime, Text, func,
    create_engine, event,
)
from sqlalchemy.orm import (
    DeclarativeBase, Mapped, mapped_column, relationship,
    Session, selectinload, joinedload,
)

engine = create_engine("sqlite:///:memory:", echo=False)


# ── 1. Declarative Base ───────────────────────────────────────
# All ORM models inherit from Base.
# Like `Model` in Sequelize or `models.Model` in Django

class Base(DeclarativeBase):
    pass


# ── 2. Model definitions ──────────────────────────────────────
# Mapped[type] + mapped_column() is the modern SQLAlchemy 2.0 style
# The type annotation IS the type hint AND the column type

class User(Base):
    __tablename__ = "users"

    id:         Mapped[int]      = mapped_column(primary_key=True)
    username:   Mapped[str]      = mapped_column(String(50), unique=True, nullable=False)
    email:      Mapped[str]      = mapped_column(String(100), unique=True, nullable=False)
    is_active:  Mapped[bool]     = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                  default=lambda: datetime.now(timezone.utc))

    # Relationship — like Sequelize's `hasMany`
    posts: Mapped[list["Post"]] = relationship("Post", back_populates="author",
                                               cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"


class Post(Base):
    __tablename__ = "posts"

    id:        Mapped[int] = mapped_column(primary_key=True)
    title:     Mapped[str] = mapped_column(String(200), nullable=False)
    body:      Mapped[str] = mapped_column(Text, nullable=False)
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    # Relationship — like Sequelize's `belongsTo`
    author: Mapped["User"] = relationship("User", back_populates="posts")

    def __repr__(self) -> str:
        return f"<Post id={self.id} title={self.title!r}>"


Base.metadata.create_all(engine)

print("=" * 60)
print("SQLAlchemy ORM — models created")
print("=" * 60)
print(f"Tables: {list(Base.metadata.tables.keys())}")


# ── 3. Session — the unit of work ─────────────────────────────
# Session tracks changes to objects and flushes them to the DB.
# Like Sequelize's `sequelize.sync()` / managed transaction scope.
# Always use `with Session(engine) as session:` — auto-closes on exit

print("\n" + "=" * 60)
print("3. CREATE — adding rows")
print("=" * 60)

with Session(engine) as session:
    alice = User(username="alice", email="alice@example.com")
    bob   = User(username="bob",   email="bob@example.com")
    session.add_all([alice, bob])
    session.commit()

    print(f"Created: {alice}")
    print(f"Created: {bob}")
    print(f"alice.id (set by DB after commit): {alice.id}")


# ── 4. READ — querying ────────────────────────────────────────
print("\n" + "=" * 60)
print("4. READ — querying")
print("=" * 60)

with Session(engine) as session:
    from sqlalchemy import select

    # Get all users — like Sequelize's User.findAll()
    all_users = session.execute(select(User)).scalars().all()
    print(f"All users: {all_users}")

    # Get by primary key — like User.findByPk(1)
    user = session.get(User, 1)
    print(f"get(User, 1): {user}")

    # Filter — like User.findOne({ where: { username: 'alice' } })
    alice = session.execute(
        select(User).where(User.username == "alice")
    ).scalar_one()
    print(f"Filter by username: {alice}")

    # Multiple filters
    stmt = (
        select(User)
        .where(User.is_active == True)
        .where(User.username.like("a%"))
        .order_by(User.created_at.desc())
        .limit(10)
    )
    results = session.execute(stmt).scalars().all()
    print(f"Complex filter: {results}")

    # Count — like User.count()
    from sqlalchemy import func
    count = session.execute(select(func.count(User.id))).scalar()
    print(f"Total users: {count}")


# ── 5. UPDATE ─────────────────────────────────────────────────
print("\n" + "=" * 60)
print("5. UPDATE")
print("=" * 60)

with Session(engine) as session:
    # Method 1: Load → modify → commit (ORM-style, triggers events)
    user = session.get(User, 2)
    user.is_active = False
    session.commit()
    print(f"Updated bob.is_active = {user.is_active}")

    # Method 2: Bulk update (Core-style, faster for many rows)
    from sqlalchemy import update
    session.execute(
        update(User).where(User.is_active == False).values(is_active=True)
    )
    session.commit()
    print("Bulk update: all users set to active")


# ── 6. DELETE ─────────────────────────────────────────────────
print("\n" + "=" * 60)
print("6. DELETE")
print("=" * 60)

with Session(engine) as session:
    # Add posts first so we can demonstrate cascade delete
    alice = session.get(User, 1)
    post1 = Post(title="Hello World", body="My first post!", author=alice)
    post2 = Post(title="Python Tips", body="Use type hints.", author=alice)
    session.add_all([post1, post2])
    session.commit()

    count_before = session.execute(select(func.count(Post.id))).scalar()
    print(f"Posts before delete: {count_before}")

    # Cascade delete: deleting alice also deletes her posts (cascade="all, delete-orphan")
    session.delete(alice)
    session.commit()

    count_after = session.execute(select(func.count(Post.id))).scalar()
    print(f"Posts after cascade delete of alice: {count_after}")


# ── 7. RELATIONSHIPS ─────────────────────────────────────────
print("\n" + "=" * 60)
print("7. RELATIONSHIPS — joins and eager loading")
print("=" * 60)

with Session(engine) as session:
    # Re-create data
    carol = User(username="carol", email="carol@ex.com")
    session.add(carol)
    session.flush()  # flush to get carol.id without committing

    p1 = Post(title="Carol's Post 1", body="Hello!", author=carol)
    p2 = Post(title="Carol's Post 2", body="World!", published=True, author=carol)
    session.add_all([p1, p2])
    session.commit()

    # Lazy loading (default) — posts loaded when accessed (N+1 risk!)
    user = session.get(User, carol.id)
    print(f"Lazy: {user.username} has {len(user.posts)} posts")

    # Eager loading with selectinload (avoids N+1 — runs 2 queries total)
    # Like Sequelize's { include: [Post] }
    stmt = select(User).where(User.id == carol.id).options(selectinload(User.posts))
    user = session.execute(stmt).scalar_one()
    print(f"Eager (selectin): {user.username} → {[p.title for p in user.posts]}")

    # joinedload — single JOIN query (good for one-to-one or small result sets)
    stmt = select(Post).options(joinedload(Post.author))
    posts = session.execute(stmt).unique().scalars().all()
    for p in posts:
        print(f"  Post '{p.title}' by {p.author.username}")


# ── 8. N+1 problem ────────────────────────────────────────────
print("\n" + "=" * 60)
print("8. N+1 PROBLEM — and how to avoid it")
print("=" * 60)

n_plus_one = """
The N+1 problem: if you load N users and then access each user.posts,
SQLAlchemy fires N extra queries (one per user).

Bad (N+1):
    users = session.execute(select(User)).scalars().all()
    for user in users:
        print(user.posts)  # each access fires a new SQL query!

Good (eager load — 2 queries total):
    stmt = select(User).options(selectinload(User.posts))
    users = session.execute(stmt).scalars().all()
    for user in users:
        print(user.posts)  # already loaded, no extra query

JS analogy: same as forgetting { include: [Post] } in Sequelize.

selectinload  → separate SELECT ... WHERE user_id IN (1, 2, 3)  [recommended]
joinedload    → JOIN in the same query  [good for 1-to-1]
lazy="dynamic" → gives you a Query object, load on demand
"""
print(n_plus_one)

print("Lesson 2 complete — run lesson 3 for Alembic migrations!")
