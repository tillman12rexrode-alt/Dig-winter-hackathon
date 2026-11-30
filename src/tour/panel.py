"""A native coach card on each real research page, with automatic local drafts."""
from datetime import date,timedelta
import json
import math
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from content.method_steps import STEPS,PHASES,DISCLAIMER,ESTIMATES,REVISION_NAMES,BANDS,BUSINESS_TYPES,UNSUITABLE,NOTES
from src.tour import state
from src.tour.engine import figure,finite,market_snapshot,relative_strength,revisions,valuation,score_sector,band_table,requirements,screen_checks,catalyst_check,valid_source
from src.data.prices import get_prices
from src.data.fred import get_fred
from src.data.universe import SECTORS,STOCKS


def clean(obj):
    if isinstance(obj,dict): return {str(k):clean(v) for k,v in obj.items()}
    if isinstance(obj,(list,tuple)): return [clean(v) for v in obj]
    if isinstance(obj,(date,pd.Timestamp)): return str(obj)[:10]
    if isinstance(obj,(np.floating,float)): return float(obj) if math.isfinite(obj) else None
    if isinstance(obj,np.integer): return int(obj)
    return obj


def edit(rows,key,columns=None,dynamic=False):
    frame=pd.DataFrame(rows,columns=columns)
    config={c:st.column_config.NumberColumn(step=.1) for c in frame if c in ['Old estimate','Current estimate','Value','NTM revenue growth (%)','Forward P/E','Market cap ($B)']}
    result=st.data_editor(frame,hide_index=True,width='stretch',num_rows='dynamic' if dynamic else 'fixed',key=key,column_config=config)
    return clean(result.to_dict('records'))


def field(spec,answer,n):
    key,kind,label,*options=spec;widget=f'tour_{n}_{key}';value=answer.get(key)
    if kind=='date':
        default=date.fromisoformat(value) if value else date.today()+timedelta(days=90 if key=='sale_date' else 1 if key=='purchase_date' else 0)
        answer[key]=str(st.date_input(label,value=default,key=widget))
    elif kind=='number':
        args={'min_value':options[0],'max_value':options[1]} if len(options)>1 else {}
        answer[key]=st.number_input(label,value=float(value) if finite(value) else None,key=widget,**args)
    elif kind=='select':
        choices=options[0];answer[key]=st.selectbox(label,choices,index=choices.index(value) if value in choices else 0,key=widget)
    else: answer[key]=st.text_input(label,value=value or '',key=widget)


def sector_data(n):
    choice=st.selectbox('Research sector',list(SECTORS),index=list(SECTORS).index(state.selected_sector()),format_func=lambda s:f'{s} · {SECTORS[s]}',key=f'tour_sector_{n}')
    state.answers(n)['sector']=choice
    state.answers(7)['sector']=choice
    return choice,st.session_state.tour_answers.setdefault('sectors',{}).setdefault(choice,{'measurements':{}})


def portfolio_review(answer):
    from src.quant.portfolio import compliance
    from src.ui.research import load_research
    _,_,table,_=load_research()
    holdings=st.session_state.get('holdings',pd.DataFrame({'ticker':['AAPL','JPM','XOM','JNJ'],'weight':[20.,20.,20.,20.]}))
    checks=compliance(holdings,table['Market cap proxy ($B)'].to_dict())
    cash=100-float(holdings.weight.sum());reserve=answer.get('cash_reserve')
    checks['Cash reserve']='Incomplete — enter required cash reserve' if not finite(reserve) else 'PASS' if cash>=reserve else 'FAIL'
    st.dataframe(pd.DataFrame({'Check':checks.keys(),'Result':checks.values()}),hide_index=True,width='stretch')
    st.caption(f'Cash: {cash:g}% · Source: current local allocation, reviewed {state.research_date()}')
    answer.update(checks=checks,holdings=holdings.to_dict('records'),cash=figure(cash,'Current local allocation',state.research_date()))


