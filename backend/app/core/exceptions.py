"""
Custom Exception Classes

Well-structured exceptions for better error handling and API responses.
All exceptions inherit from FastAPI's HTTPException for automatic
HTTP response generation.
"""

from typing import Any, Optional

from fastapi import HTTPException, status


class AppException(HTTPException):
    """
    Base exception for all application exceptions.
    
    Provides consistent error structure and HTTP status codes.
    """
    
    def __init__(
        self,
        status_code: int,
        detail: str,
        headers: Optional[dict[str, str]] = None,
    ) -> None:
        """
        Initialize application exception.
        
        Args:
            status_code: HTTP status code
            detail: Human-readable error message
            headers: Optional HTTP headers
        """
        super().__init__(status_code=status_code, detail=detail, headers=headers)


class AuthenticationException(AppException):
    """
    Authentication failed - 401 Unauthorized.
    
    Used when user credentials are invalid or token is missing/invalid.
    """
    
    def __init__(
        self,
        detail: str = "Could not validate credentials",
        headers: Optional[dict[str, str]] = None,
    ) -> None:
        if headers is None:
            headers = {"WWW-Authenticate": "Bearer"}
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers=headers,
        )


class AuthorizationException(AppException):
    """
    Authorization failed - 403 Forbidden.
    
    Used when authenticated user lacks permission for requested resource.
    """
    
    def __init__(
        self,
        detail: str = "Insufficient permissions",
    ) -> None:
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )


class NotFoundException(AppException):
    """
    Resource not found - 404 Not Found.
    
    Used when requested resource doesn't exist.
    """
    
    def __init__(
        self,
        detail: str = "Resource not found",
        resource: Optional[str] = None,
    ) -> None:
        if resource:
            detail = f"{resource} not found"
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
        )


class ConflictException(AppException):
    """
    Resource conflict - 409 Conflict.
    
    Used when request conflicts with current state
    (e.g., duplicate email registration).
    """
    
    def __init__(
        self,
        detail: str = "Resource already exists",
        resource: Optional[str] = None,
    ) -> None:
        if resource:
            detail = f"{resource} already exists"
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
        )


class ValidationException(AppException):
    """
    Validation error - 422 Unprocessable Entity.
    
    Used for business logic validation failures
    (schema validation is handled by FastAPI/Pydantic).
    """
    
    def __init__(
        self,
        detail: str = "Validation error",
        errors: Optional[list[dict[str, Any]]] = None,
    ) -> None:
        # If detailed errors provided, include them
        if errors:
            detail = f"{detail}: {errors}"
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
        )


class DatabaseException(AppException):
    """
    Database operation failed - 500 Internal Server Error.
    
    Used for database-related errors that aren't handled elsewhere.
    """
    
    def __init__(
        self,
        detail: str = "Database operation failed",
    ) -> None:
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
        )


class ExternalServiceException(AppException):
    """
    External service error - 503 Service Unavailable.
    
    Used when external service (AI provider, LM Studio, etc.) is unavailable.
    """
    
    def __init__(
        self,
        detail: str = "External service unavailable",
        service: Optional[str] = None,
    ) -> None:
        if service:
            detail = f"{service} is unavailable"
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
        )


class RateLimitException(AppException):
    """
    Rate limit exceeded - 429 Too Many Requests.
    
    Used when user exceeds rate limits.
    """
    
    def __init__(
        self,
        detail: str = "Rate limit exceeded",
        retry_after: Optional[int] = None,
    ) -> None:
        headers = None
        if retry_after:
            headers = {"Retry-After": str(retry_after)}
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
            headers=headers,
        )


class InsufficientStorageException(AppException):
    """
    Insufficient storage - 507 Insufficient Storage.
    
    Used when storage quota is exceeded.
    """
    
    def __init__(
        self,
        detail: str = "Insufficient storage space",
    ) -> None:
        super().__init__(
            status_code=status.HTTP_507_INSUFFICIENT_STORAGE,
            detail=detail,
        )


class ModelException(AppException):
    """
    AI Model operation failed - 500 Internal Server Error.
    
    Used for model loading, inference, or management errors.
    """
    
    def __init__(
        self,
        detail: str = "Model operation failed",
    ) -> None:
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
        )


# ==================== Exports ====================

__all__ = [
    "AppException",
    "AuthenticationException",
    "AuthorizationException",
    "NotFoundException",
    "ConflictException",
    "ValidationException",
    "DatabaseException",
    "ExternalServiceException",
    "RateLimitException",
    "InsufficientStorageException",
    "ModelException",
]
