"""
Base Repository - Generic CRUD Operations

Provides a base repository class with common database operations
using the Repository pattern. All specific repositories inherit from this.

Benefits:
- DRY: No need to rewrite CRUD logic for each model
- Type safety: Generic types for strong typing
- Testability: Easy to mock for unit tests
- Consistency: All repositories follow same interface
"""

from typing import Generic, Optional, Type, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Base

# Generic type for SQLAlchemy models
ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Base repository with common CRUD operations.
    
    Type Parameters:
        ModelType: SQLAlchemy model class
    
    Example:
        class UserRepository(BaseRepository[User]):
            def __init__(self, db: AsyncSession):
                super().__init__(User, db)
    """
    
    def __init__(self, model: Type[ModelType], db: AsyncSession):
        """
        Initialize repository.
        
        Args:
            model: SQLAlchemy model class
            db: Database session
        """
        self.model = model
        self.db = db
    
    async def get(self, id: int) -> Optional[ModelType]:
        """
        Get a single record by ID.
        
        Args:
            id: Record ID
        
        Returns:
            Model instance or None if not found
        
        Example:
            user = await user_repo.get(1)
            if user:
                print(user.email)
        """
        return await self.db.get(self.model, id)
    
    async def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        order_by: Optional[str] = None,
    ) -> list[ModelType]:
        """
        Get multiple records with pagination.
        
        Args:
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return
            order_by: Column name to order by (default: id descending)
        
        Returns:
            List of model instances
        
        Example:
            users = await user_repo.get_multi(skip=0, limit=20)
            for user in users:
                print(user.username)
        """
        query = select(self.model)
        
        # Apply ordering
        if order_by:
            if order_by.startswith("-"):
                # Descending order
                column = getattr(self.model, order_by[1:], None)
                if column is not None:
                    query = query.order_by(column.desc())
            else:
                # Ascending order
                column = getattr(self.model, order_by, None)
                if column is not None:
                    query = query.order_by(column)
        else:
            # Default: order by ID descending (newest first)
            query = query.order_by(self.model.id.desc())
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def create(self, **kwargs) -> ModelType:
        """
        Create a new record.
        
        Args:
            **kwargs: Model fields as keyword arguments
        
        Returns:
            Created model instance
        
        Example:
            user = await user_repo.create(
                email="test@example.com",
                username="testuser",
                password_hash="hashed_password"
            )
            print(user.id)  # Auto-generated ID
        """
        instance = self.model(**kwargs)
        self.db.add(instance)
        await self.db.flush()  # Flush to get auto-generated ID
        await self.db.refresh(instance)  # Refresh to get all fields
        return instance
    
    async def update(self, id: int, **kwargs) -> Optional[ModelType]:
        """
        Update an existing record.
        
        Args:
            id: Record ID
            **kwargs: Fields to update
        
        Returns:
            Updated model instance or None if not found
        
        Example:
            user = await user_repo.update(
                1,
                email="newemail@example.com",
                username="newusername"
            )
        """
        instance = await self.get(id)
        if instance is None:
            return None
        
        # Update fields
        for key, value in kwargs.items():
            if hasattr(instance, key) and value is not None:
                setattr(instance, key, value)
        
        await self.db.flush()
        await self.db.refresh(instance)
        return instance
    
    async def delete(self, id: int) -> bool:
        """
        Delete a record (hard delete).
        
        Args:
            id: Record ID
        
        Returns:
            True if deleted, False if not found
        
        Example:
            deleted = await user_repo.delete(1)
            if deleted:
                print("User deleted")
        """
        instance = await self.get(id)
        if instance is None:
            return False
        
        await self.db.delete(instance)
        await self.db.flush()
        return True
    
    async def soft_delete(self, id: int) -> Optional[ModelType]:
        """
        Soft delete a record (set is_active=False).
        
        Only works if model has 'is_active' field.
        
        Args:
            id: Record ID
        
        Returns:
            Updated model instance or None if not found
        
        Example:
            user = await user_repo.soft_delete(1)
            if user:
                print(f"User {user.username} deactivated")
        """
        instance = await self.get(id)
        if instance is None:
            return None
        
        if hasattr(instance, "is_active"):
            instance.is_active = False
            await self.db.flush()
            await self.db.refresh(instance)
            return instance
        
        return None
    
    async def count(self) -> int:
        """
        Count total records.
        
        Returns:
            Total number of records
        
        Example:
            total_users = await user_repo.count()
            print(f"Total users: {total_users}")
        """
        query = select(func.count()).select_from(self.model)
        result = await self.db.execute(query)
        return result.scalar_one()
    
    async def exists(self, id: int) -> bool:
        """
        Check if record exists.
        
        Args:
            id: Record ID
        
        Returns:
            True if exists, False otherwise
        
        Example:
            if await user_repo.exists(1):
                print("User exists")
        """
        instance = await self.get(id)
        return instance is not None
    
    async def bulk_create(self, objects: list[dict]) -> list[ModelType]:
        """
        Create multiple records in one transaction.
        
        More efficient than creating one by one.
        
        Args:
            objects: List of dictionaries with model fields
        
        Returns:
            List of created model instances
        
        Example:
            users = await user_repo.bulk_create([
                {"email": "user1@example.com", "username": "user1"},
                {"email": "user2@example.com", "username": "user2"},
            ])
        """
        instances = [self.model(**obj) for obj in objects]
        self.db.add_all(instances)
        await self.db.flush()
        
        # Refresh all instances
        for instance in instances:
            await self.db.refresh(instance)
        
        return instances
    
    async def bulk_update(self, updates: list[tuple[int, dict]]) -> list[ModelType]:
        """
        Update multiple records in one transaction.
        
        Args:
            updates: List of (id, fields_dict) tuples
        
        Returns:
            List of updated model instances
        
        Example:
            users = await user_repo.bulk_update([
                (1, {"email": "new1@example.com"}),
                (2, {"email": "new2@example.com"}),
            ])
        """
        instances = []
        
        for id, fields in updates:
            instance = await self.update(id, **fields)
            if instance:
                instances.append(instance)
        
        return instances


# ==================== Exports ====================

__all__ = ["BaseRepository"]
