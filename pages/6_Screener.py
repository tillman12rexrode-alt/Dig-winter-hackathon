"""A configurable stock screener over the existing fixed universe."""
import pandas as pd
import plotly.express as px
import streamlit as st
from src.ui.components import header,footer,chart
from src.ui.research import load_research,workspace_items,add_to_watchlist,csv_download
from src.data.workspace import save_item
from src.quant.research import filter_table
header('Stock screener','Build a screen, compare the matches and keep a research shortlist.')
prices,facts,table,rf=load_research()
from src.tour.panel import screener_framework
table,unsuitable,method_rules=screener_framework(table)
saved=workspace_items('screen')
PRESETS={
'Explore all':[],
'Profitable quality':[{'Metric':'Net margin (%)','Operator':'>','Value':10.},{'Metric':'ROE (%)','Operator':'>','Value':15.}],
'Positive momentum':[{'Metric':'3M return (%)','Operator':'>','Value':0.},{'Metric':'Above SMA 200 (%)','Operator':'>','Value':0.}],
'Lower volatility':[{'Metric':'Annual volatility (%)','Operator':'<','Value':25.},{'Metric':'Beta','Operator':'<','Value':1.}],
'Value ratios':[{'Metric':'P/E','Operator':'>','Value':0.},{'Metric':'P/E','Operator':'<','Value':25.}],
}
if method_rules is not None: PRESETS={'Guided method':method_rules,**PRESETS}
left,right=st.columns([2,3])
choice=left.selectbox('Start with a screen',list(PRESETS)+[f'Saved: {n}' for n in saved])
config=saved[choice[7:]] if choice.startswith('Saved: ') else {'rules':PRESETS[choice]}
query=right.text_input('Find a company or ticker',value=config.get('query',''),key='query_'+choice,placeholder='For example: Apple or AAPL')
sectors=st.multiselect('Sectors',sorted(table.Sector.unique()),default=config.get('sectors',[]),key='sectors_'+choice,placeholder='All sectors')
with st.container(border=True,key="panel_filters"):
    st.subheader('Filters')
    mode=st.radio('Match conditions',['All','Any'],index=['All','Any'].index(config.get('mode','All')),horizontal=True,key='mode_'+choice)
    metric_options=table.select_dtypes(include='number').columns.tolist()
    rules=st.data_editor(pd.DataFrame(config.get('rules',[]),columns=['Metric','Operator','Value']),num_rows='dynamic',hide_index=True,width='stretch',key='rules_'+choice,column_config={
        'Metric':st.column_config.SelectboxColumn(options=metric_options,required=True,width='large'),
        'Operator':st.column_config.SelectboxColumn(options=['>','>=','<','<=','=='],required=True,width='small'),
        'Value':st.column_config.NumberColumn(required=True,width='small')})
    st.caption('Add a row to test any numeric metric. Active filters exclude missing values; they never treat N/A as zero. Ratios use annual filings, not analyst estimates.')
base=table
if sectors: base=base[base.Sector.isin(sectors)]
if query.strip(): base=base[base.index.str.contains(query.strip(),case=False,regex=False)|base.Company.str.contains(query.strip(),case=False,regex=False)]
try: result=filter_table(base,rules.to_dict('records'),mode)
except ValueError as e: st.warning(str(e));footer();st.stop()
columns=st.multiselect('Table columns',list(table.columns),default=config.get('columns',['Company','Sector','Price ($)','1D return (%)','3M return (%)','P/E','Revenue growth (%)','Net margin (%)','RSI 14','Annual volatility (%)']),key='columns_'+choice)
st.markdown(f'### {len(result)} matching stocks')
display=result[columns].copy()
for metric in unsuitable:
    if metric in display:display[metric]='Not applicable to this business type'
with st.container(key='screen_results'):
    st.dataframe(display.style.format(precision=2,na_rep='Unavailable — missing source/history'),width='stretch',height=440)
a,b,c=st.columns([1,1,2])
with a: csv_download(result[columns],'dig-screen','screen_csv')
with b: add_to_watchlist(result.index.tolist(),'screen_watchlist')
with c:
    selected=st.selectbox('Open company',result.index.tolist(),index=None,placeholder='Choose a matching stock')
    if selected and st.button('Open stock research',key='open_screen_stock'):
        st.switch_page('pages/3_Stock.py',query_params={'ticker':selected})
with st.expander('Save this screen'):
    name=st.text_input('Screen name',value=choice[7:] if choice.startswith('Saved: ') else '')
    if st.button('Save screen',type='primary'):
        try:
            save_item('screen',name,{'rules':rules.to_dict('records'),'mode':mode,'sectors':sectors,'query':query,'columns':columns})
            st.success('Screen saved in this local workspace. It will be available after refresh.')
        except ValueError as e: st.error(str(e))
if len(result):
    with st.expander('Explore the matches on a scatter chart',expanded=True):
        a,b,c=st.columns(3)
        x=a.selectbox('Horizontal metric',metric_options,index=metric_options.index('Revenue growth (%)'))
        y=b.selectbox('Vertical metric',metric_options,index=metric_options.index('P/E'))
        color=c.selectbox('Colour by',['Sector',*metric_options])
        plot=result.reset_index().dropna(subset=[x,y])
        if len(plot): chart(px.scatter(plot,x=x,y=y,color=color,hover_name='Ticker',hover_data=['Company'],size_max=22),'Compare the current snapshot')
        else: st.info('No complete observations for those axes. Try another metric.')
st.caption('40 fixed large-cap stocks. Price/market-cap measures use adjusted daily closes and dated SEC shares. A matching stock is a research candidate, not a recommendation.')
footer()
