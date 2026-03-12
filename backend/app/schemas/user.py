"""
User Schemas - Pydantic Models

Request/response validation schemas for user-related operations.
Provides type safety and automatic validation.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserBase(BaseModel):
    """Base user schema with common fields."""
    
    email: EmailStr = Field(
        ...,
        description="User's email address (must be valid format)",
        examples=["user@example.com"],
    )
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="Username (alphanumeric, underscore, and hyphen only)",
        examples=["john_doe"],
    )
    
    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """Validate username format and content."""
        # Check for reserved usernames
        reserved = {"admin", "root", "system", "api", "www"}
        if v.lower() in reserved:
            raise ValueError(f"Username '{v}' is reserved")
        
        return v.lower()  # Normalize to lowercase


class UserCreate(UserBase):
    """Schema for user registration."""
    
    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="Password (minimum 8 characters)",
        examples=["SecureP@ssw0rd!"],
    )
    full_name: Optional[str] = Field(
        None,
        max_length=255,
        description="Optional full name",
        examples=["John Doe"],
    )
    
    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """
        Validate password strength.

        Requirements:
        - At least 8 characters
        - Contains at least one uppercase letter
        - Contains at least one lowercase letter
        - Contains at least one digit
        - Maximum 128 bytes when UTF-8 encoded (bcrypt_sha256 supports >72 bytes)
        """
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")

        # Enforce reasonable maximum (128 bytes). Use UTF-8 byte length for safety.
        # bcrypt_sha256 supports unlimited input, but we set reasonable limit for UX.
        if len(v.encode("utf-8")) > 128:
            raise ValueError("Password is too long; please use a shorter password")

        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")

        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")

        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")

        return v


class UserUpdate(BaseModel):
    """Schema for updating user profile."""
    
    email: Optional[EmailStr] = Field(
        None,
        description="New email address",
    )
    username: Optional[str] = Field(
        None,
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_-]+$",
        description="New username",
    )
    full_name: Optional[str] = Field(
        None,
        max_length=255,
        description="Full name",
    )
    bio: Optional[str] = Field(
        None,
        max_length=500,
        description="User biography",
    )
    avatar_url: Optional[str] = Field(
        None,
        max_length=512,
        description="Avatar image URL",
    )
    
    @field_validator("username")
    @classmethod
    def validate_username(cls, v: Optional[str]) -> Optional[str]:
        """Validate username if provided."""
        if v is None:
            return v
        
        # Check for reserved usernames
        reserved = {"admin", "root", "system", "api", "www"}
        if v.lower() in reserved:
            raise ValueError(f"Username '{v}' is reserved")
        
        return v.lower()


class UserResponse(UserBase):
    """Schema for user response (excludes sensitive data)."""
    
    id: int = Field(..., description="User ID")
    full_name: Optional[str] = Field(None, description="Full name")
    bio: Optional[str] = Field(None, description="User biography")
    avatar_url: Optional[str] = Field(None, description="Avatar URL")
    is_active: bool = Field(..., description="Account active status")
    is_admin: bool = Field(..., description="Administrator flag")
    is_verified: bool = Field(..., description="Email verification status")
    created_at: datetime = Field(..., description="Account creation date")
    updated_at: datetime = Field(..., description="Last update date")
    last_login: Optional[datetime] = Field(None, description="Last login date")
    
    model_config = ConfigDict(from_attributes=True)


class UserInDB(UserResponse):
    """Schema for user with password hash (internal use only)."""
    
    password_hash: str = Field(..., description="Bcrypt password hash")


class PasswordChange(BaseModel):
    """Schema for password change request."""
    
    current_password: str = Field(
        ...,
        description="Current password for verification",
    )
    new_password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="New password",
    )
    
    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate new password strength."""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")

        # Allow longer passwords (up to 128 bytes) since we use bcrypt_sha256
        if len(v.encode("utf-8")) > 128:
            raise ValueError("Password is too long; please use a shorter password")

        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")

        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")

        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")

        return v


class UserListResponse(BaseModel):
    """Schema for paginated user list."""
    
    items: list[UserResponse] = Field(..., description="List of users")
    total: int = Field(..., description="Total number of users")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    pages: int = Field(..., description="Total number of pages")


# ==================== Exports ====================

__all__ = [
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserInDB",
    "PasswordChange",
    "UserListResponse",
]
