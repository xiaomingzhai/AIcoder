"""API key management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.auth import get_current_user
from app.models.user import User
from app.models.api_key import APIKey
from app.schemas.api_key import APIKeyCreate, APIKeyResponse, APIKeyListResponse
from app.services.encryption import EncryptionService
from app.services.genai import validate_api_key
from datetime import datetime

router = APIRouter()
encryption_service = EncryptionService()


@router.post("", response_model=APIKeyResponse)
async def create_or_update_api_key(
    request: APIKeyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload or update user's GenAI API key (encrypted)."""
    # Validate API key if requested
    if request.test_connection:
        is_valid, error = await validate_api_key(request.provider, request.api_key)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid API key or provider: {error}",
            )
    
    # Encrypt the key
    encrypted_key = encryption_service.encrypt_api_key(request.api_key)
    
    # Check if key already exists for this user and provider
    result = await db.execute(
        select(APIKey).where(
            APIKey.user_id == current_user.user_id,
            APIKey.provider == request.provider,
        )
    )
    existing_key = result.scalar_one_or_none()
    
    if existing_key:
        # Update existing key
        existing_key.encrypted_key = encrypted_key
        existing_key.last_validated = datetime.utcnow()
        existing_key.status = "active"
        await db.commit()
        await db.refresh(existing_key)
        return APIKeyResponse(
            key_id=existing_key.key_id,
            provider=existing_key.provider,
            created_at=existing_key.created_at,
            last_validated=existing_key.last_validated,
            status=existing_key.status,
        )
    else:
        # Create new key
        new_key = APIKey(
            user_id=current_user.user_id,
            provider=request.provider,
            encrypted_key=encrypted_key,
            last_validated=datetime.utcnow() if request.test_connection else None,
            status="active",
        )
        db.add(new_key)
        await db.commit()
        await db.refresh(new_key)
        return APIKeyResponse(
            key_id=new_key.key_id,
            provider=new_key.provider,
            created_at=new_key.created_at,
            last_validated=new_key.last_validated,
            status=new_key.status,
        )


@router.get("", response_model=APIKeyListResponse)
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve user's API keys (metadata only, no decrypted keys)."""
    result = await db.execute(
        select(APIKey).where(APIKey.user_id == current_user.user_id)
    )
    keys = result.scalars().all()
    
    return APIKeyListResponse(
        keys=[
            APIKeyResponse(
                key_id=key.key_id,
                provider=key.provider,
                created_at=key.created_at,
                last_validated=key.last_validated,
                status=key.status,
            )
            for key in keys
        ]
    )

