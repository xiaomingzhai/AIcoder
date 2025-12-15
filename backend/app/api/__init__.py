"""API routes."""
from fastapi import APIRouter
from app.api import auth, projects, keys, data, schemes, agents, coding, run, evaluation, export, chatbot, health

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(keys.router, prefix="/keys", tags=["API Keys"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(data.router, prefix="/data", tags=["Data"])
api_router.include_router(schemes.router, prefix="/schemes", tags=["Coding Schemes"])
api_router.include_router(agents.router, prefix="/agents", tags=["AI Agents"])
api_router.include_router(run.router, prefix="/run", tags=["AI Coding"])
api_router.include_router(coding.router, prefix="/code", tags=["Coding"])
api_router.include_router(evaluation.router, prefix="/evaluation", tags=["Evaluation"])
api_router.include_router(export.router, prefix="/export", tags=["Export"])
api_router.include_router(chatbot.router, prefix="/chatbot", tags=["Chatbot"])

