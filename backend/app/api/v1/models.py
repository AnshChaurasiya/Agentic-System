"""
Model API Endpoints - Model management operations

Provides REST API for:
- Model registration (local GGUF files or cloud models)
- Model listing and filtering
- Model metadata updates
- Model deletion (soft delete)
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import NotFoundException
from app.models.user import User
from app.repositories.model_repository import ModelRepository
from app.schemas.model import (
    ModelCreate,
    ModelListResponse,
    ModelResponse,
    ModelUpdate,
)

router = APIRouter()


@router.post(
    "/",
    response_model=ModelResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new model",
    description="Register a new AI model (local GGUF or cloud provider model)",
)
async def create_model(
    model_data: ModelCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new model.
    
    For local models:
    - model_type: "local"
    - model_path: File path to GGUF file (e.g., "/models/llama-7b.gguf")
    - model_size: File size in bytes
    - quantization: Quantization level (e.g., "Q4_K_M")
    
    For cloud models:
    - model_type: "openai", "anthropic", etc.
    - model_path: Model identifier (e.g., "gpt-4", "claude-3")
    - model_size: 0 (not applicable)
    - quantization: null
    
    Args:
        model_data: Model creation data
        current_user: Authenticated user
        db: Database session
    
    Returns:
        Created model
    
    Raises:
        409: Model name already exists
    """
    repo = ModelRepository(db)
    model = await repo.create_model(current_user.id, model_data)
    return ModelResponse.model_validate(model)


@router.get(
    "/",
    response_model=ModelListResponse,
    summary="List models",
    description="Get all models for the authenticated user with pagination",
)
async def list_models(
    skip: int = Query(default=0, ge=0, description="Number of records to skip"),
    limit: int = Query(default=100, ge=1, le=100, description="Maximum number of records"),
    model_type: Optional[str] = Query(default=None, description="Filter by model type"),
    is_active: Optional[bool] = Query(default=True, description="Filter by active status"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get all models for the authenticated user.
    
    Supports:
    - Pagination (skip, limit)
    - Filtering by model type
    - Filtering by active status
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records
        model_type: Optional filter by model type
        is_active: Optional filter by active status
        current_user: Authenticated user
        db: Database session
    
    Returns:
        List of models with pagination metadata
    """
    repo = ModelRepository(db)
    
    # Get models and total count
    models = await repo.get_user_models(
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        model_type=model_type,
        is_active=is_active,
    )
    total = await repo.count_user_models(
        user_id=current_user.id,
        model_type=model_type,
        is_active=is_active,
    )
    
    # Convert to response models
    model_responses = [ModelResponse.model_validate(m) for m in models]
    
    return ModelListResponse(
        models=model_responses,
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/{model_id}",
    response_model=ModelResponse,
    summary="Get model",
    description="Get a specific model by ID",
)
async def get_model(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific model by ID.
    
    Args:
        model_id: Model ID
        current_user: Authenticated user
        db: Database session
    
    Returns:
        Model details
    
    Raises:
        404: Model not found or not owned by user
    """
    repo = ModelRepository(db)
    model = await repo.get(model_id)
    
    if model is None or model.user_id != current_user.id:
        raise NotFoundException(resource="Model")
    
    return ModelResponse.model_validate(model)


@router.put(
    "/{model_id}",
    response_model=ModelResponse,
    summary="Update model",
    description="Update model metadata",
)
async def update_model(
    model_id: int,
    model_data: ModelUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update model metadata.
    
    Can update:
    - name
    - model_path
    - model_size
    - quantization
    - context_window
    - parameters
    - is_active
    
    Args:
        model_id: Model ID
        model_data: Model update data
        current_user: Authenticated user
        db: Database session
    
    Returns:
        Updated model
    
    Raises:
        404: Model not found or not owned by user
        409: New model name already exists
    """
    repo = ModelRepository(db)
    model = await repo.update_model(model_id, current_user.id, model_data)
    return ModelResponse.model_validate(model)


@router.delete(
    "/{model_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete model",
    description="Delete model (soft delete)",
)
async def delete_model(
    model_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete model (soft delete - sets is_active to False).
    
    Args:
        model_id: Model ID
        current_user: Authenticated user
        db: Database session
    
    Raises:
        404: Model not found or not owned by user
    """
    repo = ModelRepository(db)
    await repo.delete_user_model(model_id, current_user.id)


# ==================== Exports ====================

__all__ = ["router"]
