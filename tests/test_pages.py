"""Smoke-test every page and meaningful options interaction without network."""
from pathlib import Path
import socket
import pytest
from streamlit.testing.v1 import AppTest
from src.data import cache

@pytest.mark.parametrize('page',['app.py',*[str(p) for p in sorted(Path('pages').glob('*.py'))]])
def test_pages_offline(page,tmp_path,monkeypatch):
    monkeypatch.setenv('DIG_OFFLINE','1')
    monkeypatch.setattr(cache,'DB',tmp_path/'empty.db')
    def denied(*args,**kwargs): raise AssertionError('Unexpected network call')
    monkeypatch.setattr(socket.socket,'connect',denied)
    app=AppTest.from_file(page).run(timeout=30)
    assert not app.exception
    assert any('Not investment advice' in m.value for m in app.markdown)

def test_options_controls():
    app=AppTest.from_file('pages/1_Options.py').run(timeout=30)
    app.selectbox[1].select('put').run()
    app.selectbox[2].select('gamma').run()
    app.selectbox[3].select('Covered call').run()
    assert not app.exception
    app.number_input(key='market').set_value(100000.).run()
    assert any('Market price must be' in w.value for w in app.warning)

def test_sector_and_stock_selectors():
    app=AppTest.from_file('pages/2_Sectors.py').run(timeout=30)
    app.selectbox[0].select('XLK').run()
    assert not app.exception
    assert 'AAPL' in app.dataframe[1].value['Ticker'].values
    app=AppTest.from_file('pages/3_Stock.py').run(timeout=30)
    for period in ['1M','3M','6M','1Y','5Y']:
        app.radio[0].set_value(period).run()
        assert not app.exception
    app.selectbox[0].select('XOM').run()
    assert not app.exception

def test_screener_presets_and_watchlist_creation():
    from src.data.workspace import load_items
    app=AppTest.from_file('pages/6_Screener.py').run(timeout=30)
    initial=len(app.dataframe[1].value) if len(app.dataframe)>1 else None
    app.selectbox[0].select('Lower volatility').run()
    assert not app.exception
    # The filter table is the first data editor; the results are the next dataframe.
    result=app.dataframe[1].value
    if len(result): assert (result['Annual volatility (%)']<25).all()
    app=AppTest.from_file('pages/7_Watchlists.py').run(timeout=30)
    app.text_input[0].set_value('Test research')
    app.multiselect[0].set_value(['AAPL','MSFT'])
    create=next(b for b in app.button if b.label=='Create watchlist')
    create.click().run()
    assert not app.exception
    assert load_items('watchlist')['Test research']['tickers']==['AAPL','MSFT']

def test_all_cash_saved_allocation():
    from src.data.workspace import save_item
    save_item('portfolio','Cash only',{'holdings':[]})
    app=AppTest.from_file('pages/5_Portfolio.py').run(timeout=30)
    app.selectbox[0].select('Cash only').run()
    assert not app.exception
    cash=next(m for m in app.metric if m.label=='Cash weight')
    assert cash.value=='100.0%'

def test_command_palette_opens():
    app=AppTest.from_file('app.py').run(timeout=30)
    app.button(key='command_search').click().run()
    assert not app.exception
    assert any(s.label=='Search' for s in app.selectbox)
