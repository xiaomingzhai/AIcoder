"""Database initialization script."""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.database import Base
from app.models import *
from app.config import settings

async def init_db():
    """Initialize database tables."""
    engine = create_async_engine(settings.DATABASE_URL)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("Database initialized successfully!")
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(init_db())

