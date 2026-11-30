"""Editable paper portfolio and transparent group rule checks."""
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from src.ui.components import header,footer,chart,source_note
from src.data.prices import get_prices
from src.data.sec import get_fundamentals
from src.data.fred import risk_free
from src.data.universe import STOCKS,SECTORS
from src.quant.fundamentals import stock_metrics
from src.quant.portfolio import validate_holdings,compliance
header('Portfolio & rules','A paper allocation workspace / check concentration before a pitch')
prices,status=get_prices();source_note(status)
if prices.empty: footer();st.stop()
st.caption('Weights are percentages of total portfolio value. Unallocated weight remains cash. Edits apply to this browser session only; no trades are placed.')
if 'holdings' not in st.session_state: st.session_state.holdings=pd.DataFrame({'ticker':['AAPL','JPM','XOM','JNJ'],'weight':[20.,20.,20.,20.]})
h=st.data_editor(st.session_state.holdings,num_rows='dynamic',hide_index=True,width='stretch',column_config={'ticker':st.column_config.SelectboxColumn('Ticker',options=list(STOCKS),required=True),'weight':st.column_config.NumberColumn('Weight (%)',min_value=0.,max_value=100.,required=True)},key='holdings_editor')
try: holdings=validate_holdings(h)
except ValueError as e: st.error(str(e));footer();st.stop()
if holdings.empty: st.info('All cash. Add a positive stock weight to inspect risk.');footer();st.stop()
weights=holdings.set_index('ticker').weight/100
returns=prices[weights.index].pct_change(fill_method=None).dropna().tail(252)
cov=returns.cov()*252
vol=float(np.sqrt(weights.to_numpy()@cov.to_numpy()@weights.to_numpy()))
facts,_=get_fundamentals();rf,_=risk_free()
metrics={t:stock_metrics(t,prices,facts,rf) for t in weights.index}
beta=sum(weights[t]*metrics[t]['Beta'] for t in weights.index)
cash=100-holdings.weight.sum()
c=st.columns(3);c[0].metric('Portfolio beta',f'{beta:.2f}');c[1].metric('Annual volatility',f'{vol*100:.2f}%');c[2].metric('Cash weight',f'{cash:.1f}%')
st.caption('252 daily adjusted returns; covariance-based volatility assumes constant weights, with cash beta and volatility set to zero. Historical estimates are not loss limits.')
st.subheader('DIG rules check')
checks=compliance(holdings,{t:m['Market cap proxy ($B)'] for t,m in metrics.items()})
for col,(rule,result) in zip(st.columns(4),checks.items()):
    with col:
        if result=='PASS': st.success('✓ '+rule)
        elif result=='FAIL': st.error('✕ '+rule)
        else: st.warning('? '+rule)
st.caption('Capitalization uses price × dated SEC shares. Verify current capitalization before a real rule decision. Unknown coverage never produces a green badge. These badges cover the four demo checks only.')
left,right=st.columns(2)
with left:
    sectors=holdings.assign(sector=holdings.ticker.map(lambda t:SECTORS[STOCKS[t]])).groupby('sector').weight.sum()
    if cash>0: sectors.loc['Cash']=cash
    chart(px.pie(names=sectors.index,values=sectors.values,hole=.65),'Sector exposure')
with right:
    chart(px.imshow(returns.corr(),zmin=-1,zmax=1,color_continuous_scale='RdBu',text_auto='.2f'), 'Holdings correlation / 1Y')
footer()
