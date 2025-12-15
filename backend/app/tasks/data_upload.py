"""Data upload processing task."""
import pandas as pd
import json
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from app.celery_app import celery_app
from app.config import settings
from app.models.data_item import DataItem
from app.models.task_queue import TaskQueue
from app.models.project import Project
from app.services.storage import get_storage_service
import uuid
from datetime import datetime

# Create async engine for worker
engine = create_async_engine(settings.DATABASE_URL)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@celery_app.task(name="process_data_upload", bind=True)
def process_data_upload_task(self, task_id: str, project_id: str, storage_url: str, column_mapping: dict, options: dict):
    """Process uploaded data file and create DataItem records."""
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
                # Download file from storage
                storage_service = get_storage_service()
                # Extract key from storage_url (simplified - in production, parse properly)
                file_key = storage_url.split('/')[-1]
                
                # Read file (in production, download from storage first)
                # For now, assume file is accessible
                if storage_url.endswith('.csv'):
                    df = pd.read_csv(storage_url)
                elif storage_url.endswith(('.xlsx', '.xls')):
                    df = pd.read_excel(storage_url)
                else:
                    raise ValueError(f"Unsupported file format: {storage_url}")
                
                total_rows = len(df)
                task.progress = {"total": total_rows, "processed": 0, "failed": 0, "percentage": 0.0}
                await db.commit()
                
                # Process rows
                processed = 0
                failed = 0
                
                for idx, row in df.iterrows():
                    try:
                        # Extract data based on column mapping
                        text_content = None
                        image_url = None
                        item_id = None
                        metadata = {}
                        
                        if column_mapping.get('text_column'):
                            text_content = str(row[column_mapping['text_column']]) if pd.notna(row[column_mapping['text_column']]) else None
                        
                        if column_mapping.get('image_column'):
                            image_url = str(row[column_mapping['image_column']]) if pd.notna(row[column_mapping['image_column']]) else None
                        
                        if column_mapping.get('id_column'):
                            item_id = str(row[column_mapping['id_column']]) if pd.notna(row[column_mapping['id_column']]) else None
                        
                        # Extract metadata columns
                        if column_mapping.get('metadata_columns'):
                            for col in column_mapping['metadata_columns']:
                                if col in row and pd.notna(row[col]):
                                    metadata[col] = str(row[col])
                        
                        # Determine modality
                        if text_content:
                            modality = "text"
                        elif image_url:
                            modality = "image"
                        else:
                            failed += 1
                            continue
                        
                        # Create DataItem
                        data_item = DataItem(
                            project_id=uuid.UUID(project_id),
                            modality=modality,
                            content_text=text_content,
                            storage_url=image_url,
                            is_gold_standard=False,
                            metadata=metadata,
                        )
                        db.add(data_item)
                        processed += 1
                        
                        # Update progress every 10 items
                        if processed % 10 == 0:
                            task.progress = {
                                "total": total_rows,
                                "processed": processed,
                                "failed": failed,
                                "percentage": (processed / total_rows) * 100.0,
                            }
                            await db.commit()
                    
                    except Exception as e:
                        failed += 1
                        continue
                
                # Final commit
                await db.commit()
                
                # Update task status
                task.status = "completed"
                task.progress = {
                    "total": total_rows,
                    "processed": processed,
                    "failed": failed,
                    "percentage": 100.0,
                }
                task.result = {
                    "items_created": processed,
                    "errors": [],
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
