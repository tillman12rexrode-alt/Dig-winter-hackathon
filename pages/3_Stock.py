"""Company snapshots, technicals, annual statement history and peer comparisons."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
from src.ui.components import header,footer,chart,source_note,metric_value
from src.ui.research import add_to_watchlist,csv_download
from src.ui.reports import snapshot_pdf
from src.data.prices import get_prices
from src.data.sec import get_fundamentals
from src.data.fred import risk_free
from src.data.universe import STOCKS,SECTORS,MEMBERS
from src.quant.fundamentals import stock_metrics,peer_percentile,METRICS
from src.quant.research import technical_metrics,TECHNICAL_DEFINITIONS,COMPANIES
header('Stock research','A company snapshot with the numbers, periods and comparisons behind it.')
prices,status=get_prices();source_note(status)
if prices.empty: footer();st.stop()
initial=st.query_params.get('ticker','AAPL')
if initial not in STOCKS: initial='AAPL'
a,b=st.columns([2,3])
ticker=a.selectbox('Company ticker',list(STOCKS),index=list(STOCKS).index(initial),format_func=lambda t:f'{t} · {COMPANIES[t][0]}')
window=b.radio('Chart range',['1M','3M','6M','1Y','5Y'],horizontal=True,index=3)
company,description=COMPANIES[ticker]
st.subheader(company)
st.caption(description+' '+SECTORS[STOCKS[ticker]]+' sector. Static company profile; verify current business details in the filings.')
facts,fstatus=get_fundamentals();rf,rstatus=risk_free()
with st.container(key='financial_periods'):
    own=facts[facts.ticker==ticker] if not facts.empty else pd.DataFrame()
    st.caption('Annual actuals / '+ticker+' · Latest fiscal period: '+str(own.period.max())+' · Latest filing: '+str(own.filed.max()) if not own.empty else 'SEC annual reporting periods unavailable.')
values=stock_metrics(ticker,prices,facts,rf)
tech=technical_metrics(prices[ticker],prices.SPY,rf)
metrics={**values,**tech}
c=st.columns(4)
c[0].metric('Adjusted close',f'${prices[ticker].iloc[-1]:,.2f}',f'{tech["1D return (%)"]:+.2f}% / 1D')
c[1].metric('P/E',f'{values["P/E"]:.2f}' if np.isfinite(values['P/E']) else 'Unavailable — source missing',help=METRICS['Valuation']['P/E'])
c[2].metric('1Y return',metric_value(tech['1Y return (%)'],fmt='+.2f',suffix='%'))
c[3].metric('Annual volatility',metric_value(values['Annual volatility (%)'],suffix='%'))
a,b,c=st.columns([1,1,2])
with a: add_to_watchlist([ticker],'stock_add')
with b: csv_download(pd.DataFrame({'Value':metrics}),'dig-'+ticker+'-metrics','stock_csv')
with c:
    pdf=snapshot_pdf(ticker,company,description,metrics,prices[ticker],facts)
    st.download_button('Download PDF snapshot',pdf,file_name=f'DIG-{ticker}-snapshot.pdf',mime='application/pdf',icon=':material/picture_as_pdf:')
overview,technical,financial,peers_tab,sources=st.tabs(['Overview','Technicals','Financials','Peer comparison','Sources'])
with overview:
    n={'1M':22,'3M':64,'6M':127,'1Y':253,'5Y':1261}[window]
    segment=prices[[ticker,'SPY']].tail(n);base=segment.iloc[0];p=prices[ticker]
    fig=go.Figure()
    for symbol in [ticker,'SPY']: fig.add_scatter(x=segment.index,y=segment[symbol]/base[symbol]*100,name=symbol)
    for length in [50,200]: fig.add_scatter(x=segment.index,y=p.rolling(length).mean().reindex(segment.index)/base[ticker]*100,name=f'{length}D SMA',line=dict(dash='dot'))
    fig.update_yaxes(title='Rebased to 100');chart(fig,'Performance against SPY')
    groups=st.multiselect('Metric groups',list(METRICS),default=list(METRICS))
    for group in groups:
        st.subheader(group)
        cols=st.columns(3)
        for i,(name,definition) in enumerate(METRICS[group].items()):
            with cols[i%3]: st.metric(name,f'{values[name]:,.2f}' if np.isfinite(values[name]) else 'Unavailable — source missing',help=definition)
    st.caption('Annual SEC ratios, not LTM or consensus estimates. Market-cap multiples use an adjusted-price × dated-share proxy. ROA and ROE use year-end balances.')
with technical:
    st.caption('Derived only from the stored adjusted daily prices. RSI uses Wilder smoothing; MACD uses 12/26-day exponential means. All definitions are available beside the metrics.')
    chosen=st.multiselect('Technical metrics',list(TECHNICAL_DEFINITIONS),default=['1M return (%)','3M return (%)','6M return (%)','1Y return (%)','3M vs SPY (pp)','RSI 14','Above SMA 50 (%)','Above SMA 200 (%)','From 52W high (%)','Sortino','Correlation vs SPY','Downside volatility (%)'])
    cols=st.columns(3)
    for i,name in enumerate(chosen):
        with cols[i%3]: st.metric(name,f'{tech[name]:,.2f}' if np.isfinite(tech[name]) else 'Unavailable — source missing',help=TECHNICAL_DEFINITIONS[name])
    if st.button('Open technical charts'): st.switch_page('pages/8_Charts.py',query_params={'ticker':ticker})
with financial:
    own=facts[facts.ticker==ticker] if not facts.empty else pd.DataFrame()
    if own.empty: st.info('No SEC annual observations are available for this company.')
    else:
        history=own.pivot_table(index='metric',columns='period',values='value',aggfunc='last')
        st.subheader('Annual financial history')
        st.caption('Available standardised line items from the two most recent annual periods per concept. These are not complete financial statements. Fiscal dates and coverage can differ by metric.')
        st.dataframe(history.style.format('{:,.2f}',na_rep='Unavailable — missing source/history'),width='stretch')
        metric=st.selectbox('Financial series',history.index.tolist())
        data=history.loc[metric].dropna()
        chart(px.bar(x=data.index.astype(str),y=data.values,labels={'x':'Fiscal period end','y':metric}),metric.replace('_',' ').title())
        csv_download(history,'dig-'+ticker+'-annual-history','financial_csv')
with peers_tab:
    rows=[]
    for peer in MEMBERS[STOCKS[ticker]]:
        rows.append({'Ticker':peer,'Company':COMPANIES[peer][0],**stock_metrics(peer,prices,facts,rf),**technical_metrics(prices[peer],prices.SPY,rf)})
    peers=pd.DataFrame(rows).set_index('Ticker')
    columns=st.multiselect('Compare metrics',list(metrics),default=['P/E','Revenue growth (%)','Net margin (%)','Beta','RSI 14','1Y return (%)'])
    st.dataframe(peers[['Company',*columns]].style.format(precision=2,na_rep='Unavailable — missing source/history'),width='stretch')
    ranks=[]
    for name in columns:
        percentile,count=peer_percentile(metrics[name],peers.loc[peers.index!=ticker,name].tolist())
        ranks.append({'Metric':name,'Value':metrics[name],'Peer percentile':percentile,'Valid other peers':count})
    st.dataframe(pd.DataFrame(ranks).style.format(precision=2,na_rep="Unavailable — insufficient peers"),hide_index=True,width='stretch')
    st.caption('Percentiles compare magnitude, not desirability, against only 2–3 other demo companies. At least two valid other peers are required. Banks, insurers and REITs need additional sector-specific measures.')
with sources:
    source_note(fstatus);st.caption('Sharpe risk-free proxy / DGS3MO / '+rstatus)
    if not facts.empty:
        view=facts[facts.ticker==ticker].sort_values(['metric','period']).copy()
        view['filing_url']=view.apply(lambda row:f'https://www.sec.gov/Archives/edgar/data/{int(row.cik)}/{str(row.accession).replace("-","")}/',axis=1)
        st.dataframe(view,hide_index=True,width='stretch',column_config={'filing_url':st.column_config.LinkColumn('SEC filing')})
    st.caption('Latest price observation: '+str(prices.index[-1].date())+'. Zero is never substituted for an unavailable concept. Dividend history, analyst estimates and historical valuation multiples are not in this cached dataset.')
    if st.button('Refresh SEC filings'):
        _,status=get_fundamentals(True);source_note(status)
footer()
