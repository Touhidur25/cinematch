
from pydantic import BaseModel, Field


class UserStatusUpdate(BaseModel):
    is_active: bool


class AdminUserListResponse(BaseModel):
    total: int
    users: list[dict]


class AdminUserStatusResponse(BaseModel):
    message: str
    user_id: int
    is_active: bool
