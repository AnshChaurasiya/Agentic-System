"""
API V1 Dependencies - Shared dependencies for v1 endpoints

Provides common dependencies used across v1 API routes:
- Authentication (get_current_user)
- Database sessions
- Service instances
"""

from fastapi import Depends, Header, HTTPException, status
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import AuthenticationException
from app.models.user import User
from app.repositories.user_repository import UserRepository


async def get_current_user(
    authorization: str = Header(..., description="Bearer token"),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get current authenticated user from JWT token.
    
    Validates JWT token and returns the user instance.
    
    Args:
        authorization: Authorization header with Bearer token
        db: Database session
    
    Returns:
        Authenticated user
    
    Raises:
        AuthenticationException: If token is invalid or user not found
    """
    # Extract token from header
    if not authorization.startswith("Bearer "):
        raise AuthenticationException(detail="Invalid authorization header format")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        # Decode JWT token
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        
        # Extract user ID
        user_id: int = payload.get("sub")
        if user_id is None:
            raise AuthenticationException(detail="Invalid token payload")
        
        # Get user from database
        user_repo = UserRepository(db)
        user = await user_repo.get(user_id)
        
        if user is None:
            raise AuthenticationException(detail="User not found")
        
        return user
        
    except JWTError:
        raise AuthenticationException(detail="Could not validate credentials")


# ==================== Exports ====================

__all__ = ["get_current_user"]
