"""Local, dependency-free DIG entrance and original spiral-drill identity."""
from base64 import b64encode
from pathlib import Path
import streamlit as st

ASSETS = Path(__file__).resolve().parents[2] / 'assets'

@st.cache_data(show_spinner=False)
def drill_image() -> str:
    """Return the original vector mark as an embedded asset, available offline."""
    return 'data:image/svg+xml;base64,' + b64encode((ASSETS/'dig-drill.svg').read_bytes()).decode()

def entrance_component():
    """Introduce the analyst workflow, with a once-per-browser cinematic reveal."""
    from src.tour import state
    from content.method_steps import DISCLAIMER
    state.init()
    mark = drill_image()
    visited=st.session_state.tour_completed or st.session_state.tour_skipped
    actions='<a class="dig-enter" href="#research-desk">Open research desk ↗</a>' if visited else '<button class="dig-enter dig-start-method" type="button">Start the guided method</button><button class="dig-replay dig-skip-method" type="button">Skip to workspace</button>'
    markup = f'''<section class="dig-home-hero" aria-label="Welcome to DIG">
      <div class="dig-hero-copy"><p class="dig-hero-brand">DIG / INVESTING</p>
      <h1>Research like<br>an analyst.</h1>
      <p class="dig-hero-method">Market <span>→</span> Sector <span>→</span> Stock <span>→</span> Price</p>
      <p class="dig-hero-description">Build a thesis through market context, sector comparisons, company research and valuation.</p>
      <div class="dig-hero-actions">{actions}</div>
      <p class="dig-method-disclaimer">{DISCLAIMER}</p>
      <button class="dig-replay dig-replay-intro" type="button">Replay intro</button>
      </div>
      <div class="dig-hero-object"><canvas class="dig-hero-drill" hidden role="img" aria-label="Slowly rotating silver spiral drill"></canvas><img src="{mark}" alt="Original silver spiral drill, DIG's mark"/></div>
    </section>
    <div class="dig-intro" hidden role="dialog" aria-modal="true" aria-label="DIG cinematic introduction" tabindex="-1">
      <canvas class="dig-intro-canvas" aria-hidden="true"></canvas>
      <div class="dig-intro-brand">DIG<span>INVESTING</span></div>
      <button class="dig-intro-skip" type="button">Skip intro ↗</button>
      <div class="dig-intro-message"><p>Market → Sector → Stock → Price</p><h2>Research like<br>an analyst.</h2></div>
    </div>'''
    return st.components.v2.component('dig_cinematic_entrance', html=markup,
        js=(ASSETS/'intro.js').read_text(), isolate_styles=False)


def home_entrance() -> None:
    """Mount the cinematic with Streamlit's component lifecycle and cleanup."""
    from src.tour import state
    entrance_component()(key='dig_cinematic_entrance',on_start_method_change=state.start,on_skip_method_change=state.skip)
