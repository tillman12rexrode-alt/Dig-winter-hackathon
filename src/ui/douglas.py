"""Native Streamlit bubble controls and a small DOM-positioned spotlight."""
from pathlib import Path
from html import escape
import streamlit as st
from content.douglas_script import lines_for_step,PHASES,STEPS,FIND_IT_LINE
from src.tour import state
ROOT=Path(__file__).resolve().parents[2]
NUMBER_TARGETS={3:'market_sma_number',4:'vix_read',5:'market_size_number',9:'sector_strength',11:'sector_performance_group'}
TARGETS={1:'dashboard_heading',2:'dashboard_heading',3:'spy_sma',4:'vix_read',5:'market_label',6:'allocation_table',7:'sector_scorecard',8:'sector_scorecard',9:'sector_strength',10:'sector_scorecard',11:'sector_method_weights',12:'sector_scorecard',13:'panel_filters',14:'screen_results',15:'screen_results',16:'notebook_nav',17:'chart_symbol_picker',18:'financial_periods',19:'financial_periods',20:'notebook_nav'}


def claim_flight(answers,target):
    visited=answers.setdefault('_douglas_flights',[])
    if target not in NUMBER_TARGETS.values() or target in visited or len(visited)>=5:return False
    visited.append(target);return True


def render(n,validation,render_inputs):
    helping=n in NUMBER_TARGETS and not st.session_state.tour_answers.get('_douglas_help_seen',False)
    lines=([dict(text=FIND_IT_LINE,pose='idle')] if helping else [])+lines_for_step(n);index=0 if helping else min(st.session_state.get('douglas_bubble',0),len(lines)-1)
    line=lines[index]
    with st.container(key='douglas_controls'):
        st.markdown('<div class="douglas-art '+line['pose']+'">'+(ROOT/'assets/douglas.svg').read_text()+'</div>',unsafe_allow_html=True)
        dots=''.join('<i class="'+('active' if i==STEPS[n-1]['phase'] else '')+'"></i>' for i in range(4))
        st.markdown(f'<div class="douglas-bubble"><div class="douglas-byline">DOUGLAS <span class="douglas-dots">{dots}</span></div><h3 class="douglas-title">{escape(STEPS[n-1]['title'])}</h3><p aria-live="polite">{escape(line["text"])}</p><small>{PHASES[STEPS[n-1]["phase"]].split(" · ")[0]} · {n}/20 · {index+1}/{len(lines)}</small></div>',unsafe_allow_html=True)
        if n not in [1,2]:
            with st.container(key='douglas_inputs'):
                render_inputs()
        back,nextcol=st.columns([1,2])
        if back.button('Back',key='tour_back',disabled=n==1 and index==0):
            if index>0:st.session_state.douglas_bubble=index-1;state.persist();st.rerun()
            else:state.move(-1)
        if nextcol.button('Finish walkthrough' if n==20 and index==len(lines)-1 else 'Next',key='tour_next',type='primary',width='stretch'):
            if helping:
                st.session_state.tour_answers['_douglas_help_seen']=True;st.session_state.douglas_bubble=0;state.persist();st.rerun()
            elif index<len(lines)-1:
                st.session_state.douglas_bubble=index+1;state.persist();st.rerun()
            else:
                error=validation(n,state.answers(n))
                if error:st.error(error)
                else:state.move(1)
        if st.button('Skip to workspace',key='tour_skip',width='stretch'):
            state.skip();st.rerun()
    component=st.components.v2.component('douglas_spotlight',js=(ROOT/'assets/douglas.js').read_text(),isolate_styles=False)
    target=TARGETS[n] if helping else NUMBER_TARGETS.get(n,TARGETS[n])
    number_callout=target in NUMBER_TARGETS.values()
    fly=claim_flight(st.session_state.tour_answers,target) if number_callout else False
    state.persist()
    st.markdown(f'<style>body:has(.st-key-douglas_controls):not(.douglas-active)::before{{content:"";position:fixed;inset:0;background:rgba(15,18,30,.45);z-index:999990;pointer-events:none}}body:not(.douglas-active) .st-key-{target}{{position:relative;z-index:999991;outline:2px solid #8092ff;background:white}}</style>',unsafe_allow_html=True)
    component(data={'target':target,'step':n,'bubble':index,'fly':fly,'numberCallout':number_callout,'run':st.session_state.tour_run_id},key='douglas_spotlight')
