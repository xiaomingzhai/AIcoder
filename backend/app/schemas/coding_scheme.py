"""Coding scheme schemas."""
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class CodeDefinitionCreate(BaseModel):
    """Code definition creation schema."""
    name: str
    modality: str  # "text", "image", "both"
    description: Optional[str] = None
    examples: List[Any] = []


class CodingSchemeCreate(BaseModel):
    """Coding scheme creation schema."""
    name: str
    hierarchy_json: Dict[str, Any] = {}
    code_definitions: List[CodeDefinitionCreate] = []


class CodeDefinitionResponse(BaseModel):
    """Code definition response schema."""
    code_id: UUID
    scheme_id: UUID
    name: str
    modality: str
    description: Optional[str] = None
    examples: List[Any] = []
    created_at: datetime
    
    class Config:
        from_attributes = True


class CodingSchemeResponse(BaseModel):
    """Coding scheme response schema."""
    scheme_id: UUID
    project_id: UUID
    name: str
    hierarchy_json: Dict[str, Any]
    code_definitions: List[CodeDefinitionResponse]
    created_at: datetime
    
    class Config:
        from_attributes = True

