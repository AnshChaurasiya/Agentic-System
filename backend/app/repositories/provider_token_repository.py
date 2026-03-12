"""
Provider Token Repository - Provider token-specific database operations

Extends BaseRepository with provider token-specific queries and operations.
"""

from typing import Optional

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.models.provider_token import ProviderToken
from app.repositories.base_repository import BaseRepository
from app.schemas.provider import ProviderTokenCreate, ProviderTokenUpdate


class ProviderTokenRepository(BaseRepository[ProviderToken]):
    """
    Repository for provider token-related database operations.
    
    Provides provider token-specific methods beyond basic CRUD:
    - Token registration and management
    - Provider-specific queries
    - Token encryption/decryption (via service layer)
    """
    
    def __init__(self, db: AsyncSession):
        """
        Initialize provider token repository.
        
        Args:
            db: Database session
        """
        super().__init__(ProviderToken, db)
    
    async def get_by_provider(
        self,
        user_id: int,
        provider_name: str,
    ) -> Optional[ProviderToken]:
        """
        Get provider token by provider name for a specific user.
        
        Args:
            user_id: User ID
            provider_name: Provider name (e.g., 'openai', 'anthropic')
        
        Returns:
            ProviderToken instance or None if not found
        """
        query = select(ProviderToken).where(
            and_(
                ProviderToken.user_id == user_id,
                ProviderToken.provider_name == provider_name
            )
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def provider_exists(self, user_id: int, provider_name: str) -> bool:
        """
        Check if provider token exists for a user.
        
        Args:
            user_id: User ID
            provider_name: Provider name to check
        
        Returns:
            True if provider exists, False otherwise
        """
        token = await self.get_by_provider(user_id, provider_name)
        return token is not None
    
    async def create_provider_token(
        self,
        user_id: int,
        token_data: ProviderTokenCreate,
        encrypted_token: str,
    ) -> ProviderToken:
        """
        Create a new provider token with validation.
        
        Performs:
        1. Provider uniqueness check (per user)
        2. Token creation with encrypted token
        
        Args:
            user_id: User ID
            token_data: Provider token creation data (Pydantic schema)
            encrypted_token: Encrypted API token (encrypted by service layer)
        
        Returns:
            Created provider token instance
        
        Raises:
            ConflictException: If provider token already exists for user
        """
        # Check provider uniqueness
        if await self.provider_exists(user_id, token_data.provider_name):
            raise ConflictException(
                detail=f"Token for provider '{token_data.provider_name}' already exists"
            )
        
        # Create provider token
        provider_token = await self.create(
            user_id=user_id,
            provider_name=token_data.provider_name,
            encrypted_token=encrypted_token,
            token_metadata=token_data.token_metadata or {},
            is_active=True,
        )
        
        return provider_token
    
    async def update_provider_token(
        self,
        token_id: int,
        user_id: int,
        token_data: ProviderTokenUpdate,
        encrypted_token: Optional[str] = None,
    ) -> ProviderToken:
        """
        Update provider token with validation.
        
        Args:
            token_id: Provider token ID
            user_id: User ID (for ownership check)
            token_data: Provider token update data (Pydantic schema)
            encrypted_token: Optional new encrypted token
        
        Returns:
            Updated provider token instance
        
        Raises:
            NotFoundException: If provider token not found
        """
        # Get existing provider token
        provider_token = await self.get(token_id)
        if provider_token is None or provider_token.user_id != user_id:
            raise NotFoundException(resource="Provider token")
        
        # Prepare update fields
        update_fields = token_data.model_dump(exclude_unset=True)
        
        # Add encrypted token if provided
        if encrypted_token:
            update_fields["encrypted_token"] = encrypted_token
        
        # Update provider token
        updated_token = await self.update(token_id, **update_fields)
        
        return updated_token
    
    async def get_user_providers(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 100,
        is_active: Optional[bool] = True,
    ) -> list[ProviderToken]:
        """
        Get all provider tokens for a user with optional filtering.
        
        Args:
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records
            is_active: Optional filter by active status
        
        Returns:
            List of provider tokens
        """
        conditions = [ProviderToken.user_id == user_id]
        
        if is_active is not None:
            conditions.append(ProviderToken.is_active == is_active)
        
        query = (
            select(ProviderToken)
            .where(and_(*conditions))
            .order_by(ProviderToken.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def count_user_providers(
        self,
        user_id: int,
        is_active: Optional[bool] = True,
    ) -> int:
        """
        Count provider tokens for a user with optional filtering.
        
        Args:
            user_id: User ID
            is_active: Optional filter by active status
        
        Returns:
            Number of provider tokens
        """
        conditions = [ProviderToken.user_id == user_id]
        
        if is_active is not None:
            conditions.append(ProviderToken.is_active == is_active)
        
        return await self.count(and_(*conditions))
    
    async def delete_user_provider(self, token_id: int, user_id: int) -> bool:
        """
        Delete (soft delete) a provider token for a user.
        
        Args:
            token_id: Provider token ID
            user_id: User ID (for ownership check)
        
        Returns:
            True if deleted, False if not found
        
        Raises:
            NotFoundException: If provider token not found or not owned by user
        """
        provider_token = await self.get(token_id)
        if provider_token is None or provider_token.user_id != user_id:
            raise NotFoundException(resource="Provider token")
        
        # Soft delete
        await self.update(token_id, is_active=False)
        return True


# ==================== Exports ====================

__all__ = ["ProviderTokenRepository"]
