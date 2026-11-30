"""Shared light fintech workspace, navigation and research presentation."""
from base64 import b64encode
from pathlib import Path
from html import escape
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
DISCLAIMER = 'Research and educational tool. Not investment advice. Not a recommendation to buy or sell any security.'
PAGES=[('/', 'Dashboard',''),('/Screener','Stock screener','Stock screener'),('/Sectors','Sector rotation','Sector screener'),('/Stock','Company snapshot','Stock research'),('/Watchlists','Watchlists','Watchlists'),('/Charts','Chart studio','Chart studio'),('/Portfolio','Portfolio','Portfolio & rules'),('/Macro','Macro dashboard','Macro dashboard'),('/Notebook','Notebook','Research notebook')]

@st.cache_data(show_spinner=False)
def font_faces() -> str:
    """Bundle local licensed fonts without runtime external font requests."""
    fonts=[]
    for name,family,weights in [('body','DIG Sans',[400,500,600,700,800]),('mono','DIG Mono',[400,500])]:
        for path,weight in zip(sorted((ROOT/'assets/fonts').glob(f'{name}-*.ttf')),weights):
            encoded=b64encode(path.read_bytes()).decode()
            fonts.append(f"@font-face{{font-family:'{family}';src:url(data:font/ttf;base64,{encoded}) format('truetype');font-weight:{weight};font-style:normal;font-display:swap}}")
    return '\n'.join(fonts)

@st.dialog('Search stocks, ETFs or tools')
def command_palette() -> None:
    """Offer keyboard-searchable stock/function navigation with a native shortcut."""
    from src.quant.research import COMPANIES
    from src.data.universe import TICKERS,SECTORS
    choices={f'{ticker} · {COMPANIES[ticker][0] if ticker in COMPANIES else SECTORS.get(ticker,"S&P 500")+" ETF"}':('pages/3_Stock.py' if ticker in COMPANIES else 'pages/8_Charts.py',ticker) for ticker in TICKERS}
    files={'/':'app.py','/Screener':'pages/6_Screener.py','/Sectors':'pages/2_Sectors.py','/Stock':'pages/3_Stock.py','/Watchlists':'pages/7_Watchlists.py','/Charts':'pages/8_Charts.py','/Portfolio':'pages/5_Portfolio.py','/Macro':'pages/4_Macro.py','/Notebook':'pages/9_Notebook.py'}
    choices.update({f'Tool · {label}':(files[route],None) for route,label,_ in PAGES})
    selected=st.selectbox('Search',list(choices),index=None,placeholder='Type a company, ticker or function')
    if st.button('Open',type='primary',disabled=selected is None):
        path,ticker=choices[selected]
        st.switch_page(path,query_params={'ticker':ticker} if ticker else None)
    st.caption('Cmd/Ctrl+K opens this search from any page. All listed symbols are in the cached demo universe.')

def header(title: str,subtitle: str,home: bool=False) -> None:
    """Render the shared navigation and the keyboard-driven search bar."""
    from src.ui.intro import drill_image, home_entrance
    st.set_page_config(page_title=f'{"Dashboard" if home else title} | DIG',page_icon=str(ROOT/'assets/dig-drill.svg'),layout='wide')
    st.markdown(f'<style>{font_faces()+(ROOT/"assets/styles.css").read_text()}</style>',unsafe_allow_html=True)
    with st.sidebar:
        st.markdown(f'<div class="dig-brand"><span class="brand-mark"><img src="{drill_image()}" alt="DIG drill mark"/></span>DIG</div><div class="brand-caption">Dig beneath the price.</div>',unsafe_allow_html=True)
        compact_labels={'/Screener':'Screener','/Sectors':'Sectors','/Stock':'Companies','/Charts':'Charts','/Macro':'Macro','/Options':'Options'}
        links=[]
        for i,(route,label,page_title) in enumerate(PAGES):
            if i==0: links.append('<div class="nav-section">WORKSPACE</div>')
            if i==2: links.append('<div class="nav-section">RESEARCH</div>')
            active=home if route=='/' else title==page_title
            current=(' aria-current="page"' if active else '')+(' data-tour-id="notebook_nav"' if route=='/Notebook' else '')
            links.append(f'<a href="{route}" target="_self" aria-label="{label}" title="{label}"{current}>{compact_labels.get(route,label)}</a>')
        st.markdown('<nav class="dig-nav" aria-label="Research navigation">'+''.join(links)+'</nav>',unsafe_allow_html=True)
        from src.tour.state import sidebar
        sidebar()
        st.markdown('<div class="sidebar-note">Local research workspace<br>Daily prices · Annual filings<br>Saved lists stay on this computer.</div>',unsafe_allow_html=True)
    from src.tour.state import init
    init()
    if home and not st.session_state.tour_active:
        home_entrance()
        st.html('<div id="research-desk"></div>')
    a,b=st.columns([4,1])
    with a:
        if st.button('Search stocks, ETFs or tools',icon=':material/search:',shortcut='Mod+K',width='stretch',key='command_search'):
            command_palette()
    b.markdown('<div class="topbar-note">DIG Investing</div>',unsafe_allow_html=True)
    if not st.session_state.tour_active:
        from src.ui.notebook import add_note
        add_note(title)
    from src.tour.panel import render_tour_panel
    page={'Dashboard':'Home','Macro dashboard':'Macro','Portfolio & rules':'Portfolio','Sector screener':'Sectors','Stock screener':'Screener','Chart studio':'Charts','Stock research':'Stock'}.get(title,title)
    render_tour_panel('Home' if home else page)
    if home and not st.session_state.tour_active:
        from src.tour.panel import render_saved_records
        render_saved_records()
    if not home:
        st.title(title)
        st.caption(subtitle)

