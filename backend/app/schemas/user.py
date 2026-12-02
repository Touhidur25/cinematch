
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Registration Request
class UserRegister(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100,
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
    )


# Login Request
class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128,
    )


# User Profile Update Request
class UserUpdate(BaseModel):

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    email: EmailStr | None = None


# User Response
class UserResponse(BaseModel):

    id: int
    full_name: str
    email: EmailStr
    is_active: bool
    is_admin: bool

    created_at: datetime
    updated_at: datetime

    name_updated_at: datetime | None = None
    email_updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


# Login Response
class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"
