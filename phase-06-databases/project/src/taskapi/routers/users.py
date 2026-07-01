"""User profile routes."""
from fastapi import APIRouter, Depends
from taskapi.auth import get_current_user
from taskapi.models import User
from taskapi.schemas import UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(current_user)
