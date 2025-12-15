"""Chatbot assistant endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.schemas.chatbot import ChatbotRequest, ChatbotResponse, ChatbotSuggestion
from app.api.dependencies import get_project_or_404
from app.services.chatbot import get_chatbot_response

router = APIRouter()


@router.post("/{project_id}/chat", response_model=ChatbotResponse)
async def chatbot_chat(
    project_id: UUID,
    request: ChatbotRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Send message to chatbot assistant."""
    project = await get_project_or_404(project_id, db, current_user)
    
    # Get chatbot response
    response, suggestions = await get_chatbot_response(
        project_id=project_id,
        message=request.message,
        context=request.context,
        db=db,
    )
    
    return ChatbotResponse(
        response=response,
        suggestions=[
            ChatbotSuggestion(
                type=s["type"],
                action=s["action"],
                data=s.get("data", {}),
            )
            for s in suggestions
        ],
    )

