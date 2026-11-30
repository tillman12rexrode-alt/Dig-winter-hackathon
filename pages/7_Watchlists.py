"""Named local watchlists with configurable columns and on-screen conditions."""
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from src.ui.components import header,footer,chart
from src.ui.research import load_research,workspace_items,csv_download
from src.data.workspace import save_item,delete_item
from src.quant.research import check_conditions
header('Watchlists','Keep the stocks and ETFs you want to follow, with the metrics you choose.')
prices,facts,table,rf=load_research(include_etfs=True)
lists=workspace_items('watchlist')
with st.expander('Create a watchlist',expanded=not bool(lists)):
    with st.form('create_watchlist'):
        new_name=st.text_input('New watchlist name',placeholder='For example: December research')
        new_tickers=st.multiselect('Choose stocks and ETFs',table.index.tolist(),format_func=lambda t:f'{t} · {table.loc[t,"Company"]}')
        if st.form_submit_button('Create watchlist',type='primary'):
            if new_name.strip() in lists: st.error('That name already exists. Choose another name or edit the existing list below.')
            else:
                try:
                    save_item('watchlist',new_name,{'tickers':new_tickers,'notes':''})
                    st.session_state.active_watchlist=new_name.strip()
                    st.rerun()
                except ValueError as e: st.error(str(e))
if not lists: st.info('Create your first list to begin. Lists stay in this local installation.');footer();st.stop()
if st.session_state.get('active_watchlist') not in lists: st.session_state.pop('active_watchlist',None)
name=st.selectbox('Watchlist',list(lists),key='active_watchlist')
config=lists[name]
tickers=st.multiselect('List symbols',table.index.tolist(),default=[t for t in config.get('tickers',[]) if t in table.index],format_func=lambda t:f'{t} · {table.loc[t,"Company"]}',key='members_'+name)
defaults=['Company','Price ($)','1D return (%)','1M return (%)','P/E','RSI 14','Annual volatility (%)']
columns=st.multiselect('Visible columns',list(table.columns),default=[c for c in config.get('columns',defaults) if c in table],key='watch_columns_'+name)
notes=st.text_area('Research notes',value=config.get('notes',''),key='watch_notes_'+name,height=80,max_chars=5000)
view=table.loc[tickers,columns]
if len(view): st.dataframe(view.style.format(precision=2,na_rep='Unavailable — missing source/history'),width='stretch',height=min(550,80+36*len(view)))
else: st.info('This list is empty. Choose a few stocks or ETFs above and save your changes.')
a,b,c=st.columns([1,1,2])
with a: csv_download(view,'dig-watchlist','watch_csv')
with b: st.download_button('Export list JSON',json.dumps({'name':name,'tickers':tickers,'columns':columns,'notes':notes},indent=2),file_name='dig-watchlist.json',mime='application/json')
with c:
    stock=st.selectbox('Inspect a symbol',tickers,index=None)
    if stock and st.button('Open research',key='watch_open'):
        if stock in {'SPY','XLK','XLF','XLV','XLE','XLI','XLY','XLP','XLU','XLB','XLRE','XLC'}: st.switch_page('pages/8_Charts.py',query_params={'ticker':stock})
        else: st.switch_page('pages/3_Stock.py',query_params={'ticker':stock})
st.subheader('Conditions to watch')
st.caption('These conditions are evaluated against the latest cached snapshot when you open this page. They are not background alerts and do not send notifications.')
metric_options=table.select_dtypes(include='number').columns.tolist()
conditions=st.data_editor(pd.DataFrame(config.get('conditions',[]),columns=['Ticker','Metric','Condition','Threshold']),num_rows='dynamic',hide_index=True,key='conditions_'+name,column_config={'Ticker':st.column_config.SelectboxColumn(options=tickers,required=True),'Metric':st.column_config.SelectboxColumn(options=metric_options,required=True,width='large'),'Condition':st.column_config.SelectboxColumn(options=['Above','Below'],required=True),'Threshold':st.column_config.NumberColumn(required=True)})
valid=True
try:
    checked=check_conditions(table,conditions.to_dict('records'),tickers)
    if len(checked): st.dataframe(checked.style.format(na_rep="Unavailable — source/history required"),hide_index=True,width='stretch')
except ValueError as e:
    valid=False;st.warning(str(e))
if st.button('Save watchlist changes',type='primary',disabled=not valid):
    try:
        save_item('watchlist',name,{'tickers':tickers,'columns':columns,'notes':notes,'conditions':conditions.to_dict('records')})
        st.success('Saved. Symbols, notes, columns and conditions will remain after restart.')
    except ValueError as e: st.error(str(e))
if tickers:
    st.subheader('Compare list performance')
    period=st.radio('Comparison window',['1M','3M','6M','1Y','5Y'],index=3,horizontal=True)
    n={'1M':22,'3M':64,'6M':127,'1Y':253,'5Y':1261}[period]
    data=prices[tickers].dropna().tail(n)
    if len(data)>1: chart(px.line(data/data.iloc[0]*100),'Adjusted-price performance / rebased to 100')
with st.expander('Remove this watchlist'):
    confirm=st.checkbox(f'Remove “{name}” from this local workspace',key='remove_'+name)
    if st.button('Remove list',disabled=not confirm):
        try: delete_item('watchlist',name);st.rerun()
        except ValueError as e: st.error(str(e))
st.caption('Daily adjusted prices and annual fundamentals. ETFs have price-derived metrics only; their company-fundamental fields are N/A. Saved lists are local and shared by users of this installation.')
footer()
