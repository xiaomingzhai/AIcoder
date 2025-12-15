"""AI agent configuration endpoints."""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.models.ai_agent import AIAgent
from app.models.project import Project
from app.schemas.ai_agent import AIAgentCreate, AIAgentUpdate, AIAgentResponse, PipelineConfig
from app.api.dependencies import require_project_admin, get_project_or_404

router = APIRouter()


@router.get("/{project_id}", response_model=List[AIAgentResponse])
async def list_agents(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all AI agents for a project."""
    project = await get_project_or_404(project_id, db, current_user)
    
    result = await db.execute(
        select(AIAgent).where(AIAgent.project_id == project_id)
    )
    agents = result.scalars().all()
    
    return [
        AIAgentResponse(
            agent_id=agent.agent_id,
            project_id=agent.project_id,
            name=agent.name,
            role=agent.role,
            modality=agent.modality,
            prompt_template=agent.prompt_template,
            output_structure=agent.output_structure or {},
            created_at=agent.created_at,
            updated_at=agent.updated_at,
        )
        for agent in agents
    ]


@router.post("/{project_id}", response_model=AIAgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    project_id: UUID,
    request: AIAgentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new AI agent."""
    project = await require_project_admin(project_id, db, current_user)
    
    new_agent = AIAgent(
        project_id=project_id,
        name=request.name,
        role=request.role,
        modality=request.modality,
        prompt_template=request.prompt_template,
        output_structure=request.output_structure,
    )
    db.add(new_agent)
    await db.commit()
    await db.refresh(new_agent)
    
    return AIAgentResponse(
        agent_id=new_agent.agent_id,
        project_id=new_agent.project_id,
        name=new_agent.name,
        role=new_agent.role,
        modality=new_agent.modality,
        prompt_template=new_agent.prompt_template,
        output_structure=new_agent.output_structure or {},
        created_at=new_agent.created_at,
        updated_at=new_agent.updated_at,
    )


@router.put("/{project_id}/{agent_id}", response_model=AIAgentResponse)
async def update_agent(
    project_id: UUID,
    agent_id: UUID,
    request: AIAgentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an AI agent."""
    project = await require_project_admin(project_id, db, current_user)
    
    result = await db.execute(
        select(AIAgent).where(
            AIAgent.agent_id == agent_id,
            AIAgent.project_id == project_id,
        )
    )
    agent = result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if request.name is not None:
        agent.name = request.name
    if request.role is not None:
        agent.role = request.role
    if request.modality is not None:
        agent.modality = request.modality
    if request.prompt_template is not None:
        agent.prompt_template = request.prompt_template
    if request.output_structure is not None:
        agent.output_structure = request.output_structure
    
    await db.commit()
    await db.refresh(agent)
    
    return AIAgentResponse(
        agent_id=agent.agent_id,
        project_id=agent.project_id,
        name=agent.name,
        role=agent.role,
        modality=agent.modality,
        prompt_template=agent.prompt_template,
        output_structure=agent.output_structure or {},
        created_at=agent.created_at,
        updated_at=agent.updated_at,
    )


@router.post("/{project_id}/pipeline")
async def update_pipeline(
    project_id: UUID,
    request: PipelineConfig,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update agent pipeline configuration."""
    project = await require_project_admin(project_id, db, current_user)
    
    # Store pipeline in project metadata
    if not project.metadata:
        project.metadata = {}
    project.metadata["agent_pipeline"] = request.dict()
    
    await db.commit()
    await db.refresh(project)
    
    return {"message": "Pipeline configuration saved", "pipeline": project.metadata.get("agent_pipeline", {})}


@router.delete("/{project_id}/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    project_id: UUID,
    agent_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an AI agent."""
    project = await require_project_admin(project_id, db, current_user)
    
    result = await db.execute(
        select(AIAgent).where(
            AIAgent.agent_id == agent_id,
            AIAgent.project_id == project_id,
        )
    )
    agent = result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    await db.delete(agent)
    await db.commit()

