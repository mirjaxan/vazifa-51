import psycopg2
from environs import Env

env = Env()
env.read_env()

def get_conn():
    return psycopg2.connect(
        dbname=env.str("DB_NAME"),
        user=env.str("DB_USER"),
        password=env.str("DB_PASS"),
        host=env.str("DB_HOST"),
        port=env.str("DB_PORT")
    )

def create_table():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            user_id BIGINT,
            task TEXT
        )
    """)
    conn.commit()
    cur.close()
    conn.close()
