"""Task queue model."""
from sqlalchemy import Column, String, Text, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class TaskQueue(Base):
    """Task queue model (for tracking async tasks)."""
    __tablename__ = "task_queue"
    
    task_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=True, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    task_type = Column(String(50), nullable=False, index=True)  # 'data_upload', 'ai_coding', 'evaluation'
    status = Column(String(50), default="queued", index=True)  # 'queued', 'processing', 'completed', 'failed'
    progress = Column(JSONB, default={})
    result = Column(JSONB, default={})
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    project = relationship("Project", backref="tasks")
    user = relationship("User", backref="tasks")

