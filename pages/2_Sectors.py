"""Price-based cross-sectional sector screen."""
import pandas as pd
import plotly.express as px
import streamlit as st
from src.ui.components import header,footer,chart,source_note
from src.data.prices import get_prices
from src.data.universe import SECTORS,MEMBERS
from src.quant.sector_score import score_sectors
from src.quant.metrics import risk,total_return
header("Sector screener", "Forecasts → performance → valuation / complete evidence before a verdict")
prices,status=get_prices();source_note(status)
if prices.empty: footer();st.stop()
frame=score_sectors(prices)
from datetime import date
from src.tour import state
from src.tour.engine import relative_strength,score_sector,band_table,revisions,valuation,finite
from content.method_steps import BANDS,REVISION_NAMES
from src.tour.panel import edit,field
state.init()
with st.container(key='sector_method'):
    st.subheader('The method / seven measurements')
    st.caption('1–5 points each. Forecast 40% · Performance 40% · Valuation 20%. All seven inputs are required; a partial score is never a final score.')
    sectors=st.session_state.tour_answers.setdefault('sectors',{})
    rows=[]
    for etf,name in SECTORS.items():
        data=sectors.setdefault(etf,{'measurements':{}});m=data.setdefault('measurements',{})
        m.update(relative_strength(prices,etf,state.research_date()))
        if data.get('revision_entries'):m.update(revisions(data['revision_entries'],state.research_date()))
        v=data.get('valuation_inputs',{})
        m['Forward P/E premium (%)']=valuation(v.get('current'),v.get('average'),v.get('source'),v.get('asof'),v.get('definition'),v.get('comparable'),state.research_date())
        score=data['score']=score_sector(m)
        row={'ETF':etf,'Sector':name}
        for measure in BANDS:
            value=m.get(measure,{}).get('value')
            row[measure]=f'{value:.2f}' if finite(value) else 'Estimates required'
            row[measure+' / points']=str(score['scores'].get(measure,'Incomplete'))
        row.update({k.title():f'{score[k]:.2f}' if finite(score[k]) else 'Pending' for k in ['forecast','performance','valuation','final']})
        row['Verdict']=score['verdict'];rows.append(row)
    ordered=['ETF','Sector','Relative strength 1M (pp)','Relative strength 1M (pp) / points','Relative strength 3M (pp)','Relative strength 3M (pp) / points','Performance','Forecast','Valuation','Final','Verdict']
    with st.container(key='sector_scorecard'):
        st.dataframe(pd.DataFrame(rows)[ordered+[c for c in rows[0] if c not in ordered]],hide_index=True,width='stretch')
    selected=state.selected_sector();readings=sectors[selected]['measurements']
    st.caption(selected+' / computed from prices. Performance can be complete while the overall verdict remains Incomplete.')
    columns=st.columns(2)
    for i,name in enumerate(['Relative strength 1M (pp)','Relative strength 3M (pp)']):
        with columns[i]:
            with st.container(key='sector_strength' if i==0 else 'sector_strength_3m'):
                value=readings[name]['value'];points=sectors[selected]['score']['scores'].get(name)
                st.metric(name,f'{value:+.2f} pp' if finite(value) else 'Unavailable')
                st.caption(f'{points} / 5 points' if points else 'Price history required')
    with st.container(key='sector_method_weights'):
        selected=state.selected_sector();score=sectors[selected]['score']
        st.caption(selected+' / group scores — real research')
        cols=st.columns(3)
        cols[0].metric('Forecast / 40%',f"{score['forecast']:.2f} / 5" if finite(score['forecast']) else 'Pending — estimates required')
        with cols[1]:
            with st.container(key='sector_performance_group'):
                st.metric('Performance / 40%',f"{score['performance']:.2f} / 5" if finite(score['performance']) else 'Pending — price history required')
        cols[2].metric('Valuation / 20%',f"{score['valuation']:.2f} / 5" if finite(score['valuation']) else 'Pending — estimates required')
        st.caption('Overall: '+score['verdict']+' · A final score requires all seven measurements.')
    with st.container(key='worked_example_control'):
        sample=st.toggle('Show worked example with sample estimates',value=False,key='sector_sample_example')
    if sample:
        from src.tour.examples import sample_inputs,SAMPLE_VALUES
        st.warning('Worked example only. All seven example inputs, including performance, are SAMPLE. The real scorecard above is unchanged; sample evidence is not saved as research.')
        scenario=st.selectbox('Verdict to study',list(SAMPLE_VALUES),key='sample_verdict')
        m=sample_inputs(scenario,state.research_date())
        examples=pd.DataFrame([{'Measurement':k,'Sample value':v['value'],'Origin':'SAMPLE'} for k,v in m.items()])
        edited=st.data_editor(examples,disabled=['Measurement','Origin'],hide_index=True,width='stretch',key='sample_values_'+scenario)
        for r in edited.to_dict('records'):m[r['Measurement']]['value']=r['Sample value']
        result=score_sector(m)
        st.dataframe(pd.DataFrame([{'Measurement':k,'Value (SAMPLE)':v['value'],'1–5 points':result['scores'].get(k),'Origin':'SAMPLE'} for k,v in m.items()]).style.format(precision=2,na_rep='Incomplete'),hide_index=True,width='stretch')
        st.write(f"Forecast {result['forecast']} × 40% + Performance {result['performance']} × 40% + Valuation {result['valuation']} × 20% = {result['final']}")
        st.write('**'+result['verdict']+' — based on sample estimates, not live data.**')
    with st.expander('Enter sourced estimates / view scoring bands'):
        etf=st.selectbox('Sector evidence',list(SECTORS),format_func=lambda x:f'{x} / {SECTORS[x]}',key='permanent_sector')
        data=sectors[etf]
        st.info('Estimates required. Annual reported results cannot substitute for forecasts. Compare the same fiscal year, with exact 30- and 90-day snapshot dates.')
        defaults=[{'Measurement':n,'Old estimate':None,'Current estimate':None,'Old FY':'','Current FY':'','Old date':'','As-of':'','Source':''} for n in REVISION_NAMES]
        data['revision_entries']=edit(data.get('revision_entries',defaults),'sector_estimates_'+etf)
        v=data.setdefault('valuation_inputs',{})
        for spec in [('current','number','Current forward P/E'),('average','number','Five-year average forward P/E'),('source','text','Valuation source'),('asof','date','Valuation as-of date'),('definition','text','Earnings definition and forecast period')]:field(spec,v,'permanent_'+etf)
        v['comparable']=st.checkbox('Same earnings definition and monthly five-year observations',value=v.get('comparable',False),key='sector_comparable_'+etf)
        if st.button('Save sector evidence',key='sector_save'):
            state.persist();st.rerun()
        st.dataframe(pd.DataFrame(band_table()),hide_index=True,width='stretch')
