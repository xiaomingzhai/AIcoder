"""User schemas."""
from pydantic import BaseModel
from typing import Optional
from uuid import UUID


class UserResponse(BaseModel):
    """User response schema."""
    user_id: UUID
    email: str
    name: Optional[str] = None
    
    class Config:
        from_attributes = True

