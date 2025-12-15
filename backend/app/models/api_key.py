"""API key model."""
from sqlalchemy import Column, String, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class APIKey(Base):
    """API key model (encrypted GenAI keys)."""
    __tablename__ = "api_keys"
    
    key_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    provider = Column(String(50), nullable=False, index=True)  # 'openai', 'anthropic', 'google'
    encrypted_key = Column(Text, nullable=False)  # AES-256 encrypted
    last_validated = Column(DateTime(timezone=True))
    status = Column(String(50), default="active", index=True)  # 'active', 'invalid', 'expired'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", backref="api_keys")

