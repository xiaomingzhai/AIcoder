"""Data item schemas."""
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class ColumnMapping(BaseModel):
    """Column mapping schema."""
    text_column: Optional[str] = None
    image_column: Optional[str] = None
    id_column: Optional[str] = None
    metadata_columns: List[str] = []


class UploadOptions(BaseModel):
    """Upload options schema."""
    skip_duplicates: bool = True
    batch_size: int = 100


class DataUploadRequest(BaseModel):
    """Data upload request schema."""
    project_id: UUID
    column_mapping: ColumnMapping
    options: Optional[UploadOptions] = UploadOptions()


class DataUploadResponse(BaseModel):
    """Data upload response schema."""
    task_id: UUID
    status: str
    message: str
    estimated_items: int = 0


class DataItemResponse(BaseModel):
    """Data item response schema."""
    item_id: UUID
    project_id: UUID
    modality: str  # "text" | "image"
    content_text: Optional[str] = None
    storage_url: Optional[str] = None
    is_gold_standard: bool
    metadata: Dict[str, Any] = {}
    created_at: datetime
    
    class Config:
        from_attributes = True


class DataItemListResponse(BaseModel):
    """Data item list response schema."""
    items: List[DataItemResponse]
    pagination: Dict[str, Any]

