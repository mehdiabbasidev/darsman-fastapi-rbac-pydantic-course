from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.database import Db
from app.auth import CurrentUser
from app.models import UserRole
from app.schemas.auth import RegisterIn, TokenOut
from app.schemas.user import UserRead
from app.services import auth as auth_service
from app.services import users as user_service

# --------------------------------------------------------------------------------
router = APIRouter(prefix="/auth", tags=["auth"])

# --------------------------------------------------------------------------------
# POST /auth/register
@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED,)
def register(
    data: RegisterIn,
    session: Db,
):
    
    if user_service.get_user_by_email(session, data.email):
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    password_hash = auth_service.hash_password(data.password)

    return user_service.create_user(
        session=session,
        email=data.email,
        password_hash=password_hash,
        role=UserRole.USER.value,
    )


# --------------------------------------------------------------------------------
# POST /auth/login
@router.post("/login", response_model=TokenOut)
def login(
    session: Db,
    data: OAuth2PasswordRequestForm = Depends(),
):
    user = auth_service.authenticate_user(
        session,
        email=data.username,
        password=data.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth_service.create_access_token(user.id)

    return TokenOut(access_token=access_token)


# --------------------------------------------------------------------------------
# GET /auth/me
@router.get("/me", response_model=UserRead)
def get_me(
    current_user:CurrentUser
):
    return current_user
