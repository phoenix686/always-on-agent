import os
import sqlite3
from datetime import datetime
from contextlib import contextmanager
from pathlib import Path

from datetime_utils import AGENT_TIMEZONE


DATABASE_PATH = Path(
    os.getenv("ALWAYS_ON_DB", Path(__file__).with_name("always_on.db"))
)


@contextmanager
def connect():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        try:
            connection.execute(
                "ALTER TABLE reminders ADD COLUMN completed INTEGER NOT NULL DEFAULT 0"
            )
        except sqlite3.OperationalError as error:
            if "duplicate column name" not in str(error).lower():
                raise
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()
        try:
            yield connection
        except Exception:
            connection.rollback()
            raise
        else:
            connection.commit()
    finally:
        connection.close()


def add_reminder(task, date, time):
    with connect() as connection:
        existing = connection.execute(
            """
            SELECT 1 FROM reminders
            WHERE task = ? AND date = ? AND time = ?
            LIMIT 1
            """,
            (task, date, time),
        ).fetchone()
        if existing:
            return False

        connection.execute(
            "INSERT INTO reminders (task, date, time) VALUES (?, ?, ?)",
            (task, date, time),
        )
        return True


def add_memory(content):
    with connect() as connection:
        connection.execute(
            "INSERT INTO memories (content) VALUES (?)",
            (content,),
        )


def get_reminders():
    with connect() as connection:
        return connection.execute(
            "SELECT id, task, date, time FROM reminders ORDER BY id"
        ).fetchall()


def get_memories():
    with connect() as connection:
        return connection.execute(
            "SELECT content, created_at FROM memories ORDER BY id"
        ).fetchall()


def get_due_reminders(now: datetime | None = None):
    current = now or datetime.now(AGENT_TIMEZONE)
    due = []

    with connect() as connection:
        reminders = connection.execute(
            """
            SELECT id, task, date, time
            FROM reminders
            WHERE completed = 0
            ORDER BY date, time, id
            """
        ).fetchall()

    for reminder in reminders:
        try:
            scheduled = datetime.fromisoformat(
                f"{reminder['date']}T{reminder['time']}:00+05:30"
            )
        except ValueError:
            # Older reminders may contain natural-language dates. They are
            # left untouched until the user recreates them in normalized form.
            continue

        if scheduled <= current:
            due.append(reminder)

    return due


def mark_reminder_completed(reminder_id):
    with connect() as connection:
        connection.execute(
            "UPDATE reminders SET completed = 1 WHERE id = ?",
            (reminder_id,),
        )


def delete_reminder(reminder_id: int):
    """Delete one reminder by its numeric database id."""
    with connect() as connection:
        cursor = connection.execute(
            "DELETE FROM reminders WHERE id = ?",
            (reminder_id,),
        )
        return cursor.rowcount == 1
