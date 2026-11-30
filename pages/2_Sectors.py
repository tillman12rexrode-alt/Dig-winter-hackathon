"""Price-based cross-sectional sector screen."""
import pandas as pd
import plotly.express as px
import streamlit as st
from src.ui.components import header,footer,chart,source_note
from src.data.prices import get_prices
from src.data.universe import SECTORS,MEMBERS
from src.quant.sector_score import score_sectors
from src.quant.metrics import risk,total_return
header("Sector screener", "11 sectors / four transparent signals / one research shortlist")
prices,status=get_prices();source_note(status)
if prices.empty: footer();st.stop()
frame=score_sectors(prices)
c=st.columns(4)
for col,(title,value) in zip(c,[("12–1 momentum","35%"),("Relative strength","25%"),("Sample breadth","20%"),("Volatility penalty","20%")]): col.metric(title,value)
st.caption("Z-scores compare the 11 ETFs today. Relative strength averages 3M and 6M return differences versus SPY. Breadth uses only the 3–4 demo stocks in each sector, not the full ETF. Higher volatility subtracts from the score.")
view=frame[['Rank','Sector','Composite','Momentum_z','Relative_strength_z','Breadth_z','Volatility_z']].copy()
# Color cells without requiring a separate plotting dependency.
def tint(value: float) -> str:
    """Style signed component values without implying a trade recommendation."""
    return 'color: #027a48' if value>0 else 'color: #b42318' if value<0 else ''
view=view.rename(columns={'Momentum_z':'Momentum z','Relative_strength_z':'Strength z','Breadth_z':'Breadth z','Volatility_z':'Volatility z'})
st.dataframe(view.style.format({x:'{:.2f}' for x in view.select_dtypes('float').columns}).map(tint,subset=['Composite']),height=425,width='stretch')
left,right=st.columns([1,1.7])
with left: chart(px.bar(frame.reset_index(),x='Composite',y='Sector',orientation='h',color='Composite',color_continuous_scale=['#f97066','#f2f4f7','#465fff']),"Composite ranking")
with right:
    data=prices[list(SECTORS)].tail(253);chart(px.line(data/data.iloc[0]*100),"Sector performance / rebased to 100")
st.subheader("Inside the sector")
from src.tour.state import selected_sector
requested=selected_sector() if st.session_state.get('tour_active') else frame.index[0]
sector=st.selectbox('Sector',list(frame.index),index=list(frame.index).index(requested),format_func=lambda s:f'{s} / {SECTORS[s]}',key='sector_members_'+requested)
rows=[]
for ticker in MEMBERS[sector]:
    rr=risk(prices[ticker],prices.SPY)
    rows.append({'Ticker':ticker,'Adjusted close ($)':prices[ticker].iloc[-1],'3M return (%)':total_return(prices[ticker],63)*100,'1Y return (%)':total_return(prices[ticker],252)*100,'Volatility (%)':rr['volatility']*100,'Beta':rr['beta']})
st.dataframe(pd.DataFrame(rows).style.format(precision=2),hide_index=True,width='stretch')
st.caption("Click a column heading to sort. Rankings describe historical price behaviour; investigate business fundamentals and catalysts separately.")
footer()
