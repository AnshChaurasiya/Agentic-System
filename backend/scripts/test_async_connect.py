import asyncio
import os
from urllib.parse import urlparse
import asyncpg

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:password@localhost:5433/ai_agent_db')
parsed = urlparse(DATABASE_URL)
user = parsed.username
password = parsed.password
host = parsed.hostname
port = parsed.port
dbname = parsed.path.lstrip('/')

async def main():
    try:
        conn = await asyncpg.connect(user=user, password=password, database=dbname, host=host, port=port)
        r = await conn.fetchval('SELECT 1')
        print('asyncpg connection OK, SELECT 1 ->', r)
        await conn.close()
    except Exception as e:
        print('asyncpg connection FAILED:', type(e).__name__, e)

    # Try explicitly via 127.0.0.1
    try:
        conn = await asyncpg.connect(user=user, password=password, database=dbname, host='127.0.0.1', port=port)
        r = await conn.fetchval('SELECT 1')
        print('asyncpg via 127.0.0.1 OK ->', r)
        await conn.close()
    except Exception as e:
        print('asyncpg via 127.0.0.1 FAILED:', type(e).__name__, e)

if __name__ == '__main__':
    asyncio.run(main())