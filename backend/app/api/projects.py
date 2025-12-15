"""Project management endpoints."""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from uuid import UUID
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.models.project import Project, ProjectCoder
from app.models.data_item import DataItem
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse, ProjectListResponse, ProjectSummary, CoderAssignmentRequest
from app.api.dependencies import require_project_owner, require_project_admin, get_project_or_404

router = APIRouter()


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    request: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new project."""
    new_project = Project(
        owner_id=current_user.user_id,
        name=request.name,
        description=request.description,
        status=request.status,
        metadata={},
    )
    db.add(new_project)
    await db.commit()
    await db.refresh(new_project)
    return ProjectResponse(
        project_id=new_project.project_id,
        owner_id=new_project.owner_id,
        name=new_project.name,
        description=new_project.description,
        status=new_project.status,
        metadata=new_project.metadata or {},
        created_at=new_project.created_at,
        updated_at=new_project.updated_at,
    )


@router.get("", response_model=ProjectListResponse)
async def list_projects(
    status_filter: Optional[str] = Query(None, alias="status"),
    role_filter: Optional[str] = Query(None, alias="role"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all projects accessible to the user."""
    # Get projects where user is owner
    query = select(Project).where(Project.owner_id == current_user.user_id)
    
    # Also get projects where user is assigned coder
    coder_query = select(Project).join(ProjectCoder).where(
        ProjectCoder.user_id == current_user.user_id
    )
    
    # Combine queries
    if status_filter:
        query = query.where(Project.status == status_filter)
        coder_query = coder_query.where(Project.status == status_filter)
    
    result = await db.execute(query)
    owned_projects = result.scalars().all()
    
    result = await db.execute(coder_query)
    coder_projects = result.scalars().all()
    
    # Combine and deduplicate
    all_projects = {p.project_id: p for p in owned_projects}
    for p in coder_projects:
        if p.project_id not in all_projects:
            all_projects[p.project_id] = p
    
    # Get counts and owner names
    projects_list = []
    for project in all_projects.values():
        # Get item count
        item_count_result = await db.execute(
            select(func.count(DataItem.item_id)).where(DataItem.project_id == project.project_id)
        )
        item_count = item_count_result.scalar() or 0
        
        # Get coder count
        coder_count_result = await db.execute(
            select(func.count(ProjectCoder.project_coder_id)).where(
                ProjectCoder.project_id == project.project_id
            )
        )
        coder_count = coder_count_result.scalar() or 0
        
        # Get owner name
        owner_result = await db.execute(select(User).where(User.user_id == project.owner_id))
        owner = owner_result.scalar_one_or_none()
        
        projects_list.append(ProjectSummary(
            project_id=project.project_id,
            name=project.name,
            description=project.description,
            status=project.status,
            owner_id=project.owner_id,
            owner_name=owner.name if owner else None,
            item_count=item_count,
            coder_count=coder_count,
            created_at=project.created_at,
        ))
    
    return ProjectListResponse(projects=projects_list, total=len(projects_list))


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get project details."""
    from app.api.dependencies import get_project_or_404
    project = await get_project_or_404(project_id, db, current_user)
    
    return ProjectResponse(
        project_id=project.project_id,
        owner_id=project.owner_id,
        name=project.name,
        description=project.description,
        status=project.status,
        metadata=project.metadata or {},
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    request: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update project details."""
    from app.api.dependencies import require_project_owner
    project = await require_project_owner(project_id, db, current_user)
    
    if request.name is not None:
        project.name = request.name
    if request.description is not None:
        project.description = request.description
    if request.status is not None:
        project.status = request.status
    if request.metadata is not None:
        project.metadata = request.metadata
    
    await db.commit()
    await db.refresh(project)
    
    return ProjectResponse(
        project_id=project.project_id,
        owner_id=project.owner_id,
        name=project.name,
        description=project.description,
        status=project.status,
        metadata=project.metadata or {},
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a project (soft delete recommended)."""
    from app.api.dependencies import require_project_owner
    project = await require_project_owner(project_id, db, current_user)
    
    # Soft delete by changing status
    project.status = "archived"
    await db.commit()


@router.get("/{project_id}/coders")
async def list_project_coders(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all coders assigned to a project."""
    project = await get_project_or_404(project_id, db, current_user)
    
    result = await db.execute(
        select(ProjectCoder).where(ProjectCoder.project_id == project_id)
    )
    coders = result.scalars().all()
    
    coder_list = []
    for coder in coders:
        result = await db.execute(select(User).where(User.user_id == coder.user_id))
        user = result.scalar_one_or_none()
        coder_list.append({
            "project_coder_id": str(coder.project_coder_id),
            "user_id": str(coder.user_id),
            "role": coder.role,
            "user": {
                "user_id": str(user.user_id),
                "email": user.email,
                "name": user.name,
            } if user else None,
        })
    
    return coder_list


@router.post("/{project_id}/coders")
async def assign_coder(
    project_id: UUID,
    request: CoderAssignmentRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Assign a coder to a project."""
    project = await require_project_admin(project_id, db, current_user)
    email = request.email
    role = request.role
    
    # Find user by email
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if already assigned
    result = await db.execute(
        select(ProjectCoder).where(
            ProjectCoder.project_id == project_id,
            ProjectCoder.user_id == user.user_id,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="User already assigned to this project")
    
    # Create assignment
    new_coder = ProjectCoder(
        project_id=project_id,
        user_id=user.user_id,
        role=role,
    )
    db.add(new_coder)
    await db.commit()
    
    return {"message": "Coder assigned successfully", "project_coder_id": str(new_coder.project_coder_id)}


@router.delete("/{project_id}/coders/{coder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_coder(
    project_id: UUID,
    coder_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Remove a coder from a project."""
    project = await require_project_admin(project_id, db, current_user)
    
    result = await db.execute(
        select(ProjectCoder).where(
            ProjectCoder.project_coder_id == coder_id,
            ProjectCoder.project_id == project_id,
        )
    )
    coder = result.scalar_one_or_none()
    
    if not coder:
        raise HTTPException(status_code=404, detail="Coder assignment not found")
    
    await db.delete(coder)
    await db.commit()

