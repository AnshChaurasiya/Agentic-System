import psycopg2
conn=psycopg2.connect(dbname='ai_agent_db', user='postgres', password='password', host='127.0.0.1')
cur=conn.cursor()
cur.execute("SELECT version_num FROM alembic_version")
rows=cur.fetchall()
print('alembic_version rows:', rows)
cur.close();conn.close()