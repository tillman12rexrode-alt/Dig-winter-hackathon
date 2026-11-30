"""Native Streamlit bubble controls and a small DOM-positioned spotlight."""
from pathlib import Path
from html import escape
import streamlit as st
from content.douglas_script import lines_for_step,PHASES,STEPS,FIND_IT_LINE
from src.tour import state
ROOT=Path(__file__).resolve().parents[2]
NUMBER_TARGETS={3:'market_sma_number',4:'vix_read',5:'market_size_number',9:'method_strength_number',11:'method_points_number'}


def claim_flight(answers,target):
    visited=answers.setdefault('_douglas_flights',[])
    if target not in NUMBER_TARGETS.values() or target in visited or len(visited)>=5:return False
    visited.append(target);return True


TARGETS={1:'method_work',2:'method_work',3:'spy_sma',4:'vix_read',5:'market_label',6:'method_work',7:'sector_scorecard',8:'method_work',9:'method_work',10:'method_work',11:'method_work',12:'method_work',13:'method_work',14:'method_work',15:'method_work',16:'method_work',17:'method_work',18:'method_work',19:'method_work',20:'method_work'}


def render(n,validation):
    helping=n in NUMBER_TARGETS and not st.session_state.tour_answers.get('_douglas_help_seen',False)
    lines=([dict(text=FIND_IT_LINE,pose='idle')] if helping else [])+lines_for_step(n);index=0 if helping else min(st.session_state.get('douglas_bubble',0),len(lines)-1)
    line=lines[index]
    with st.container(key='douglas_controls'):
        st.markdown('<div class="douglas-art '+line['pose']+'">'+(ROOT/'assets/douglas.svg').read_text()+'</div>',unsafe_allow_html=True)
        dots=''.join('<i class="'+('active' if i==STEPS[n-1]['phase'] else '')+'"></i>' for i in range(4))
        st.markdown(f'<div class="douglas-bubble"><div class="douglas-byline">DOUGLAS <span class="douglas-dots">{dots}</span></div><p aria-live="polite">{escape(line["text"])}</p><small>{PHASES[STEPS[n-1]["phase"]].split(" · ")[0]} · {n}/20 · {index+1}/{len(lines)}</small></div>',unsafe_allow_html=True)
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
    target='method_work' if helping else NUMBER_TARGETS.get(n,'notebook_handoff' if n==16 and index<15 else TARGETS[n])
    number_callout=target in NUMBER_TARGETS.values()
    fly=claim_flight(st.session_state.tour_answers,target) if number_callout else False
    state.persist()
    component(data={'target':target,'step':n,'bubble':index,'fly':fly,'numberCallout':number_callout},key='douglas_spotlight')
