"""Persistent local research settings, kept separate from committed market data."""
from contextlib import closing
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from src.data.cache import ROOT

WORKSPACE_DB = Path(os.getenv('DIG_WORKSPACE_DB', str(ROOT/'data/workspace.db')))
KINDS = {'watchlist','screen','layout','portfolio','alert','formula'}

def connect() -> sqlite3.Connection:
    """Open the local workspace and initialise its starter list once."""
    WORKSPACE_DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(WORKSPACE_DB, timeout=10)
    con.execute('CREATE TABLE IF NOT EXISTS items (kind TEXT, name TEXT, payload TEXT, updated TEXT, PRIMARY KEY(kind,name))')
    con.execute('CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY)')
    if not con.execute("SELECT 1 FROM metadata WHERE key='initialised'").fetchone():
        con.execute('INSERT OR IGNORE INTO items VALUES (?,?,?,?)', ('watchlist','Starter list',json.dumps({'tickers':['AAPL','MSFT','TSLA','AMZN'],'notes':'A starting point for your own research.'}), datetime.now(timezone.utc).isoformat()))
        con.execute("INSERT INTO metadata VALUES ('initialised')")
        con.commit()
    return con

def load_items(kind: str) -> dict[str,dict]:
    """Return saved named items in one category, without reading a network feed."""
    if kind not in KINDS: raise ValueError('Unsupported workspace category.')
    try:
        with closing(connect()) as con:
            rows=con.execute('SELECT name,payload FROM items WHERE kind=? ORDER BY name COLLATE NOCASE',(kind,)).fetchall()
        return {name:json.loads(payload) for name,payload in rows}
    except (sqlite3.Error,OSError,json.JSONDecodeError) as e:
        raise ValueError('The local workspace could not be read. Check the data folder permissions.') from e

def save_item(kind: str, name: str, payload: dict) -> None:
    """Create or replace an explicitly named local research item."""
    if kind not in KINDS: raise ValueError('Unsupported workspace category.')
    name=name.strip()
    if not name or len(name)>80: raise ValueError('Use a name between 1 and 80 characters.')
    try:
        encoded=json.dumps(payload,allow_nan=False)
        if len(encoded)>1_000_000: raise ValueError('This saved item is too large.')
        with closing(connect()) as con:
            con.execute('INSERT OR REPLACE INTO items VALUES (?,?,?,?)',(kind,name,encoded,datetime.now(timezone.utc).isoformat()))
            con.commit()
    except (sqlite3.Error,OSError) as e:
        raise ValueError('Could not save the local workspace. Your current screen has not changed.') from e

def delete_item(kind: str, name: str) -> None:
    """Delete only the explicitly selected local item."""
    if kind not in KINDS: raise ValueError('Unsupported workspace category.')
    try:
        with closing(connect()) as con:
            con.execute('DELETE FROM items WHERE kind=? AND name=?',(kind,name))
            con.commit()
    except (sqlite3.Error,OSError) as e: raise ValueError('Could not remove that saved item.') from e