def sector_work(n,answer):
    sector,data=sector_data(n);m=data.setdefault('measurements',{})
    if n==8:
        st.info(ESTIMATES)
        defaults=[{'Measurement':name,'Old estimate':None,'Current estimate':None,'Old FY':'','Current FY':'','Old date':'','As-of':'','Source':''} for name in REVISION_NAMES]
        data['revision_entries']=edit(data.get('revision_entries',defaults),'tour_revisions_'+sector)
        m.update(revisions(data['revision_entries'],state.research_date()))
        st.dataframe(pd.DataFrame([{'Measurement':name,'Revision (%)':v['value'],'Dollar change':v['dollar_change'],'Status':v['percentage_status']} for name,v in revisions(data['revision_entries'],state.research_date()).items()] ).style.format(precision=2,na_rep='Unavailable — evidence required'),hide_index=True,width='stretch')
    if n in [7,9,11,12]:
        prices,_=get_prices();m.update(relative_strength(prices,sector,state.research_date()))
    if n==9:
        with st.container(key='method_strength_number'):
            reading=m.get('Relative strength 1M (pp)',{})
            st.metric('1M sector return minus SPY',f"{reading['value']:+.2f} pp" if finite(reading.get('value')) else 'Unavailable — aligned price history required')
            st.caption(reading.get('period','')+' · '+reading.get('source',''))
        st.dataframe(pd.DataFrame([{'Measurement':name,**value} for name,value in m.items() if name.startswith('Relative strength')] ).style.format(precision=2,na_rep='Unavailable — evidence required'),hide_index=True,width='stretch')
    if n==10:
        st.info(ESTIMATES)
        v=data.setdefault('valuation_inputs',{})
        for spec in [('current','number','Current forward P/E'),('average','number','Five-year average forward P/E'),('source','text','Valuation source'),('asof','date','Valuation as-of date'),('definition','text','Earnings definition and forecast period')]:field(spec,v,'valuation_'+sector)
        v['comparable']=st.checkbox('Same earnings definition; five-year average uses monthly observations',value=v.get('comparable',False),key='tour_val_same_'+sector)
        m['Forward P/E premium (%)']=valuation(v.get('current'),v.get('average'),v.get('source'),v.get('asof'),v.get('definition'),v['comparable'],state.research_date())
        st.write('Forward P/E premium: '+(f'{m["Forward P/E premium (%)"]["value"]:.2f}%' if finite(m['Forward P/E premium (%)']['value']) else 'Incomplete'))
    for reading in m.values():
        if reading.get('as_of','')>state.research_date():reading['value']=None
    data['score']=score_sector(m)
    if n in [11,12]:
        st.dataframe(pd.DataFrame([{'Measurement':name,'Value':m.get(name,{}).get('value') if finite(m.get(name,{}).get('value')) else 'Estimates required','Points':data['score']['scores'].get(name,'Incomplete'),'As-of':m.get(name,{}).get('as_of','')} for name in BANDS] ).style.format(precision=2,na_rep='Unavailable — evidence required'),hide_index=True,width='stretch')
        st.write('Method verdict: **'+data['score']['verdict']+'**')
        if n==11:
            with st.container(key='method_points_number'):
                st.metric('Relative strength 1M / points',str(data['score']['scores'].get('Relative strength 1M (pp)','Incomplete'))+' / 5')
                st.caption('One measurement only. The final score still requires all seven inputs.')
            answer['score']=data['score']
            st.dataframe(pd.DataFrame(band_table()),hide_index=True,width='stretch')
            if data['score']['final'] is not None:st.json({k:v for k,v in data['score'].items() if k!='scores'})
            else: st.info(NOTES['no_score'])
        if n==12:
            sectors=st.session_state.tour_answers.get('sectors',{})
            prices,_=get_prices()
            for etf,values in sectors.items():
                values.setdefault('measurements',{}).update(relative_strength(prices,etf,state.research_date()))
                values['score']=score_sector(values.get('measurements',{}))
            st.dataframe(pd.DataFrame([{'ETF':k,'Verdict':v['score']['verdict'],'Final score':v['score']['final']} for k,v in sectors.items()] ).style.format(precision=2,na_rep='Unavailable — evidence required'),hide_index=True,width='stretch')
            qualifying=[k for k,v in sectors.items() if v['score']['verdict']=='Advance']
            answer['selected']=st.multiselect('Qualifying sectors to advance (zero is valid)',qualifying,default=[s for s in answer.get('selected',[]) if s in qualifying],max_selections=2,key='tour_selected_sectors')
            answer['rejected']=[k for k in sectors if k not in answer['selected']]
            old={r['ETF']:r for r in answer.get('sector_decisions',[])}
            answer['sector_decisions']=edit([old.get(k,{'ETF':k,'Decision':'Advance' if k in answer['selected'] else 'Pass / research further','Reason':'Required estimate inputs missing' if v['score']['verdict']=='Incomplete' else v['score']['verdict'],'Source':'Method evidence and user judgement','As-of':state.research_date()}) for k,v in sectors.items()],'tour_sector_decisions')
            if answer.get('sector_catalyst') or answer.get('sector_catalyst_date'):
                answer['catalyst_timing']=catalyst_check(answer.get('sector_catalyst_date',''),state.answers(2).get('purchase_date',''),state.answers(2).get('sale_date',''))
                st.write(answer['catalyst_timing'])
            data['catalyst']={k:v for k,v in answer.items() if k.startswith('sector_catalyst') or k=='catalyst_timing'}
            data['main_risk']=answer.get('sector_risk','')


