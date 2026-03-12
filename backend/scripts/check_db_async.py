import asyncio
import os
import sys

# Ensure project root is on sys.path
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if root not in sys.path:
    sys.path.insert(0, root)

from app.core.database import check_db_connection, engine

async def main():
    print('Engine url:', engine.sync_engine.url)
    try:
        async with engine.connect() as conn:
            r = await conn.scalar('SELECT 1')
            print('engine.connect SELECT 1 ->', r)
    except Exception as e:
        print('engine.connect FAILED:', type(e).__name__, e)

    ok = await check_db_connection()
    print('check_db_connection ->', ok)

if __name__ == '__main__':
    asyncio.run(main())