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
