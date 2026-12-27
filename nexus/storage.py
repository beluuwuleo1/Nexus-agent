import sqlite3
from pathlib import Path
from datetime import datetime, timezone


class Store:
    def __init__(self, path):
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.db() as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS messages("
                "id INTEGER PRIMARY KEY, role TEXT, content TEXT, created_at TEXT)"
            )
            connection.execute(
                "CREATE TABLE IF NOT EXISTS notes("
                "id INTEGER PRIMARY KEY, note TEXT, created_at TEXT)"
            )
            connection.execute(
                "CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)"
            )

    def db(self):
        return sqlite3.connect(self.path)

    def add_message(self, role, content):
        with self.db() as connection:
            connection.execute(
                "INSERT INTO messages(role,content,created_at) VALUES(?,?,?)",
                (role, content[:10000], datetime.now(timezone.utc).isoformat()),
            )

    def history(self, limit=12):
        with self.db() as connection:
            rows = connection.execute(
                "SELECT role,content FROM messages ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [{"role": role, "content": content} for role, content in reversed(rows)]

    def add_note(self, note):
        with self.db() as connection:
            connection.execute(
                "INSERT INTO notes(note,created_at) VALUES(?,?)",
                (note[:2000], datetime.now(timezone.utc).isoformat()),
            )

    def notes(self, limit=10):
        with self.db() as connection:
            return connection.execute(
                "SELECT note,created_at FROM notes ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()

    def paused(self):
        with self.db() as connection:
            row = connection.execute(
                "SELECT value FROM settings WHERE key='paused'"
            ).fetchone()
        return bool(row and row[0] == "1")

    def set_paused(self, value):
        with self.db() as connection:
            connection.execute(
                "INSERT OR REPLACE INTO settings(key,value) VALUES('paused',?)",
                ("1" if value else "0",),
            )
