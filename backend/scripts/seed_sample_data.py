"""Seed sample data for development/testing."""
import asyncio
import sys
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models.user import User
from app.models.project import Project
from app.models.coding_scheme import CodingScheme, CodeDefinition
from app.models.data_item import DataItem
from app.models.ai_agent import AIAgent
from app.auth import get_password_hash
from sqlalchemy import select
from uuid import uuid4

async def seed_data():
    """Seed sample data."""
    engine = create_async_engine(settings.DATABASE_URL)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with AsyncSessionLocal() as db:
        # Create sample user
        result = await db.execute(
            select(User).where(User.email == "demo@example.com")
        )
        user = result.scalar_one_or_none()
        
        if not user:
            user = User(
                email="demo@example.com",
                password_hash=get_password_hash("demo123"),
                name="Demo User",
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            print(f"Created demo user: {user.email}")
        else:
            print(f"Demo user already exists: {user.email}")
        
        # Create sample project
        from app.models.project import Project
        from sqlalchemy import select
        
        result = await db.execute(
            select(Project).where(Project.name == "Sample Research Project")
        )
        project = result.scalar_one_or_none()
        
        if not project:
            project = Project(
                owner_id=user.user_id,
                name="Sample Research Project",
                description="A sample project for testing the platform",
                status="active",
                metadata={},
            )
            db.add(project)
            await db.commit()
            await db.refresh(project)
            print(f"Created sample project: {project.name}")
        else:
            print(f"Sample project already exists: {project.name}")
        
        # Create sample coding scheme
        from app.models.coding_scheme import CodingScheme, CodeDefinition
        
        result = await db.execute(
            select(CodingScheme).where(CodingScheme.project_id == project.project_id)
        )
        scheme = result.scalar_one_or_none()
        
        if not scheme:
            scheme = CodingScheme(
                project_id=project.project_id,
                name="Sentiment Analysis",
                description="Codes for analyzing sentiment in text",
                modality="text",
                hierarchy_json={
                    "positive": {"negative": {}, "neutral": {}},
                },
            )
            db.add(scheme)
            await db.commit()
            await db.refresh(scheme)
            
            # Add code definitions
            codes = [
                {"name": "positive", "description": "Positive sentiment"},
                {"name": "negative", "description": "Negative sentiment"},
                {"name": "neutral", "description": "Neutral sentiment"},
            ]
            
            for code_data in codes:
                code_def = CodeDefinition(
                    scheme_id=scheme.scheme_id,
                    name=code_data["name"],
                    description=code_data["description"],
                    parent_code_id=None,
                )
                db.add(code_def)
            
            await db.commit()
            print(f"Created sample coding scheme: {scheme.name}")
        else:
            print(f"Sample coding scheme already exists: {scheme.name}")
        
        # Create sample data items
        result = await db.execute(
            select(DataItem).where(DataItem.project_id == project.project_id).limit(1)
        )
        existing_item = result.scalar_one_or_none()
        
        if not existing_item:
            sample_texts = [
                "I love this product! It's amazing.",
                "This is terrible. I'm very disappointed.",
                "It's okay, nothing special.",
            ]
            
            for text in sample_texts:
                item = DataItem(
                    project_id=project.project_id,
                    modality="text",
                    content_text=text,
                    is_gold_standard=False,
                    metadata={},
                )
                db.add(item)
            
            await db.commit()
            print(f"Created {len(sample_texts)} sample data items")
        else:
            print("Sample data items already exist")
        
        print("\n✅ Sample data seeded successfully!")
        print(f"Login with: demo@example.com / demo123")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(seed_data())

