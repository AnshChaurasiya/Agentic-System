"""
Provider Schemas - Pydantic Models

Request/response validation schemas for cloud provider token operations.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProviderTokenBase(BaseModel):
    """Base provider token schema."""
    
    provider_name: str = Field(
        ...,
        description="Provider name: 'openai', 'anthropic', etc.",
        examples=["openai", "anthropic"],
    )


class ProviderTokenCreate(ProviderTokenBase):
    """Schema for creating a provider token."""
    
    api_token: str = Field(
        ...,
        min_length=1,
        description="Plain text API token (will be encrypted)",
        examples=["sk-..."],
    )
    token_metadata: Optional[dict] = Field(
        None,
        description="Optional metadata",
        examples=[{
            "rate_limit": 3500,
            "model_access": ["gpt-4", "gpt-3.5-turbo"]
        }],
    )
    
    @field_validator("provider_name")
    @classmethod
    def validate_provider_name(cls, v: str) -> str:
        """Validate provider name."""
        allowed_providers = {
            "openai", "anthropic", "claude", "huggingface",
            "openrouter", "cohere", "replicate", "custom"
        }
        if v.lower() not in allowed_providers:
            raise ValueError(
                f"Provider must be one of: {', '.join(allowed_providers)}"
            )
        return v.lower()
    
    @field_validator("api_token")
    @classmethod
    def validate_api_token(cls, v: str) -> str:
        """Validate API token format."""
        if len(v.strip()) == 0:
            raise ValueError("API token cannot be empty")
        if len(v) < 10:
            raise ValueError("API token seems too short (min 10 characters)")
        return v.strip()


class ProviderTokenUpdate(BaseModel):
    """Schema for updating a provider token."""
    
    api_token: Optional[str] = Field(
        None,
        min_length=10,
        description="New API token"
    )
    token_metadata: Optional[dict] = None
    is_active: Optional[bool] = None


class ProviderTokenResponse(ProviderTokenBase):
    """Schema for provider token response (token hidden)."""
    
    id: int = Field(..., description="Token ID")
    user_id: int = Field(..., description="Owner user ID")
    token_metadata: Optional[dict] = None
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    is_active: bool = Field(..., description="Active status")
    # Note: encrypted_token is NOT included in response for security
    
    model_config = ConfigDict(from_attributes=True)


class ProviderTokenListResponse(BaseModel):
    """Schema for provider token list."""
    
    items: list[ProviderTokenResponse] = Field(..., description="List of tokens")
    total: int = Field(..., description="Total number of tokens")


# ==================== Message Schemas ====================

class MessageResponse(BaseModel):
    """Generic message response."""
    
    message: str = Field(..., description="Response message")
    success: bool = Field(default=True, description="Operation success")


# ==================== Exports ====================

__all__ = [
    "ProviderTokenBase",
    "ProviderTokenCreate",
    "ProviderTokenUpdate",
    "ProviderTokenResponse",
    "ProviderTokenListResponse",
    "MessageResponse",
]
