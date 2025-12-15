"""AI coding execution endpoints."""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.models.task_queue import TaskQueue
from app.schemas.task import TaskStatusResponse
from app.api.dependencies import require_project_admin
from app.tasks.ai_coding import run_ai_coding_task

router = APIRouter()


@router.post("/{project_id}", response_model=TaskStatusResponse, status_code=status.HTTP_202_ACCEPTED)
async def trigger_ai_coding(
    project_id: UUID,
    item_ids: Optional[List[UUID]] = None,
    agent_ids: Optional[List[UUID]] = None,
    options: Optional[dict] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trigger asynchronous AI coding pipeline."""
    project = await require_project_admin(project_id, db, current_user)
    
    # Create task record
    task = TaskQueue(
        project_id=project_id,
        user_id=current_user.user_id,
        task_type="ai_coding",
        status="queued",
        progress={"total": 0, "processed": 0, "failed": 0, "percentage": 0.0},
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    # Queue Celery task
    run_ai_coding_task.delay(
        str(task.task_id),
        str(project_id),
        [str(i) for i in item_ids] if item_ids else None,
        [str(a) for a in agent_ids] if agent_ids else None,
        options or {},
    )
    
    return TaskStatusResponse(
        task_id=task.task_id,
        status="queued",
        progress=None,
        result=None,
        error_message=None,
        created_at=task.created_at,
        updated_at=task.updated_at,
        completed_at=None,
    )


@router.get("/{project_id}/{task_id}/status", response_model=TaskStatusResponse)
async def get_ai_coding_status(
    project_id: UUID,
    task_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Check AI coding task status."""
    from app.api.dependencies import get_project_or_404
    project = await get_project_or_404(project_id, db, current_user)
    
    from sqlalchemy import select
    result = await db.execute(select(TaskQueue).where(TaskQueue.task_id == task_id))
    task = result.scalar_one_or_none()
    
    if not task or task.project_id != project_id:
        raise HTTPException(status_code=404, detail="Task not found")
    
    from app.schemas.task import TaskProgress
    progress = None
    if task.progress:
        progress = TaskProgress(
            total=task.progress.get("total", 0),
            processed=task.progress.get("processed", 0),
            failed=task.progress.get("failed", 0),
            percentage=task.progress.get("percentage", 0.0),
        )
    
    return TaskStatusResponse(
        task_id=task.task_id,
        status=task.status,
        progress=progress,
        result=task.result,
        error_message=task.error_message,
        created_at=task.created_at,
        updated_at=task.updated_at,
        completed_at=task.completed_at,
    )

