#!/usr/bin/env python
"""Fix the alembic_version table"""
import asyncio
from sqlalchemy import text
from app.core.database import engine


async def reset_migration():
    async with engine.begin() as conn:
        # Delete the bad entry
        await conn.execute(text("DELETE FROM alembic_version WHERE version_num = '0cffadd41d4f'"))
        # Set to version 001
        await conn.execute(text("INSERT INTO alembic_version (version_num) VALUES ('001')"))
        print("Reset alembic version to 001")


if __name__ == "__main__":
    asyncio.run(reset_migration())
