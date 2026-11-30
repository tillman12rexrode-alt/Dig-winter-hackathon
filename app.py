"""DIG dashboard: cached-market views and a saved, modular research workspace."""
from html import escape
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from src.ui.components import header,footer,chart
from src.ui.research import load_research,workspace_items
from src.data.workspace import save_item
from src.data.universe import STOCKS,SECTORS

header('Dashboard','',home=True)
prices,facts,table,rf=load_research(include_etfs=True)
st.title('Your research dashboard')
st.markdown('<p class="dashboard-tagline">Dig beneath the price. Follow your ideas from the market to the company.</p>',unsafe_allow_html=True)
lists=workspace_items('watchlist');layouts=workspace_items('layout')
with st.popover('Customize dashboard',icon=':material/tune:'):
    layout=st.selectbox('Saved layout',list(dict.fromkeys(['Default',*layouts])))
    config=layouts.get(layout,{})
    pinned=st.multiselect('Pinned ticker cards',table.index.tolist(),default=config.get('pinned',['AAPL','MSFT','TSLA','AMZN']),max_selections=4,key='pinned_'+layout)
    panels=st.multiselect('Visible panels',['Performance','Watchlist','Sector returns','Market movers'],default=config.get('panels',['Performance','Watchlist','Sector returns','Market movers']),key='panels_'+layout)
    layout_name=st.text_input('Layout name',value=layout)
    if st.button('Save layout',type='primary'):
        try: save_item('layout',layout_name,{'pinned':pinned,'panels':panels});st.success('Dashboard layout saved locally.')
        except ValueError as e: st.error(str(e))
if pinned:
    cols=st.columns(len(pinned))
    for col,ticker in zip(cols,pinned):
        row=table.loc[ticker];change=row['1D return (%)'];css='change-positive' if change>=0 else 'change-negative'
        with col:
            st.markdown(f'<div class="ticker-card"><div class="ticker-head"><span class="ticker-monogram">{escape(ticker[0])}</span><div><div class="ticker-symbol">{ticker}</div><div class="ticker-company">{escape(row.Company)}</div></div></div><div class="ticker-bottom"><span class="ticker-price">${row["Price ($)"]:,.2f}</span><span class="{css}">{change:+.2f}% · 1D</span></div></div>',unsafe_allow_html=True)
st.write('')

def performance_panel() -> None:
    """Draw an illustrative equal-weight research basket against SPY."""
    with st.container(border=True,key="panel_performance"):
        st.subheader('Research basket performance')
        a,b=st.columns([2,1])
        choice=a.selectbox('Basket',['SPY',*lists],label_visibility='collapsed')
        period=b.selectbox('Window',['1M','3M','6M','1Y','5Y'],index=3,label_visibility='collapsed')
        tickers=['SPY'] if choice=='SPY' else [t for t in lists[choice].get('tickers',[]) if t in prices]
        if not tickers: st.info('That watchlist is empty. Add a few tickers on the Watchlists page.');return
        n={'1M':22,'3M':64,'6M':127,'1Y':253,'5Y':1261}[period]
        data=prices[list(dict.fromkeys([*tickers,'SPY']))].dropna().tail(n)
        basket=data[tickers].pct_change(fill_method=None).fillna(0).mean(axis=1)
        wealth=(1+basket).cumprod()*10000
        fig=go.Figure(go.Scatter(x=wealth.index,y=wealth,name=choice,line=dict(width=2),fill='tozeroy'))
        if choice!='SPY': fig.add_scatter(x=data.index,y=data.SPY/data.SPY.iloc[0]*10000,name='SPY',line=dict(width=1.5,dash='dot'))
        fig.update_yaxes(tickprefix='$',rangemode='normal');fig.update_layout(height=355)
        chart(fig)
        st.caption('Illustrative $10,000 start. Watchlist baskets rebalance to equal weights daily; no fees, cash flows or actual-account returns. Prices are adjusted daily closes.')

def watch_panel() -> None:
    """Show a compact saved-watchlist preview with working company links."""
    with st.container(border=True,key="panel_watchlist"):
        st.subheader('My watchlist')
        if not lists: st.info('Create a watchlist to keep your ideas here.');return
        name=st.selectbox('Preview watchlist',list(lists),label_visibility='collapsed')
        for ticker in lists[name].get('tickers',[])[:5]:
            if ticker not in table.index: continue
            row=table.loc[ticker];change=row['1D return (%)'];cls='positive' if change>=0 else 'negative'
            route='/Stock' if ticker in STOCKS else '/Charts'
            st.html(f'<a class="mini-watch-row" href="{route}?ticker={ticker}" target="_self"><div><div class="mini-watch-name">{ticker}</div><div class="mini-watch-company">{escape(row.Company)}</div></div><div><div class="mini-watch-price">${row["Price ($)"]:,.2f}</div><div class="mini-watch-change {cls}">{change:+.2f}%</div></div></a>')
        st.markdown('<div class="dashboard-links"><a href="/Watchlists" target="_self">Manage watchlists →</a></div>',unsafe_allow_html=True)

