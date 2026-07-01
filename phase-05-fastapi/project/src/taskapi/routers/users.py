"""User profile routes."""
from fastapi import APIRouter, Depends
from taskapi.models import UserOut, UserInDB
from taskapi.auth import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
def get_me(current_user: UserInDB = Depends(get_current_user)) -> UserOut:
    """Return the currently authenticated user's profile."""
    return UserOut(**current_user.model_dump())
