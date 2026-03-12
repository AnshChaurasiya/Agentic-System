"""
Model Schemas - Pydantic Models

Request/response validation schemas for model-related operations.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ModelBase(BaseModel):
    """Base model schema with common fields."""
    
    model_config = ConfigDict(protected_namespaces=())
    
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Model display name",
        examples=["Llama-2-7B-Chat-Q4"],
    )
    model_type: str = Field(
        ...,
        description="Model type: 'local', 'openai', 'anthropic', etc.",
        examples=["local", "openai"],
    )


class ModelCreate(ModelBase):
    """Schema for creating a new model."""
    
    model_path: Optional[str] = Field(
        None,
        max_length=500,
        description="File path or API model identifier",
        examples=["/models/llama-2-7b.gguf", "gpt-4"],
    )
    model_size: Optional[int] = Field(
        None,
        ge=0,
        description="Size in bytes (for local models)",
        examples=[4368709120],
    )
    quantization: Optional[str] = Field(
        None,
        max_length=50,
        description="Quantization level",
        examples=["Q4_K_M", "Q5_K_S", "Q8_0"],
    )
    context_window: Optional[int] = Field(
        None,
        ge=1,
        le=128000,
        description="Maximum context length in tokens",
        examples=[4096, 8192, 32768],
    )
    parameters: Optional[dict] = Field(
        None,
        description="Model configuration parameters",
        examples=[{"temperature": 0.7, "top_p": 0.9, "top_k": 40}],
    )
    
    @field_validator("model_type")
    @classmethod
    def validate_model_type(cls, v: str) -> str:
        """Validate model type."""
        allowed_types = {
            "local", "openai", "anthropic", "claude",
            "huggingface", "openrouter", "custom"
        }
        if v.lower() not in allowed_types:
            raise ValueError(
                f"Model type must be one of: {', '.join(allowed_types)}"
            )
        return v.lower()
    
    @field_validator("model_path")
    @classmethod
    def validate_model_path(cls, v: Optional[str]) -> Optional[str]:
        """Validate model path."""
        if v and len(v.strip()) == 0:
            raise ValueError("Model path cannot be empty")
        return v


class ModelUpdate(BaseModel):
    """Schema for updating a model."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    model_path: Optional[str] = Field(None, max_length=500)
    model_size: Optional[int] = Field(None, ge=0)
    quantization: Optional[str] = Field(None, max_length=50)
    context_window: Optional[int] = Field(None, ge=1, le=128000)
    parameters: Optional[dict] = None
    is_active: Optional[bool] = None


class ModelResponse(ModelBase):
    """Schema for model response."""
    
    id: int = Field(..., description="Model ID")
    user_id: int = Field(..., description="Owner user ID")
    model_path: Optional[str] = None
    model_size: Optional[int] = None
    quantization: Optional[str] = None
    context_window: Optional[int] = None
    parameters: Optional[dict] = None
    created_at: datetime = Field(..., description="Creation timestamp")
    is_active: bool = Field(..., description="Active status")
    
    model_config = ConfigDict(from_attributes=True)


class ModelListResponse(BaseModel):
    """Schema for paginated model list."""
    
    items: list[ModelResponse] = Field(..., description="List of models")
    total: int = Field(..., description="Total number of models")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    pages: int = Field(..., description="Total number of pages")


# ==================== Exports ====================

__all__ = [
    "ModelBase",
    "ModelCreate",
    "ModelUpdate",
    "ModelResponse",
    "ModelListResponse",
]
