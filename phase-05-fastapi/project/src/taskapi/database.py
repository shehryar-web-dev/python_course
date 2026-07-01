"""In-memory database — replace with SQLAlchemy in Phase 6."""
from datetime import datetime, timezone
from taskapi.models import UserInDB, TaskInDB


def _now() -> datetime:
    return datetime.now(timezone.utc)


class InMemoryDB:
    """Thread-safe-ish in-memory store for demo purposes."""

    def __init__(self) -> None:
        self._users: dict[int, UserInDB] = {}
        self._tasks: dict[int, TaskInDB] = {}
        self._user_id_seq = 0
        self._task_id_seq = 0

    # ── User operations ───────────────────────────────────────

    def create_user(self, **kwargs) -> UserInDB:
        self._user_id_seq += 1
        user = UserInDB(id=self._user_id_seq, created_at=_now(), **kwargs)
        self._users[user.id] = user
        return user

    def get_user_by_id(self, user_id: int) -> UserInDB | None:
        return self._users.get(user_id)

    def get_user_by_username(self, username: str) -> UserInDB | None:
        return next((u for u in self._users.values() if u.username == username), None)

    def get_user_by_email(self, email: str) -> UserInDB | None:
        return next((u for u in self._users.values() if u.email == email), None)

    def list_users(self) -> list[UserInDB]:
        return list(self._users.values())

    # ── Task operations ───────────────────────────────────────

    def create_task(self, **kwargs) -> TaskInDB:
        self._task_id_seq += 1
        now = _now()
        task = TaskInDB(id=self._task_id_seq, created_at=now, updated_at=now, **kwargs)
        self._tasks[task.id] = task
        return task

    def get_task(self, task_id: int) -> TaskInDB | None:
        return self._tasks.get(task_id)

    def list_tasks(
        self,
        owner_id: int | None = None,
        status: str | None = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[TaskInDB], int]:
        tasks = list(self._tasks.values())
        if owner_id is not None:
            tasks = [t for t in tasks if t.owner_id == owner_id]
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        total = len(tasks)
        offset = (page - 1) * limit
        return tasks[offset : offset + limit], total

    def update_task(self, task_id: int, **updates) -> TaskInDB | None:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        updated = task.model_copy(update={**updates, "updated_at": _now()})
        self._tasks[task_id] = updated
        return updated

    def delete_task(self, task_id: int) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def reset(self) -> None:
        """Used in tests to clear state between tests."""
        self.__init__()


# Singleton — shared across the entire app lifetime
db = InMemoryDB()
