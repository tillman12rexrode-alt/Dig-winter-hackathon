"""DIG home, research entry points and the analyst workflow."""
from base64 import b64encode
from pathlib import Path
import streamlit as st
from src.ui.components import header, footer
from src.data.prices import get_prices
from src.data.fred import get_fred, risk_free
from src.data.sec import get_fundamentals

header('Home', '', home=True)
prices, price_status = get_prices()
rate, rate_status = risk_free()
asset = Path(__file__).parent / 'assets/dig-mine.webp'
art = '<div class="hero-art"></div>'
if asset.exists():
    encoded = b64encode(asset.read_bytes()).decode()
    art = f'<div class="hero-art"><img src="data:image/webp;base64,{encoded}" alt="Cutaway of a dark mountain with a mine shaft and an exposed mineral seam."></div>'
st.markdown(f'''
<div class="home-top"><strong>DIG Investing</strong><span>Research starts below the surface.</span></div>
<section class="home-hero" aria-label="Welcome to DIG">
<div class="hero-copy"><div class="home-kicker">A clearer view of the market</div><h1>Dig beneath<br>the price.</h1><p>Follow the market. Compare the sectors. Understand the business behind the ticker.</p><a class="hero-link" href="/Sectors" target="_self">Start researching <span aria-hidden="true">↗</span></a></div>
{art}
</section>
''', unsafe_allow_html=True)
spot = f'${prices.SPY.iloc[-1]:,.2f}' if not prices.empty else 'Unavailable'
price_date = str(prices.index[-1].date()) if not prices.empty else 'No observation'
fred_series, _ = get_fred('DGS3MO')
rate_date = str(fred_series.index[-1].date()) if len(fred_series) else 'Manual assumption'
st.markdown(f'''
<div class="snapshot" aria-label="Dataset snapshot">
<div class="snapshot-item"><div class="snapshot-label">S&amp;P 500 · SPY</div><div class="snapshot-value">{spot}</div><div class="snapshot-date">Adjusted close · {price_date}</div></div>
<div class="snapshot-item"><div class="snapshot-label">3-month Treasury</div><div class="snapshot-value">{rate*100:.2f}%</div><div class="snapshot-date">DGS3MO · {rate_date}</div></div>
<div class="snapshot-item"><div class="snapshot-label">Research universe</div><div class="snapshot-value">40 stocks</div><div class="snapshot-date">11 sectors · fixed demo universe</div></div>
</div>
<h2 class="home-section-title">Your research desk.</h2>
<p class="home-section-description">One place to explore the evidence and test your assumptions.</p>
''', unsafe_allow_html=True)
rows = [
    ('01', 'Sector screener', 'Compare 11 sectors on momentum, strength, breadth and risk.', '/Sectors'),
    ('02', 'Stock research', 'Read price history, company fundamentals and peer comparisons.', '/Stock'),
    ('03', 'Options lab', 'Explore theoretical value, Greeks and multi-leg payoff scenarios.', '/Options'),
    ('04', 'Macro', 'Put the market in context with rates, inflation and volatility.', '/Macro'),
    ('05', 'Portfolio', 'Check concentration, sector exposure and historical risk.', '/Portfolio'),
]
links = ''.join(f'<a class="research-row" href="{route}" target="_self"><span class="research-number">{number}</span><span class="research-name">{name}</span><span class="research-description">{description}</span><span class="research-arrow" aria-hidden="true">↗</span></a>' for number, name, description, route in rows)
st.markdown('<div class="research-list">' + links + '</div>', unsafe_allow_html=True)

with st.expander('The DIG process: Market → Sector → Stock → Price'):
    st.markdown('<p class="process-intro">Work from the big picture to the individual idea. A screen narrows the research; the thesis still needs your judgment.</p>', unsafe_allow_html=True)
    steps = [
        ('Market', 'Check the environment before taking risk. DIG uses SPY versus its 200-day average and VIX versus 20: both supportive is Green, both weak is Red, otherwise Yellow. Missing or stale observations never qualify as Green.'),
        ('Sector', 'Compare momentum, relative strength, sample breadth and volatility. This lite screener uses price-based signals. The full analyst guide’s forecast-revision scorecard is a separate method.'),
        ('Stock', 'Understand the business, compare peers and check the reporting periods. Banks, REITs and pre-profit companies need methods suited to their financial statements.'),
        ('Price', 'Test the assumptions behind a valuation. Record research, purchase and planned sale dates. A catalyst after the planned sale is outside the thesis horizon. The options lab is a learning tool outside DIG’s stock-only investment rules.'),
    ]
    st.markdown(''.join(f'<div class="process-step"><strong>{name}</strong><p>{body}</p></div>' for name, body in steps), unsafe_allow_html=True)
    st.caption('Separate reported facts, forecasts and assumptions. Compare returns using the same dates and dividend treatment. A high rank or calculated value cannot guarantee a return.')

with st.expander('Data sources & observation dates'):
    refresh = st.button('Refresh market data', help='Fetch when connected, with a 24-hour cache window. Cached observations remain available offline.')
    if refresh:
        prices, price_status = get_prices(True)
    st.caption(price_status)
    for series in ['DGS3MO','DGS10','DGS2','T10Y2Y','CPIAUCSL','UNRATE','VIXCLS']:
        _, status = get_fred(series, refresh)
        st.caption(series + ' / ' + status)
    _, filing_status = get_fundamentals()
    st.caption(filing_status)
    st.caption('Prices: Yahoo Finance adjusted daily closes. Macro: FRED. Fundamentals: annual SEC filings. Observation dates may predate retrieval dates. This is a fixed educational dataset, not a real-time feed.')
footer()
