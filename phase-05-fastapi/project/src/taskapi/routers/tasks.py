"""Task CRUD routes."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from taskapi.models import (
    TaskCreate, TaskUpdate, TaskOut, TaskStatus, PaginatedTasks, UserInDB,
)
from taskapi.database import db
from taskapi.auth import get_current_user

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/", response_model=PaginatedTasks)
def list_tasks(
    status: TaskStatus | None = Query(None, description="Filter by status"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: UserInDB = Depends(get_current_user),
) -> PaginatedTasks:
    """List tasks owned by the current user."""
    tasks, total = db.list_tasks(
        owner_id=current_user.id,
        status=status.value if status else None,
        page=page,
        limit=limit,
    )
    return PaginatedTasks(
        total=total,
        page=page,
        limit=limit,
        items=[TaskOut(**t.model_dump()) for t in tasks],
    )


@router.post("/", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    body: TaskCreate,
    current_user: UserInDB = Depends(get_current_user),
) -> TaskOut:
    task = db.create_task(owner_id=current_user.id, **body.model_dump())
    return TaskOut(**task.model_dump())


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    current_user: UserInDB = Depends(get_current_user),
) -> TaskOut:
    task = db.get_task(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskOut(**task.model_dump())


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    body: TaskUpdate,
    current_user: UserInDB = Depends(get_current_user),
) -> TaskOut:
    task = db.get_task(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")

    updates = body.model_dump(exclude_none=True)
    updated = db.update_task(task_id, **updates)
    return TaskOut(**updated.model_dump())


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    task = db.get_task(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete_task(task_id)
