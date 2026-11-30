"""Single-stock evidence, annual filing ratios and price risk."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from src.ui.components import header,footer,chart,source_note
from src.data.prices import get_prices
from src.data.sec import get_fundamentals
from src.data.fred import risk_free
from src.data.universe import STOCKS,SECTORS,MEMBERS
from src.quant.fundamentals import stock_metrics,peer_percentile,METRICS
header('Stock research','Price history, business fundamentals and risk in one view')
prices,status=get_prices();source_note(status)
if prices.empty: footer();st.stop()
a,b=st.columns([2,3]);ticker=a.selectbox('Company ticker',list(STOCKS));window=b.radio('Chart range',['1M','3M','6M','1Y','5Y'],horizontal=True,index=3)
st.caption(f'{SECTORS[STOCKS[ticker]]} / {ticker} / adjusted close through {prices.index[-1].date()}')
n={'1M':22,'3M':64,'6M':127,'1Y':253,'5Y':1261}[window]
p=prices[ticker];segment=prices[[ticker,'SPY']].tail(n);base=segment.iloc[0]
fig=go.Figure()
for symbol in [ticker,'SPY']: fig.add_scatter(x=segment.index,y=segment[symbol]/base[symbol]*100,name=symbol)
for length in [50,200]: fig.add_scatter(x=segment.index,y=p.rolling(length).mean().reindex(segment.index)/base[ticker]*100,name=f'{length}D SMA',line=dict(dash='dot'))
fig.update_yaxes(title='Rebased to 100 / adjusted prices');chart(fig,'Performance against SPY')
st.caption('Both price series are independently rebased at the selected start date. Moving averages use prior history and the stock’s same rebasing factor.')
refresh=st.button('Refresh SEC filings',help='Fetch the fixed universe, cached for 24 hours. May take up to several minutes on a slow connection.')
facts,fstatus=get_fundamentals(refresh);source_note(fstatus)
rf,rstatus=risk_free();st.caption('Sharpe risk-free proxy / DGS3MO / '+rstatus)
values=stock_metrics(ticker,prices,facts,rf)
peers={peer:stock_metrics(peer,prices,facts,rf) for peer in MEMBERS[STOCKS[ticker]] if peer!=ticker}
st.caption('Annual SEC data, not analyst forecasts or LTM. Peer percentiles use only the other 2–3 demo companies and show relative magnitude, not investment quality. Lower values are not always better. Market-cap and valuation proxies use dated shares and may be affected by splits or issuance.')
for group,metrics in METRICS.items():
    st.subheader(group)
    cols=st.columns(4)
    for i,(name,definition) in enumerate(metrics.items()):
        value=values[name];pct,count=peer_percentile(value,[x[name] for x in peers.values()])
        with cols[i%4]:
            st.metric(name,f'{value:,.2f}' if np.isfinite(value) else 'N/A',help=definition)
            color='#c7d9a0' if pct>=50 else '#d99a91'
            if np.isfinite(pct): st.markdown(f'<span style="color:{color};font-size:12px">Percentile {pct:.0f} · {count} peers</span>',unsafe_allow_html=True)
            else: st.caption(f'Percentile unavailable / {count} valid peers')
with st.expander('Filing provenance and reporting periods'):
    if not facts.empty:
        view=facts[facts.ticker==ticker].sort_values(['metric','period']).copy()
        view['filing_url']=view.apply(lambda row:f'https://www.sec.gov/Archives/edgar/data/{int(row.cik)}/{str(row.accession).replace("-","")}/',axis=1)
        st.dataframe(view,hide_index=True,width='stretch',column_config={'filing_url':st.column_config.LinkColumn('SEC filing')})
    st.caption('Revenue, earnings and operating cash flow use full fiscal years. Balance-sheet values must match the annual period for profitability ratios. N/A is not zero. Financial companies and REITs need additional sector-specific analysis.')
footer()
