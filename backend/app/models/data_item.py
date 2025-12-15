"""Data item model."""
from sqlalchemy import Column, String, Text, Boolean, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class DataItem(Base):
    """Data item model (text or image to be coded)."""
    __tablename__ = "data_items"
    
    item_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=False, index=True)
    modality = Column(String(50), nullable=False, index=True)  # 'text', 'image'
    content_text = Column(Text)  # For text items
    storage_url = Column(String(500))  # For images or large text files in object storage
    is_gold_standard = Column(Boolean, default=False, index=True)
    metadata = Column(JSONB, default={})  # Additional metadata from upload
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    project = relationship("Project", back_populates="data_items")
    coding_outputs = relationship("CodingOutput", back_populates="item", cascade="all, delete-orphan")

