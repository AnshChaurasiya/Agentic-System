"""
Provider Token API Endpoints - Provider token management operations

Provides REST API for:
- Provider token registration (OpenAI, Anthropic, etc.)
- Provider token listing
- Provider token updates
- Provider token deletion (soft delete)

Security:
- All tokens are encrypted before storage using AES-256
- Decrypted tokens are NEVER returned in API responses
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import NotFoundException
from app.models.user import User
from app.repositories.provider_token_repository import ProviderTokenRepository
from app.schemas.provider import (
    ProviderTokenCreate,
    ProviderTokenListResponse,
    ProviderTokenResponse,
    ProviderTokenUpdate,
)
from app.services.encryption_service import EncryptionService

router = APIRouter()


@router.post(
    "/",
    response_model=ProviderTokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add provider token",
    description="Add API token for a cloud provider (OpenAI, Anthropic, etc.)",
)
async def create_provider_token(
    token_data: ProviderTokenCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Add API token for a cloud provider.
    
    Supported providers:
    - openai: OpenAI API
    - anthropic: Anthropic Claude API
    - huggingface: HuggingFace Inference API
    - openrouter: OpenRouter API
    - cohere: Cohere API
    - replicate: Replicate API
    
    Security:
    - Tokens are encrypted using AES-256 before storage
    - Decrypted tokens are NEVER returned in API responses
    
    Args:
        token_data: Provider token creation data
        current_user: Authenticated user
        db: Database session
    
    Returns:
        Created provider token (WITHOUT decrypted token)
    
    Raises:
        409: Provider token already exists
    """
    # Encrypt the API token
    encryption_service = EncryptionService()
    encrypted_token = encryption_service.encrypt(token_data.api_token)
    
    # Create provider token
    repo = ProviderTokenRepository(db)
    provider_token = await repo.create_provider_token(
        current_user.id,
        token_data,
        encrypted_token,
    )
    
    return ProviderTokenResponse.model_validate(provider_token)


@router.get(
    "/",
    response_model=ProviderTokenListResponse,
    summary="List provider tokens",
    description="Get all provider tokens for the authenticated user",
)
async def list_provider_tokens(
    skip: int = Query(default=0, ge=0, description="Number of records to skip"),
    limit: int = Query(default=100, ge=1, le=100, description="Maximum number of records"),
    is_active: Optional[bool] = Query(default=True, description="Filter by active status"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get all provider tokens for the authenticated user.
    
    Returns metadata only - encrypted tokens are NOT included.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records
        is_active: Optional filter by active status
        current_user: Authenticated user
        db: Database session
    
    Returns:
        List of provider tokens with pagination metadata
    """
    repo = ProviderTokenRepository(db)
    
    # Get provider tokens and total count
    tokens = await repo.get_user_providers(
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        is_active=is_active,
    )
    total = await repo.count_user_providers(
        user_id=current_user.id,
        is_active=is_active,
    )
    
    # Convert to response models
    token_responses = [ProviderTokenResponse.model_validate(t) for t in tokens]
    
    return ProviderTokenListResponse(
        tokens=token_responses,
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/{token_id}",
    response_model=ProviderTokenResponse,
    summary="Get provider token",
    description="Get a specific provider token by ID",
)
async def get_provider_token(
    token_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific provider token by ID.
    
    Returns metadata only - encrypted token is NOT included.
    
    Args:
        token_id: Provider token ID
        current_user: Authenticated user
        db: Database session
    
    Returns:
        Provider token details
    
    Raises:
        404: Provider token not found or not owned by user
    """
    repo = ProviderTokenRepository(db)
    provider_token = await repo.get(token_id)
    
    if provider_token is None or provider_token.user_id != current_user.id:
        raise NotFoundException(resource="Provider token")
    
    return ProviderTokenResponse.model_validate(provider_token)


@router.put(
    "/{token_id}",
    response_model=ProviderTokenResponse,
    summary="Update provider token",
    description="Update provider token (metadata or API token)",
)
async def update_provider_token(
    token_id: int,
    token_data: ProviderTokenUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update provider token.
    
    Can update:
    - api_token (will be re-encrypted)
    - token_metadata
    - is_active
    
    Args:
        token_id: Provider token ID
        token_data: Provider token update data
        current_user: Authenticated user
        db: Database session
    
    Returns:
        Updated provider token (WITHOUT decrypted token)
    
    Raises:
        404: Provider token not found or not owned by user
    """
    # Encrypt new API token if provided
    encrypted_token = None
    if token_data.api_token:
        encryption_service = EncryptionService()
        encrypted_token = encryption_service.encrypt(token_data.api_token)
    
    # Update provider token
    repo = ProviderTokenRepository(db)
    provider_token = await repo.update_provider_token(
        token_id,
        current_user.id,
        token_data,
        encrypted_token,
    )
    
    return ProviderTokenResponse.model_validate(provider_token)


@router.delete(
    "/{token_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete provider token",
    description="Delete provider token (soft delete)",
)
async def delete_provider_token(
    token_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete provider token (soft delete - sets is_active to False).
    
    Args:
        token_id: Provider token ID
        current_user: Authenticated user
        db: Database session
    
    Raises:
        404: Provider token not found or not owned by user
    """
    repo = ProviderTokenRepository(db)
    await repo.delete_user_provider(token_id, current_user.id)


# ==================== Exports ====================

__all__ = ["router"]
