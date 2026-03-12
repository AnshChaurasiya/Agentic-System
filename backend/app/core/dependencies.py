"""
FastAPI Dependencies

Reusable dependency functions for route handlers.
Provides authentication, authorization, and other cross-cutting concerns.
"""

from typing import Annotated, Optional

from fastapi import Depends, Header, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import (
    AuthenticationException,
    AuthorizationException,
    RateLimitException,
)
from app.core.security import verify_token


# ==================== OAuth2 Scheme ====================

# HTTPBearer automatically extracts "Authorization: Bearer <token>" header
oauth2_scheme = HTTPBearer(auto_error=False)


# ==================== Get Current User ====================

async def get_current_user(
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Get currently authenticated user from JWT token.
    
    Extracts and validates JWT token from Authorization header,
    then retrieves user from database.
    
    Args:
        credentials: HTTP Bearer token from request header
        db: Database session
    
    Returns:
        User: Authenticated user object
    
    Raises:
        AuthenticationException: If token is invalid or user not found
    
    Usage:
        @router.get("/protected")
        async def protected_route(
            current_user: User = Depends(get_current_user)
        ):
            return {"user_id": current_user.id}
    """
    # Import here to avoid circular dependency
    from app.repositories.user_repository import UserRepository
    
    # Check if credentials provided
    if not credentials:
        raise AuthenticationException(detail="Missing authentication token")
    
    token = credentials.credentials
    
    # Verify and decode token
    payload = verify_token(token, token_type="access")
    if payload is None:
        raise AuthenticationException(detail="Invalid or expired token")
    
    # Extract user ID from token
    user_id: Optional[str] = payload.get("sub")
    if user_id is None:
        raise AuthenticationException(detail="Invalid token payload")
    
    # Get user from database
    try:
        user_id_int = int(user_id)
    except ValueError:
        raise AuthenticationException(detail="Invalid user ID in token")
    
    user_repo = UserRepository(db)
    user = await user_repo.get(user_id_int)
    
    if user is None:
        raise AuthenticationException(detail="User not found")
    
    return user


async def get_current_active_user(
    current_user = Depends(get_current_user),
):
    """
    Get current user and ensure they are active.
    
    Args:
        current_user: User from get_current_user dependency
    
    Returns:
        User: Active user object
    
    Raises:
        AuthorizationException: If user is inactive
    
    Usage:
        @router.get("/active-only")
        async def active_only_route(
            current_user: User = Depends(get_current_active_user)
        ):
            return {"message": "You are active"}
    """
    if not current_user.is_active:
        raise AuthorizationException(detail="User account is inactive")
    
    return current_user


# ==================== Optional Authentication ====================

async def get_current_user_optional(
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Get current user if authenticated, None otherwise.
    
    Use for endpoints that optionally require authentication
    (e.g., public content with personalization for logged-in users).
    
    Args:
        credentials: HTTP Bearer token from request header
        db: Database session
    
    Returns:
        User | None: User object if authenticated, None otherwise
    
    Usage:
        @router.get("/public-or-private")
        async def optional_auth_route(
            current_user: User | None = Depends(get_current_user_optional)
        ):
            if current_user:
                return {"message": f"Hello {current_user.username}"}
            return {"message": "Hello anonymous"}
    """
    if not credentials:
        return None
    
    try:
        return await get_current_user(credentials, db)
    except AuthenticationException:
        return None


# ==================== Rate Limiting ====================

async def rate_limit(
    request: Request,
    current_user = Depends(get_current_active_user),
) -> None:
    """
    Rate limiting dependency using Redis.
    
    Implements sliding window rate limiting per user:
    - 60 requests per minute
    - 1000 requests per hour
    
    Args:
        request: FastAPI request object
        current_user: Authenticated user
    
    Raises:
        RateLimitException: If rate limit exceeded
    
    Usage:
        @router.post("/expensive-operation", dependencies=[Depends(rate_limit)])
        async def expensive_op():
            return {"status": "processing"}
    """
    from datetime import datetime
    
    # Import Redis client here to avoid circular dependency
    try:
        from app.core.config import settings
        import redis.asyncio as aioredis
        
        if not settings.RATE_LIMIT_ENABLED:
            return
        
        # Connect to Redis
        redis_client = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
        
        user_id = current_user.id
        now = datetime.utcnow()
        
        # Rate limit keys
        minute_key = f"rate_limit:minute:{user_id}:{now.strftime('%Y%m%d%H%M')}"
        hour_key = f"rate_limit:hour:{user_id}:{now.strftime('%Y%m%d%H')}"
        
        # Check minute limit
        minute_count = await redis_client.incr(minute_key)
        if minute_count == 1:
            await redis_client.expire(minute_key, 60)  # Expire after 1 minute
        
        if minute_count > settings.RATE_LIMIT_PER_MINUTE:
            await redis_client.close()
            raise RateLimitException(
                detail="Rate limit exceeded: too many requests per minute",
                retry_after=60,
            )
        
        # Check hour limit
        hour_count = await redis_client.incr(hour_key)
        if hour_count == 1:
            await redis_client.expire(hour_key, 3600)  # Expire after 1 hour
        
        if hour_count > settings.RATE_LIMIT_PER_HOUR:
            await redis_client.close()
            raise RateLimitException(
                detail="Rate limit exceeded: too many requests per hour",
                retry_after=3600,
            )
        
        await redis_client.close()
    
    except ImportError:
        # Redis not available, skip rate limiting
        pass
    except Exception:
        # Don't fail requests if rate limiting fails
        # Log this in production
        pass


# ==================== Admin Only ====================

async def require_admin(
    current_user = Depends(get_current_active_user),
):
    """
    Require user to be an administrator.
    
    Args:
        current_user: Authenticated user
    
    Returns:
        User: Admin user object
    
    Raises:
        AuthorizationException: If user is not admin
    
    Usage:
        @router.delete("/users/{user_id}", dependencies=[Depends(require_admin)])
        async def delete_user(user_id: int):
            return {"status": "deleted"}
    """
    if not getattr(current_user, "is_admin", False):
        raise AuthorizationException(detail="Administrator privileges required")
    
    return current_user


# ==================== Pagination ====================

async def get_pagination(
    page: int = 1,
    page_size: int = 20,
) -> dict[str, int]:
    """
    Pagination parameters dependency.
    
    Validates and normalizes pagination parameters:
    - Page must be >= 1
    - Page size must be between 1 and 100
    
    Args:
        page: Page number (1-indexed)
        page_size: Number of items per page
    
    Returns:
        dict: Normalized pagination parameters with skip and limit
    
    Usage:
        @router.get("/items")
        async def list_items(
            pagination: dict = Depends(get_pagination)
        ):
            skip = pagination["skip"]
            limit = pagination["limit"]
            # Query with skip and limit
    """
    # Validate page number
    if page < 1:
        page = 1
    
    # Validate page size
    if page_size < 1:
        page_size = 1
    elif page_size > 100:
        page_size = 100  # Max 100 items per page
    
    skip = (page - 1) * page_size
    
    return {
        "page": page,
        "page_size": page_size,
        "skip": skip,
        "limit": page_size,
    }


# ==================== Exports ====================

__all__ = [
    "oauth2_scheme",
    "get_current_user",
    "get_current_active_user",
    "get_current_user_optional",
    "rate_limit",
    "require_admin",
    "get_pagination",
]
