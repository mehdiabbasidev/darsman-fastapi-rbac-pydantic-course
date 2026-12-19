from __future__ import annotations
from datetime import datetime

from pydantic import (
    BaseModel, 
    ConfigDict, 
    EmailStr, 
    field_validator)

from app.models.enums import UserRole


# ---------------------------------------------------------------------------
class UserUpdate(BaseModel):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()

# ---------------------------------------------------------------------------
class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: UserRole
    created_at: datetime | None = None

# ---------------------------------------------------------------------------
class ProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    full_name: str
    avatar_url: str | None = None
    bio: str | None = None
    created_at: datetime | None = None
