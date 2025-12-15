"""Create an admin user script."""
import asyncio
import sys
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from app.config import settings
from app.models.user import User
from app.auth import get_password_hash

async def create_admin(email: str, password: str, name: str = "Admin"):
    """Create an admin user."""
    engine = create_async_engine(settings.DATABASE_URL)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with AsyncSessionLocal() as db:
        # Check if user exists
        result = await db.execute(select(User).where(User.email == email))
        existing = result.scalar_one_or_none()
        
        if existing:
            print(f"User with email {email} already exists!")
            return
        
        # Create admin user
        admin = User(
            email=email,
            password_hash=get_password_hash(password),
            name=name,
        )
        db.add(admin)
        await db.commit()
        await db.refresh(admin)
        
        print(f"Admin user created successfully!")
        print(f"Email: {admin.email}")
        print(f"User ID: {admin.user_id}")
    
    await engine.dispose()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python create_admin.py <email> <password> [name]")
        sys.exit(1)
    
    email = sys.argv[1]
    password = sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "Admin"
    
    asyncio.run(create_admin(email, password, name))

