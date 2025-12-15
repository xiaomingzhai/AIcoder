"""Health check schemas."""
from pydantic import BaseModel
from typing import Dict, Any, Optional


class HealthCheckResponse(BaseModel):
    """Basic health check response."""
    status: str
    service: str


class DetailedHealthCheckResponse(BaseModel):
    """Detailed health check response."""
    status: str
    service: str
    checks: Dict[str, Dict[str, Any]]

