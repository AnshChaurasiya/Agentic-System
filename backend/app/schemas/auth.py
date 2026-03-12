"""
Authentication Schemas - Pydantic Models

Request/response validation schemas for authentication operations.
"""

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Schema for login request."""
    
    email: EmailStr = Field(
        ...,
        description="User's email address",
        examples=["user@example.com"],
    )
    password: str = Field(
        ...,
        description="User's password",
        examples=["SecurePassword123"],
    )


class TokenResponse(BaseModel):
    """Schema for authentication token response."""
    
    access_token: str = Field(
        ...,
        description="JWT access token for API authentication",
    )
    refresh_token: str = Field(
        ...,
        description="JWT refresh token for obtaining new access tokens",
    )
    token_type: str = Field(
        default="bearer",
        description="Token type (always 'bearer')",
    )
    expires_in: int = Field(
        ...,
        description="Access token expiration time in seconds",
    )


class RefreshTokenRequest(BaseModel):
    """Schema for refresh token request."""
    
    refresh_token: str = Field(
        ...,
        description="JWT refresh token",
    )


class TokenPayload(BaseModel):
    """Schema for JWT token payload (decoded token)."""
    
    sub: str = Field(
        ...,
        description="Subject (user ID)",
    )
    exp: datetime = Field(
        ...,
        description="Expiration time",
    )
    iat: datetime = Field(
        ...,
        description="Issued at time",
    )
    type: Literal["access", "refresh"] = Field(
        ...,
        description="Token type",
    )


class PasswordResetRequest(BaseModel):
    """Schema for password reset request."""
    
    email: EmailStr = Field(
        ...,
        description="Email address to send reset link",
        examples=["user@example.com"],
    )


class PasswordResetConfirm(BaseModel):
    """Schema for password reset confirmation."""
    
    token: str = Field(
        ...,
        description="Password reset token from email",
    )
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="New password",
    )


class EmailVerificationRequest(BaseModel):
    """Schema for email verification resend request."""
    
    email: EmailStr = Field(
        ...,
        description="Email address to send verification link",
    )


class MessageResponse(BaseModel):
    """Generic message response."""
    
    message: str = Field(
        ...,
        description="Response message",
        examples=["Operation successful"],
    )


# ==================== Exports ====================

__all__ = [
    "LoginRequest",
    "TokenResponse",
    "RefreshTokenRequest",
    "TokenPayload",
    "PasswordResetRequest",
    "PasswordResetConfirm",
    "EmailVerificationRequest",
    "MessageResponse",
]