def candidate_work(n,answer):
    from src.ui.research import load_research
    _,_,table,_=load_research()
    ticker=st.selectbox('Candidate for manual checks',list(STOCKS),index=list(STOCKS).index(state.answers(13).get('ticker','AAPL')),key=f'tour_candidate_{n}')
    state.answers(13)['ticker']=ticker
    companies=st.session_state.tour_answers.setdefault('companies',{});data=companies.setdefault(ticker,{})
    default_type='Banks and insurers' if ticker in ['JPM','BAC','GS','UNH'] else 'REITs' if STOCKS[ticker]=='XLRE' else BUSINESS_TYPES[0]
    business=st.selectbox('Business measurement framework',BUSINESS_TYPES,index=BUSINESS_TYPES.index(data.get('business_type',default_type)),key=f'tour_business_{n}_{ticker}')
    data['business_type']=business
    label=state.answers(5).get('label','Yellow');req=requirements(label)
    if n in [13,14]:
        st.info(ESTIMATES)
        st.caption(NOTES['proxy_checks'])
        st.dataframe(table.loc[[ticker],['Price ($)','Market cap proxy ($B)','Beta']],width='stretch')
        existing={r['Measurement']:r for r in data.get('manual',[])}
        rows=[existing.get(name,{'Measurement':name,'Value':None,'Period':'','Source':'','As-of':''}) for name in req]
        data['manual']=edit(rows,'tour_manual_'+ticker+'_'+label)
        if n==14:st.write('Applied market label: **'+label+'**')
        checks=screen_checks(data['manual'],label,business,state.research_date());data['checks']=checks
        st.dataframe(pd.DataFrame(checks).style.format(precision=2,na_rep="Unavailable — evidence required"),hide_index=True,width='stretch')
        exception=st.checkbox('Record an explicit filter exception',value=data.get('exception_requested',False),key=f'tour_exception_{n}_{ticker}')
        data['exception_requested']=exception
        if exception:data['exception_reason']=st.text_input('Required exception reason',value=data.get('exception_reason',''),key=f'tour_exception_reason_{n}_{ticker}')
        data['verdict']='Incomplete' if label=='Incomplete' else 'Specialist review required' if business!=BUSINESS_TYPES[0] else 'Incomplete' if any(c['Status']=='Incomplete' for c in checks) else 'Fails starting rules' if any(c['Status']=='Fail' for c in checks) else 'Passes recorded filters'
        st.write('Candidate status: **'+data['verdict']+'**')
    if n==15:st.info(NOTES['specialist'])
    if n==16:
        selected=state.answers(12).get('selected',[])
        eligible=[t for t in STOCKS if not selected or STOCKS[t] in selected]
        answer['finalists']=st.multiselect('Research finalists (zero to three)',eligible,default=[t for t in answer.get('finalists',[]) if t in eligible],max_selections=3,key='tour_finalists')
        if not selected:st.warning(NOTES['no_sector'])
        reviewed=list(dict.fromkeys([*companies,*answer['finalists']]))
        decisions={r['Ticker']:r for r in answer.get('candidate_decisions',[])}
        if reviewed:
            answer['candidate_decisions']=edit([decisions.get(t,{'Ticker':t,'Decision':'Finalist' if t in answer['finalists'] else 'Pass / research further','Reason':companies.get(t,{}).get('verdict','Needs further evidence'),'Source':'User research judgement','As-of':state.research_date()}) for t in reviewed],'tour_candidate_decisions')
        defaults=[]
        for t in answer['finalists']:
            if not any(e.get('Ticker')==t for e in answer.get('events',[])): defaults.append({'Ticker':t,'Event':'','Date':'','Source':'','As-of':'','Status':'Estimated','Possible benefit':'','Downside':''})
        rows=edit(answer.get('events',[])+defaults,'tour_events',columns=['Ticker','Event','Date','Source','As-of','Status','Possible benefit','Downside'],dynamic=True)
        for r in rows:
            r['Timing']=catalyst_check(r.get('Date',''),state.answers(2).get('purchase_date',''),state.answers(2).get('sale_date',''))
            r['Verified']=bool(valid_source({'Source':r.get('Source'),'As-of':r.get('As-of'),'Period':'Event'}) and r.get('As-of','')<=state.research_date() and r.get('Status')=='Confirmed' and r.get('Event') and r['Timing']!='Dates required')
        answer['events']=rows
        if rows:st.dataframe(pd.DataFrame(rows).style.format(precision=2,na_rep="Unavailable — evidence required"),hide_index=True,width='stretch')


