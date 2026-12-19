from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt import ExpiredSignatureError, InvalidTokenError
from typing import Annotated

from app.database import Db
from app.models import User
from app.services import auth as auth_service
from app.services import users as user_service

# --------------------------------------------------------------------------------
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# --------------------------------------------------------------------------------
def get_current_user(
    session: Db,
    token: str = Depends(oauth2_scheme),
) -> User:
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not validate credentials or Token has expired",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = auth_service.decode_access_token(token)
        user_id = int(payload.get("sub",""))
        
    except ExpiredSignatureError:
        raise credentials_exception
    
    except (InvalidTokenError, TypeError, ValueError):
        raise credentials_exception


    user = user_service.get_user(session, user_id)
    if user is None:
        raise credentials_exception

    return user


# --------------------------------------------------------------------------------
def require_role(allowed_roles: list[str]):

    def check_role(
        current_user: User = Depends(get_current_user)
    ):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied"
            )

        return current_user

    return check_role



# --------------------------------------------------------------------------------
CurrentUser = Annotated[User, Depends(get_current_user)]

