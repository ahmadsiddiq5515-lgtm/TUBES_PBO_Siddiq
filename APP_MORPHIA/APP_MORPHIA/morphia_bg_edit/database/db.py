from sqlalchemy import create_engine, text
from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
from urllib.parse import quote_plus

URL=f"mysql+pymysql://{quote_plus(DB_USER)}:{quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
engine=create_engine(URL,pool_pre_ping=True,pool_recycle=1800,future=True)

def query(sql, params=None, fetch=True):
    with engine.begin() as conn:
        result=conn.execute(text(sql),params or {})
        return [dict(r) for r in result.mappings().all()] if fetch else result.rowcount

def insert(sql, params=None):
    with engine.begin() as conn:
        result=conn.execute(text(sql),params or {})
        return result.lastrowid

def initialize():
    # SQL schema is imported through phpMyAdmin. This verifies DB connectivity.
    with engine.connect() as conn:
        conn.execute(text('SELECT 1'))