def growth_inputs(answer):
    finalists=state.answers(16).get('finalists',[])
    if not finalists:st.info(NOTES['no_finalists']);return
    st.info(ESTIMATES)
    existing={r['Ticker']:r for r in answer.get('scatter',[])}
    answer['scatter']=edit([existing.get(t,{'Ticker':t,'NTM revenue growth (%)':None,'Forward P/E':None,'Market cap ($B)':None,'Period':'','Source':'','As-of':''}) for t in finalists],'tour_scatter')
    answer['examine_first']=st.selectbox('Examine first',finalists,index=finalists.index(answer.get('examine_first')) if answer.get('examine_first') in finalists else 0,key='tour_examine_first')


def summary_markdown(answers):
    def cell(value):
        if value is None:return 'Incomplete'
        if isinstance(value,float):return f'{value:,.2f}'
        return str(value).replace('|','\\|').replace('\n',' ')
    lines=['# Research method summary','',DISCLAIMER,'','**Status:** Recorded research only. Price is not built. Missing evidence remains Incomplete.','', '## Research plan','']
    for key,value in answers.get('2',{}).items():lines.append(f'- {key.replace("_"," ").title()}: {cell(value)}')
    market=answers.get('5',{})
    lines.extend(['','## Market','',f'- Label: {cell(market.get("label"))}',f'- Normal position size multiplier: {cell(market.get("multiplier"))}', '', '| Measurement | Value | Source | As of |','|---|---:|---|---|'])
    for key in ['close','sma','vix']:
        f=market.get(key) or {};lines.append('| '+' | '.join(cell(x) for x in [key,f.get('value'),f.get('source'),f.get('as_of')])+' |')
    exposure=answers.get('6',{})
    lines.extend(['',f'Exposure review: {cell(exposure.get("exposure_decision"))}',f'Exposure note: {cell(exposure.get("exposure_note"))}','','## Sector evidence',''])
    for etf,data in answers.get('sectors',{}).items():
        score=data.get('score',{})
        lines.extend([f'### {etf}',f'Verdict: **{cell(score.get("verdict"))}** · Final score: {cell(score.get("final"))}','','| Measurement | Value | Source | As of | Period |','|---|---:|---|---|---|'])
        for name,f in data.get('measurements',{}).items():lines.append('| '+' | '.join(cell(x) for x in [name,f.get('value'),f.get('source'),f.get('as_of'),f.get('period')])+' |')
    decision=answers.get('12',{})
    lines.extend(['',f'Sectors selected: {cell(", ".join(decision.get("selected",[])) or "None")}',f'Reasons: {cell(decision.get("sector_reason"))}','','## Company research',''])
    for key,value in answers.get('16',{}).items():
        if key!='events':lines.append(f'- {key.replace("_"," ").title()}: {cell(", ".join(map(str,value)) if isinstance(value,list) else value)}')
    for event in answers.get('16',{}).get('events',[]):
        if not any(event.get(k) for k in ['Event','Date','Source']):continue
        lines.extend(['',f'Event: {cell(event.get("Ticker"))} · {cell(event.get("Event"))} · {cell(event.get("Date"))}',f'Source: {cell(event.get("Source"))} · As of: {cell(event.get("As-of"))} · {cell(event.get("Status"))}',f'Timing: {cell(event.get("Timing"))}'])
    assessment=answers.get('19',{})
    lines.extend(['','## Finalist assessment','',cell(assessment.get('assessment')),'',f'Claim type: {cell(assessment.get("claim_kind"))} · Source: {cell(assessment.get("estimate_source"))} · As of: {cell(assessment.get("estimate_asof"))}','','## Price — not built','', 'An entry price has not been established. Completing this walkthrough is not a recommendation.','','<details><summary>Full recorded inputs, filters, scores and source details</summary>','','```json',json.dumps(answers,indent=2,ensure_ascii=False),'```','','</details>',''])
    return '\n'.join(lines)


