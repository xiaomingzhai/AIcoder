"""AI agent model."""
from sqlalchemy import Column, String, Text, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class AIAgent(Base):
    """AI agent configuration model."""
    __tablename__ = "ai_agents"
    
    agent_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, index=True)  # 'primary_coder', 'validation', 'confidence_evaluator', 'refinement'
    modality = Column(String(50), nullable=False)  # 'text', 'image', 'both'
    prompt_template = Column(Text, nullable=False)
    output_structure = Column(JSONB, nullable=False, default={})  # JSON schema
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="agents")

