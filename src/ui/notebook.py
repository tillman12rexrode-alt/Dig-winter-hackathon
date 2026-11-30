"""Permanent notebook controls and editable research plan."""
from datetime import date
from uuid import uuid4
import streamlit as st
from src.data import notebook
from content.douglas_script import DATE_EXPLANATIONS


def add_note(page):
    with st.popover('Add to notebook',icon=':material/edit_note:'):
        section=st.selectbox('Notebook section',['Open questions','Market read','Sector work','Candidates'],key='note_section')
        text=st.text_area('Note or open question',key='note_text')
        source=st.text_input('Source',value='User research note / '+page,key='note_source')
        asof=st.date_input('Note as-of date',value=date.today(),key='note_asof')
        if st.button('Save note',key='note_save',disabled=not text.strip()):
            try:notebook.record(section,str(uuid4()),{'note':text},source,str(asof));st.success('Saved to your notebook.')
            except ValueError as e:st.error(str(e))


def date_editor(key='notebook'):
    from src.tour import state
    state.init();values=state.answers(2)
    edited={}
    for name,explanation in DATE_EXPLANATIONS.items():
        edited[name]=str(st.date_input(name.replace('_',' ').title(),value=date.fromisoformat(values[name]),help=explanation,key=key+'_'+name))
        st.caption(explanation)
    if st.button('Save research dates',key=key+'_save'):
        if not edited['research_date']<=edited['purchase_date']<=edited['sale_date']:st.error('Dates must run from research to purchase to sale.')
        else:
            state.answers(2).update(edited)
            for n in [3,4,5]:
                state.answers(n)['confirmed']=False;st.session_state.pop(f'tour_confirm_{n}',None)
            state.persist();st.success('Plan saved. Market observations need confirmation again.')


def entry_label(entry):
    key=entry['key'].split(':')[-1]
    return {'plan':'Research plan','5':'Market label and evidence','6':'Allocation review','12':'Sector decisions and rejected ideas','16':'Finalists and passes','17':'Growth and valuation comparison','19':'Finalist assessment'}.get(key,key if len(key)<12 else 'Research note')


def render_entry(entry):
    import pandas as pd
    from src.tour.engine import finite
    payload=entry['payload']
    st.caption('Recorded '+entry['recorded_at']+' · As of '+entry['as_of']+' · Source: '+entry['source'])
    if payload.get('note'):st.write(payload['note']);return
    if payload.get('snapshot'):
        snap=payload['snapshot'];st.write('**'+snap['label']+'** · Normal size '+(f"{snap['multiplier']:.0%}" if finite(snap['multiplier']) else 'Incomplete'))
        st.dataframe(pd.DataFrame([{'Reading':n,'Value':payload.get(n,{}).get('value'),'Source':payload.get(n,{}).get('source'),'As of':payload.get(n,{}).get('as_of')} for n in ['close','sma','vix']]).style.format(na_rep='Unavailable — source required'),hide_index=True,width='stretch')
    if payload.get('measurements'):
        score=payload.get('score',{});st.write('Verdict: **'+score.get('verdict','Incomplete')+'**')
        rows=[{'Measurement':n,'Value':v.get('value'),'Points':score.get('scores',{}).get(n),'Source':v.get('source') or 'Estimates required','As of':v.get('as_of') or 'Estimates required'} for n,v in payload['measurements'].items()]
        st.dataframe(pd.DataFrame(rows).style.format(precision=2,na_rep='Estimates required'),hide_index=True,width='stretch')
    for key in ['sector_decisions','candidate_decisions','checks','events']:
        if isinstance(payload.get(key),list) and payload[key]:st.dataframe(pd.DataFrame(payload[key]).style.format(na_rep='Unavailable — evidence required'),hide_index=True,width='stretch')
    for key in ['exposure_note','exposure_decision','sector_reason','ranking','idea','problems','next_task','assessment','verdict']:
        if payload.get(key):st.write('**'+key.replace('_',' ').title()+'** · '+str(payload[key]))
    with st.expander('Complete evidence and source stamps'):st.json(payload)
