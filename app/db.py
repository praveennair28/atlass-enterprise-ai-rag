import json
from contextlib import contextmanager
import psycopg
from psycopg.rows import dict_row
from app.config import settings


@contextmanager
def connection():
    # Render provides a PostgreSQL connection URL. Prefer its external URL
    # for a FastAPI process running on your computer.
    url = settings().database_url
    if not url:
        raise RuntimeError("DATABASE_URL is missing from .env")
    with psycopg.connect(url, row_factory=dict_row, connect_timeout=10) as conn:
        yield conn


def audit(conn, actor, tenant, action, detail):
    conn.execute(
        "INSERT INTO audit_events (actor,tenant_id,action,detail) VALUES (%s,%s,%s,%s)",
        (actor, tenant, action, json.dumps(detail)),
    )


"""
Step by step:

with connection() asks for a context manager. @contextmanager supplies one, and entering it starts the generator.
The generator runs until yield: it reads DATABASE_URL, raises if it is missing, then hits the inner with psycopg.connect(...). 

That inner with opens the real database connection and names it conn.
yield conn pauses the generator and becomes the value of as conn in the caller. audit(...) runs while connection() is still paused on that yield.

When audit returns, or raises, the with ends. The decorator resumes the generator at yield. There is no code after yield, so the generator ends, which leaves the inner with psycopg.connect(...). psycopg’s own __exit__ closes the connection.
So each piece has one job. yield pauses and passes conn out. with guarantees the exit path runs. @contextmanager turns “code, then yield, then code” into the __enter__ and __exit__ that with expects.

"""
