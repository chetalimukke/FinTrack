"""SQLite database connection and initialization helpers for FinTrack."""

from pathlib import Path
import sqlite3

DATABASE_DIR = Path(__file__).resolve().parent
DB_PATH = DATABASE_DIR / "fintrack.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_db_connection() -> sqlite3.Connection:
    """Open a connection to the FinTrack SQLite database with dict-like row access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create database tables and seed default categories from schema.sql."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn = get_db_connection()
    try:
        conn.executescript(schema_sql)
        conn.commit()
    finally:
        conn.close()
