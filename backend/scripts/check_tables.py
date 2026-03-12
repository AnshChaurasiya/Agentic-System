import psycopg2
conn=psycopg2.connect(dbname='ai_agent_db', user='postgres', password='password', host='127.0.0.1')
cur=conn.cursor()
cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
print('tables in public:')
for r in cur.fetchall():
    print('-', r[0])
cur.close(); conn.close()