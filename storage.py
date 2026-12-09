# storage.py
import sqlite3
from datetime import date, timedelta
from contextlib import contextmanager

DB_FILE = "learning_data.db"


@contextmanager
def _get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _init_db():
    with _get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS progress (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                total_explained INTEGER NOT NULL DEFAULT 0,
                streak INTEGER NOT NULL DEFAULT 0,
                last_date TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS searches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                style TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        row = conn.execute("SELECT id FROM progress WHERE id = 1").fetchone()
        if row is None:
            conn.execute(
                "INSERT INTO progress (id, total_explained, streak, last_date) VALUES (1, 0, 0, NULL)"
            )


_init_db()


def record_topic(topic, style):
    """Call this after a successful explanation to update streak/history."""
    with _get_connection() as conn:
        row = conn.execute("SELECT * FROM progress WHERE id = 1").fetchone()

        today = date.today()
        today_str = str(today)
        yesterday_str = str(today - timedelta(days=1))

        last_date = row["last_date"]
        streak = row["streak"]
        total_explained = row["total_explained"]

        if last_date != today_str:
            if last_date == yesterday_str:
                streak += 1
            else:
                streak = 1
            last_date = today_str

        total_explained += 1

        conn.execute(
            "UPDATE progress SET total_explained = ?, streak = ?, last_date = ? WHERE id = 1",
            (total_explained, streak, last_date)
        )

        conn.execute("DELETE FROM searches WHERE topic = ?", (topic,))

        conn.execute(
            "INSERT INTO searches (topic, style, created_at) VALUES (?, ?, ?)",
            (topic, style, str(date.today()))
        )

        conn.execute("""
            DELETE FROM searches WHERE id NOT IN (
                SELECT id FROM searches ORDER BY id DESC LIMIT 8
            )
        """)
    return get_progress()


def get_progress():
    with _get_connection() as conn:
        row = conn.execute("SELECT * FROM progress WHERE id = 1").fetchone()
        searches = conn.execute(
            "SELECT topic, style FROM searches ORDER BY id DESC LIMIT 8"
        ).fetchall()

        return {
            "total_explained": row["total_explained"] if row else 0,
            "streak": row["streak"] if row else 0,
            "last_date": row["last_date"] if row else None,
            "recent_searches": [{"topic": r["topic"], "style": r["style"]} for r in searches],
        }
