"""Shared DIG identity, navigation and research presentation."""
from base64 import b64encode
from pathlib import Path
from html import escape
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
DISCLAIMER = "Research and educational tool. Not investment advice. Not a recommendation to buy or sell any security."

def stylesheet() -> str:
    """Load project-local typography and styles without external requests."""
    fonts = []
    for name, family, weights in [('body', 'DIG Sans', [400,500,600,700,800]), ('mono', 'DIG Mono', [400,500])]:
        for path, weight in zip(sorted((ROOT / 'assets/fonts').glob(f'{name}-*.ttf')), weights):
            encoded = b64encode(path.read_bytes()).decode()
            fonts.append(f"@font-face{{font-family:'{family}';src:url(data:font/ttf;base64,{encoded}) format('truetype');font-weight:{weight};font-style:normal;font-display:swap}}")
    return '\n'.join(fonts) + (ROOT / 'assets/styles.css').read_text()

def header(title: str, subtitle: str, home: bool = False) -> None:
    """Render DIG navigation and a compact research page heading."""
    st.set_page_config(page_title=f"{'Home' if home else title} | DIG", page_icon='D', layout='wide')
    st.markdown(f'<style>{stylesheet()}</style>', unsafe_allow_html=True)
    with st.sidebar:
        st.markdown('<div class="dig-brand">DIG<span>.</span></div><div class="brand-caption">Dig beneath the price.</div>', unsafe_allow_html=True)
        links = []
        for route, label, page_title in [('/', 'Home', ''), ('/Sectors', 'Sector screener', 'Sector screener'), ('/Stock', 'Stock research', 'Stock research'), ('/Options', 'Options lab', 'Options laboratory'), ('/Macro', 'Macro', 'Macro dashboard'), ('/Portfolio', 'Portfolio', 'Portfolio & rules')]:
            active = home if route == '/' else title == page_title
            current = ' aria-current="page"' if active else ''
            links.append(f'<a href="{route}" target="_self"{current}>{label}</a>')
        st.markdown('<nav class="dig-nav" aria-label="Research navigation">' + ''.join(links) + '</nav>', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-note">Independent thinking.<br>Evidence first.</div>', unsafe_allow_html=True)
    if not home:
        st.markdown('<div class="workspace-label">DIG / Research workspace</div>', unsafe_allow_html=True)
        st.title(title)
        st.caption(subtitle)

def source_note(status: str) -> None:
    """Keep dataset provenance visible without a full-size warning banner."""
    st.markdown(f'<div class="source-note">{escape(status)}</div>', unsafe_allow_html=True)

def footer() -> None:
    """Show the mandatory educational disclaimer."""
    st.markdown(f'<div class="foot">DIG Investing<br>{DISCLAIMER}</div>', unsafe_allow_html=True)

def chart(fig, title: str = '') -> None:
    """Apply the same restrained financial chart styling throughout the app."""
    fig.update_layout(template='plotly_dark', title=dict(text=title,font=dict(size=14)), paper_bgcolor='#101210', plot_bgcolor='#101210', font=dict(color='#b9c3af',family='Arial',size=11), colorway=['#c7d9a0','#8eacb8','#c99c77','#9994a9'], margin=dict(l=25,r=20,t=45,b=30), legend=dict(orientation='h',y=-.2), hovermode='x unified')
    palette = ['#c7d9a0','#8eacb8','#c99c77','#9994a9','#91b8a0','#b9b39c','#8f9e8a','#aa8f95','#b8c6ba','#9d997a','#789a9e']
    for index, trace in enumerate(fig.data):
        if trace.type == 'scatter':
            trace.line.color = palette[index % len(palette)]
        elif trace.type == 'pie':
            trace.marker.colors = palette
    fig.update_xaxes(gridcolor='#282e24',zerolinecolor='#384032')
    fig.update_yaxes(gridcolor='#282e24',zerolinecolor='#384032')
    st.plotly_chart(fig, width='stretch')
