"""Project schemas."""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class ProjectCreate(BaseModel):
    """Project creation schema."""
    name: str
    description: Optional[str] = None
    status: str = "draft"  # "draft", "active", "archived"


class ProjectUpdate(BaseModel):
    """Project update schema."""
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ProjectResponse(BaseModel):
    """Project response schema."""
    project_id: UUID
    owner_id: UUID
    name: str
    description: Optional[str] = None
    status: str
    metadata: Dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProjectSummary(BaseModel):
    """Project summary for list view."""
    project_id: UUID
    name: str
    description: Optional[str] = None
    status: str
    owner_id: UUID
    owner_name: Optional[str] = None
    item_count: int = 0
    coder_count: int = 0
    created_at: datetime


class ProjectListResponse(BaseModel):
    """Project list response schema."""
    projects: list[ProjectSummary]
    total: int

