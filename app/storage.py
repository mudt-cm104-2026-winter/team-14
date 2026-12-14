"""Where the entries are kept.

For now: a Python list in memory. Simple, and it forgets everything when
the app restarts. That is fine for this stage.

The rest of the app only uses the functions below. Later in the semester
this file can be replaced by one that keeps the entries somewhere else.
As long as the function names stay the same, main.py does not change.
"""


"""Store calculator history in PostgreSQL."""

import os
import psycopg
from psycopg.types.json import Jsonb

TABLE = """
CREATE TABLE IF NOT EXISTS entries (
    id SERIAL PRIMARY KEY,
    data JSONB NOT NULL
)
"""


def _connect():
    """Connect to PostgreSQL and create the table."""
    conn = psycopg.connect(
        os.environ["DATABASE_URL"],
        connect_timeout=3,
        autocommit=True
    )
    conn.execute(TABLE)
    return conn


def _entry(row):
    """Convert a database row into a dictionary."""
    return {"id": row[0], **row[1]}


def all_entries():
    """Return all calculations, oldest first."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, data FROM entries ORDER BY id"
        ).fetchall()

    return [_entry(row) for row in rows]


def add_entry(a, operator, b, result):
    """Save a new calculation."""
    fields = {
        "a": a,
        "operator": operator,
        "b": b,
        "result": result
    }

    with _connect() as conn:
        row = conn.execute(
            "INSERT INTO entries (data) VALUES (%s) RETURNING id, data",
            [Jsonb(fields)]
        ).fetchone()

    return _entry(row)


def delete_entry(entry_id):
    """Delete one calculation."""
    with _connect() as conn:
        cur = conn.execute(
            "DELETE FROM entries WHERE id = %s",
            [entry_id]
        )
    return cur.rowcount > 0


def clear_entries():
    """Remove every calculation."""
    for entry in all_entries():
        delete_entry(entry["id"])


def stats():
    """Return count, highest and lowest results."""
    entries = all_entries()

    if not entries:
        return None

    results = [entry["result"] for entry in entries]

    return {
        "count": len(results),
        "highest": max(results),
        "lowest": min(results)
    }