def summary_view():
    a=st.session_state.tour_answers
    dates=a.get('2',{});market=a.get('5',{})
    st.write('Research / purchase / sale:',dates.get('research_date','Not recorded'),'/',dates.get('purchase_date','Not recorded'),'/',dates.get('sale_date','Not recorded'))
    st.write('Market label:',market.get('label','Incomplete'),'· Normal size multiplier:',market.get('multiplier','Incomplete'))
    st.write('Sectors selected:',', '.join(a.get('12',{}).get('selected',[])) or 'None')
    st.write('Finalists:',', '.join(a.get('16',{}).get('finalists',[])) or 'None')
    st.write('Company assessment:',a.get('19',{}).get('assessment','Not recorded'))
    st.download_button('Download summary',summary_markdown(a),file_name='DIG-method-summary.md',mime='text/markdown',key='tour_summary')
    with st.expander('All recorded answers and source stamps'):st.json(a)
    with st.container(border=True):
        st.subheader('Phase 4: Price — coming soon')
        st.write(NOTES['price_unbuilt'])


def validation(n,a):
    if n==2:
        if not (a.get('research_date','')<=a.get('purchase_date','')<=a.get('sale_date','')):return 'Dates must run from research to purchase to sale.'
    if n in [3,4,5] and not a.get('confirmed'):return 'Confirm the observation to continue.'
    if n==6 and (a.get('exposure_decision')=='Not reviewed' or a.get('cash_reserve') is None or not a.get('exposure_note','').strip()):return 'Record Confirmed or Blocked, the required cash reserve, and an exposure note before continuing.'
    if n==12 and not a.get('sector_reason','').strip():return 'Record why sectors advance, remain incomplete, or are passed over.'
    if n==19 and not a.get('assessment','').strip():return 'Record a short assessment, including missing evidence.'
    if n in [13,14]:
        d=st.session_state.tour_answers.get('companies',{}).get(state.answers(13).get('ticker'),{})
        if d.get('exception_requested') and not d.get('exception_reason','').strip():return 'Type the reason for the exception before continuing.'
    return None


