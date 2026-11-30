"""One market-risk panel shared by the workspace and walkthrough."""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from src.tour.engine import market_snapshot,finite
from src.data.prices import get_prices
from src.data.fred import get_fred
from src.ui.components import chart,source_note


def market_panel(research_date):
    prices,status=get_prices();vix,vstatus=get_fred('VIXCLS')
    snap=market_snapshot(prices,vix,research_date)
    with st.container(key='market_read',border=True):
        st.subheader('Market read')
        with st.container(key='spy_sma'):
            cols=st.columns(3)
            for col,name,key in zip(cols,['SPY adjusted close','200-day SMA','Gap to SMA'],['close','sma','gap']):
                value=(snap['close']/snap['sma']-1)*100 if key=='gap' and finite(snap['sma']) and snap['sma'] else snap.get(key)
                with col:
                    with st.container(key='market_'+key+'_number'):
                        st.metric(name,('%.2f%%' if key=='gap' else '$%.2f')%value if finite(value) else 'Missing history')
            st.caption(f"SPY and SMA date: {snap['as_of'] or 'Missing'} · {snap['trend']} the average. SMA requires 200 closes.")
            if 'SPY' in prices:
                spy=prices.SPY.loc[:pd.Timestamp(research_date)].dropna()
                fig=go.Figure();fig.add_scatter(x=spy.tail(300).index,y=spy.tail(300),name='SPY')
                fig.add_scatter(x=spy.tail(300).index,y=spy.rolling(200).mean().tail(300),name='200-day SMA')
                chart(fig,'SPY / 200-day simple moving average')
        with st.container(key='vix_read'):
            st.metric('VIX / latest observation',f"{snap['vix']:.2f}" if finite(snap['vix']) else 'Missing VIX')
            st.caption(f"FRED VIXCLS date: {snap['vix_as_of'] or 'Missing'} · Latest available VIX: {str(vix.index[-1].date()) if len(vix) else 'Missing'}")
        with st.container(key='market_label'):
            st.metric('Market label',snap['label'])
            with st.container(key='market_size_number'):
                st.metric('Normal position size',f"{snap['multiplier']:.0%}" if finite(snap['multiplier']) else 'Unavailable — complete the market inputs first')
            st.caption(f"Inputs: SPY {snap['trend'].lower()} its SMA; VIX {snap['vix'] if finite(snap['vix']) else 'missing'} versus 20. Equality at either threshold is Yellow.")
            if snap['label']=='Incomplete':
                missing=[name for name in ['close','sma','vix'] if not finite(snap[name])]
                st.warning('Incomplete: '+(', '.join(missing)+' missing. ' if missing else '')+('One or both SPY/VIX observations are over five calendar days old or unavailable.' if snap['stale'] else ''))
        source_note(status+' · '+vstatus+' · Latest available observations; each date is shown separately.')
    return snap
