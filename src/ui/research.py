"""Common data loading, downloads and local watchlist actions."""
from io import BytesIO
import pandas as pd
import streamlit as st
from src.data.prices import get_prices
from src.data.sec import get_fundamentals
from src.data.fred import risk_free
from src.data.workspace import load_items,save_item
from src.quant.research import research_table
from src.ui.components import source_note,footer

@st.cache_data(show_spinner=False)
def cached_table(prices: pd.DataFrame,facts: pd.DataFrame,rf: float, include_etfs: bool=False) -> pd.DataFrame:
    """Reuse derived analytics while the source observations remain unchanged."""
    return research_table(prices,facts,rf,include_etfs)

def load_research(include_etfs: bool=False) -> tuple[pd.DataFrame,pd.DataFrame,pd.DataFrame,float]:
    """Load only the existing cached source data and derived snapshot."""
    prices,status=get_prices();source_note(status)
    if prices.empty: st.info('No price observations are available.');footer();st.stop()
    facts,_=get_fundamentals();rf,_=risk_free()
    return prices,facts,cached_table(prices,facts,rf,include_etfs),rf

def workspace_items(kind: str) -> dict[str,dict]:
    """Surface an unavailable workspace as an inline error, without a traceback."""
    try: return load_items(kind)
    except ValueError as e: st.error(str(e));return {}

def add_to_watchlist(tickers: list[str],key: str) -> None:
    """Offer a named save action; merge chosen tickers without losing old ones."""
    lists=workspace_items('watchlist')
    with st.popover('Add to watchlist',icon=':material/bookmark_add:'):
        selection=st.selectbox('Destination',['Create a new list',*lists],key=key+'_destination')
        name=st.text_input('Watchlist name',key=key+'_name') if selection=='Create a new list' else selection
        st.caption(f'{len(tickers)} ticker(s) will be added. Existing tickers remain in the list.')
        if st.button('Save tickers',key=key+'_save',disabled=not tickers):
            try:
                old=lists.get(name,{})
                merged=list(dict.fromkeys([*old.get('tickers',[]),*tickers]))
                save_item('watchlist',name,{**old,'tickers':merged})
                st.success(f'Saved {len(merged)} tickers to {name.strip()}.')
            except ValueError as e: st.error(str(e))

def workbook_bytes(frame: pd.DataFrame) -> bytes:
    """Create a workbook table with formula-like text explicitly kept as text."""
    from openpyxl.styles import Font, PatternFill
    buffer=BytesIO()
    with pd.ExcelWriter(buffer,engine='openpyxl') as writer:
        frame.to_excel(writer,na_rep="Unavailable",sheet_name='Research data')
        sheet=writer.book['Research data']
        sheet.freeze_panes='B2';sheet.auto_filter.ref=sheet.dimensions
        for row in sheet:
            for cell in row:
                if isinstance(cell.value,str) and cell.value.startswith(('=','+','-','@')): cell.data_type='s'
        for cell in sheet[1]:
            cell.font=Font(color='FFFFFF',bold=True);cell.fill=PatternFill('solid',fgColor='465FFF')
        for column in sheet.columns:
            letter=column[0].column_letter
            sheet.column_dimensions[letter].width=min(38,max(14,max(len(str(c.value or '')) for c in column)+2))
        notes=writer.book.create_sheet('Read me')
        notes.append(['DIG Investing','Research and educational tool. Not investment advice.'])
        notes.append(['Data scope','Daily adjusted prices; annual SEC data; a fixed educational universe.'])
        notes.append(['Dates','See the application source panel for the observation and filing periods.'])
        notes.append(['Missing data','Unavailable values are labelled, never assumed to be zero.'])
        notes.column_dimensions['A'].width=20;notes.column_dimensions['B'].width=100
    return buffer.getvalue()

def csv_download(frame: pd.DataFrame,name: str,key: str) -> None:
    """Offer the displayed dataset in CSV and styled workbook formats."""
    # Prefix formula-like strings so spreadsheet applications treat them as text.
    safe=frame.copy()
    for column in safe.select_dtypes(include=['object','string']).columns:
        safe[column]=safe[column].map(lambda v: "'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v)
    safe.index=safe.index.map(lambda v: "'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v)
    with st.popover('Export table',icon=':material/download:'):
        st.download_button('CSV',safe.to_csv(na_rep="Unavailable").encode(),file_name=name+'.csv',mime='text/csv',key=key)
        st.download_button('Workbook (.xlsx)',workbook_bytes(frame),file_name=name+'.xlsx',mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',key=key+'_xlsx')