def render_tour_panel(current_page):
    state.init()
    if not st.session_state.tour_active:return
    n=st.session_state.tour_step;step=STEPS[n-1]
    if current_page!=step['page']:return
    a=state.answers(n)
    with st.container(border=True,key='method_work'):
        st.caption(PHASES[step['phase']]+f' · Step {n} of 20')
        st.subheader(step['title'] if n!=2 else 'Market first')
        if n in [1,2]:
            st.markdown('**Market → Sector → Stock → Price**')
            st.caption('One research decision at a time. Douglas will show you where to look.')
        if n==16:
            with st.container(key='notebook_handoff'):
                st.markdown('**Your research notebook**')
                plan=state.answers(2)
                st.write('Research: '+plan['research_date']+' · Purchase: '+plan['purchase_date']+' · Sale: '+plan['sale_date'])
                st.caption('Dates, evidence, chosen ideas and rejected ideas are recorded with sources and timestamps.')
                st.markdown('<a href="/Notebook" target="_self">Open research notebook →</a>',unsafe_allow_html=True)
        if n!=2:
            for spec in step['record_spec']:field(spec,a,n)
        if n in [3,4,5]:
            prices,_=get_prices();vix,_=get_fred('VIXCLS');snap=market_snapshot(prices,vix,state.research_date())
            if n==3:a.update(close=figure(snap['close'],'Yahoo adjusted closes',snap['as_of']),sma=figure(snap['sma'],'Yahoo / 200-day average',snap['as_of']),trend=snap['trend'])
            if n==4:a['vix']=figure(snap['vix'],'FRED VIXCLS',snap['vix_as_of'])
            if n==5:a.update(snapshot=snap,label=snap['label'],multiplier=snap['multiplier'],close=figure(snap['close'],'Yahoo adjusted closes',snap['as_of']),sma=figure(snap['sma'],'Yahoo / 200-day average',snap['as_of']),vix=figure(snap['vix'],'FRED VIXCLS',snap['vix_as_of']))
            a['confirmed']=st.checkbox('I confirm this observation' if n!=5 else 'I confirm the label and size adjustment',value=a.get('confirmed',False),key=f'tour_confirm_{n}')
        if n==6:portfolio_review(a)
        if n in [7,8,9,10,11,12]:sector_work(n,a)
        if n==16:
            with st.expander('Research notebook / edit the holding window',expanded=st.session_state.get('douglas_bubble',0)>=14):
                from src.ui.notebook import date_editor
                date_editor('handoff')
        if n in [13,14,15,16]:candidate_work(n,a)
        if n==17:growth_inputs(a)
        if n==18:
            from src.data.sec import get_fundamentals
            facts,_=get_fundamentals();ticker=state.answers(17).get('examine_first',state.answers(13).get('ticker','AAPL'))
            st.caption('Annual actuals / '+ticker+' · Compare period ends and filing dates. These are not forecasts.')
            if not facts.empty:st.dataframe(facts.loc[facts.ticker==ticker,['metric','value','period','filed','tag']],hide_index=True,width='stretch')
            else:st.info('Unavailable — SEC filing observations are missing.')
        if n==19:
            from src.ui.research import load_research
            _,_,table,_=load_research();ticker=state.answers(17).get('examine_first',state.answers(13).get('ticker','AAPL'))
            st.info(ESTIMATES)
            st.dataframe(table.loc[[ticker],['Revenue growth (%)','EPS growth (%)']].style.format(precision=2,na_rep='Unavailable — filing history'),width='stretch')
            st.caption(NOTES['annual_substitute'])
            a['figures']={name:figure(a.get(name),a.get('estimate_source',''),a.get('estimate_asof',''),a.get('claim_kind',''),a.get('estimate_period','')) for name in ['ntm_revenue_growth','ntm_eps_growth']}
            a['status']='Recorded analyst estimate' if all(finite(a.get(k)) for k in ['ntm_revenue_growth','ntm_eps_growth']) and a.get('estimate_source') and a.get('estimate_period') and a.get('claim_kind')=='Analyst estimate' and a.get('eps_profitable')=='Yes' and a.get('estimate_asof','')<=state.research_date() else 'Incomplete / claim type requires review'
            st.write(a['status'])
        if n==20:summary_view()
        st.session_state.tour_answers=clean(st.session_state.tour_answers)
        try:state.persist()
        except ValueError as e:st.error(str(e))
    from src.ui.douglas import render
    render(n,validation)


