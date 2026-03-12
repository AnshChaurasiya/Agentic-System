"""
Route Registration Module

Centralized route registration for all API versions.
Makes it easy to manage and organize endpoints.
"""

from fastapi import APIRouter, FastAPI

from app.api.v1 import auth, models, providers

# API version prefix
API_V1_PREFIX = "/api/v1"


def initialize_routes(app: FastAPI) -> None:
    """
    Register all API routes to the FastAPI application.
    
    Organizes routes by version (v1, v2, etc.) for easy versioning.
    
    Args:
        app: FastAPI application instance
    
    Example:
        from fastapi import FastAPI
        from app.api.routes import initialize_routes
        
        app = FastAPI()
        initialize_routes(app)
    """
    # Create v1 router
    api_v1_router = APIRouter(prefix=API_V1_PREFIX)
    
    # Register v1 routes
    api_v1_router.include_router(
        auth.router,
        tags=["Authentication"],
    )
    
    # Level 2: Model Management
    api_v1_router.include_router(
        models.router,
        prefix="/models",
        tags=["AI Models"],
    )
    api_v1_router.include_router(
        providers.router,
        prefix="/providers",
        tags=["Provider Tokens"],
    )
    
    # Future routes (Level 3+):
    # api_v1_router.include_router(agents.router, tags=["Agents"])
    # api_v1_router.include_router(conversations.router, tags=["Conversations"])
    
    # Register v1 router to app
    app.include_router(api_v1_router)


# ==================== Exports ====================

__all__ = ["initialize_routes", "API_V1_PREFIX"]
