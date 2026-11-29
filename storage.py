import os
import sqlite3
from pathlib import Path


DATABASE_PATH = Path(
    os.getenv("ALWAYS_ON_DB", Path(__file__).with_name("always_on.db"))
)


def connect():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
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
    return connection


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
            "SELECT task, date, time FROM reminders ORDER BY id"
        ).fetchall()


def get_memories():
    with connect() as connection:
        return connection.execute(
            "SELECT content, created_at FROM memories ORDER BY id"
        ).fetchall()
