from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from app.db.models import UserRole

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str
    role: UserRole
    created_at: datetime

class TokenResponse(BaseModel):
    token: str
    user: UserResponse