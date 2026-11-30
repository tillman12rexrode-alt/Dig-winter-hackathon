"""Append-only, timestamped research notebook; independent of tour restarts."""
from contextlib import closing
from datetime import date,datetime,timedelta,timezone
import hashlib
import json
import pandas as pd
from pandas.tseries.holiday import (AbstractHolidayCalendar,Holiday,nearest_workday,USMartinLutherKingJr,USPresidentsDay,GoodFriday,USMemorialDay,USLaborDay,USThanksgivingDay)
from src.data.workspace import connect

class TradingHolidays(AbstractHolidayCalendar):
    rules=[Holiday('New Year',month=1,day=1,observance=lambda d:d+pd.offsets.Day(1) if d.weekday()==6 else d),USMartinLutherKingJr,USPresidentsDay,GoodFriday,USMemorialDay,Holiday('Juneteenth',month=6,day=19,start_date='2022-01-01',observance=nearest_workday),Holiday('Independence',month=7,day=4,observance=nearest_workday),USLaborDay,USThanksgivingDay,Holiday('Christmas',month=12,day=25,observance=nearest_workday)]


def default_dates(today=None):
    today=today or date.today();purchase=today+timedelta(days=1)
    holidays=set(TradingHolidays().holidays(today,today+timedelta(days=30)).date)
    while purchase.weekday()>4 or purchase in holidays:purchase+=timedelta(days=1)
    return dict(research_date=str(today),purchase_date=str(purchase),sale_date=str(today+timedelta(days=30)))


def initialise(con):
    con.execute('CREATE TABLE IF NOT EXISTS notebook (id INTEGER PRIMARY KEY, section TEXT, entry_key TEXT, payload TEXT, source TEXT, as_of TEXT, recorded_at TEXT, digest TEXT)')


def entries(section=None):
    with closing(connect()) as con:
        initialise(con)
        rows=con.execute('SELECT section,entry_key,payload,source,as_of,recorded_at FROM notebook '+('WHERE section=? ' if section else '')+'ORDER BY id', (section,) if section else ()).fetchall();con.commit()
    return [dict(section=r[0],key=r[1],payload=json.loads(r[2]),source=r[3],as_of=r[4],recorded_at=r[5]) for r in rows]


def record(section,key,payload,source,as_of):
    if not source.strip():raise ValueError('A notebook entry needs a source.')
    date.fromisoformat(str(as_of))
    encoded=json.dumps(payload,sort_keys=True,ensure_ascii=False,allow_nan=False)
    digest=hashlib.sha256((encoded+source+str(as_of)).encode()).hexdigest()
    with closing(connect()) as con:
        initialise(con)
        last=con.execute('SELECT digest FROM notebook WHERE section=? AND entry_key=? ORDER BY id DESC LIMIT 1',(section,key)).fetchone()
        if not last or last[0]!=digest:
            con.execute('INSERT INTO notebook(section,entry_key,payload,source,as_of,recorded_at,digest) VALUES (?,?,?,?,?,?,?)',(section,key,encoded,source,str(as_of),datetime.now(timezone.utc).isoformat(),digest));con.commit()


def dates():
    saved=entries('Dates')
    return saved[-1]['payload'] if saved else default_dates()


def capture(answers,run_id):
    research=answers.get('2',dates()).get('research_date',str(date.today()))
    if answers.get('2'):record('Dates','plan',answers['2'],'User research plan / default trading calendar',research)
    for name,key in [('Market read','5'),('Market read','6'),('Sector work','12'),('Candidates','16'),('Candidates','17'),('Candidates','19')]:
        if answers.get(key):record(name,run_id+':'+key,answers[key],'User decisions; underlying source stamps retained in evidence',research)
    for name,key in [('Sector work','sectors'),('Candidates','companies')]:
        for ticker,data in answers.get(key,{}).items():
            if data:record(name,run_id+':'+ticker,{'ticker':ticker,**data},'Sourced evidence / user entries; see individual measurement sources and dates',research)


def markdown():
    lines=['# DIG Research Notebook','','Research and educational tool. Not investment advice.','']
    all_entries=entries()
    for section in ['Dates','Market read','Sector work','Candidates','Open questions','Timeline']:
        lines.extend(['## '+section,''])
        if section=='Timeline':
            for e in all_entries:lines.append(f"- {e['recorded_at']} · {e['section']} / {e['key']} · as of {e['as_of']} · {e['source']}")
        else:
            latest={e['key']:e for e in all_entries if e['section']==section}
            for e in latest.values():
                lines.extend([f"### {e['key']}",f"Recorded {e['recorded_at']} · As of {e['as_of']} · Source: {e['source']}",'','```json',json.dumps(e['payload'],indent=2,ensure_ascii=False),'```',''])
        if not any(e['section']==section for e in all_entries) and section!='Timeline':lines.append('No entries yet.\n')
    lines.extend(['','## Complete timestamped decision history','', '```json',json.dumps(all_entries,indent=2,ensure_ascii=False),'```'])
    return '\n'.join(lines)