with st.expander('Separate price-behaviour ranking'):
    st.caption('Momentum 43.75% · relative strength 31.25% · volatility penalty 25%. Original weights redistributed after removing breadth. Breadth unavailable: the demo member sets are too small to measure a sector. This is not the method score.')
    st.dataframe(frame[['Rank','Sector','Composite','Momentum_z','Relative_strength_z','Volatility_z']].style.format(precision=2,na_rep='Unavailable — insufficient history'),width='stretch')
left,right=st.columns([1,1.7])
with left: chart(px.bar(frame.reset_index(),x='Composite',y='Sector',orientation='h',color='Composite',color_continuous_scale=['#f97066','#f2f4f7','#465fff']),"Separate price-behaviour composite")
with right:
    data=prices[list(SECTORS)].tail(253);chart(px.line(data/data.iloc[0]*100),"Sector performance / rebased to 100")
st.subheader("Inside the sector")
st.caption("Beta uses up to 252 aligned daily returns versus SPY. A negative observed beta is retained, never changed to fit an expected sign.")
from src.tour.state import selected_sector
requested=selected_sector() if st.session_state.get('tour_active') else frame.index[0]
sector=st.selectbox('Sector',list(frame.index),index=list(frame.index).index(requested),format_func=lambda s:f'{s} / {SECTORS[s]}',key='sector_members_'+requested)
rows=[]
for ticker in MEMBERS[sector]:
    rr=risk(prices[ticker],prices.SPY)
    rows.append({'Ticker':ticker,'Adjusted close ($)':prices[ticker].iloc[-1],'3M return (%)':total_return(prices[ticker],63)*100,'1Y return (%)':total_return(prices[ticker],252)*100,'Volatility (%)':rr['volatility']*100,'Beta':rr['beta']})
st.dataframe(pd.DataFrame(rows).style.format(precision=2,na_rep="Unavailable — insufficient history"),hide_index=True,width='stretch')
st.caption("Click a column heading to sort. Rankings describe historical price behaviour; investigate business fundamentals and catalysts separately.")
footer()
