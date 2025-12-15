"""Task queue schemas."""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class TaskProgress(BaseModel):
    """Task progress schema."""
    total: int
    processed: int
    failed: int
    percentage: float


class TaskStatusResponse(BaseModel):
    """Task status response schema."""
    task_id: UUID
    status: str  # "queued" | "processing" | "completed" | "failed"
    progress: Optional[TaskProgress] = None
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

