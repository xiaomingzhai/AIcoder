"""API dependencies for authorization and access control."""
from typing import Optional
from uuid import UUID
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.models.project import Project, ProjectCoder


async def get_project_or_404(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Project:
    """Get project and verify user has access."""
    result = await db.execute(select(Project).where(Project.project_id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Check if user is owner or assigned coder
    if project.owner_id != current_user.user_id:
        result = await db.execute(
            select(ProjectCoder).where(
                ProjectCoder.project_id == project_id,
                ProjectCoder.user_id == current_user.user_id,
            )
        )
        coder = result.scalar_one_or_none()
        if not coder:
            raise HTTPException(status_code=403, detail="Access denied to this project")
    
    return project


async def require_project_owner(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Project:
    """Require user to be project owner."""
    project = await get_project_or_404(project_id, db, current_user)
    if project.owner_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Only project owner can perform this action")
    return project


async def require_project_admin(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Project:
    """Require user to be project owner or admin."""
    project = await get_project_or_404(project_id, db, current_user)
    if project.owner_id == current_user.user_id:
        return project
    
    result = await db.execute(
        select(ProjectCoder).where(
            ProjectCoder.project_id == project.project_id,
            ProjectCoder.user_id == current_user.user_id,
            ProjectCoder.role == "admin",
        )
    )
    coder = result.scalar_one_or_none()
    if not coder:
        raise HTTPException(status_code=403, detail="Only project owner or admin can perform this action")
    
    return project


async def require_project_coder(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Project:
    """Require user to be assigned as coder (any role)."""
    project = await get_project_or_404(project_id, db, current_user)
    # Owner is automatically a coder
    if project.owner_id == current_user.user_id:
        return project
    
    result = await db.execute(
        select(ProjectCoder).where(
            ProjectCoder.project_id == project.project_id,
            ProjectCoder.user_id == current_user.user_id,
        )
    )
    coder = result.scalar_one_or_none()
    if not coder:
        raise HTTPException(status_code=403, detail="You are not assigned as a coder for this project")
    
    return project

