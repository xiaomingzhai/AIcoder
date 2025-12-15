"""Coding output models."""
from sqlalchemy import Column, String, ForeignKey, DateTime, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class CodingOutput(Base):
    """Coding output model (aggregated result for one data item)."""
    __tablename__ = "coding_outputs"
    
    output_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    item_id = Column(UUID(as_uuid=True), ForeignKey("data_items.item_id", ondelete="CASCADE"), nullable=False, index=True)
    source_type = Column(String(50), nullable=False, index=True)  # 'human', 'ai', 'human_override'
    source_id = Column(UUID(as_uuid=True), nullable=False, index=True)  # user_id or agent_id
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    metadata = Column(JSONB, default={})
    
    # Relationships
    item = relationship("DataItem", back_populates="coding_outputs")
    assigned_codes = relationship("AssignedCode", back_populates="output", cascade="all, delete-orphan")


class AssignedCode(Base):
    """Assigned code model (detailed record for a single code)."""
    __tablename__ = "assigned_codes"
    
    assigned_code_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    output_id = Column(UUID(as_uuid=True), ForeignKey("coding_outputs.output_id", ondelete="CASCADE"), nullable=False, index=True)
    code_id = Column(UUID(as_uuid=True), ForeignKey("code_definitions.code_id", ondelete="CASCADE"), nullable=False, index=True)
    confidence = Column(Numeric(3, 2))  # 0.0 to 1.0, indexed for queries
    rationale = Column(Text)
    spans_json = Column(JSONB, default=[])  # [[start, end], ...] for text
    regions_json = Column(JSONB, default=[])  # [{type, coordinates}, ...] for images
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    output = relationship("CodingOutput", back_populates="assigned_codes")
    code_definition = relationship("CodeDefinition", back_populates="assigned_codes")

