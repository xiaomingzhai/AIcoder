"""Evaluation endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.models.evaluation import EvaluationMetric
from app.models.task_queue import TaskQueue
from app.schemas.evaluation import EvaluationResponse, EvaluationComputeRequest, EvaluationMetricDetail, EvaluationSummary
from app.schemas.task import TaskStatusResponse
from app.api.dependencies import get_project_or_404, require_project_admin
from app.tasks.evaluation import compute_evaluation_metrics_task

router = APIRouter()


@router.get("/{project_id}", response_model=EvaluationResponse)
async def get_evaluation_metrics(
    project_id: UUID,
    metric_type: Optional[str] = Query(None, alias="metric_type"),
    comparison_group: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve computed IRR and accuracy metrics."""
    project = await get_project_or_404(project_id, db, current_user)
    
    # Build query
    query = select(EvaluationMetric).where(EvaluationMetric.project_id == project_id)
    
    if metric_type:
        query = query.where(EvaluationMetric.metric_type == metric_type)
    if comparison_group:
        query = query.where(EvaluationMetric.comparison_group == comparison_group)
    
    result = await db.execute(query.order_by(EvaluationMetric.timestamp.desc()))
    metrics = result.scalars().all()
    
    # Get summary statistics
    from app.models.coding_output import CodingOutput
    from app.models.data_item import DataItem
    from app.models.ai_agent import AIAgent
    from sqlalchemy import func, distinct
    
    # Count coders (distinct human coders)
    subquery = select(DataItem.item_id).where(DataItem.project_id == project_id)
    coder_result = await db.execute(
        select(func.count(func.distinct(CodingOutput.source_id))).where(
            CodingOutput.item_id.in_(subquery),
            CodingOutput.source_type == "human",
        )
    )
    total_coders = coder_result.scalar() or 0
    
    # Count agents
    agent_result = await db.execute(
        select(func.count(AIAgent.agent_id)).where(AIAgent.project_id == project_id)
    )
    total_agents = agent_result.scalar() or 0
    
    # Count items
    item_result = await db.execute(
        select(func.count(DataItem.item_id)).where(DataItem.project_id == project_id)
    )
    total_items = item_result.scalar() or 0
    
    return EvaluationResponse(
        project_id=project_id,
        metrics=[
            EvaluationMetricDetail(
                metric_id=m.metric_id,
                metric_name=m.metric_name,
                metric_type=m.metric_type,
                value=m.value,
                comparison_group=m.comparison_group,
                details=m.details or {},
                timestamp=m.timestamp,
            )
            for m in metrics
        ],
        summary=EvaluationSummary(
            total_coders=total_coders,
            total_agents=total_agents,
            total_items=total_items,
            computed_at=metrics[0].timestamp if metrics else None,
        ),
    )


@router.post("/{project_id}/compute", response_model=TaskStatusResponse, status_code=status.HTTP_202_ACCEPTED)
async def compute_evaluation_metrics(
    project_id: UUID,
    request: EvaluationComputeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trigger computation of evaluation metrics (async task)."""
    project = await require_project_admin(project_id, db, current_user)
    
    # Create task record
    task = TaskQueue(
        project_id=project_id,
        user_id=current_user.user_id,
        task_type="evaluation",
        status="queued",
        progress={},
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    # Queue Celery task
    compute_evaluation_metrics_task.delay(
        str(task.task_id),
        str(project_id),
        request.metric_types,
        request.options,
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

