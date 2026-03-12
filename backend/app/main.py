"""
FastAPI Main Application

Production-grade FastAPI application with:
- CORS configuration
- Exception handlers
- Middleware for logging and monitoring
- Lifecycle events (startup/shutdown)
- API documentation
- Health checks
"""

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import initialize_routes
from app.core.config import settings
from app.core.database import check_db_connection, dispose_engine
from app.core.exceptions import AppException
from app.utils.logger import get_logger, log_request

# Initialize logger
logger = get_logger(__name__)


# ==================== Lifecycle Management ====================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown events:
    - Startup: Check database connection, initialize resources
    - Shutdown: Close connections, cleanup resources
    """
    # ========== Startup ==========
    logger.info(
        "application_starting",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        debug=settings.DEBUG,
    )
    
    # Check database connection
    db_healthy = await check_db_connection()
    if not db_healthy:
        logger.error("database_connection_failed")
        # Continue anyway - let endpoints fail individually
    else:
        logger.info("database_connected")
    
    # Log configuration (redact sensitive info)
    logger.info(
        "configuration_loaded",
        database_host=settings.DATABASE_HOST,
        redis_host=settings.REDIS_HOST,
        cors_origins=settings.CORS_ORIGINS_LIST,
        workers=settings.WORKERS,
    )
    
    logger.info("application_started")
    
    yield  # Application runs here
    
    # ========== Shutdown ==========
    logger.info("application_shutting_down")
    
    # Dispose database engine
    await dispose_engine()
    logger.info("database_connections_closed")
    
    logger.info("application_shutdown_complete")


# ==================== Create FastAPI App ====================

app = FastAPI(
    title=settings.APP_NAME,
    description="Privacy-first hybrid local-cloud AI agent platform",
    version=settings.APP_VERSION,
    docs_url="/docs" if settings.DEBUG else None,  # Disable in production
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
    lifespan=lifespan,
    # Optimization: Disable JSONAPI features we don't need
    separate_input_output_schemas=False,
)


# ==================== CORS Middleware ====================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS_LIST,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
    # Security: Expose specific headers only
    expose_headers=["X-Request-ID", "X-Total-Count"],
    # Cache preflight requests for 1 hour
    max_age=3600,
)


# ==================== Request Logging Middleware ====================

@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Log all HTTP requests with timing information."""
    return await log_request(request, call_next)


# ==================== Exception Handlers ====================

@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """
    Handle application-specific exceptions.
    
    These are exceptions we explicitly raise (AuthenticationException, etc.)
    """
    logger.warning(
        "application_exception",
        path=request.url.path,
        exception_type=exc.__class__.__name__,
        detail=exc.detail,
        status_code=exc.status_code,
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """
    Handle Pydantic validation errors.
    
    Provides detailed error messages for invalid request data.
    """
    logger.warning(
        "validation_error",
        path=request.url.path,
        errors=exc.errors(),
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": exc.errors(),
        },
    )


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(
    request: Request,
    exc: SQLAlchemyError,
) -> JSONResponse:
    """
    Handle database errors.
    
    Logs full error details but returns generic message to client.
    """
    logger.error(
        "database_error",
        path=request.url.path,
        error=str(exc),
        error_type=exc.__class__.__name__,
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Database operation failed. Please try again later."
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """
    Catch-all handler for unexpected exceptions.
    
    Logs full error and returns generic 500 error to client.
    """
    logger.error(
        "unhandled_exception",
        path=request.url.path,
        error=str(exc),
        error_type=exc.__class__.__name__,
        exc_info=True,  # Include full traceback
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An unexpected error occurred. Please try again later."
        },
    )


# ==================== Health Check Endpoint ====================

@app.get(
    "/health",
    tags=["Health"],
    summary="Health check",
    description="Check if the API is running and database is accessible.",
)
async def health_check() -> dict[str, Any]:
    """
    Health check endpoint.
    
    Used by:
    - Load balancers
    - Monitoring tools
    - Container orchestration (Docker, Kubernetes)
    
    Returns:
    - 200 OK: Service is healthy
    - 503 Service Unavailable: Database connection failed
    """
    # Check database connection
    db_healthy = await check_db_connection()
    
    health_status = {
        "status": "healthy" if db_healthy else "unhealthy",
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "database": "connected" if db_healthy else "disconnected",
    }
    
    if not db_healthy:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=health_status,
        )
    
    return health_status


@app.get(
    "/",
    tags=["Root"],
    summary="API Root",
    description="Get basic information about the API.",
)
async def root() -> dict[str, Any]:
    """
    API root endpoint.
    
    Provides basic information and links.
    """
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs" if settings.DEBUG else None,
        "health": "/health",
        "api": "/api/v1",
    }


# ==================== Register Routes ====================

initialize_routes(app)


# ==================== Development Server ====================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD and settings.IS_DEVELOPMENT,
        workers=settings.WORKERS,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=True,
    )


# ==================== Exports ====================

__all__ = ["app"]
