"""
Database Initialization Script

Initialize database schema and optionally create test users.

Usage:
    # Create tables only
    python scripts/init_db.py
    
    # Create tables and test user
    python scripts/init_db.py --create-test-user
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import text

from app.core.config import settings
from app.core.database import AsyncSessionLocal, engine, Base
from app.core.security import hash_password
from app.models.user import User
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def create_tables() -> None:
    """
    Create all database tables.
    
    Note: In production, use Alembic migrations instead.
    This is for development/testing only.
    """
    logger.info("creating_database_tables")
    
    async with engine.begin() as conn:
        # Drop all tables first (only in development!)
        if settings.IS_DEVELOPMENT:
            logger.warning("dropping_all_tables")
            await conn.run_sync(Base.metadata.drop_all)
        
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("database_tables_created")


async def create_test_user() -> None:
    """
    Create a test user for development.
    
    Credentials:
    - Email: admin@example.com
    - Username: admin
    - Password: Admin123!
    
    WARNING: Only use in development!
    """
    logger.info("creating_test_user")
    
    async with AsyncSessionLocal() as db:
        # Check if test user already exists
        result = await db.execute(
            text("SELECT id FROM users WHERE email = :email"),
            {"email": "admin@example.com"}
        )
        existing_user = result.first()
        
        if existing_user:
            logger.info("test_user_already_exists")
            return
        
        # Create test user
        test_user = User(
            email="admin@example.com",
            username="admin",
            password_hash=hash_password("Admin123!"),
            full_name="Test Administrator",
            is_active=True,
            is_admin=True,
            is_verified=True,
        )
        
        db.add(test_user)
        await db.commit()
        await db.refresh(test_user)
        
        logger.info(
            "test_user_created",
            user_id=test_user.id,
            email=test_user.email,
            username=test_user.username,
        )
        
        print("\n" + "="*60)
        print("TEST USER CREATED")
        print("="*60)
        print(f"Email:    admin@example.com")
        print(f"Username: admin")
        print(f"Password: Admin123!")
        print("="*60)
        print("\nWARNING: Change these credentials in production!")
        print("="*60 + "\n")


async def verify_connection() -> bool:
    """
    Verify database connection is working.
    
    Returns:
        bool: True if connection successful
    """
    logger.info("verifying_database_connection")
    
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("database_connection_verified")
        return True
    except Exception as e:
        logger.error("database_connection_failed", error=str(e))
        return False


async def main() -> None:
    """Main initialization function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Initialize database")
    parser.add_argument(
        "--create-test-user",
        action="store_true",
        help="Create a test user for development",
    )
    args = parser.parse_args()
    
    logger.info(
        "database_initialization_started",
        database_url=settings.DATABASE_URL.replace(settings.DATABASE_PASSWORD, "****"),
        environment=settings.APP_ENV,
    )
    
    # Verify connection
    if not await verify_connection():
        logger.error("initialization_failed_no_connection")
        print("\n❌ Database connection failed!")
        print("Make sure PostgreSQL is running:")
        print("  docker-compose up -d postgres")
        sys.exit(1)
    
    print("\n✅ Database connection successful")
    
    # Create tables
    try:
        await create_tables()
        print("✅ Database tables created")
    except Exception as e:
        logger.error("table_creation_failed", error=str(e))
        print(f"\n❌ Failed to create tables: {e}")
        sys.exit(1)
    
    # Create test user if requested
    if args.create_test_user:
        try:
            await create_test_user()
            print("✅ Test user created")
        except Exception as e:
            logger.error("test_user_creation_failed", error=str(e))
            print(f"\n❌ Failed to create test user: {e}")
            sys.exit(1)
    
    # Close engine
    await engine.dispose()
    
    logger.info("database_initialization_complete")
    print("\n✅ Database initialization complete!\n")


if __name__ == "__main__":
    asyncio.run(main())
