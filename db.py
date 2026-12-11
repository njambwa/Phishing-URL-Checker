#   SQLite keeps everything in one file, scans.db, next to the code.
#   init_db() creates the "scans" table the first time the app runs.
#   save_scan() adds one row per scan: website name, score, risk level, whether PhishTank listed it, and the time.
import os
import sqlite3
from contextlib import closing
from pathlib import Path

# On Vercel the project folder is read-only, so the file lives in /tmp there
# (/tmp is wiped now and then, so history stored on Vercel is temporary).
if os.environ.get("VERCEL"):
    DB_PATH = Path("/tmp/scans.db")
else:
    DB_PATH = Path(__file__).with_name("scans.db")


def _connect():
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create the scans table the first time the app runs."""
    try:
        with closing(_connect()) as conn, conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS scans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hostname TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    risk TEXT NOT NULL,
                    on_phishtank INTEGER NOT NULL,
                    scanned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
    except sqlite3.Error as error:
        print("Database unavailable:", error)


def save_scan(hostname: str, score: int, risk: str, on_phishtank: bool):
    """Save one scan (hostname only, never the full link)."""
    try:
        with closing(_connect()) as conn, conn:
            conn.execute(
                "INSERT INTO scans (hostname, score, risk, on_phishtank) VALUES (?, ?, ?, ?)",
                (hostname, score, risk, int(on_phishtank)),
            )
    except sqlite3.Error as error:
        print("Could not save scan:", error)