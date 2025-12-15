"""Evaluation metric model."""
from sqlalchemy import Column, String, ForeignKey, DateTime, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class EvaluationMetric(Base):
    """Evaluation metric model."""
    __tablename__ = "evaluation_metrics"
    
    metric_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False, index=True)
    metric_name = Column(String(100), nullable=False)  # 'cohens_kappa', 'f1_score', 'precision', etc.
    metric_type = Column(String(50), nullable=False, index=True)  # 'irr', 'accuracy', 'confidence'
    value = Column(Numeric(10, 4))
    comparison_group = Column(String(255))  # 'human_vs_human', 'ai_vs_gold_standard', etc.
    details = Column(JSONB, default={})  # Stores matrices, additional data
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    project = relationship("Project", back_populates="metrics")

