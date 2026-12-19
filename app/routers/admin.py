from fastapi import APIRouter, Depends, HTTPException, status

from app.database import Db
from app.models.user import User
from app.models.enums import UserRole
from app.auth import require_role
from app.schemas.admin import AdminUserCreate
from app.schemas.user import  UserRead
from app.services import auth as auth_service
from app.services import users as user_service


# ---------------------------------------------------------------------------
router = APIRouter(prefix="/admin", tags=["Admin"])

# ---------------------------------------------------------------------------
# POST /admin/users
@router.post(
    "/users",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
)
def admin_create_user(
    data: AdminUserCreate,
    session: Db,
    current_user: User = Depends(require_role([UserRole.ADMIN])),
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
        role=data.role.value,
    )
