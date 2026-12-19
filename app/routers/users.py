from typing import Annotated
from fastapi import APIRouter, HTTPException, Response, Depends, status, Path, Query

from app.database import Db
from app.services import users as user_service
from app.auth import CurrentUser, require_role
from app.models import User
from app.schemas.user import ProfileRead, UserRead, UserUpdate

# --------------------------------------------------------------------------------
router = APIRouter(prefix="/users", tags=["users"])

# --------------------------------------------------------------------------------
def ensure_owner(
        user_id: int, 
        current_user: User) -> None:
    
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only modify your own account",
        )

# --------------------------------------------------------------------------------
# GET /users
@router.get("", response_model=list[UserRead])
def get_users(
        session: Db,

        skip: Annotated[int, Query(ge=0, description="Number of items to skip."),] = 0,

        limit: Annotated[int, Query(ge=1, le=100, description="Maximum number of items to return."),] = 2,

    ):

    return user_service.get_users(session, skip=skip, limit=limit)


# --------------------------------------------------------------------------------
# GET /users/{user_id}
@router.get("/{user_id}", response_model=UserRead)
def get_user(
        user_id: Annotated[int, Path(ge=1, le=3, description="The id of the user.", examples=[1]),], 
            
        session: Db
    ):

    user = user_service.get_user(session, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user
    
# --------------------------------------------------------------------------------
# GET /users/{user_id}/profile
@router.get("/{user_id}/profile", response_model=ProfileRead)
def get_user_profile(
        user_id: Annotated[
            int,
            Path(ge=1, description="The id of the user.", examples=[1]),], 

        session: Db,

        current_user: CurrentUser,
    ):
    
    ensure_owner(user_id, current_user)
    
    if user_service.get_user(session, user_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    profile = user_service.get_profile(session, user_id)

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )

    return profile

# --------------------------------------------------------------------------------
# PUT /users/{user_id}
@router.put("/{user_id}", response_model=UserRead)
def update_user(
        user_id: Annotated[
            int,
            Path(ge=1, description="The id of the user.", examples=[1]),], 

        data: UserUpdate,

        session: Db,

        current_user: Annotated[User, Depends(require_role(["admin", "editor"]))]
    ):

    user = user_service.get_user(session, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    existing_user = user_service.get_user_by_email(session, data.email)
    if existing_user and existing_user.id != user_id:
        raise HTTPException(status_code=400, detail="Email already exists")

    return user_service.update_user(session, user, data.email)


# --------------------------------------------------------------------------------
# DELETE /users/{user_id}
@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
        user_id: Annotated[
            int,
            Path(ge=1, description="The id of the user.", examples=[1]),], 

        session: Db,

        current_user: Annotated[User, Depends(require_role(["admin"]))],
    ):
    
    user = user_service.get_user(session, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found" )

    user_service.delete_user(session, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
