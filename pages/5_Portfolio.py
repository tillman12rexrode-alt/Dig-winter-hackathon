"""Saved paper allocations, historical illustrations and allocation rule checks."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from src.ui.components import header,footer,chart,source_note
from src.ui.research import workspace_items,csv_download
from src.data.workspace import save_item
from src.data.prices import get_prices
from src.data.sec import get_fundamentals
from src.data.fred import risk_free
from src.data.universe import STOCKS,SECTORS
from src.quant.fundamentals import stock_metrics
from src.quant.portfolio import validate_holdings,compliance,portfolio_history
header('Portfolio & rules','Save a paper allocation, compare its history and inspect concentration.')
prices,status=get_prices();source_note(status)
if prices.empty: footer();st.stop()
saved=workspace_items('portfolio')
selection=st.selectbox('Saved allocation',['Working allocation',*saved])
default=pd.DataFrame({'ticker':['AAPL','JPM','XOM','JNJ'],'weight':[20.,20.,20.,20.]})
start=pd.DataFrame(saved[selection]['holdings'],columns=['ticker','weight']) if selection in saved else st.session_state.get('holdings',default)
st.caption('Target weights are percentages of total value. The remainder is cash. Save an allocation to keep it after a restart; no brokerage account is connected.')
with st.container(key='allocation_table'):
    h=st.data_editor(start,num_rows='dynamic',hide_index=True,width='stretch',column_config={'ticker':st.column_config.SelectboxColumn('Ticker',options=list(STOCKS),required=True),'weight':st.column_config.NumberColumn('Weight (%)',min_value=0.,max_value=100.,required=True)},key='holdings_editor_'+selection)
try: holdings=validate_holdings(h)
except ValueError as e: st.error(str(e));footer();st.stop()
st.session_state.holdings=holdings
name=st.text_input('Allocation name',value=selection if selection in saved else '')
a,b=st.columns([1,3])
with a:
    if st.button('Save allocation',type='primary'):
        try: save_item('portfolio',name,{'holdings':holdings.to_dict('records')});st.success('Allocation saved locally.')
        except ValueError as e: st.error(str(e))
with b: csv_download(holdings,'dig-portfolio-allocation','holdings_csv')
weights=holdings.set_index('ticker').weight/100
returns=prices[weights.index].pct_change(fill_method=None).dropna().tail(252)
facts,_=get_fundamentals();rf,_=risk_free()
metrics={t:stock_metrics(t,prices,facts,rf) for t in weights.index}
vol=float(np.sqrt(weights.to_numpy()@(returns.cov()*252).to_numpy()@weights.to_numpy())) if len(weights) else 0.
beta=sum(weights[t]*metrics[t]['Beta'] for t in weights.index)
cash=100-holdings.weight.sum()
c=st.columns(3);c[0].metric('Portfolio beta',f'{beta:.2f}' if pd.notna(beta) else 'Unavailable — price history');c[1].metric('Annual volatility',f'{vol*100:.2f}%' if pd.notna(vol) else 'Unavailable — price history');c[2].metric('Cash weight',f'{cash:.1f}%')
st.caption('Risk uses 252 daily returns and constant target weights. Cash has zero beta and volatility. Historical estimates are not loss limits.')
performance,exposure,rules=st.tabs(['Performance illustration','Exposure & correlation','Allocation rules'])
with performance:
    a,b=st.columns(2)
    period=a.selectbox('Historical window',['1M','3M','6M','1Y','5Y'],index=3)
    initial=b.number_input('Illustrative starting value ($)',min_value=1.,max_value=1_000_000_000.,value=10000.)
    n={'1M':22,'3M':64,'6M':127,'1Y':253,'5Y':1261}[period]
    data=prices.tail(n)
    wealth=portfolio_history(data,holdings,initial)
    benchmark=prices.SPY.reindex(wealth.index)/prices.SPY.reindex(wealth.index).iloc[0]*initial
    fig=go.Figure(go.Scatter(x=wealth.index,y=wealth,name='Paper portfolio',fill='tozeroy'))
    fig.add_scatter(x=benchmark.index,y=benchmark,name='SPY',line=dict(dash='dot'))
    fig.update_yaxes(tickprefix='$');chart(fig,'Starting allocation vs SPY')
    a,b,c=st.columns(3)
    gain=wealth.iloc[-1]-initial
    a.metric('Illustrative ending value',f'${wealth.iloc[-1]:,.2f}')
    b.metric('Illustrative gain / loss',f'${gain:+,.2f}')
    c.metric('Return vs SPY',f'{(wealth.iloc[-1]/initial-benchmark.iloc[-1]/initial)*100:+.2f} pp')
    st.caption('Buy-and-hold illustration: starting target weights are converted to fixed positions at the beginning of the chosen window. Cash earns zero, weights drift, and no fees or cash flows are modelled. This is not actual account performance or a strategy backtest.')
    csv_download(pd.DataFrame({'Paper portfolio':wealth,'SPY':benchmark}),'dig-portfolio-illustration','portfolio_history_csv')
with exposure:
    if holdings.empty: st.info('All cash. Add a positive stock weight to see holdings correlations.')
    else:
        left,right=st.columns(2)
        with left:
            sectors=holdings.assign(sector=holdings.ticker.map(lambda t:SECTORS[STOCKS[t]])).groupby('sector').weight.sum()
            if cash>0: sectors.loc['Cash']=cash
            chart(px.pie(names=sectors.index,values=sectors.values,hole=.65),'Sector exposure')
        with right: chart(px.imshow(returns.corr(),zmin=-1,zmax=1,color_continuous_scale='RdBu',text_auto='.2f'),'Holdings correlation / 1Y')
with rules:
    checks=compliance(holdings,{t:m['Market cap proxy ($B)'] for t,m in metrics.items()})
    for col,(rule,result) in zip(st.columns(4),checks.items()):
        with col:
            if result=='PASS': st.success('✓ '+rule)
            elif result=='FAIL': st.error('✕ '+rule)
            else: st.warning('? '+rule)
    st.caption('Capitalization uses price × dated SEC shares. Verify current capitalization before a real rule decision. Unknown coverage never produces a green badge. These badges cover only the four displayed checks.')
footer()
