"""Data upload and management endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
import json
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.models.data_item import DataItem
from app.models.task_queue import TaskQueue
from app.schemas.data import DataUploadRequest, DataUploadResponse, DataItemResponse, DataItemListResponse
from app.api.dependencies import require_project_admin, get_project_or_404, require_project_owner
from app.services.storage import get_storage_service
from app.tasks.data_upload import process_data_upload_task

router = APIRouter()


@router.post("/upload", response_model=DataUploadResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_data(
    file: UploadFile = File(...),
    project_id: UUID = Form(...),
    column_mapping: str = Form(...),  # JSON string
    options: Optional[str] = Form(None),  # JSON string
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Handle file upload and start preprocessing task."""
    # Verify project access
    project = await require_project_admin(project_id, db, current_user)
    
    # Parse column mapping and options
    try:
        mapping = json.loads(column_mapping)
        opts = json.loads(options) if options else {}
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON in column_mapping or options")
    
    # Upload file to object storage
    storage_service = get_storage_service()
    file_key = f"projects/{project_id}/uploads/{file.filename}"
    storage_url = await storage_service.upload_file(
        file.file,
        file_key,
        file.content_type or "application/octet-stream",
    )
    
    # Create task record
    task = TaskQueue(
        project_id=project_id,
        user_id=current_user.user_id,
        task_type="data_upload",
        status="queued",
        progress={"total": 0, "processed": 0, "failed": 0, "percentage": 0.0},
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    # Queue Celery task
    process_data_upload_task.delay(
        str(task.task_id),
        str(project_id),
        storage_url,
        mapping,
        opts,
    )
    
    return DataUploadResponse(
        task_id=task.task_id,
        status="processing",
        message="Upload accepted, processing started",
        estimated_items=0,
    )


@router.get("/upload/{task_id}/status", response_model=DataUploadResponse)
async def get_upload_status(
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Check upload/preprocessing task status."""
    result = await db.execute(select(TaskQueue).where(TaskQueue.task_id == task_id))
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if task.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return DataUploadResponse(
        task_id=task.task_id,
        status=task.status,
        message=f"Task {task.status}",
        estimated_items=task.progress.get("total", 0) if task.progress else 0,
    )


@router.get("/projects/{project_id}/data", response_model=DataItemListResponse)
async def list_data_items(
    project_id: UUID,
    modality: Optional[str] = Query(None),
    is_gold_standard: Optional[bool] = Query(None),
    item_ids: Optional[str] = Query(None),  # Comma-separated list
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List data items in a project."""
    project = await get_project_or_404(project_id, db, current_user)
    
    # Build query
    query = select(DataItem).where(DataItem.project_id == project_id)
    
    if modality:
        query = query.where(DataItem.modality == modality)
    if is_gold_standard is not None:
        query = query.where(DataItem.is_gold_standard == is_gold_standard)
    if item_ids:
        item_id_list = [UUID(id.strip()) for id in item_ids.split(',')]
        query = query.where(DataItem.item_id.in_(item_id_list))
    
    # Get total count
    from sqlalchemy import func
    count_query = select(func.count(DataItem.item_id)).where(DataItem.project_id == project_id)
    if modality:
        count_query = count_query.where(DataItem.modality == modality)
    if is_gold_standard is not None:
        count_query = count_query.where(DataItem.is_gold_standard == is_gold_standard)
    if item_ids:
        item_id_list = [UUID(id.strip()) for id in item_ids.split(',')]
        count_query = count_query.where(DataItem.item_id.in_(item_id_list))
    
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    # Get paginated results
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    items = result.scalars().all()
    
    return DataItemListResponse(
        items=[
            DataItemResponse(
                item_id=item.item_id,
                project_id=item.project_id,
                modality=item.modality,
                content_text=item.content_text,
                storage_url=item.storage_url,
                is_gold_standard=item.is_gold_standard,
                metadata=item.metadata or {},
                created_at=item.created_at,
            )
            for item in items
        ],
        pagination={
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size,
        },
    )


@router.patch("/projects/{project_id}/data/{item_id}", response_model=DataItemResponse)
async def update_data_item(
    project_id: UUID,
    item_id: UUID,
    is_gold_standard: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a data item (e.g., mark as gold standard)."""
    project = await require_project_admin(project_id, db, current_user)
    
    result = await db.execute(
        select(DataItem).where(
            DataItem.item_id == item_id,
            DataItem.project_id == project_id,
        )
    )
    item = result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(status_code=404, detail="Data item not found")
    
    if is_gold_standard is not None:
        item.is_gold_standard = is_gold_standard
    
    await db.commit()
    await db.refresh(item)
    
    return DataItemResponse(
        item_id=item.item_id,
        project_id=item.project_id,
        modality=item.modality,
        content_text=item.content_text,
        storage_url=item.storage_url,
        is_gold_standard=item.is_gold_standard,
        metadata=item.metadata or {},
        created_at=item.created_at,
    )

