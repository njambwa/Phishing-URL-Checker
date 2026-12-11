#   SQLite keeps everything in one file, scans.db, next to the code.
#   init_db() creates the "scans" table the first time the app runs.
#   save_scan() adds one row per scan: website name, score, risk level, whether PhishTank listed it, and the time.
import sqlite3
from contextlib import closing
from pathlib import Path

# The database is a single file that sits next to this script.
DB_PATH = Path(__file__).with_name("scans.db")


def _connect():
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create the scans table the first time the app runs."""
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


def save_scan(hostname: str, score: int, risk: str, on_phishtank: bool):
    """
    Save one scan. Only the hostname is stored (not the full URL), because full
    links can contain private tokens or personal details.
    """
    with closing(_connect()) as conn, conn:
        conn.execute(
            "INSERT INTO scans (hostname, score, risk, on_phishtank) VALUES (?, ?, ?, ?)",
            (hostname, score, risk, int(on_phishtank)),
        )
