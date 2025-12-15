"""API key schemas."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID


class APIKeyCreate(BaseModel):
    """API key creation schema."""
    provider: str  # "openai", "anthropic", "google"
    api_key: str
    test_connection: bool = True


class APIKeyResponse(BaseModel):
    """API key response schema (metadata only, no decrypted key)."""
    key_id: UUID
    provider: str
    created_at: datetime
    last_validated: Optional[datetime] = None
    status: str
    
    class Config:
        from_attributes = True


class APIKeyListResponse(BaseModel):
    """API key list response schema."""
    keys: list[APIKeyResponse]

