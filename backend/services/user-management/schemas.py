from pydantic import BaseModel, EmailStr
from typing import Optional
import uuid

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: str
    department: Optional[str] = None
    is_active: Optional[bool] = True

class UserCreate(UserBase):
    password_hash: str

class UserRead(UserBase):
    id: uuid.UUID
    class Config:
        orm_mode = True