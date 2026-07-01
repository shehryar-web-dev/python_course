"""Auth routes: register, login."""
from fastapi import APIRouter, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends
from taskapi.models import UserCreate, UserOut, TokenResponse
from taskapi.database import db
from taskapi import auth as auth_utils

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(body: UserCreate) -> UserOut:
    if db.get_user_by_username(body.username):
        raise HTTPException(status_code=400, detail="Username already taken")
    if db.get_user_by_email(body.email):
        raise HTTPException(status_code=400, detail="Email already registered")

    user = db.create_user(
        username=body.username,
        email=body.email,
        hashed_password=auth_utils.hash_password(body.password),
    )
    return UserOut(**user.model_dump())


@router.post("/login", response_model=TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends()) -> TokenResponse:
    user = db.get_user_by_username(form.username)
    if user is None or not auth_utils.verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = auth_utils.create_access_token(user.id, user.username)
    return TokenResponse(access_token=token)
