"""Local method records and resumable drafts, separate from market-data seeds."""
from contextlib import closing
from datetime import datetime,timezone
import json
from src.data.workspace import connect

TABLES=('rotation_log','sector_heat_list','watchlist_backlog','catalyst_calendar')

def initialise(con):
    con.execute('CREATE TABLE IF NOT EXISTS tour_progress (run_id TEXT PRIMARY KEY, step INTEGER, answers TEXT, completed INTEGER, skipped INTEGER, updated TEXT)')
    for table in TABLES:
        con.execute(f'CREATE TABLE IF NOT EXISTS {table} (id TEXT PRIMARY KEY, run_id TEXT, research_date TEXT, saved_at TEXT, payload TEXT)')


def load_progress():
    try:
        with closing(connect()) as con:
            initialise(con);row=con.execute('SELECT run_id,step,answers,completed,skipped FROM tour_progress ORDER BY updated DESC LIMIT 1').fetchone();con.commit()
        return dict(run_id=row[0],step=row[1],answers=json.loads(row[2]),completed=bool(row[3]),skipped=bool(row[4])) if row else None
    except Exception as e: raise ValueError('The saved method could not be read. Check local workspace access.') from e


def save_progress(run_id,step,answers,completed=False,skipped=False,records=(),replace_tables=()):
    now=datetime.now(timezone.utc).isoformat()
    try:
        encoded=json.dumps(answers,allow_nan=False)
        with closing(connect()) as con:
            initialise(con)
            con.execute('INSERT OR REPLACE INTO tour_progress VALUES (?,?,?,?,?,?)',(run_id,step,encoded,int(completed),int(skipped),now))
            for table in replace_tables:
                if table not in TABLES:raise ValueError('Unknown method record type.')
                con.execute(f'DELETE FROM {table} WHERE run_id=?',(run_id,))
            for table,key,payload in records:
                if table not in TABLES: raise ValueError('Unknown method record type.')
                research=answers.get('2',{}).get('research_date') or now[:10]
                con.execute(f'INSERT OR REPLACE INTO {table} VALUES (?,?,?,?,?)',(f'{run_id}:{key}',run_id,research,now,json.dumps(payload,allow_nan=False)))
            con.commit()
    except Exception as e: raise ValueError('Could not save the method locally. Your current answers remain in this session.') from e


def read_records(run_id):
    with closing(connect()) as con:
        initialise(con)
        result={table:[json.loads(row[0]) for row in con.execute(f'SELECT payload FROM {table} WHERE run_id=? ORDER BY saved_at',(run_id,))] for table in TABLES};con.commit()
    return result


def research_runs():
    with closing(connect()) as con:
        initialise(con)
        rows=con.execute('SELECT run_id,step,answers,completed,skipped,updated FROM tour_progress ORDER BY updated DESC').fetchall();con.commit()
    return [dict(run_id=r[0],step=r[1],answers=json.loads(r[2]),completed=bool(r[3]),skipped=bool(r[4]),updated=r[5]) for r in rows]
