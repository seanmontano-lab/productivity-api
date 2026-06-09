from pydantic import BaseModel, Field
from typing import Optional as Opt
from datetime import datetime


class UserBase(BaseModel):
    email: str = Field(..., max_length=255)
    name: str = Field(..., max_length=255)
    role: str = Field(..., max_length=50)


class UserCreate(UserBase):
    firebase_uid: Opt[str] = Field(None, max_length=255)


class UserUpdate(BaseModel):
    email: Opt[str] = Field(None, max_length=255)
    name: Opt[str] = Field(None, max_length=255)
    role: Opt[str] = Field(None, max_length=50)
    firebase_uid: Opt[str] = Field(None, max_length=255)
    is_active: Opt[bool] = None


class UserResponse(UserBase):
    id: int
    firebase_uid: Opt[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserAuthResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str
    firebase_uid: Opt[str]

    class Config:
        from_attributes = True
