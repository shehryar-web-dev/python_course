"""Task CRUD routes — backed by SQLAlchemy."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from taskapi.auth import get_current_user
from taskapi.database import get_db
from taskapi.models import Task, TaskStatus, User
from taskapi.schemas import TaskCreate, TaskOut, TaskUpdate, PaginatedTasks

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/", response_model=PaginatedTasks)
def list_tasks(
    task_status: TaskStatus | None = Query(None, alias="status"),
    page:  int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PaginatedTasks:
    stmt = select(Task).where(Task.owner_id == current_user.id)
    if task_status:
        stmt = stmt.where(Task.status == task_status)

    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
    tasks = db.execute(
        stmt.order_by(Task.created_at.desc()).offset((page - 1) * limit).limit(limit)
    ).scalars().all()

    return PaginatedTasks(
        total=total,
        page=page,
        limit=limit,
        items=[TaskOut.model_validate(t) for t in tasks],
    )


@router.post("/", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    body: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskOut:
    task = Task(**body.model_dump(), owner_id=current_user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return TaskOut.model_validate(task)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskOut:
    task = db.get(Task, task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(404, "Task not found")
    return TaskOut.model_validate(task)


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    body: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TaskOut:
    task = db.get(Task, task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(404, "Task not found")

    for field, value in body.model_dump(exclude_none=True).items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return TaskOut.model_validate(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    task = db.get(Task, task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(404, "Task not found")
    db.delete(task)
    db.commit()
