"""SQLite connection handling and schema for the Scholarship Application Tracker."""

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "scholarship.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS applications (
    application_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    scholarship_name TEXT NOT NULL COLLATE NOCASE
                     CHECK (length(trim(scholarship_name)) BETWEEN 3 AND 150),
    provider         TEXT NOT NULL COLLATE NOCASE
                     CHECK (length(trim(provider)) BETWEEN 2 AND 100),
    applied_date     TEXT NOT NULL
                     CHECK (applied_date IS date(applied_date)),
    status           TEXT NOT NULL DEFAULT 'Applied'
                     CHECK (status IN ('Applied', 'Selected', 'Rejected')),
    UNIQUE (scholarship_name, provider, applied_date)
);
CREATE INDEX IF NOT EXISTS idx_applications_provider ON applications (provider);
CREATE INDEX IF NOT EXISTS idx_applications_status ON applications (status);
"""


def db_path() -> str:
    """Return the database location; SCHOLARSHIP_DB overrides it (used by the tests)."""
    return os.environ.get("SCHOLARSHIP_DB", str(DEFAULT_DB_PATH))


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Yield a connection that commits on success, rolls back on error and always closes."""
    # FastAPI may open the connection in one worker thread and use it in another.
    # Each request has its own connection, so it is never used by two threads at once.
    connection = sqlite3.connect(db_path(), check_same_thread=False)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db() -> None:
    """Create the applications table and its indexes if they do not exist."""
    with get_connection() as connection:
        connection.executescript(SCHEMA)
