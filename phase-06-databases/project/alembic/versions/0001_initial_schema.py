"""Initial schema — users and tasks tables.

Revision ID: 0001
Revises:
Create Date: 2026-07-01
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None    # first migration — no parent
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id",              sa.Integer(),     primary_key=True),
        sa.Column("username",        sa.String(50),    nullable=False, unique=True),
        sa.Column("email",           sa.String(100),   nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(200),   nullable=False),
        sa.Column("is_active",       sa.Boolean(),     nullable=False, server_default="1"),
        sa.Column("created_at",      sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "tasks",
        sa.Column("id",          sa.Integer(),  primary_key=True),
        sa.Column("title",       sa.String(200), nullable=False),
        sa.Column("description", sa.Text(),      nullable=False, server_default=""),
        sa.Column("status",      sa.String(20),  nullable=False, server_default="todo"),
        sa.Column("priority",    sa.String(20),  nullable=False, server_default="medium"),
        sa.Column("owner_id",    sa.Integer(),   sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at",  sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at",  sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_tasks_owner_id", "tasks", ["owner_id"])


def downgrade() -> None:
    op.drop_index("ix_tasks_owner_id", table_name="tasks")
    op.drop_table("tasks")
    op.drop_table("users")
