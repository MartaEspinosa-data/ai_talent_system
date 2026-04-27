"""
Memory Service — SQLite persistence layer.
Stores and retrieves past candidate analyses.
"""

import sqlite3
import json
import logging
from datetime import datetime
from contextlib import contextmanager

from backend.config import settings

logger = logging.getLogger(__name__)

# ─── Database Schema ────────────────────────────────────────────────────

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_name TEXT NOT NULL,
    job_title TEXT NOT NULL,
    score INTEGER NOT NULL,
    recommendation TEXT NOT NULL,
    result_json TEXT NOT NULL,
    mode TEXT NOT NULL DEFAULT 'ai',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""


# ─── Connection Management ──────────────────────────────────────────────

@contextmanager
def _get_connection():
    """Context manager for safe database connections."""
    conn = sqlite3.connect(settings.SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _ensure_table():
    """Create the analyses table if it doesn't exist and run simple migrations."""
    with _get_connection() as conn:
        conn.execute(CREATE_TABLE_SQL)
        
        # Simple migration: Add 'mode' column if it doesn't exist
        try:
            conn.execute("ALTER TABLE analyses ADD COLUMN mode TEXT NOT NULL DEFAULT 'ai'")
            logger.info("Migrated database: added 'mode' column")
        except sqlite3.OperationalError:
            # Column already exists
            pass


# Initialize table on module load
_ensure_table()


# ─── Public API ─────────────────────────────────────────────────────────

def save_analysis(
    candidate_name: str,
    job_title: str,
    score: int,
    recommendation: str,
    result_dict: dict,
    mode: str = "ai",
) -> int:
    """
    Persist an analysis result to the database.

    Returns:
        The ID of the inserted record.
    """
    with _get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO analyses (candidate_name, job_title, score, recommendation, result_json, mode)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                candidate_name,
                job_title,
                score,
                recommendation,
                json.dumps(result_dict),
                mode,
            ),
        )
        record_id = cursor.lastrowid
        logger.info(
            f"Saved analysis #{record_id} for '{candidate_name}' "
            f"(score: {score}, rec: {recommendation}, mode: {mode})"
        )
        return record_id


def get_history(limit: int = 20) -> list[dict]:
    """
    Retrieve the most recent analyses.

    Returns:
        List of analysis records as dictionaries.
    """
    with _get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, candidate_name, job_title, score, recommendation, created_at
            FROM analyses
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        return [dict(row) for row in rows]


def get_total_count() -> int:
    """Get total number of analyses in the database."""
    with _get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) as cnt FROM analyses").fetchone()
        return row["cnt"]


def get_analysis_by_id(analysis_id: int) -> dict | None:
    """
    Retrieve a single analysis by ID, including the full result JSON.

    Returns:
        The analysis record as a dictionary, or None if not found.
    """
    with _get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, candidate_name, job_title, score, recommendation,
                   result_json, mode, created_at
            FROM analyses
            WHERE id = ?
            """,
            (analysis_id,),
        ).fetchone()

        if row is None:
            return None

        record = dict(row)
        record["result"] = json.loads(record.pop("result_json"))
        # Ensure mode is always present
        if "mode" not in record:
            record["mode"] = "ai"
        return record
