"""Coding output schemas."""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from decimal import Decimal


class AssignedCodeCreate(BaseModel):
    """Assigned code creation schema."""
    code_id: UUID
    confidence: Optional[Decimal] = None
    rationale: Optional[str] = None
    spans_json: List[List[int]] = []  # [[start, end], ...] for text
    regions_json: List[Dict[str, Any]] = []  # [{type, coordinates}, ...] for images


class CodingSubmitRequest(BaseModel):
    """Human coding submission schema."""
    assigned_codes: List[AssignedCodeCreate]
    source_type: str = "human"  # "human" | "human_override"
    ai_output_id: Optional[UUID] = None  # if human_override, reference original AI output


class CodingSubmitResponse(BaseModel):
    """Coding submission response schema."""
    output_id: UUID
    item_id: UUID
    source_type: str
    assigned_codes_count: int
    message: str = "Coding submitted successfully"


class AssignedCodeResponse(BaseModel):
    """Assigned code response schema."""
    assigned_code_id: UUID
    code_id: UUID
    code_name: str
    confidence: Optional[Decimal] = None
    rationale: Optional[str] = None
    spans_json: List[List[int]] = []
    regions_json: List[Dict[str, Any]] = []
    
    class Config:
        from_attributes = True


class CodingOutputResponse(BaseModel):
    """Coding output response schema."""
    output_id: UUID
    source_type: str
    source_id: UUID
    source_name: Optional[str] = None
    timestamp: datetime
    assigned_codes: List[AssignedCodeResponse]
    
    class Config:
        from_attributes = True

