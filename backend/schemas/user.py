from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class RegisterSchema(BaseModel):
    username: str = Field(min_length=4, max_length=50)
    email: str = Field(min_length=4, max_length=50)
    password: str = Field(min_length=8, max_length=20)


class UserResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    username: str = Field(min_length=4, max_length=50)
    email: str = Field(min_length=4, max_length=50)
    is_active: bool = Field(default=True)
    created_at: datetime

class LoginSchema(BaseModel):
    email: str = Field(min_length=4, max_length=50)
    password: str = Field(min_length=8, max_length=20)


class LoginResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    access_token: str
    refresh_token: str
    token_type: str = Field(default="bearer")


class RefreshSchema(BaseModel):

    refresh_token: str = Field(min_length=1)