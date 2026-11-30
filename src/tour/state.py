"""Session navigation, durable answers and phase checkpoint creation."""
from datetime import date,timedelta
from uuid import uuid4
import streamlit as st
from content.method_steps import STEPS
from src.data import notebook
from src.tour.records import load_progress,save_progress

FILES={'Home':'app.py','Macro':'pages/4_Macro.py','Portfolio':'pages/5_Portfolio.py','Sectors':'pages/2_Sectors.py','Screener':'pages/6_Screener.py','Charts':'pages/8_Charts.py','Stock':'pages/3_Stock.py'}

def init():
    if 'tour_active' in st.session_state:
        st.session_state.tour_answers.setdefault('2',notebook.dates())
        st.session_state.setdefault('douglas_bubble',st.session_state.tour_answers.get('_douglas_bubble',0))
        return
    saved=load_progress()
    defaults={'tour_active':False,'tour_step':saved['step'] if saved else 1,'tour_answers':saved['answers'] if saved else {},'tour_completed':saved['completed'] if saved else False,'tour_skipped':saved['skipped'] if saved else False,'tour_run_id':saved['run_id'] if saved else str(uuid4()),'tour_has_draft':bool(saved),'tour_last_saved':[]}
    for key,value in defaults.items(): st.session_state[key]=value
    st.session_state.tour_answers.setdefault('2',notebook.dates())
    st.session_state.setdefault('douglas_bubble',st.session_state.tour_answers.get('_douglas_bubble',0))


def answers(n): return st.session_state.tour_answers.setdefault(str(n),{})

def selected_sector(): return answers(7).get('sector','XLK')

def research_date(): return answers(2).get('research_date',str(date.today()))

def phase_records(through,partial=False):
    a=st.session_state.tour_answers;records=[]
    if through>=6 or partial:
        records.append(('rotation_log','market',{'phase':'Market','partial':partial,'dates':a.get('2',{}),'observations':a.get('5',{}),'exposure':a.get('6',{})}))
    if through>=12 or partial:
        for sector,data in a.get('sectors',{}).items():
            records.append(('sector_heat_list',sector,{'ETF':sector,**data,'decision':a.get('12',{}),'partial':partial}))
        records.append(('rotation_log','sectors',{'phase':'Sector','decision':a.get('12',{}),'sectors':a.get('sectors',{}),'partial':partial}))
    if through>=17 or partial:
        tickers=list(dict.fromkeys([*a.get('companies',{}),*a.get('16',{}).get('finalists',[])]))
        for ticker in tickers:
            records.append(('watchlist_backlog',ticker,{'ticker':ticker,'filter_results':a.get('companies',{}).get(ticker,{}),'research':a.get('16',{}),'comparison':a.get('17',{}),'partial':partial}))
        for i,event in enumerate(a.get('16',{}).get('events',[])):
            if not any(event.get(k) for k in ['Event','Date','Source']):continue
            records.append(('catalyst_calendar',str(i),{**event,'dates':a.get('2',{}),'partial':partial}))
    return records


def persist(records=()):
    st.session_state.tour_answers['_douglas_bubble']=st.session_state.get('douglas_bubble',0)
    tables=()
    if records:
        tables=('rotation_log','sector_heat_list','watchlist_backlog','catalyst_calendar') if st.session_state.tour_step>=17 or st.session_state.tour_skipped else ('rotation_log','sector_heat_list') if st.session_state.tour_step>=12 else ('rotation_log',)
    save_progress(st.session_state.tour_run_id,st.session_state.tour_step,st.session_state.tour_answers,st.session_state.tour_completed,st.session_state.tour_skipped,records,replace_tables=tables)
    notebook.capture(st.session_state.tour_answers,st.session_state.tour_run_id)
    st.session_state.tour_has_draft=True


def start():
    init();st.session_state.tour_active=True;st.session_state.tour_step=1;st.session_state.tour_completed=False;st.session_state.tour_skipped=False
    st.session_state.tour_answers={'2':notebook.dates(),'sectors':st.session_state.tour_answers.get('sectors',{}),'companies':st.session_state.tour_answers.get('companies',{})};st.session_state.douglas_bubble=0;st.session_state.tour_last_saved=[];st.session_state.tour_run_id=str(uuid4());persist()


def resume():
    init();st.session_state.tour_active=True;st.session_state.tour_skipped=False


def skip():
    init();st.session_state.tour_active=False;st.session_state.tour_skipped=True
    records=phase_records(st.session_state.tour_step,True);persist(records)


def move(delta):
    st.session_state.douglas_bubble=0
    old=st.session_state.tour_step
    if delta>0 and old in [6,12,17,20]:
        records=phase_records(old);persist(records);st.session_state.tour_last_saved=records
    if old==20 and delta>0:
        st.session_state.tour_completed=True;st.session_state.tour_active=False;persist();st.rerun()
    st.session_state.tour_step=max(1,min(20,old+delta));persist();navigate()


def navigate():
    target=STEPS[st.session_state.tour_step-1]['page']
    ticker=answers(17).get('examine_first')
    st.switch_page(FILES[target],query_params={'ticker':ticker} if target=='Stock' and ticker else None)


def sidebar():
    init()
    if st.session_state.tour_has_draft and not st.session_state.tour_completed:
        if st.button('Continue method',key='tour_resume',help='Continue where you left off',width='stretch'):
            resume();navigate()
    if st.session_state.tour_completed or st.session_state.tour_skipped:
        if st.button('Replay the guided method',key='tour_replay',width='stretch'):
            start();navigate()
