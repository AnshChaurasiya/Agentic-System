"""
Model Repository - Model-specific Database Operations

Extends BaseRepository with model-specific queries and operations.
"""

from typing import Optional

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.models.model import Model
from app.repositories.base_repository import BaseRepository
from app.schemas.model import ModelCreate, ModelUpdate


class ModelRepository(BaseRepository[Model]):
    """
    Repository for model-related database operations.
    
    Provides model-specific methods beyond basic CRUD:
    - Model registration and management
    - Model search by type, quantization, etc.
    - User-specific model queries
    """
    
    def __init__(self, db: AsyncSession):
        """
        Initialize model repository.
        
        Args:
            db: Database session
        """
        super().__init__(Model, db)
    
    async def get_by_name(self, user_id: int, name: str) -> Optional[Model]:
        """
        Get model by name for a specific user.
        
        Args:
            user_id: User ID
            name: Model name
        
        Returns:
            Model instance or None if not found
        """
        query = select(Model).where(
            and_(
                Model.user_id == user_id,
                Model.name == name
            )
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def name_exists(self, user_id: int, name: str) -> bool:
        """
        Check if model name exists for a user.
        
        Args:
            user_id: User ID
            name: Model name to check
        
        Returns:
            True if name exists, False otherwise
        """
        model = await self.get_by_name(user_id, name)
        return model is not None
    
    async def create_model(self, user_id: int, model_data: ModelCreate) -> Model:
        """
        Create a new model with validation.
        
        Performs:
        1. Name uniqueness check (per user)
        2. Model creation
        
        Args:
            user_id: User ID
            model_data: Model creation data (Pydantic schema)
        
        Returns:
            Created model instance
        
        Raises:
            ConflictException: If model name already exists for user
        """
        # Check name uniqueness
        if await self.name_exists(user_id, model_data.name):
            raise ConflictException(
                detail=f"Model '{model_data.name}' already exists"
            )
        
        # Create model
        model = await self.create(
            user_id=user_id,
            name=model_data.name,
            model_type=model_data.model_type,
            model_path=model_data.model_path,
            model_size=model_data.model_size,
            quantization=model_data.quantization,
            context_window=model_data.context_window,
            parameters=model_data.parameters,
            is_active=True,
        )
        
        return model
    
    async def update_model(
        self,
        model_id: int,
        user_id: int,
        model_data: ModelUpdate,
    ) -> Model:
        """
        Update model with validation.
        
        Args:
            model_id: Model ID
            user_id: User ID (for ownership check)
            model_data: Model update data (Pydantic schema)
        
        Returns:
            Updated model instance
        
        Raises:
            NotFoundException: If model not found
            ConflictException: If new name already exists
        """
        # Get existing model
        model = await self.get(model_id)
        if model is None or model.user_id != user_id:
            raise NotFoundException(resource="Model")
        
        # Check name uniqueness (if changing name)
        if model_data.name and model_data.name != model.name:
            if await self.name_exists(user_id, model_data.name):
                raise ConflictException(
                    detail=f"Model '{model_data.name}' already exists"
                )
        
        # Prepare update fields
        update_fields = model_data.model_dump(exclude_unset=True)
        
        # Update model
        updated_model = await self.update(model_id, **update_fields)
        
        return updated_model
    
    async def get_user_models(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 100,
        model_type: Optional[str] = None,
        is_active: Optional[bool] = True,
    ) -> list[Model]:
        """
        Get all models for a user with optional filtering.
        
        Args:
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records
            model_type: Optional filter by model type
            is_active: Optional filter by active status
        
        Returns:
            List of models
        """
        conditions = [Model.user_id == user_id]
        
        if model_type:
            conditions.append(Model.model_type == model_type)
        
        if is_active is not None:
            conditions.append(Model.is_active == is_active)
        
        query = (
            select(Model)
            .where(and_(*conditions))
            .order_by(Model.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def count_user_models(
        self,
        user_id: int,
        model_type: Optional[str] = None,
        is_active: Optional[bool] = True,
    ) -> int:
        """
        Count models for a user with optional filtering.
        
        Args:
            user_id: User ID
            model_type: Optional filter by model type
            is_active: Optional filter by active status
        
        Returns:
            Number of models
        """
        conditions = [Model.user_id == user_id]
        
        if model_type:
            conditions.append(Model.model_type == model_type)
        
        if is_active is not None:
            conditions.append(Model.is_active == is_active)
        
        return await self.count(and_(*conditions))
    
    async def delete_user_model(self, model_id: int, user_id: int) -> bool:
        """
        Delete (soft delete) a model for a user.
        
        Args:
            model_id: Model ID
            user_id: User ID (for ownership check)
        
        Returns:
            True if deleted, False if not found
        
        Raises:
            NotFoundException: If model not found or not owned by user
        """
        model = await self.get(model_id)
        if model is None or model.user_id != user_id:
            raise NotFoundException(resource="Model")
        
        # Soft delete
        await self.update(model_id, is_active=False)
        return True


# ==================== Exports ====================

__all__ = ["ModelRepository"]
