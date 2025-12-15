"""Project models."""
from sqlalchemy import Column, String, Text, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class Project(Base):
    """Project model."""
    __tablename__ = "projects"
    
    project_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(String(50), default="draft", index=True)  # 'draft', 'active', 'archived'
    metadata = Column(JSONB, default={})  # Stores agent_pipeline, settings, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    owner = relationship("User", backref="owned_projects")
    coders = relationship("ProjectCoder", back_populates="project", cascade="all, delete-orphan")
    schemes = relationship("CodingScheme", back_populates="project", cascade="all, delete-orphan")
    data_items = relationship("DataItem", back_populates="project", cascade="all, delete-orphan")
    agents = relationship("AIAgent", back_populates="project", cascade="all, delete-orphan")
    metrics = relationship("EvaluationMetric", back_populates="project", cascade="all, delete-orphan")


class ProjectCoder(Base):
    """Project-Coder many-to-many relationship."""
    __tablename__ = "project_coders"
    
    project_coder_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(50), default="coder")  # 'coder', 'admin'
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="coders")
    user = relationship("User", backref="project_assignments")
    
    # Unique constraint
    __table_args__ = (UniqueConstraint("project_id", "user_id", name="uq_project_coder"),)

