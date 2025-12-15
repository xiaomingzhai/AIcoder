"""Export schemas."""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID


class ExportRequest(BaseModel):
    """Export request schema."""
    format: str = "csv"  # "csv" | "xlsx" | "json"
    include_codes: bool = True
    include_metrics: bool = False


class ExportResponse(BaseModel):
    """Export response schema."""
    export_id: UUID
    status: str  # "ready" | "processing"
    download_url: Optional[str] = None
    expires_at: Optional[datetime] = None

