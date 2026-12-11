"""SQLite persistence helpers."""
import sqlite3
from pathlib import Path
DEFAULT_DB = Path("opencreator.db")

def connect(db_path=DEFAULT_DB):
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init_db(db_path=DEFAULT_DB):
    with connect(db_path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS campaigns (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, platform TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'Planning', start_date TEXT NOT NULL DEFAULT '', notes TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY AUTOINCREMENT, campaign_id INTEGER NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE, title TEXT NOT NULL, publish_date TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'Draft', impressions INTEGER NOT NULL DEFAULT 0, likes INTEGER NOT NULL DEFAULT 0, comments INTEGER NOT NULL DEFAULT 0, shares INTEGER NOT NULL DEFAULT 0, clicks INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS referrals (id INTEGER PRIMARY KEY AUTOINCREMENT, campaign_id INTEGER REFERENCES campaigns(id) ON DELETE SET NULL, source TEXT NOT NULL, referral_count INTEGER NOT NULL DEFAULT 0, conversions INTEGER NOT NULL DEFAULT 0, notes TEXT NOT NULL DEFAULT '');
        """)

def rows(query, params=(), db_path=DEFAULT_DB):
    with connect(db_path) as con:
        return [dict(row) for row in con.execute(query, params).fetchall()]

def execute(query, params=(), db_path=DEFAULT_DB):
    with connect(db_path) as con:
        cursor = con.execute(query, params)
        return cursor.lastrowid
