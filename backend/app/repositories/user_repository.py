"""
User Repository - User-specific Database Operations

Extends BaseRepository with user-specific queries and operations.
"""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.core.security import hash_password, verify_password
from app.models.user import User
from app.repositories.base_repository import BaseRepository
from app.schemas.user import UserCreate, UserUpdate


class UserRepository(BaseRepository[User]):
    """
    Repository for user-related database operations.
    
    Provides user-specific methods beyond basic CRUD:
    - Authentication
    - Email/username uniqueness checks
    - User search
    """
    
    def __init__(self, db: AsyncSession):
        """
        Initialize user repository.
        
        Args:
            db: Database session
        """
        super().__init__(User, db)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email address.
        
        Args:
            email: User's email address
        
        Returns:
            User instance or None if not found
        
        Example:
            user = await user_repo.get_by_email("test@example.com")
            if user:
                print(user.username)
        """
        query = select(User).where(User.email == email.lower())
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_by_username(self, username: str) -> Optional[User]:
        """
        Get user by username.
        
        Args:
            username: User's username
        
        Returns:
            User instance or None if not found
        
        Example:
            user = await user_repo.get_by_username("john_doe")
        """
        query = select(User).where(User.username == username.lower())
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_by_email_or_username(
        self,
        email: str,
        username: str,
    ) -> Optional[User]:
        """
        Get user by email or username.
        
        Useful for login where user can use either email or username.
        
        Args:
            email: Email address
            username: Username
        
        Returns:
            User instance or None if not found
        """
        query = select(User).where(
            or_(
                User.email == email.lower(),
                User.username == username.lower(),
            )
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def email_exists(self, email: str) -> bool:
        """
        Check if email is already registered.
        
        Args:
            email: Email address to check
        
        Returns:
            True if email exists, False otherwise
        
        Example:
            if await user_repo.email_exists("test@example.com"):
                raise ConflictException("Email already registered")
        """
        user = await self.get_by_email(email)
        return user is not None
    
    async def username_exists(self, username: str) -> bool:
        """
        Check if username is already taken.
        
        Args:
            username: Username to check
        
        Returns:
            True if username exists, False otherwise
        """
        user = await self.get_by_username(username)
        return user is not None
    
    async def create_user(self, user_data: UserCreate) -> User:
        """
        Create a new user with validation and password hashing.
        
        Performs:
        1. Email uniqueness check
        2. Username uniqueness check
        3. Password hashing
        4. User creation
        
        Args:
            user_data: User creation data (Pydantic schema)
        
        Returns:
            Created user instance
        
        Raises:
            ConflictException: If email or username already exists
        
        Example:
            from app.schemas.user import UserCreate
            
            user_data = UserCreate(
                email="test@example.com",
                username="testuser",
                password="SecurePass123"
            )
            user = await user_repo.create_user(user_data)
            print(f"Created user: {user.id}")
        """
        # Check email uniqueness
        if await self.email_exists(user_data.email):
            raise ConflictException(
                detail=f"Email '{user_data.email}' is already registered"
            )
        
        # Check username uniqueness
        if await self.username_exists(user_data.username):
            raise ConflictException(
                detail=f"Username '{user_data.username}' is already taken"
            )
        
        # Hash password
        try:
            password_hash = hash_password(user_data.password)
        except ValueError as e:
            # Convert bcrypt-specific errors to a validation exception
            from app.core.exceptions import ValidationException
            raise ValidationException(detail=str(e))

        # Create user
        user = await self.create(
            email=user_data.email.lower(),
            username=user_data.username.lower(),
            password_hash=password_hash,
            full_name=user_data.full_name,
            is_active=True,
            is_admin=False,
            is_verified=False,
        )
        
        return user
    
    async def authenticate(
        self,
        email: str,
        password: str,
    ) -> Optional[User]:
        """
        Authenticate user with email and password.
        
        Performs constant-time password comparison to prevent timing attacks.
        
        Args:
            email: User's email address
            password: Plain text password
        
        Returns:
            User instance if authentication successful, None otherwise
        
        Example:
            user = await user_repo.authenticate("test@example.com", "password123")
            if user:
                print(f"Login successful: {user.username}")
            else:
                print("Invalid credentials")
        """
        # Get user by email
        user = await self.get_by_email(email)
        if user is None:
            return None
        
        # Verify password (constant-time comparison)
        if not verify_password(password, user.password_hash):
            return None
        
        # Check if user is active
        if not user.is_active:
            return None
        
        return user
    
    async def update_user(
        self,
        user_id: int,
        user_data: UserUpdate,
    ) -> User:
        """
        Update user profile with validation.
        
        Args:
            user_id: User ID
            user_data: User update data (Pydantic schema)
        
        Returns:
            Updated user instance
        
        Raises:
            NotFoundException: If user not found
            ConflictException: If email/username already exists
        
        Example:
            from app.schemas.user import UserUpdate
            
            user_data = UserUpdate(
                email="newemail@example.com",
                full_name="John Doe"
            )
            user = await user_repo.update_user(1, user_data)
        """
        # Get existing user
        user = await self.get(user_id)
        if user is None:
            raise NotFoundException(resource="User")
        
        # Check email uniqueness (if changing email)
        if user_data.email and user_data.email != user.email:
            if await self.email_exists(user_data.email):
                raise ConflictException(
                    detail=f"Email '{user_data.email}' is already registered"
                )
        
        # Check username uniqueness (if changing username)
        if user_data.username and user_data.username != user.username:
            if await self.username_exists(user_data.username):
                raise ConflictException(
                    detail=f"Username '{user_data.username}' is already taken"
                )
        
        # Prepare update fields
        update_fields = user_data.model_dump(exclude_unset=True)
        
        # Normalize email and username
        if "email" in update_fields:
            update_fields["email"] = update_fields["email"].lower()
        if "username" in update_fields:
            update_fields["username"] = update_fields["username"].lower()
        
        # Update user
        updated_user = await self.update(user_id, **update_fields)
        
        return updated_user
    
    async def update_last_login(self, user_id: int) -> None:
        """
        Update user's last login timestamp.
        
        Should be called after successful authentication.
        
        Args:
            user_id: User ID
        
        Example:
            await user_repo.update_last_login(user.id)
        """
        await self.update(user_id, last_login=datetime.now(timezone.utc))
    
    async def change_password(
        self,
        user_id: int,
        current_password: str,
        new_password: str,
    ) -> User:
        """
        Change user's password with verification.
        
        Args:
            user_id: User ID
            current_password: Current password for verification
            new_password: New password
        
        Returns:
            Updated user instance
        
        Raises:
            NotFoundException: If user not found
            ValidationException: If current password is incorrect
        
        Example:
            user = await user_repo.change_password(
                user_id=1,
                current_password="OldPass123",
                new_password="NewPass456"
            )
        """
        from app.core.exceptions import ValidationException
        
        # Get user
        user = await self.get(user_id)
        if user is None:
            raise NotFoundException(resource="User")
        
        # Verify current password
        if not verify_password(current_password, user.password_hash):
            raise ValidationException(detail="Current password is incorrect")
        
        # Hash new password
        new_password_hash = hash_password(new_password)
        
        # Update password
        updated_user = await self.update(user_id, password_hash=new_password_hash)
        
        return updated_user
    
    async def get_active_users(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[User]:
        """
        Get all active users with pagination.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records
        
        Returns:
            List of active users
        """
        query = (
            select(User)
            .where(User.is_active == True)
            .order_by(User.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def search_users(
        self,
        search_term: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[User]:
        """
        Search users by email or username.
        
        Case-insensitive search with partial matching.
        
        Args:
            search_term: Search query
            skip: Number of records to skip
            limit: Maximum number of records
        
        Returns:
            List of matching users
        
        Example:
            users = await user_repo.search_users("john")
            # Returns users with "john" in email or username
        """
        search_pattern = f"%{search_term.lower()}%"
        query = (
            select(User)
            .where(
                or_(
                    User.email.ilike(search_pattern),
                    User.username.ilike(search_pattern),
                )
            )
            .order_by(User.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())


# ==================== Exports ====================

__all__ = ["UserRepository"]
