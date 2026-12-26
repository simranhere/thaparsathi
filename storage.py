"""Use PostgreSQL in production and SQLite for local development."""
import os,sqlite3
from pathlib import Path
from contextlib import contextmanager
from threading import Lock
from fastapi import HTTPException

URL=os.getenv('DATABASE_URL') or os.getenv('POSTGRES_URL')
CLOUD=os.getenv('VERCEL')=='1'
MODE='postgres' if URL else ('preview' if CLOUD else 'sqlite')
DB=Path(os.environ.get('SATHI_DATABASE',Path(__file__).with_name('campus.sqlite3')))
schema=[
"""CREATE TABLE IF NOT EXISTS saved(
 id {pk},owner TEXT NOT NULL,question TEXT NOT NULL,topic TEXT NOT NULL,
 UNIQUE(owner,question,topic))""",
"""CREATE TABLE IF NOT EXISTS feedback(owner TEXT,topic TEXT,helpful INTEGER,
 PRIMARY KEY(owner,topic))""",
"""CREATE TABLE IF NOT EXISTS donations(id {pk},participant TEXT,question TEXT,
 topic TEXT,style TEXT,consent TEXT,UNIQUE(participant,question))""",
"""CREATE TABLE IF NOT EXISTS participants(owner TEXT PRIMARY KEY,code TEXT)"""]
initialized=False
lock=Lock()

class Connection:
    def __init__(self,c):self.c=c
    def execute(self,sql,args=()):
        return self.c.execute(sql.replace('?','%s') if URL else sql,args)

@contextmanager
def database():
    global initialized
    if MODE=='preview':
        raise HTTPException(503,'Connect PostgreSQL to enable persistence.')
    if URL:
        import psycopg
        from psycopg.rows import dict_row
        c=psycopg.connect(URL,row_factory=dict_row,connect_timeout=6,prepare_threshold=None)
    else:
        c=sqlite3.connect(DB,timeout=8)
        c.row_factory=sqlite3.Row
    try:
        with c:
            if not initialized:
                with lock:
                    if not initialized:
                        if URL:c.execute('SELECT pg_advisory_xact_lock(72518551)')
                        for stmt in schema:
                            c.execute(stmt.format(pk='BIGSERIAL PRIMARY KEY' if URL else 'INTEGER PRIMARY KEY'))
                        c.commit()
                        initialized=True
            yield Connection(c)
    finally:c.close()
