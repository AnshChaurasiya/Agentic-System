"""
Structured Logging Module

Production-grade logging with:
- Structured JSON logging for easy parsing
- Contextual information (request ID, user ID, etc.)
- Performance monitoring
- Different output formats for development and production
"""

import logging
import sys
from typing import Any

import structlog
from structlog.types import EventDict, WrappedLogger

from app.core.config import settings


# ==================== Custom Processors ====================

def add_app_context(
    logger: WrappedLogger,
    method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """
    Add application context to log entries.
    
    Adds:
    - Application name
    - Environment (development/production)
    - Version
    """
    event_dict["app"] = settings.APP_NAME
    event_dict["env"] = settings.APP_ENV
    event_dict["version"] = settings.APP_VERSION
    return event_dict


def censor_sensitive_data(
    logger: WrappedLogger,
    method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """
    Censor sensitive data from logs.
    
    Replaces sensitive fields with [REDACTED].
    Prevents accidental logging of passwords, tokens, etc.
    """
    sensitive_keys = {
        "password",
        "token",
        "secret",
        "api_key",
        "access_token",
        "refresh_token",
        "authorization",
    }
    
    for key in list(event_dict.keys()):
        if any(sensitive in key.lower() for sensitive in sensitive_keys):
            event_dict[key] = "[REDACTED]"
    
    return event_dict


# ==================== Configure structlog ====================

def configure_logging() -> None:
    """
    Configure structured logging for the application.
    
    Development: Human-readable console output with colors
    Production: JSON output for log aggregation tools
    """
    # Shared processors
    shared_processors = [
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        add_app_context,
        censor_sensitive_data,
    ]
    
    # Format-specific processors
    if settings.LOG_FORMAT == "json":
        # JSON output for production
        processors = shared_processors + [
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ]
    else:
        # Console output for development
        processors = shared_processors + [
            structlog.processors.ExceptionPrettyPrinter(),
            structlog.dev.ConsoleRenderer(colors=True),
        ]
    
    # Configure structlog
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelName(settings.LOG_LEVEL)
        ),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.getLevelName(settings.LOG_LEVEL),
    )
    
    # Reduce noise from third-party libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


# ==================== Logger Factory ====================

def get_logger(name: str = None) -> structlog.stdlib.BoundLogger:
    """
    Get a structured logger instance.
    
    Args:
        name: Logger name (typically __name__ of calling module)
    
    Returns:
        BoundLogger: Structured logger with bound context
    
    Example:
        logger = get_logger(__name__)
        logger.info("user_logged_in", user_id=123, ip="1.2.3.4")
        # Output: {"event": "user_logged_in", "user_id": 123, "ip": "1.2.3.4", ...}
    """
    if name is None:
        name = "app"
    
    return structlog.get_logger(name)


# ==================== Request Logging Middleware ====================

async def log_request(request, call_next):
    """
    Middleware to log all HTTP requests.
    
    Logs:
    - Request method and path
    - Response status code
    - Response time
    - User ID (if authenticated)
    
    Usage in main.py:
        app.middleware("http")(log_request)
    """
    import time
    from uuid import uuid4
    
    logger = get_logger("http")
    
    # Generate request ID
    request_id = str(uuid4())
    
    # Bind request context
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        client_ip=request.client.host if request.client else None,
    )
    
    # Log request start
    start_time = time.time()
    logger.info("request_started")
    
    # Process request
    response = await call_next(request)
    
    # Calculate response time
    duration = time.time() - start_time
    
    # Log request completion
    logger.info(
        "request_completed",
        status_code=response.status_code,
        duration_ms=round(duration * 1000, 2),
    )
    
    # Add request ID to response headers
    response.headers["X-Request-ID"] = request_id
    
    return response


# ==================== Performance Logging ====================

class LogExecutionTime:
    """
    Context manager for logging execution time.
    
    Usage:
        logger = get_logger(__name__)
        
        with LogExecutionTime(logger, "database_query"):
            result = await db.execute(query)
    """
    
    def __init__(self, logger: structlog.stdlib.BoundLogger, operation: str):
        """
        Initialize execution time logger.
        
        Args:
            logger: Logger instance
            operation: Name of operation being timed
        """
        self.logger = logger
        self.operation = operation
        self.start_time = None
    
    def __enter__(self):
        """Start timing."""
        import time
        self.start_time = time.time()
        self.logger.debug(f"{self.operation}_started")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Log execution time."""
        import time
        duration = time.time() - self.start_time
        
        if exc_type is not None:
            self.logger.error(
                f"{self.operation}_failed",
                duration_ms=round(duration * 1000, 2),
                error=str(exc_val),
            )
        else:
            self.logger.info(
                f"{self.operation}_completed",
                duration_ms=round(duration * 1000, 2),
            )


# ==================== Initialize Logging ====================

# Configure logging on module import
configure_logging()


# ==================== Exports ====================

__all__ = [
    "configure_logging",
    "get_logger",
    "log_request",
    "LogExecutionTime",
]
