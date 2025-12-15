"""Human coding endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.models.data_item import DataItem
from app.models.coding_output import CodingOutput, AssignedCode
from app.models.coding_scheme import CodeDefinition
from app.schemas.coding import CodingSubmitRequest, CodingSubmitResponse, CodingOutputResponse, AssignedCodeResponse
from app.api.dependencies import require_project_coder, get_project_or_404

router = APIRouter()


@router.post("/{item_id}", response_model=CodingSubmitResponse, status_code=status.HTTP_201_CREATED)
async def submit_coding(
    item_id: UUID,
    request: CodingSubmitRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit human coding output."""
    # Get data item and verify access
    result = await db.execute(select(DataItem).where(DataItem.item_id == item_id))
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Data item not found")
    
    project = await require_project_coder(item.project_id, db, current_user)
    
    # Create coding output
    output = CodingOutput(
        item_id=item_id,
        source_type=request.source_type,
        source_id=current_user.user_id,
    )
    db.add(output)
    await db.flush()
    
    # Create assigned codes
    for ac_create in request.assigned_codes:
        assigned_code = AssignedCode(
            output_id=output.output_id,
            code_id=ac_create.code_id,
            confidence=ac_create.confidence,
            rationale=ac_create.rationale,
            spans_json=ac_create.spans_json,
            regions_json=ac_create.regions_json,
        )
        db.add(assigned_code)
    
    await db.commit()
    await db.refresh(output)
    
    return CodingSubmitResponse(
        output_id=output.output_id,
        item_id=item_id,
        source_type=request.source_type,
        assigned_codes_count=len(request.assigned_codes),
        message="Coding submitted successfully",
    )


@router.get("/{item_id}/outputs", response_model=List[CodingOutputResponse])
async def get_coding_outputs(
    item_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all coding outputs for an item (human and AI)."""
    # Verify item exists and user has access
    result = await db.execute(select(DataItem).where(DataItem.item_id == item_id))
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Data item not found")
    
    project = await get_project_or_404(item.project_id, db, current_user)
    
    # Get all outputs
    result = await db.execute(
        select(CodingOutput).where(CodingOutput.item_id == item_id)
        .order_by(CodingOutput.timestamp)
    )
    outputs = result.scalars().all()
    
    # Get assigned codes for each output
    output_responses = []
    for output in outputs:
        result = await db.execute(
            select(AssignedCode).where(AssignedCode.output_id == output.output_id)
        )
        assigned_codes = result.scalars().all()
        
        # Get code names
        code_responses = []
        for ac in assigned_codes:
            result = await db.execute(
                select(CodeDefinition).where(CodeDefinition.code_id == ac.code_id)
            )
            code_def = result.scalar_one_or_none()
            
            code_responses.append(AssignedCodeResponse(
                assigned_code_id=ac.assigned_code_id,
                code_id=ac.code_id,
                code_name=code_def.name if code_def else "Unknown",
                confidence=ac.confidence,
                rationale=ac.rationale,
                spans_json=ac.spans_json or [],
                regions_json=ac.regions_json or [],
            ))
        
        # Get source name
        source_name = None
        if output.source_type == "human":
            result = await db.execute(
                select(User).where(User.user_id == output.source_id)
            )
            user = result.scalar_one_or_none()
            source_name = user.name if user else None
        
        output_responses.append(CodingOutputResponse(
            output_id=output.output_id,
            source_type=output.source_type,
            source_id=output.source_id,
            source_name=source_name,
            timestamp=output.timestamp,
            assigned_codes=code_responses,
        ))
    
    return output_responses

