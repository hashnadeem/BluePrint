from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)
    role: Literal["admin", "member"] = "member"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # allows .model_validate(orm_object)

    id: int
    name: str
    email: EmailStr
    role: str
    created_at: datetime
