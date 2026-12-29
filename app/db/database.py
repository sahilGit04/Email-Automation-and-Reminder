import logging
import os
import sqlite3
from datetime import UTC
from pathlib import Path

DB_PATH = Path(os.getenv("DATABASE_PATH", "data/mailflowx.db"))


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            department TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL, department TEXT DEFAULT '',
            subject TEXT NOT NULL, template TEXT NOT NULL, event TEXT DEFAULT '',
            scheduled_at TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS email_queue (
            id INTEGER PRIMARY KEY, contact_id INTEGER REFERENCES contacts(id),
            recipient TEXT NOT NULL, subject TEXT NOT NULL, body TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending', retry_count INTEGER NOT NULL DEFAULT 0,
            scheduled_at TEXT NOT NULL, sent_at TEXT, error TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS templates (
            id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, body TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS inbound_emails (
            id INTEGER PRIMARY KEY, message_id TEXT UNIQUE NOT NULL, sender TEXT NOT NULL,
            subject TEXT NOT NULL, body TEXT NOT NULL DEFAULT '', category TEXT NOT NULL,
            priority TEXT NOT NULL, summary TEXT NOT NULL, proposed_date TEXT,
            proposed_time TEXT, duration TEXT, location TEXT, suggested_reply TEXT,
            status TEXT NOT NULL DEFAULT 'classified', created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS processing_log (
            id INTEGER PRIMARY KEY, timestamp TEXT NOT NULL, step TEXT NOT NULL,
            status TEXT NOT NULL, duration REAL NOT NULL DEFAULT 0, error TEXT
        );
        CREATE INDEX IF NOT EXISTS queue_due_idx ON email_queue(status, scheduled_at);
        CREATE INDEX IF NOT EXISTS inbound_created_idx ON inbound_emails(created_at);
        """)


def log_step(step, status, duration=0, error=None):
    from datetime import datetime

    with connect() as db:
        db.execute(
            "INSERT INTO processing_log(timestamp, step, status, duration, error) VALUES (?, ?, ?, ?, ?)",
            (datetime.now(UTC).isoformat(), step, status, duration, error),
        )
    logging.getLogger("mailflowx").info(
        "processing_step",
        extra={
            "step": step,
            "status": status,
            "duration": round(duration, 4),
            "error": error,
        },
    )


def import_csv_data():

    with connect() as db:
        for path in (Path(__file__).parents[1] / "templates").glob("*.txt"):
            body = path.read_text(encoding="utf-8")
            db.execute(
                "INSERT OR IGNORE INTO templates(name, body) VALUES (?, ?)",
                (path.stem, body),
            )


def export_csv_data():
    import csv
    from pathlib import Path

    Path("data").mkdir(exist_ok=True)
    Path("campaigns").mkdir(exist_ok=True)
    with connect() as db:
        for table, path, columns in [
            ("contacts", "data/contacts_export.csv", ("name", "email", "department")),
            (
                "campaigns",
                "campaigns/campaigns_export.csv",
                ("name", "department", "subject", "template", "event", "scheduled_at"),
            ),
        ]:
            rows = db.execute(f"SELECT {', '.join(columns)} FROM {table}").fetchall()
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(columns)
                writer.writerows([tuple(row) for row in rows])
