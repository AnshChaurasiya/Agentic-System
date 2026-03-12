import os
import sys
import psycopg2
from urllib.parse import urlparse

# Read DATABASE_URL from env (fallback to defaults)
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:password@localhost:5433/ai_agent_db')

# Parse the URL and extract components for psycopg2
# Expect format: postgresql+asyncpg://user:pass@host:port/dbname
parsed = urlparse(DATABASE_URL)
username = parsed.username or 'postgres'
password = parsed.password or 'password'
host = parsed.hostname or 'localhost'
port = parsed.port or 5432
dbname = parsed.path.lstrip('/') or 'ai_agent_db'

print(f"Testing DB connection to {host}:{port}/{dbname} as {username}")

try:
    conn = psycopg2.connect(dbname=dbname, user=username, password=password, host=host, port=port)
    cur = conn.cursor()
    cur.execute('SELECT 1')
    print('DB connection OK, SELECT 1 ->', cur.fetchone())
    cur.close()
    conn.close()
except Exception as e:
    print('DB connection FAILED:', type(e).__name__, e)
    sys.exit(1)
