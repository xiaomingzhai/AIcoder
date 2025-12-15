"""AI coding execution task."""
import json
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from app.celery_app import celery_app
from app.config import settings
from app.models.data_item import DataItem
from app.models.ai_agent import AIAgent
from app.models.coding_output import CodingOutput, AssignedCode
from app.models.task_queue import TaskQueue
from app.models.api_key import APIKey
from app.services.encryption import EncryptionService
from app.services.genai import call_llm_api, call_vision_api

engine = create_async_engine(settings.DATABASE_URL)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
encryption_service = EncryptionService()


@celery_app.task(name="run_ai_coding", bind=True)
def run_ai_coding_task(self, task_id: str, project_id: str, item_ids: list[str] | None, agent_ids: list[str] | None, options: dict):
    """Execute AI coding pipeline for data items."""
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
                # Get project metadata for pipeline
                from app.models.project import Project
                result = await db.execute(select(Project).where(Project.project_id == uuid.UUID(project_id)))
                project = result.scalar_one_or_none()
                if not project:
                    raise ValueError("Project not found")
                
                pipeline_config = project.metadata.get("agent_pipeline", {}) if project.metadata else {}
                
                # Get agents
                query = select(AIAgent).where(AIAgent.project_id == uuid.UUID(project_id))
                if agent_ids:
                    query = query.where(AIAgent.agent_id.in_([uuid.UUID(aid) for aid in agent_ids]))
                
                result = await db.execute(query)
                agents = result.scalars().all()
                
                if not agents:
                    raise ValueError("No agents found")
                
                # Get data items
                query = select(DataItem).where(DataItem.project_id == uuid.UUID(project_id))
                if item_ids:
                    query = query.where(DataItem.item_id.in_([uuid.UUID(iid) for iid in item_ids]))
                
                result = await db.execute(query)
                items = result.scalars().all()
                
                total_items = len(items)
                task.progress = {"total": total_items, "processed": 0, "failed": 0, "percentage": 0.0}
                await db.commit()
                
                # Get user's API key
                result = await db.execute(
                    select(APIKey).where(APIKey.user_id == task.user_id, APIKey.status == "active")
                )
                api_key_record = result.scalar_one_or_none()
                if not api_key_record:
                    raise ValueError("No active API key found for user")
                
                # Decrypt API key (just-in-time)
                api_key = encryption_service.decrypt_api_key(api_key_record.encrypted_key)
                provider = api_key_record.provider
                
                processed = 0
                failed = 0
                
                # Process each item
                for item in items:
                    try:
                        # Get coding scheme for prompt construction
                        from app.models.coding_scheme import CodingScheme, CodeDefinition
                        result = await db.execute(
                            select(CodingScheme).where(CodingScheme.project_id == uuid.UUID(project_id))
                        )
                        scheme = result.scalar_one_or_none()
                        
                        code_definitions = []
                        if scheme:
                            result = await db.execute(
                                select(CodeDefinition).where(CodeDefinition.scheme_id == scheme.scheme_id)
                            )
                            code_definitions = result.scalars().all()
                        
                        # Process with each agent (simplified - in production, respect pipeline dependencies)
                        for agent in agents:
                            # Construct prompt
                            prompt = agent.prompt_template
                            prompt = prompt.replace("{coding_scheme_json}", json.dumps(scheme.hierarchy_json if scheme else {}))
                            prompt = prompt.replace("{agent_role}", agent.role)
                            
                            # Add code definitions
                            codes_text = "\n".join([
                                f"- {cd.name}: {cd.description}" for cd in code_definitions
                            ])
                            prompt = prompt.replace("{code_definitions}", codes_text)
                            
                            # Add data item content
                            if item.modality == "text":
                                prompt = prompt.replace("{data_item_content}", item.content_text or "")
                            else:
                                prompt = prompt.replace("{data_item_content}", item.storage_url or "")
                            
                            # Call GenAI API
                            try:
                                if item.modality == "text":
                                    response_text = await call_llm_api(
                                        provider, api_key, prompt
                                    )
                                else:
                                    response_text = await call_vision_api(
                                        provider, api_key, prompt, item.storage_url or ""
                                    )
                                
                                # Parse JSON response
                                try:
                                    response_json = json.loads(response_text)
                                except json.JSONDecodeError as e:
                                    raise ValueError(f"Invalid JSON response: {e}")
                                
                                # Validate structure
                                from app.utils.validators import validate_json_structure
                                is_valid, error_msg = validate_json_structure(
                                    response_json,
                                    agent.output_structure or {}
                                )
                                if not is_valid:
                                    raise ValueError(f"Invalid response structure: {error_msg}")
                                
                                if "codes" not in response_json:
                                    raise ValueError("Invalid response structure: missing 'codes'")
                                
                                # Create coding output
                                output = CodingOutput(
                                    item_id=item.item_id,
                                    source_type="ai",
                                    source_id=agent.agent_id,
                                )
                                db.add(output)
                                await db.flush()
                                
                                # Create assigned codes
                                for code_data in response_json["codes"]:
                                    # Find code definition
                                    code_def = next(
                                        (cd for cd in code_definitions if cd.name == code_data.get("code")),
                                        None
                                    )
                                    if not code_def:
                                        continue
                                    
                                    assigned_code = AssignedCode(
                                        output_id=output.output_id,
                                        code_id=code_def.code_id,
                                        confidence=code_data.get("confidence", 0.5),
                                        rationale=code_data.get("note"),
                                        spans_json=code_data.get("spans", []),
                                        regions_json=code_data.get("regions", []),
                                    )
                                    db.add(assigned_code)
                                
                                await db.commit()
                            
                            except Exception as e:
                                # Log error but continue
                                failed += 1
                                continue
                        
                        processed += 1
                        
                        # Update progress
                        if processed % 5 == 0:
                            task.progress = {
                                "total": total_items,
                                "processed": processed,
                                "failed": failed,
                                "percentage": (processed / total_items) * 100.0,
                            }
                            await db.commit()
                    
                    except Exception as e:
                        failed += 1
                        continue
                
                # Clear API key from memory (best practice)
                api_key = None
                
                # Update task status
                task.status = "completed"
                task.progress = {
                    "total": total_items,
                    "processed": processed,
                    "failed": failed,
                    "percentage": 100.0,
                }
                task.result = {
                    "outputs_created": processed,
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
