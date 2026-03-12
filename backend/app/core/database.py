"""
Database Module - Async SQLAlchemy Configuration

Production-grade async database setup with:
- Connection pooling optimized for low-end systems
- Proper session management
- Transaction handling
- Graceful connection recycling
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy import MetaData, event, pool
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import settings

# ==================== Naming Convention ====================
# Consistent naming for database constraints (improves migrations)
convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(naming_convention=convention)

# ==================== Base Model ====================
Base = declarative_base(metadata=metadata)


# ==================== Engine Configuration ====================

def create_engine_with_config() -> AsyncEngine:
    """
    Create async SQLAlchemy engine with optimized configuration.
    
    Optimizations:
    - Reduced pool size (5 instead of default 10) for memory efficiency
    - Pool pre-ping for connection health checks
    - Connection recycling to prevent stale connections
    - Proper timeout settings
    
    Returns:
        AsyncEngine: Configured async database engine
    """
    # Connection arguments for asyncpg
    connect_args: dict[str, Any] = {
        "server_settings": {
            # Set timezone to UTC for consistency
            "timezone": "UTC",
            # Optimize for low-end systems
            "jit": "off",  # Disable JIT compilation to save memory
        },
        # Command timeout (prevent hanging queries)
        "command_timeout": 60,
        # Statement cache size (reduce memory usage)
        "statement_cache_size": 0,  # Disable statement caching for lower memory
    }
    
    # Choose pool class based on environment
    if settings.APP_ENV == "testing":
        # Use NullPool for testing (each connection is fresh)
        poolclass = NullPool
        pool_args = {}
    else:
        # Use QueuePool for production/development
        poolclass = QueuePool
        pool_args = {
            "pool_size": settings.DB_POOL_SIZE,
            "max_overflow": settings.DB_MAX_OVERFLOW,
            "pool_timeout": settings.DB_POOL_TIMEOUT,
            "pool_recycle": settings.DB_POOL_RECYCLE,
            "pool_pre_ping": True,  # Health check before using connection
        }
    
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DB_ECHO,
        future=True,
        poolclass=poolclass,
        connect_args=connect_args,
        **pool_args,
    )
    
    # Register event listeners for connection management
    @event.listens_for(engine.sync_engine, "connect")
    def receive_connect(dbapi_conn, connection_record):
        """Set up connection on connect."""
        # Set statement timeout to prevent long-running queries
        # This is PostgreSQL-specific
        try:
            pid = None
            if hasattr(dbapi_conn, "get_backend_pid") and callable(dbapi_conn.get_backend_pid):
                pid = dbapi_conn.get_backend_pid()
            elif hasattr(dbapi_conn, "get_server_pid") and callable(dbapi_conn.get_server_pid):
                pid = dbapi_conn.get_server_pid()
            connection_record.info["pid"] = pid
        except Exception:
            # Best effort: do not raise on unsupported DBAPI implementations
            connection_record.info["pid"] = None
    
    @event.listens_for(engine.sync_engine, "close")
    def receive_close(dbapi_conn, connection_record):
        """Clean up on connection close."""
        pid = connection_record.info.get("pid")
        if pid:
            # Log connection close (in production, use proper logging)
            pass
    
    return engine


# Create global engine instance
engine: AsyncEngine = create_engine_with_config()


# ==================== Session Factory ====================

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Don't expire objects after commit
    autocommit=False,
    autoflush=False,  # Manual control over flushing
)


# ==================== Database Dependency ====================

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency for database sessions.
    
    Provides an async session with proper transaction handling:
    - Automatic commit on success
    - Automatic rollback on exception
    - Proper cleanup in finally block
    
    Usage:
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    
    Yields:
        AsyncSession: Database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except SQLAlchemyError:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """
    Context manager for database sessions (non-FastAPI usage).
    
    Usage:
        async with get_db_context() as db:
            user = await db.get(User, user_id)
            user.name = "New Name"
            await db.commit()
    
    Yields:
        AsyncSession: Database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except SQLAlchemyError:
            await session.rollback()
            raise
        finally:
            await session.close()


# ==================== Database Utilities ====================

async def init_db() -> None:
    """
    Initialize database schema.
    
    Creates all tables defined in models.
    Should be called on application startup in development.
    In production, use Alembic migrations instead.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_db() -> None:
    """
    Drop all database tables.
    
    WARNING: This will delete all data!
    Use only in development/testing.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def dispose_engine() -> None:
    """
    Dispose of the database engine.
    
    Closes all connections in the pool.
    Should be called on application shutdown.
    """
    await engine.dispose()


async def check_db_connection() -> bool:
    """
    Check if database connection is healthy.
    
    Returns:
        bool: True if connection is healthy, False otherwise
    """
    from sqlalchemy import text
    try:
        async with engine.connect() as conn:
            await conn.scalar(text("SELECT 1"))
        return True
    except Exception as e:
        # Log the exception for diagnostics in development
        try:
            from app.utils.logger import get_logger
            logger = get_logger(__name__)
            logger.error("db_health_check_failed", error=str(e))
        except Exception:
            pass
        return False


# ==================== Transaction Context Manager ====================

@asynccontextmanager
async def transaction_context(db: AsyncSession) -> AsyncGenerator[AsyncSession, None]:
    """
    Explicit transaction context manager.
    
    Useful for operations that require explicit transaction control.
    
    Usage:
        async with transaction_context(db) as tx:
            # All operations here are in a transaction
            user = User(email="test@example.com")
            tx.add(user)
            # Transaction commits on exit, rolls back on exception
    
    Args:
        db: Database session
    
    Yields:
        AsyncSession: Session with active transaction
    """
    async with db.begin():
        yield db


# ==================== Exports ====================

__all__ = [
    "Base",
    "engine",
    "AsyncSessionLocal",
    "get_db",
    "get_db_context",
    "init_db",
    "drop_db",
    "dispose_engine",
    "check_db_connection",
    "transaction_context",
    "metadata",
]
