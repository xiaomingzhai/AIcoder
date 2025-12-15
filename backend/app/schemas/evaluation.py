"""Evaluation schemas."""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from decimal import Decimal


class EvaluationMetricDetail(BaseModel):
    """Evaluation metric detail schema."""
    metric_id: UUID
    metric_name: str
    metric_type: str  # "irr", "accuracy", "confidence"
    value: Optional[Decimal] = None
    comparison_group: Optional[str] = None
    details: Dict[str, Any] = {}
    timestamp: datetime
    
    class Config:
        from_attributes = True


class EvaluationSummary(BaseModel):
    """Evaluation summary schema."""
    total_coders: int
    total_agents: int
    total_items: int
    computed_at: datetime


class EvaluationResponse(BaseModel):
    """Evaluation response schema."""
    project_id: UUID
    metrics: List[EvaluationMetricDetail]
    summary: EvaluationSummary


class EvaluationComputeRequest(BaseModel):
    """Evaluation computation request schema."""
    metric_types: List[str] = ["irr", "accuracy", "confidence"]
    options: Dict[str, Any] = {
        "include_gold_standard": True,
        "include_ai_outputs": True,
        "include_human_outputs": True,
    }