def render_method_chart():
    state.init();rows=state.answers(17).get('scatter',[])
    if not rows:return
    from src.ui.components import chart
    with st.container(border=True):
        st.subheader('Guided comparison · forward estimates')
        valid=[r for r in rows if valid_source(r) and r['As-of']<=state.research_date() and all(finite(r.get(k)) for k in ['NTM revenue growth (%)','Forward P/E','Market cap ($B)']) and r['Forward P/E']>0 and r['Market cap ($B)']>0]
        if not valid:st.info(NOTES['chart_missing']);return
        frame=pd.DataFrame(valid)
        if frame.Period.nunique()>1:
            st.warning(NOTES['chart_period']);return
        fig=px.scatter(frame,x='NTM revenue growth (%)',y='Forward P/E',size='Market cap ($B)',hover_name='Ticker',hover_data=['Period','Source','As-of'])
        if len(frame)>=3 and frame['NTM revenue growth (%)'].nunique()>1:
            x=frame['NTM revenue growth (%)'];m,b=np.polyfit(x,frame['Forward P/E'],1)
            fig.add_scatter(x=[x.min(),x.max()],y=[m*x.min()+b,m*x.max()+b],mode='lines',name='Sample fitted line')
        chart(fig)
        st.caption(NOTES['chart_caveat'])


def screener_framework(table):
    """Mask unsuitable measurements and expose only available method filters."""
    state.init();active=st.session_state.tour_active and 13<=st.session_state.tour_step<=16
    if not active:return table,[],None
    ticker=state.answers(13).get('ticker','AAPL');data=st.session_state.tour_answers.get('companies',{}).get(ticker,{})
    business=data.get('business_type',BUSINESS_TYPES[0]);bad=UNSUITABLE[business]
    result=table.copy()
    if business=='Banks and insurers':result=result.loc[result.index.intersection(['JPM','BAC','GS','UNH'])]
    elif business=='REITs':result=result.loc[[t for t in result.index if STOCKS[t]=='XLRE']]
    elif business=='Pre-profit biotech':result=result.iloc[0:0]
    else:result=result.drop(index=[t for t in result.index if t in ['JPM','BAC','GS','UNH'] or STOCKS[t]=='XLRE'])
    for name in bad:
        if name in result:result[name]=np.nan
    rules=[{'Metric':'Market cap proxy ($B)','Operator':'>','Value':2.},{'Metric':'Price ($)','Operator':'>=','Value':5.}]
    if state.answers(5).get('label')=='Red':rules.append({'Metric':'Beta','Operator':'<','Value':.8})
    return result,bad,rules


def render_saved_records():
    state.init()
    if not st.session_state.tour_has_draft:return
    from src.tour.records import read_records,research_runs
    with st.expander('Saved method records'):
        try:
            runs=research_runs();by_id={r['run_id']:r for r in runs}
            run_id=st.selectbox('Research run',list(by_id),format_func=lambda r:by_id[r]['updated'][:16]+' · '+by_id[r]['answers'].get('2',{}).get('research_date','No research date')+' · '+('Completed' if by_id[r]['completed'] else 'Draft'))
            records=read_records(run_id)
            names={'rotation_log':'Rotation log','sector_heat_list':'Sector heat list','watchlist_backlog':'Watchlist and backlog','catalyst_calendar':'Catalyst calendar'}
            for table,name in names.items():
                st.markdown('**'+name+'**')
                if records[table]:st.json(records[table])
                else:st.caption('No entries saved yet.')
            st.download_button('Download saved method summary',summary_markdown(by_id[run_id]['answers']),file_name='DIG-method-summary.md',mime='text/markdown',key='saved_method_summary')
        except ValueError as e:st.error(str(e))
