"""Interactive options laboratory."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from src.quant.options import price, greeks, implied_vol, payoff
from src.ui.components import header, footer, chart, source_note
header("Options laboratory", "European pricing / sensitivity analysis / expiry scenarios")
st.caption("Black-Scholes assumes constant volatility and rates, no dividends, and European exercise. All values are per share; a typical US equity contract represents 100 shares.")
from src.data.prices import get_prices
from src.data.universe import TICKERS
prices,status=get_prices();source_note(status)
initial=st.query_params.get('ticker','SPY')
if initial not in TICKERS: initial='SPY'
ticker=st.selectbox("Underlying",TICKERS,index=TICKERS.index(initial))
spot=float(prices[ticker].iloc[-1]) if not prices.empty else 100.
hv=float(prices[ticker].pct_change(fill_method=None).tail(252).std()*np.sqrt(252)) if not prices.empty else .2
st.caption(f"1Y historical volatility: {hv*100:.2f}% / daily adjusted returns, 252 trading days. Spot defaults to the latest daily adjusted close; override with an executable quote.")
from src.data.fred import risk_free
rate,rate_status=risk_free()
st.caption("DGS3MO / "+rate_status+" / Treasury yield used as a continuous-rate proxy; editable below.")
c=st.columns(3)+st.columns(3)
s=c[0].number_input("Spot price ($)",min_value=.01,value=spot,key=f"spot_{ticker}")
k=c[1].number_input("Strike ($)",min_value=.01,value=round(spot,2),key=f"strike_{ticker}")
days=c[2].number_input("Days to expiry",min_value=1,value=365)
v=c[3].number_input("Volatility (%)",min_value=.01,max_value=500.,value=round(hv*100,2),key=f"vol_{ticker}")/100
r=c[4].number_input("Risk-free rate (%)",min_value=-10.,max_value=100.,value=round(rate*100,3))/100
kind=c[5].selectbox("Option type",["call","put"])
t=days/365
p=price(s,k,t,r,v,kind); g=greeks(s,k,t,r,v,kind)
helptext={'delta':'Price change for a $1 move in the stock.','gamma':'Change in delta for a $1 stock move.','vega':'Price change for a one percentage point volatility rise.','theta':'Price change for one calendar day passing.','rho':'Price change for a one percentage point rate rise.'}
cols=st.columns(3)+st.columns(3);cols[0].metric("Theoretical price",f"${p:.3f}")
for col,(name,val) in zip(cols[1:],g.items()): col.metric(name.title(),f"{val:.4f}",help=helptext[name])
parity=price(s,k,t,r,v)-price(s,k,t,r,v,'put')-(s-k*np.exp(-r*t))
st.caption(f"Put-call parity ✓ / residual {parity:.2e} / C − P = S − K exp(−rT)")
left,right=st.columns([1,2])
with left:
    st.subheader("Implied volatility")
    market=st.number_input("Observed option premium ($)",min_value=0.,value=round(p,3),key="market")
    try: st.metric("Solved IV",f"{implied_vol(market,s,k,t,r,kind)*100:.2f}%")
    except ValueError as e: st.warning(str(e))
    st.caption("Brent root solver / compare a market premium with the same strike and expiry.")
with right:
    spots=np.linspace(s*.45,s*1.55,100)
    fig=go.Figure(go.Scatter(x=spots,y=[price(x,k,t,r,v,kind) for x in spots],name="Model value",line_color="#027a48"))
    fig.update_xaxes(title="Underlying spot ($)");fig.update_yaxes(title="Option price ($)")
    chart(fig,"Price sensitivity")
a,b=st.columns(2)
with a:
    greek=st.selectbox("Greek to inspect",list(g))
    fig=go.Figure(go.Scatter(x=spots,y=[greeks(x,k,t,r,v,kind)[greek] for x in spots],name=greek))
    fig.update_xaxes(title="Underlying spot ($)");chart(fig,f"{greek.title()} vs spot")
with b:
    profit=payoff(spots,[dict(kind=kind,qty=1,strike=k,premium=p)],s)
    fig=go.Figure(go.Scatter(x=spots,y=profit,name="Long option profit",fill="tozeroy"))
    fig.add_hline(y=0,line_color="#9ba591")
    be=k+p if kind=='call' else k-p
    if be>=0: fig.add_vline(x=be,line_dash="dot",annotation_text=f"Breakeven ${be:.2f}")
    fig.update_xaxes(title="Stock price at expiry ($)");fig.update_yaxes(title="Profit / loss per share ($)")
    chart(fig,"Expiry payoff, net of premium")
st.subheader("Build a strategy")
st.caption("Choose a preset, then edit 2–4 legs. Signed quantity: +1 long, −1 short. Stock legs use the spot input as cost basis. All options share the expiry above; fees and financing are excluded.")
preset=st.selectbox("Strategy preset",["Bull call spread","Straddle","Covered call","Protective put"])
def leg(kind: str,qty: float,strike: float) -> dict:
    """Create a leg using the current theoretical premium."""
    return dict(kind=kind,qty=qty,strike=strike,premium=0. if kind=='stock' else price(s,strike,t,r,v,kind))
presets={"Bull call spread":[leg('call',1,k),leg('call',-1,k*1.1)],"Straddle":[leg('call',1,k),leg('put',1,k)],"Covered call":[leg('stock',1,s),leg('call',-1,k)],"Protective put":[leg('stock',1,s),leg('put',1,k)]}
legs=st.data_editor(pd.DataFrame(presets[preset]),num_rows="dynamic",key=f"legs_{preset}_{s}_{k}_{t}_{r}_{v}",hide_index=True,column_config={"kind":st.column_config.SelectboxColumn(options=['call','put','stock'],required=True),"strike":st.column_config.NumberColumn(min_value=.01,required=True),"qty":st.column_config.NumberColumn(required=True),"premium":st.column_config.NumberColumn(min_value=0.,required=True)})
if 2<=len(legs)<=4 and not legs.isna().any().any() and np.isfinite(legs[['qty','strike','premium']].to_numpy()).all():
    fig=go.Figure(go.Scatter(x=spots,y=payoff(spots,legs.to_dict('records'),s),name="Combined P/L",fill="tozeroy"));fig.add_hline(y=0)
    fig.update_xaxes(title="Stock price at expiry ($)");fig.update_yaxes(title="Profit / loss per share ($)");chart(fig,"Combined strategy payoff")
else: st.warning("Enter 2–4 complete legs with finite numbers.")
footer()