def source_note(status: str) -> None:
    """Keep source dates visible without an oversized data warning banner."""
    st.markdown(f'<div class="source-note">{escape(status)}</div>',unsafe_allow_html=True)

def footer() -> None:
    """Display the educational scope on every research screen."""
    hover_cleanup=st.components.v2.component('dig_hover_cleanup',js=(ROOT/'assets/chart-hover.js').read_text(),isolate_styles=False)
    hover_cleanup(key='dig_hover_cleanup')
    st.markdown(f'<div class="foot">DIG Investing · Local research workspace<br>{DISCLAIMER}</div>',unsafe_allow_html=True)

def chart(fig,title: str='') -> None:
    """Use white financial charts, blue emphasis and consistent series colours."""
    palette=['#465fff','#12b76a','#0ba5ec','#f79009','#9b8afb','#ee7094','#6172f3','#6b9b6d','#b7a56c','#8098a9','#a07ab2']
    fig.update_layout(template='plotly_white',title=dict(text=title,font=dict(size=13,color='#344054')),paper_bgcolor='#ffffff',plot_bgcolor='#ffffff',height=fig.layout.height or 380,font=dict(color='#667085',family='Arial',size=10),colorway=palette,margin=dict(l=15,r=12,t=38,b=25),legend=dict(orientation='h',y=-.18),hovermode='x unified')
    for index,trace in enumerate(fig.data):
        if trace.type=='scatter':
            trace.line.color=palette[index%len(palette)]
            if trace.fill=='tozeroy': trace.fillcolor='rgba(70,95,255,0.06)'
        elif trace.type=='pie': trace.marker.colors=palette
    fig.update_xaxes(gridcolor='#f0f2f6',zerolinecolor='#e4e7ec')
    fig.update_yaxes(gridcolor='#f0f2f6',zerolinecolor='#e4e7ec')
    # A zero-filled area must not force a financial time series to a zero baseline.
    import numpy as np
    axes={}
    line_axes={t.yaxis or 'y' for t in fig.data if t.type=='scatter' and t.mode!='markers'}
    for trace in fig.data:
        if trace.type=='scatter' and (trace.yaxis or 'y') in line_axes and trace.y is not None:
            if trace.fill=='tozeroy':trace.fill=None
            values=np.asarray(trace.y,dtype=float);values=values[np.isfinite(values)]
            if len(values):axes.setdefault(trace.yaxis or 'y',[]).extend(values)
    for axis,values in axes.items():
        existing=getattr(fig.layout,'yaxis'+axis[1:],None)
        if existing is not None and existing.range is not None:continue
        low,high=min(values),max(values);pad=(high-low)*.05 or max(abs(low)*.05,.01)
        fig.update_layout(**{('yaxis'+axis[1:]):dict(range=[low-pad,high+pad],autorange=False)})
    fig.update_layout(hovermode='closest',hoverdistance=15,legend=dict(y=-.3))
    # Plotly point labels stay beside their points; the legend has its own lower row.
    fig.update_traces(hoverlabel=dict(namelength=24))
    st.plotly_chart(fig,width='stretch')


def metric_value(value,fmt=',.2f',prefix='',suffix=''):
    """Do not format NaN or missing history as a financial observation."""
    import math
    try:return prefix+format(float(value),fmt)+suffix if math.isfinite(float(value)) else 'Unavailable — source/history required'
    except (ValueError,TypeError):return 'Unavailable — source/history required'
