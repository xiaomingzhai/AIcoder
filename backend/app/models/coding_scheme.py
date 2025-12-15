"""Coding scheme models."""
from sqlalchemy import Column, String, Text, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class CodingScheme(Base):
    """Coding scheme model."""
    __tablename__ = "coding_schemes"
    
    scheme_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    hierarchy_json = Column(JSONB, nullable=False, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="schemes")
    code_definitions = relationship("CodeDefinition", back_populates="scheme", cascade="all, delete-orphan")


class CodeDefinition(Base):
    """Code definition model."""
    __tablename__ = "code_definitions"
    
    code_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scheme_id = Column(UUID(as_uuid=True), ForeignKey("coding_schemes.scheme_id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    modality = Column(String(50), nullable=False, index=True)  # 'text', 'image', 'both'
    description = Column(Text)
    examples = Column(JSONB, default=[])
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    scheme = relationship("CodingScheme", back_populates="code_definitions")
    assigned_codes = relationship("AssignedCode", back_populates="code_definition")
    
    # Unique constraint
    __table_args__ = (UniqueConstraint("scheme_id", "name", name="uq_scheme_code"),)