def sector_panel() -> None:
    """Compare cached sector ETF returns over a chosen trading window."""
    with st.container(border=True,key="panel_sectors"):
        st.subheader('Sector performance')
        period=st.radio('Sector return window',['1D','1M','3M'],index=1,horizontal=True)
        name={'1D':'1D return (%)','1M':'1M return (%)','3M':'3M return (%)'}[period]
        series=table.loc[list(SECTORS),name].sort_values()
        fig=go.Figure(go.Bar(x=series.values,y=[SECTORS[t] for t in series.index],orientation='h',marker_color=['#465fff' if v>=0 else '#f97066' for v in series.values]))
        fig.update_xaxes(ticksuffix='%');fig.update_layout(height=365)
        chart(fig)

def movers_panel() -> None:
    """Show actual leaders and laggards in the fixed daily-price universe."""
    with st.container(border=True,key="panel_movers"):
        st.subheader('Market movers')
        direction=st.radio('Show',['Gainers','Decliners'],horizontal=True)
        movers=table.loc[list(STOCKS)].sort_values('1D return (%)',ascending=direction=='Decliners').head(7)
        st.dataframe(movers[['Company','Price ($)','1D return (%)']].style.format({'Price ($)':'${:,.2f}','1D return (%)':'{:+.2f}%'},na_rep='N/A'),width='stretch',height=310)
        st.caption('Top moves in the 40-stock demo universe, not the entire market.')

if 'Performance' in panels and 'Watchlist' in panels:
    a,b=st.columns([2.1,1])
    with a: performance_panel()
    with b: watch_panel()
else:
    if 'Performance' in panels: performance_panel()
    if 'Watchlist' in panels: watch_panel()
if 'Sector returns' in panels and 'Market movers' in panels:
    a,b=st.columns([1.2,1])
    with a: sector_panel()
    with b: movers_panel()
else:
    if 'Sector returns' in panels: sector_panel()
    if 'Market movers' in panels: movers_panel()
if not panels: st.info('Use Customize dashboard to add the panels you want to see.')
st.markdown('<div class="dashboard-links"><a href="/Screener" target="_self">Build a stock screen →</a><a href="/Charts" target="_self">Compare charts →</a><a href="/Options" target="_self">Open options lab →</a></div>',unsafe_allow_html=True)
with st.expander('How DIG researches: Market → Sector → Stock → Price'):
    for name,body in [('Market','Start with rates, volatility and the broad market trend. DIG uses SPY against its 200-day average and VIX against 20: both supportive is Green, both weak is Red, otherwise Yellow. Missing or stale data never qualify as Green.'),('Sector','Compare momentum, relative strength, sample breadth and volatility across 11 sectors. This price-based composite is different from the full analyst guide’s forecast-revision scorecard.'),('Stock','Check the business, financial periods, growth, profitability and risk. The screener narrows a research universe; it cannot replace a thesis.'),('Price','Test the assumptions behind a valuation. Record your research, purchase and sale dates. A catalyst after the planned sale falls outside the thesis horizon. The options lab is an educational model outside DIG’s stock-only investment rules.')]:
        st.markdown(f'<div class="process-step"><strong>{name}</strong><p>{body}</p></div>',unsafe_allow_html=True)
    st.caption('Separate facts, forecasts and assumptions. Compare returns over the same dates with the same dividend treatment. No score guarantees a future result.')
with st.expander('Data sources & observation dates'):
    from src.data.prices import get_prices
    from src.data.fred import get_fred,SERIES
    from src.data.sec import get_fundamentals
    refresh=st.button('Refresh market data')
    _,status=get_prices(refresh);st.caption(status)
    for series in SERIES:
        _,status=get_fred(series,refresh);st.caption(series+' / '+status)
    _,status=get_fundamentals();st.caption(status)
    st.caption('Local watchlists, screens and layouts are stored separately from the market cache. They are shared within this local installation, without accounts or subscriptions.')
footer()
