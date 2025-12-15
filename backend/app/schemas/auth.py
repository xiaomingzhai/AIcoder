"""Authentication schemas."""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from uuid import UUID


class LoginRequest(BaseModel):
    """Login request schema."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response schema."""
    user_id: UUID
    email: str
    name: Optional[str] = None
    
    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """Login response schema."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600
    user: UserResponse


class RegisterRequest(BaseModel):
    """Registration request schema."""
    email: EmailStr
    password: str
    name: Optional[str] = None


class RegisterResponse(BaseModel):
    """Registration response schema."""
    user_id: UUID
    email: str
    name: Optional[str] = None
    message: str = "User created successfully"

