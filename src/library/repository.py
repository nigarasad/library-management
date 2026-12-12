"""SQLite storage. Every query uses bound parameters."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS book (
    isbn TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS copy (
    id INTEGER PRIMARY KEY,
    isbn TEXT NOT NULL REFERENCES book(isbn),
    status TEXT NOT NULL
        CHECK (status IN ('AVAILABLE','ON_LOAN','ON_HOLD','LOST','WITHDRAWN'))
);
CREATE TABLE IF NOT EXISTS member (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    type TEXT NOT NULL DEFAULT 'STANDARD' CHECK (type IN ('STANDARD','STUDENT'))
);
CREATE TABLE IF NOT EXISTS loan (
    id INTEGER PRIMARY KEY,
    copy_id INTEGER NOT NULL REFERENCES copy(id),
    member_id INTEGER NOT NULL REFERENCES member(id),
    loaned_on TEXT NOT NULL,
    due_on TEXT NOT NULL,
    returned_on TEXT,
    renewals INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS reservation (
    id INTEGER PRIMARY KEY,
    isbn TEXT NOT NULL REFERENCES book(isbn),
    member_id INTEGER NOT NULL REFERENCES member(id),
    status TEXT NOT NULL
        CHECK (status IN ('WAITING','READY','FULFILLED','CANCELLED','EXPIRED')),
    copy_id INTEGER REFERENCES copy(id),
    expires_on TEXT
);
CREATE TABLE IF NOT EXISTS fine_entry (
    id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES member(id),
    loan_id INTEGER REFERENCES loan(id),
    amount INTEGER NOT NULL,
    created_on TEXT NOT NULL
);
"""


class Repository:
    def __init__(self, path: str = ":memory:"):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        # SQLite's LIKE ignores case only for English letters, so fold in Python.
        self.db.create_function("fold", 1, str.casefold, deterministic=True)
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(SCHEMA)
        self._migrate()

    def _migrate(self) -> None:
        """Add columns that older database files do not have (CR-01)."""
        columns = [row["name"] for row in self.db.execute("PRAGMA table_info(member)")]
        if "type" not in columns:
            self.db.execute(
                "ALTER TABLE member ADD COLUMN type TEXT NOT NULL DEFAULT 'STANDARD'"
                " CHECK (type IN ('STANDARD','STUDENT'))")
            self.db.commit()

    def one(self, sql: str, *args):
        return self.db.execute(sql, args).fetchone()

    def all(self, sql: str, *args):
        return self.db.execute(sql, args).fetchall()

    def run(self, sql: str, *args) -> int:
        return self.db.execute(sql, args).lastrowid

    def transaction(self):
        """Context manager: commit on success, roll back on any exception."""
        return self.db

    def close(self) -> None:
        self.db.close()
