"""Multi-series charts, technical overlays and safe custom research formulas."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from src.ui.components import header,footer,chart
from src.ui.research import load_research,workspace_items,csv_download
from src.data.workspace import save_item
from src.data.universe import TICKERS
from src.data.fred import SERIES,get_fred
from src.quant.research import indicators
from src.quant.formulas import ALIASES,calculate_formula
header('Chart studio','Compare assets, test indicators and build your own snapshot ratios.')
prices,facts,table,rf=load_research()
from src.tour.panel import render_method_chart
render_method_chart()
price_tab,macro_tab,formula_tab=st.tabs(['Prices & indicators','Macro comparison','Formula builder'])
with price_tab:
    initial=st.query_params.get('ticker','AAPL')
    if initial not in TICKERS: initial='AAPL'
    with st.container(key='chart_symbol_picker'):
        symbols=st.multiselect('Compare symbols',TICKERS,default=list(dict.fromkeys([initial,'SPY'])),max_selections=8)
    a,b,c=st.columns(3)
    period=a.selectbox('Time range',['1M','3M','6M','1Y','5Y'],index=3)
    mode=b.selectbox('Chart transformation',['Rebase to 100','Return (%)','Adjusted price ($)','First / second ratio'])
    overlays=c.multiselect('Technical overlays',['SMA 20','SMA 50','SMA 200','EMA 20','Bollinger bands'],default=[])
    st.caption('Overlays apply to the first selected symbol. Ratios use the first two symbols; price histories have the same adjusted-close treatment.')
    if symbols:
        n={'1M':22,'3M':64,'6M':127,'1Y':253,'5Y':1261}[period]
        data=prices[symbols].dropna().tail(n)
        fig=go.Figure();base=data.iloc[0]
        if mode=='First / second ratio':
            if len(symbols)<2: st.info('Choose two or more symbols for a relative-price ratio.')
            else: fig.add_scatter(x=data.index,y=data[symbols[0]]/data[symbols[1]],name=f'{symbols[0]} / {symbols[1]}')
        else:
            transformed=data if mode=='Adjusted price ($)' else data/base*100 if mode=='Rebase to 100' else (data/base-1)*100
            for symbol in symbols: fig.add_scatter(x=data.index,y=transformed[symbol],name=symbol)
            ind=indicators(prices[symbols[0]])
            chosen=[x for x in overlays if x!='Bollinger bands']+(['Bollinger upper','Bollinger lower'] if 'Bollinger bands' in overlays else [])
            for name in chosen:
                values=ind[name].reindex(data.index)
                if mode!='Adjusted price ($)': values=values/base[symbols[0]]*100-(100 if mode=='Return (%)' else 0)
                fig.add_scatter(x=data.index,y=values,name=f'{symbols[0]} {name}',line=dict(dash='dot',width=1.4))
        with st.container(key='asset_comparison'):chart(fig,'Asset comparison')
        indicator=st.selectbox('Indicator panel',['None','RSI 14','MACD'])
        if indicator!='None':
            ind=indicators(prices[symbols[0]]).reindex(data.index)
            if indicator=='RSI 14':
                fig=px.line(ind,y='RSI 14');fig.add_hline(y=70,line_dash='dot');fig.add_hline(y=30,line_dash='dot');fig.update_yaxes(range=[0,100])
            else: fig=px.line(ind,y=['MACD','MACD signal'])
            chart(fig,f'{symbols[0]} / {indicator}')
        if st.checkbox('Show return correlations'):
            corr=prices[symbols].pct_change(fill_method=None).tail(n-1).corr()
            chart(px.imshow(corr,zmin=-1,zmax=1,color_continuous_scale='RdBu',text_auto='.2f'),'Daily return correlation')
        csv_download(data,'dig-chart-observations','chart_csv')
    else: st.info('Choose a stock or ETF to draw a chart.')
with macro_tab:
    chosen=st.multiselect('FRED series',list(SERIES),default=['DGS3MO','DGS2','DGS10'],format_func=lambda s:f'{s} · {SERIES[s]}')
    transform=st.radio('Macro transformation',['Original units','Rebase to 100'],horizontal=True)
    fig=go.Figure()
    for symbol in chosen:
        series,status=get_fred(symbol)
        st.caption(symbol+' / '+status)
        if len(series):
            # Each series retains its own release calendar; do not forward-fill economic releases.
            values=series if transform=='Original units' else series/series.iloc[0]*100 if series.iloc[0]!=0 else None
            if values is not None: fig.add_scatter(x=series.index,y=values,name=symbol)
    if chosen:
        chart(fig,'FRED observations / original release calendars')
        st.caption('Original units may differ across series. Rebasing changes the scale, not the release frequency. No missing dates are interpolated.')
with formula_tab:
    st.write('Create a ratio or score from metrics already in the research snapshot. Values use the displayed percentage units.')
    saved=workspace_items('formula')
    preset=st.selectbox('Formula template',['Growth / valuation','Risk-adjusted momentum','Profitability / valuation',*['Saved: '+n for n in saved]])
    templates={'Growth / valuation':'revenue_growth / pe','Risk-adjusted momentum':'return_3m / volatility','Profitability / valuation':'net_margin / ps'}
    default=saved[preset[7:]]['expression'] if preset.startswith('Saved: ') else templates[preset]
    expression=st.text_input('Formula',value=default,key='formula_'+preset,placeholder='For example: revenue_growth / pe')
    with st.expander('Available metric names'):
        st.dataframe(pd.DataFrame(ALIASES.items(),columns=['Name','Metric']),hide_index=True,width='stretch')
        st.caption('Allowed: metric names, finite numbers, parentheses, + − * /. No code, functions, powers or imports. Zero denominators and missing data produce N/A.')
    try:
        values=calculate_formula(table,expression)
        result=table[['Company','Sector']].assign(**{'Custom formula':values}).sort_values('Custom formula',ascending=False,na_position='last')
        st.dataframe(result.style.format({'Custom formula':'{:.4f}'},na_rep='Unavailable — missing source/history'),width='stretch',height=400)
        chart(px.bar(result.dropna().head(15).reset_index(),x='Ticker',y='Custom formula'),'Largest formula values / current snapshot')
        csv_download(result,'dig-custom-formula','formula_csv')
        name=st.text_input('Save formula as',value=preset[7:] if preset.startswith('Saved: ') else '')
        if st.button('Save formula'):
            try: save_item('formula',name,{'expression':expression});st.success('Formula saved locally.')
            except ValueError as e: st.error(str(e))
    except ValueError as e: st.warning(str(e))
st.caption('This studio uses the existing 52-symbol daily-price universe and cached FRED observations. Custom ratios describe the current annual-filing snapshot; they do not reconstruct historical valuation series.')
footer()
