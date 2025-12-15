"""Formatting utilities."""
from datetime import datetime
from uuid import UUID
from typing import Optional


def format_timestamp(dt: Optional[datetime]) -> Optional[str]:
    """Format datetime to ISO string."""
    if dt is None:
        return None
    return dt.isoformat()


def format_uuid(uuid_obj: UUID) -> str:
    """Format UUID to string."""
    return str(uuid_obj)

