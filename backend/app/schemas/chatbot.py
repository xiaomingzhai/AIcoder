"""Chatbot schemas."""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from uuid import UUID


class ChatbotContext(BaseModel):
    """Chatbot context schema."""
    page: Optional[str] = None  # "scheme_editor" | "agent_config" | "evaluation"
    item_id: Optional[UUID] = None
    agent_id: Optional[UUID] = None


class ChatbotRequest(BaseModel):
    """Chatbot request schema."""
    message: str
    context: Optional[ChatbotContext] = None


class ChatbotSuggestion(BaseModel):
    """Chatbot suggestion schema."""
    type: str  # "refine_scheme" | "debug_prompt" | "explain_discrepancy"
    action: str
    data: Dict[str, Any] = {}


class ChatbotResponse(BaseModel):
    """Chatbot response schema."""
    response: str
    suggestions: list[ChatbotSuggestion] = []

