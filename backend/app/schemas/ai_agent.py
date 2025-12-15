"""AI agent schemas."""
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class AIAgentCreate(BaseModel):
    """AI agent creation schema."""
    name: str
    role: str  # "primary_coder", "validation", "confidence_evaluator", "refinement"
    modality: str  # "text", "image", "both"
    prompt_template: str
    output_structure: Dict[str, Any] = {}


class AIAgentUpdate(BaseModel):
    """AI agent update schema."""
    name: Optional[str] = None
    role: Optional[str] = None
    modality: Optional[str] = None
    prompt_template: Optional[str] = None
    output_structure: Optional[Dict[str, Any]] = None


class AIAgentResponse(BaseModel):
    """AI agent response schema."""
    agent_id: UUID
    project_id: UUID
    name: str
    role: str
    modality: str
    prompt_template: str
    output_structure: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PipelineAgent(BaseModel):
    """Pipeline agent configuration."""
    agent_id: UUID
    order: int
    dependencies: List[UUID] = []


class ParallelGroup(BaseModel):
    """Parallel execution group."""
    group_id: str
    agent_ids: List[UUID]


class PipelineConfig(BaseModel):
    """Pipeline configuration schema."""
    type: str  # "sequential" | "dag"
    agents: List[PipelineAgent]
    parallel_groups: List[ParallelGroup] = []

