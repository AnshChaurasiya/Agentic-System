"""Create ai_agent_db on local host Postgres if missing."""
import os
import sys

pw = os.environ.get("PGPASSWORD") or "password"
import psycopg2
from psycopg2 import sql

try:
    conn = psycopg2.connect(dbname="postgres", user="postgres", password=pw, host="127.0.0.1", port=5432)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname='ai_agent_db';")
    r = cur.fetchone()
    if not r:
        cur.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier('ai_agent_db')))
        print('Database ai_agent_db created in host Postgres')
    else:
        print('Database ai_agent_db already exists in host Postgres')
    cur.close()
    conn.close()
except Exception as e:
    print('ERROR:', e)
    sys.exit(1)
