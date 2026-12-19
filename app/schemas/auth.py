from __future__ import annotations

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ValidationInfo,
    field_validator,
    model_validator,
)


# ---------------------------------------------------------------------------
class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    confirm_password: str = Field(min_length=6, max_length=128)


    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()


    @field_validator("confirm_password")
    @classmethod
    def confirm_password_must_match(cls, value: str, info: ValidationInfo) -> str:
        if value != info.data.get("password"):
            raise ValueError("passwords do not match")
        return value



    @model_validator(mode="after")
    def password_must_differ_from_email(self) -> RegisterIn:
        if self.password.lower() == self.email:
            raise ValueError("password must not be the same as email")
        return self


# ---------------------------------------------------------------------------
class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
