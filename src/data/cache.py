"""Small SQLite JSON cache with an explicit 24-hour freshness window."""
import json
import os
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[2]
DB=Path(os.getenv('DIG_DB',str(ROOT/'data/dig.db')))
SEED=ROOT/'data/seed'

def read(key: str) -> tuple[dict | None,bool]:
    """Read payload and freshness without ever making a network request."""
    try:
        with sqlite3.connect(DB) as con:
            con.execute('CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, payload TEXT, fetched TEXT)')
            row=con.execute('SELECT payload,fetched FROM cache WHERE key=?',(key,)).fetchone()
        if row:
            fresh=(datetime.now(timezone.utc)-datetime.fromisoformat(row[1])).total_seconds()<86400
            return json.loads(row[0]),fresh
    except (sqlite3.Error,ValueError,OSError): pass
    return None,False

def write(key: str, payload: dict) -> None:
    """Persist validated data; cache write failures must not break the UI."""
    try:
        DB.parent.mkdir(parents=True,exist_ok=True)
        with sqlite3.connect(DB) as con:
            con.execute('CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, payload TEXT, fetched TEXT)')
            con.execute('INSERT OR REPLACE INTO cache VALUES (?,?,?)',(key,json.dumps(payload,allow_nan=False),datetime.now(timezone.utc).isoformat()))
    except (sqlite3.Error,ValueError,OSError): pass

def offline() -> bool:
    """Return whether all external requests have been disabled."""
    return os.getenv('DIG_OFFLINE','0')=='1'
