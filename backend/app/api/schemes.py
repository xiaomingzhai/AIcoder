"""Coding scheme endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.models.coding_scheme import CodingScheme, CodeDefinition
from app.schemas.coding_scheme import CodingSchemeCreate, CodingSchemeResponse, CodeDefinitionResponse
from app.api.dependencies import require_project_admin, get_project_or_404

router = APIRouter()


@router.get("/{project_id}", response_model=CodingSchemeResponse)
async def get_coding_scheme(
    project_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get coding scheme for a project."""
    project = await get_project_or_404(project_id, db, current_user)
    
    result = await db.execute(
        select(CodingScheme).where(CodingScheme.project_id == project_id)
    )
    scheme = result.scalar_one_or_none()
    
    if not scheme:
        raise HTTPException(status_code=404, detail="Coding scheme not found")
    
    # Get code definitions
    result = await db.execute(
        select(CodeDefinition).where(CodeDefinition.scheme_id == scheme.scheme_id)
    )
    code_definitions = result.scalars().all()
    
    return CodingSchemeResponse(
        scheme_id=scheme.scheme_id,
        project_id=scheme.project_id,
        name=scheme.name,
        hierarchy_json=scheme.hierarchy_json or {},
        code_definitions=[
            CodeDefinitionResponse(
                code_id=cd.code_id,
                scheme_id=cd.scheme_id,
                name=cd.name,
                modality=cd.modality,
                description=cd.description,
                examples=cd.examples or [],
                created_at=cd.created_at,
            )
            for cd in code_definitions
        ],
        created_at=scheme.created_at,
    )


@router.post("/{project_id}", response_model=CodingSchemeResponse)
async def create_or_update_coding_scheme(
    project_id: UUID,
    request: CodingSchemeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create or update coding scheme."""
    project = await require_project_admin(project_id, db, current_user)
    
    # Check if scheme exists
    result = await db.execute(
        select(CodingScheme).where(CodingScheme.project_id == project_id)
    )
    scheme = result.scalar_one_or_none()
    
    if scheme:
        # Update existing scheme
        scheme.name = request.name
        scheme.hierarchy_json = request.hierarchy_json
        # Delete old code definitions
        result = await db.execute(
            select(CodeDefinition).where(CodeDefinition.scheme_id == scheme.scheme_id)
        )
        old_defs = result.scalars().all()
        for old_def in old_defs:
            await db.delete(old_def)
    else:
        # Create new scheme
        scheme = CodingScheme(
            project_id=project_id,
            name=request.name,
            hierarchy_json=request.hierarchy_json,
        )
        db.add(scheme)
        await db.flush()
    
    # Create code definitions
    code_definitions = []
    for cd_create in request.code_definitions:
        code_def = CodeDefinition(
            scheme_id=scheme.scheme_id,
            name=cd_create.name,
            modality=cd_create.modality,
            description=cd_create.description,
            examples=cd_create.examples,
        )
        db.add(code_def)
        code_definitions.append(code_def)
    
    await db.commit()
    await db.refresh(scheme)
    for cd in code_definitions:
        await db.refresh(cd)
    
    return CodingSchemeResponse(
        scheme_id=scheme.scheme_id,
        project_id=scheme.project_id,
        name=scheme.name,
        hierarchy_json=scheme.hierarchy_json or {},
        code_definitions=[
            CodeDefinitionResponse(
                code_id=cd.code_id,
                scheme_id=cd.scheme_id,
                name=cd.name,
                modality=cd.modality,
                description=cd.description,
                examples=cd.examples or [],
                created_at=cd.created_at,
            )
            for cd in code_definitions
        ],
        created_at=scheme.created_at,
    )

