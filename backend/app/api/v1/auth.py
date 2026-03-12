"""
Authentication API Endpoints

Secure authentication system with:
- User registration with validation
- Login with JWT token generation
- Token refresh
- Password management
- Current user retrieval
"""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_active_user, get_current_user
from app.core.exceptions import AuthenticationException, ValidationException
from app.core.security import create_access_token, create_refresh_token, verify_token
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, MessageResponse, RefreshTokenRequest, TokenResponse
from app.schemas.user import PasswordChange, UserCreate, UserResponse
from app.utils.logger import get_logger

# Initialize router
router = APIRouter(prefix="/auth", tags=["authentication"])

# Initialize logger
logger = get_logger(__name__)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with email, username, and password.",
)
async def register(
    user_data: UserCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserResponse:
    """
    Register a new user.
    
    Validation:
    - Email format validation (Pydantic)
    - Username format (alphanumeric, underscore, hyphen only)
    - Password strength (min 8 chars, uppercase, lowercase, digit)
    - Email uniqueness check
    - Username uniqueness check
    
    Returns:
    - 201 Created: User successfully registered
    - 409 Conflict: Email or username already exists
    - 422 Unprocessable Entity: Validation error
    """
    logger.info(
        "user_registration_attempt",
        email=user_data.email,
        username=user_data.username,
    )
    
    # Create user (repository handles validation)
    user_repo = UserRepository(db)
    user = await user_repo.create_user(user_data)
    
    logger.info(
        "user_registered",
        user_id=user.id,
        email=user.email,
        username=user.username,
    )
    
    return UserResponse.model_validate(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login with credentials",
    description="Authenticate user and return JWT tokens.",
)
async def login(
    credentials: LoginRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TokenResponse:
    """
    Authenticate user and generate JWT tokens.
    
    Process:
    1. Validate credentials (email + password)
    2. Check user is active
    3. Generate access token (30 min)
    4. Generate refresh token (7 days)
    5. Update last login timestamp
    
    Returns:
    - 200 OK: Authentication successful
    - 401 Unauthorized: Invalid credentials or inactive user
    """
    logger.info("login_attempt", email=credentials.email)
    
    # Authenticate user
    user_repo = UserRepository(db)
    user = await user_repo.authenticate(
        email=credentials.email,
        password=credentials.password,
    )
    
    if user is None:
        logger.warning("login_failed", email=credentials.email, reason="invalid_credentials")
        raise AuthenticationException(
            detail="Incorrect email or password"
        )
    
    # Check if user is active
    if not user.is_active:
        logger.warning("login_failed", email=credentials.email, reason="inactive_user")
        raise AuthenticationException(
            detail="User account is inactive"
        )
    
    # Generate tokens
    token_data = {"sub": str(user.id)}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    # Update last login
    await user_repo.update_last_login(user.id)
    await db.commit()
    
    logger.info(
        "login_successful",
        user_id=user.id,
        email=user.email,
        username=user.username,
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    description="Get a new access token using a refresh token.",
)
async def refresh_token(
    request: RefreshTokenRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> TokenResponse:
    """
    Refresh access token using refresh token.
    
    Process:
    1. Validate refresh token
    2. Extract user ID from token
    3. Verify user still exists and is active
    4. Generate new access token
    5. Return new token (refresh token remains the same)
    
    Returns:
    - 200 OK: Token refreshed successfully
    - 401 Unauthorized: Invalid or expired refresh token
    """
    logger.info("token_refresh_attempt")
    
    # Verify refresh token
    payload = verify_token(request.refresh_token, token_type="refresh")
    if payload is None:
        logger.warning("token_refresh_failed", reason="invalid_token")
        raise AuthenticationException(
            detail="Invalid or expired refresh token"
        )
    
    # Extract user ID
    user_id_str = payload.get("sub")
    if user_id_str is None:
        logger.warning("token_refresh_failed", reason="missing_subject")
        raise AuthenticationException(
            detail="Invalid token payload"
        )
    
    try:
        user_id = int(user_id_str)
    except ValueError:
        logger.warning("token_refresh_failed", reason="invalid_user_id")
        raise AuthenticationException(
            detail="Invalid user ID in token"
        )
    
    # Verify user exists and is active
    user_repo = UserRepository(db)
    user = await user_repo.get(user_id)
    
    if user is None:
        logger.warning("token_refresh_failed", reason="user_not_found", user_id=user_id)
        raise AuthenticationException(
            detail="User not found"
        )
    
    if not user.is_active:
        logger.warning("token_refresh_failed", reason="inactive_user", user_id=user_id)
        raise AuthenticationException(
            detail="User account is inactive"
        )
    
    # Generate new access token
    token_data = {"sub": str(user.id)}
    access_token = create_access_token(token_data)
    
    logger.info(
        "token_refreshed",
        user_id=user.id,
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=request.refresh_token,  # Return same refresh token
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Get the currently authenticated user's profile.",
)
async def get_current_user_info(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> UserResponse:
    """
    Get current authenticated user.
    
    Requires valid access token in Authorization header:
    `Authorization: Bearer <access_token>`
    
    Returns:
    - 200 OK: User profile
    - 401 Unauthorized: Missing or invalid token
    """
    logger.info(
        "user_profile_accessed",
        user_id=current_user.id,
        username=current_user.username,
    )
    
    return UserResponse.model_validate(current_user)


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Logout user",
    description="Logout the current user (client-side token removal).",
)
async def logout(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> MessageResponse:
    """
    Logout user.
    
    Note: JWT tokens are stateless, so logout is primarily client-side.
    The client should:
    1. Remove access_token from storage
    2. Remove refresh_token from storage
    
    For additional security, consider:
    - Token blacklisting (requires Redis)
    - Short token expiration times
    
    Returns:
    - 200 OK: Logout successful (informational only)
    """
    logger.info(
        "user_logged_out",
        user_id=current_user.id,
        username=current_user.username,
    )
    
    return MessageResponse(
        message="Successfully logged out. Please remove tokens from client storage."
    )


@router.post(
    "/change-password",
    response_model=MessageResponse,
    summary="Change password",
    description="Change the current user's password.",
)
async def change_password(
    password_data: PasswordChange,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MessageResponse:
    """
    Change user's password.
    
    Requires:
    - Current password for verification
    - New password meeting strength requirements
    
    Returns:
    - 200 OK: Password changed successfully
    - 401 Unauthorized: Invalid current password
    - 422 Unprocessable Entity: New password doesn't meet requirements
    """
    logger.info(
        "password_change_attempt",
        user_id=current_user.id,
        username=current_user.username,
    )
    
    # Change password (repository handles verification)
    user_repo = UserRepository(db)
    try:
        await user_repo.change_password(
            user_id=current_user.id,
            current_password=password_data.current_password,
            new_password=password_data.new_password,
        )
        await db.commit()
    except ValidationException as e:
        logger.warning(
            "password_change_failed",
            user_id=current_user.id,
            reason="incorrect_current_password",
        )
        raise e
    
    logger.info(
        "password_changed",
        user_id=current_user.id,
        username=current_user.username,
    )
    
    return MessageResponse(
        message="Password changed successfully"
    )


# ==================== Exports ====================

__all__ = ["router"]
