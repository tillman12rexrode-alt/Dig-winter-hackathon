"""Shared research workspace styling and chart presentation."""
import streamlit as st

DISCLAIMER = "Research and educational tool. Not investment advice. Not a recommendation to buy or sell any security."

def header(title: str, subtitle: str) -> None:
    """Render the common workspace header and navigation branding."""
    st.set_page_config(page_title=f"{title} | DIG Research", page_icon="◈", layout="wide")
    st.markdown('''<style>
    .block-container{padding-top:3.8rem;max-width:1600px}
    h1{font-size:2.25rem!important;letter-spacing:-.06rem;font-weight:650!important}
    h2{font-size:1.35rem!important} h3{font-size:1.08rem!important}
    [data-testid="stMetric"]{background:#151e29;border:1px solid #253243;border-radius:6px;padding:14px}
    [data-testid="stMetricValue"]{font-family:ui-monospace,monospace;font-size:1.65rem}
    [data-testid="stSidebar"]{border-right:1px solid #253243}
    .eyebrow{color:#50d6b0;letter-spacing:.16em;font-size:11px;font-weight:700}
    .foot{border-top:1px solid #253243;margin-top:2rem;padding-top:1rem;color:#98a8bb;font-size:12px}
    [data-testid="stMetricLabel"] p{white-space:normal!important}
    @media(min-width:641px) and (max-width:1100px){
      [data-testid="stMetricValue"]{font-size:1.15rem!important}
      [data-testid="stMetric"]{padding:10px}
    }
    </style>''', unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("## ◈ DIG / RESEARCH")
        st.caption("STUDENT INVESTMENT WORKSPACE")
        st.divider()
        st.caption("Market → Sector → Stock → Price")
        st.caption("Understand the evidence. Test the assumptions.")
    st.markdown('<div class="eyebrow">DIG INVESTING / RESEARCH DESK</div>', unsafe_allow_html=True)
    st.title(title)
    st.caption(subtitle)

def footer() -> None:
    """Show the mandatory educational disclaimer."""
    st.markdown(f'<div class="foot">{DISCLAIMER}</div>', unsafe_allow_html=True)

def chart(fig, title: str = "") -> None:
    """Apply one readable theme to every Plotly chart."""
    fig.update_layout(template="plotly_dark", title=title, paper_bgcolor="#0c1118", plot_bgcolor="#0c1118", font_color="#bac7d7", colorway=["#50d6b0", "#6ea8fe", "#eebc6a", "#b89df2"], margin=dict(l=25,r=20,t=45,b=30), legend=dict(orientation="h",y=-.2), hovermode="x unified")
    fig.update_xaxes(gridcolor="#202c3b")
    fig.update_yaxes(gridcolor="#202c3b")
    st.plotly_chart(fig, width="stretch")
