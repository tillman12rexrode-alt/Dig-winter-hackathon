"""DIG research home and analyst workflow."""
import streamlit as st
from src.ui.components import header, footer
header("A disciplined way to research.", "A compact research desk for learning the methods behind an investment thesis.")
st.markdown("## Market → Sector → Stock → Price")
st.write("Start with the environment, narrow the universe, understand the business, then test the price. A screen is a research shortlist; it is not a decision.")
for name, question, body in [
    ("01 / Market", "How much risk are we taking?", "Read SPY's trend alongside the VIX and Treasury curve. DIG calls conditions Green when SPY is above its 200-day average and VIX is below 20; Red when both conditions reverse; otherwise Yellow. Missing or stale inputs never qualify as Green."),
    ("02 / Sector", "Where is the evidence improving?", "Compare sectors on momentum, relative strength, breadth and volatility. This lite app uses the price-based composite in the build brief. It does not implement the separate forecast-revision scorecard in the analyst guide."),
    ("03 / Stock", "What explains the business and the risk?", "Compare peers, verify reporting periods, inspect profitability and balance sheets, and ask what could invalidate the thesis. Banks, REITs and pre-profit businesses need different valuation methods."),
    ("04 / Price", "Which assumptions drive the result?", "Use the options lab to study theoretical prices and sensitivity. Record research, purchase and planned sale dates in your pitch. A catalyst after the planned sale is outside the thesis horizon.")]:
    with st.container(border=True):
        st.caption(name)
        st.subheader(question)
        st.write(body)
st.page_link("pages/1_Options.py", label="Open the options pricing engine →")
st.markdown("### Research discipline")
st.write("Separate reported facts, forecasts and assumptions. Compare returns over the same dates with the same dividend treatment. Record the source and period of each number. A high rank or calculated value cannot guarantee a return.")
st.caption("DIG's process is an educational investing-group workflow, not a claim to reproduce a bank's proprietary models. Options are included in this hackathon brief as a learning lab, outside the group's stock-only investment rules.")
st.markdown("### Data desk")
st.info("Source status will appear here when the data layer is connected.")
footer()
