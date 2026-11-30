"""Dated FRED macro observations and Treasury curve comparison."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from src.data.fred import get_fred,SERIES
from src.ui.components import header,footer,chart
header('Macro dashboard','Rates, inflation and risk / sourced from the Federal Reserve Bank of St. Louis')
from src.ui.market import market_panel
from src.tour.state import research_date
market_panel(research_date())
data={s:get_fred(s) for s in SERIES}
st.caption('Cached observations load instantly. Refresh from Home when connected. Each series has its own release date.')
cols=st.columns(4)
for col,s in zip(cols,['DGS3MO','T10Y2Y','UNRATE','VIXCLS']):
    series,status=data[s]
    col.metric(SERIES[s],f'{series.iloc[-1]:.2f}' if len(series) else 'Unavailable — '+s+' source missing',help=status)
    col.caption(f'{s} / {series.index[-1].date()}' if len(series) else status)
spread=data['T10Y2Y'][0]
if len(spread):
    (st.warning if spread.iloc[-1]<0 else st.info)(f"{'Inverted' if spread.iloc[-1]<0 else 'Not inverted'} at latest observation: 10Y−2Y = {spread.iloc[-1]:.2f} percentage points ({spread.index[-1].date()}). This is an observation, not a forecast.")
left,right=st.columns(2)
with left:
    curve=pd.concat([data[s][0] for s in ['DGS3MO','DGS2','DGS10']],axis=1).dropna()
    if not curve.empty:
        latest=curve.iloc[-1];previous=curve.loc[:curve.index[-1]-pd.DateOffset(years=1)]
        fig=go.Figure(go.Scatter(x=[.25,2,10],y=latest,mode='lines+markers',name=str(curve.index[-1].date())))
        if not previous.empty: fig.add_scatter(x=[.25,2,10],y=previous.iloc[-1],mode='lines+markers',name=str(previous.index[-1].date()))
        fig.update_xaxes(title='Maturity (years)',tickvals=[.25,2,10]);fig.update_yaxes(title='Yield (%)');chart(fig,'Treasury curve / latest vs one year earlier')
        st.caption('DGS3MO · DGS2 · DGS10 / common observation dates; three maturities only.')
with right:
    if len(spread): chart(px.line(spread),f'T10Y2Y / through {spread.index[-1].date()}')
for col,s in zip(st.columns(3),['CPIAUCSL','UNRATE','VIXCLS']):
    with col:
        series,status=data[s]
        if len(series):
            plotted=series.pct_change(12)*100 if s=='CPIAUCSL' else series
            chart(px.line(plotted.tail(60 if s!='VIXCLS' else 252)),f'{s} / {series.index[-1].date()}')
            st.caption('CPI year-over-year (%) = index / index 12 months ago − 1.' if s=='CPIAUCSL' else SERIES[s])
        st.caption(status)
gdp=data.get('GDPC1',(pd.Series(dtype=float),'Unavailable'))[0]
if len(gdp):
    st.subheader('Real economic growth')
    growth=((gdp/gdp.shift(1))**4-1)*100
    fig=px.bar(x=growth.tail(16).index,y=growth.tail(16).values,labels={'x':'Quarter','y':'Quarter-on-quarter annualised growth (%)'})
    chart(fig,f'GDPC1 / through {gdp.index[-1].date()}')
    st.caption('FRED real GDP, quarterly; growth = (current quarter / prior quarter)^4 − 1. Release calendars and consensus forecasts are not included.')
footer()
