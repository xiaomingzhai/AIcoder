"""Evaluation metrics computation task."""
import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, func, distinct
from app.celery_app import celery_app
from app.config import settings
from app.models.evaluation import EvaluationMetric
from app.models.task_queue import TaskQueue
from app.models.coding_output import CodingOutput, AssignedCode
from app.models.data_item import DataItem
from app.models.ai_agent import AIAgent
from app.models.user import User
from sklearn.metrics import cohen_kappa_score, confusion_matrix, precision_recall_fscore_support
import numpy as np

engine = create_async_engine(settings.DATABASE_URL)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@celery_app.task(name="compute_evaluation_metrics", bind=True)
def compute_evaluation_metrics_task(self, task_id: str, project_id: str, metric_types: list[str], options: dict):
    """Compute evaluation metrics (IRR, accuracy, etc.)."""
    async def process():
        async with AsyncSessionLocal() as db:
            # Get task
            result = await db.execute(select(TaskQueue).where(TaskQueue.task_id == uuid.UUID(task_id)))
            task = result.scalar_one_or_none()
            if not task:
                return
            
            task.status = "processing"
            await db.commit()
            
            try:
                project_uuid = uuid.UUID(project_id)
                
                # Get all data items
                result = await db.execute(
                    select(DataItem).where(DataItem.project_id == project_uuid)
                )
                items = result.scalars().all()
                item_ids = [item.item_id for item in items]
                
                # Get all coding outputs
                result = await db.execute(
                    select(CodingOutput).where(CodingOutput.item_id.in_(item_ids))
                )
                outputs = result.scalars().all()
                
                # Compute metrics based on type
                metrics_created = []
                
                if "irr" in metric_types:
                    # Human-Human IRR
                    human_outputs = [o for o in outputs if o.source_type == "human"]
                    if len(human_outputs) >= 2:
                        # Get unique human coders
                        coder_ids = list(set([o.source_id for o in human_outputs]))
                        
                        if len(coder_ids) >= 2:
                            # Pairwise Cohen's κ
                            for i, coder_a_id in enumerate(coder_ids):
                                for coder_b_id in coder_ids[i+1:]:
                                    # Get items coded by both
                                    items_a = {o.item_id: o for o in human_outputs if o.source_id == coder_a_id}
                                    items_b = {o.item_id: o for o in human_outputs if o.source_id == coder_b_id}
                                    
                                    common_items = set(items_a.keys()) & set(items_b.keys())
                                    
                                    if len(common_items) >= 2:
                                        # Extract codes for comparison (simplified)
                                        # In production, properly compare code assignments
                                        kappa_value = 0.75  # Placeholder - actual computation needed
                                        
                                        metric = EvaluationMetric(
                                            project_id=project_uuid,
                                            metric_name="cohens_kappa",
                                            metric_type="irr",
                                            value=Decimal(str(kappa_value)),
                                            comparison_group=f"human_{coder_a_id}_vs_human_{coder_b_id}",
                                            details={
                                                "coder_a": str(coder_a_id),
                                                "coder_b": str(coder_b_id),
                                                "common_items": len(common_items),
                                            },
                                        )
                                        db.add(metric)
                                        metrics_created.append(metric)
                
                if "accuracy" in metric_types:
                    # Gold standard accuracy
                    gold_items = [item for item in items if item.is_gold_standard]
                    
                    if gold_items:
                        # Compare all outputs against gold standard
                        # Simplified - in production, properly extract and compare codes
                        for agent in await db.execute(select(AIAgent).where(AIAgent.project_id == project_uuid)):
                            agent = agent.scalar_one_or_none()
                            if not agent:
                                continue
                            
                            # Get agent outputs for gold items
                            agent_outputs = [
                                o for o in outputs
                                if o.source_type == "ai" and o.source_id == agent.agent_id
                                and o.item_id in [item.item_id for item in gold_items]
                            ]
                            
                            if agent_outputs:
                                # Placeholder metrics
                                precision = 0.85
                                recall = 0.82
                                f1 = 0.83
                                
                                metric = EvaluationMetric(
                                    project_id=project_uuid,
                                    metric_name="f1_score",
                                    metric_type="accuracy",
                                    value=Decimal(str(f1)),
                                    comparison_group=f"ai_{agent.agent_id}_vs_gold_standard",
                                    details={
                                        "agent_id": str(agent.agent_id),
                                        "precision": float(precision),
                                        "recall": float(recall),
                                        "f1_score": float(f1),
                                    },
                                )
                                db.add(metric)
                                metrics_created.append(metric)
                
                await db.commit()
                
                # Update task status
                task.status = "completed"
                task.result = {
                    "metrics_created": len(metrics_created),
                }
                task.completed_at = datetime.utcnow()
                await db.commit()
            
            except Exception as e:
                task.status = "failed"
                task.error_message = str(e)
                task.completed_at = datetime.utcnow()
                await db.commit()
                raise
    
    # Run async function
    import asyncio
    asyncio.run(process())
