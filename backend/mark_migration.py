#!/usr/bin/env python
"""Mark migration as applied"""
import asyncio
from sqlalchemy import text
from app.core.database import engine


async def mark_migration():
    async with engine.begin() as conn:
        # Mark the first migration as applied
        await conn.execute(text("INSERT INTO alembic_version (version_num) VALUES ('2026_01_31_0001_initial_users')"))
        print("Marked 2026_01_31_0001_initial_users as applied")


if __name__ == "__main__":
    asyncio.run(mark_migration())
