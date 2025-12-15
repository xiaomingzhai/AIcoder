"""Chatbot assistant service."""
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from app.models.coding_scheme import CodingScheme
from app.models.ai_agent import AIAgent
from app.schemas.chatbot import ChatbotContext

async def get_chatbot_response(
    project_id: UUID,
    message: str,
    context: Optional[ChatbotContext],
    db: AsyncSession,
) -> tuple[str, List[Dict[str, Any]]]:
    """Get chatbot response with contextual awareness.
    
    Returns:
        Tuple of (response_text, suggestions_list)
    """
    # Gather context (but never raw data)
    scheme_summary = None
    agent_summary = None
    
    # Get coding scheme summary
    result = await db.execute(
        select(CodingScheme).where(CodingScheme.project_id == project_id)
    )
    scheme = result.scalar_one_or_none()
    if scheme:
        scheme_summary = {
            "name": scheme.name,
            "code_count": len(scheme.hierarchy_json.get("codes", [])) if scheme.hierarchy_json else 0,
        }
    
    # Get agent summary
    result = await db.execute(
        select(AIAgent).where(AIAgent.project_id == project_id)
    )
    agents = result.scalars().all()
    if agents:
        agent_summary = {
            "count": len(agents),
            "roles": [a.role for a in agents],
        }
    
    # Simple rule-based responses (in production, use LLM)
    response = f"I understand you're working on project {project_id}. "
    
    if context and context.page == "scheme_editor":
        response += "I can help you refine your coding scheme. "
        if "mutual exclusivity" in message.lower():
            response += "To ensure mutual exclusivity, make sure codes don't overlap in their definitions."
    elif context and context.page == "agent_config":
        response += "I can help you debug your agent prompts. "
        if "disagreement" in message.lower():
            response += "If agents are disagreeing, try adding more specific examples to your prompt template."
    elif context and context.page == "evaluation":
        response += "I can help explain discrepancies in your evaluation metrics. "
    
    suggestions = []
    if context and context.page == "scheme_editor":
        suggestions.append({
            "type": "refine_scheme",
            "action": "Review code definitions for clarity",
            "data": {},
        })
    
    return response, suggestions

