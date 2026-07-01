"""Auth routes: register + login."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from taskapi import auth as auth_utils
from taskapi.database import get_db
from taskapi.models import User
from taskapi.schemas import TokenResponse, UserCreate, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(body: UserCreate, db: Session = Depends(get_db)) -> UserOut:
    if db.execute(select(User).where(User.username == body.username)).scalar_one_or_none():
        raise HTTPException(400, "Username already taken")
    if db.execute(select(User).where(User.email == body.email)).scalar_one_or_none():
        raise HTTPException(400, "Email already registered")

    user = User(
        username=body.username,
        email=body.email,
        hashed_password=auth_utils.hash_password(body.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserOut.model_validate(user)


@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> TokenResponse:
    user = db.execute(
        select(User).where(User.username == form.username)
    ).scalar_one_or_none()

    if user is None or not auth_utils.verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = auth_utils.create_access_token(user.id, user.username)
    return TokenResponse(access_token=token)
