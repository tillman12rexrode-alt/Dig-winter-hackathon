"""Offline safety, parser selection, and missing-data regressions."""
import socket
import numpy as np
import pandas as pd
import pytest
from src.data import cache
from src.data.prices import get_prices
from src.data.fred import get_fred,SERIES
from src.data.sec import get_fundamentals,parse_facts
from src.quant.fundamentals import stock_metrics

def test_seed_only_with_network_forbidden(tmp_path,monkeypatch):
    monkeypatch.setattr(cache,'DB',tmp_path/'empty.db')
    monkeypatch.setenv('DIG_OFFLINE','1')
    def denied(*args,**kwargs): raise AssertionError('Network is forbidden in this test')
    monkeypatch.setattr(socket.socket,'connect',denied)
    prices,status=get_prices(True)
    assert prices.shape[1]==52 and len(prices)>1000 and 'seed' in status
    for s in SERIES:
        series,status=get_fred(s,True);assert len(series)>12 and 'seed' in status
    facts,status=get_fundamentals(True);assert facts.ticker.nunique()>=39
    assert np.isfinite(stock_metrics('AAPL',prices,facts,.04)['Beta'])

def test_cache_roundtrip_and_expiry(tmp_path,monkeypatch):
    import sqlite3
    monkeypatch.setattr(cache,'DB',tmp_path/'cache.db')
    cache.write('test',{'value':1})
    assert cache.read('test')==({'value':1},True)
    with sqlite3.connect(cache.DB) as con: con.execute("UPDATE cache SET fetched='2000-01-01T00:00:00+00:00'")
    assert cache.read('test')==({'value':1},False)

def test_sec_ignores_quarter_and_uses_restatement():
    facts=[dict(start='2024-01-01',end='2024-12-31',filed='2025-02-01',form='10-K',val=100,accn='a'),dict(start='2024-01-01',end='2024-12-31',filed='2025-03-01',form='10-K/A',val=110,accn='b'),dict(start='2025-01-01',end='2025-03-31',filed='2025-05-01',form='10-Q',val=40,accn='c')]
    p={'cik':1,'facts':{'us-gaap':{'Revenues':{'units':{'USD':facts}}}}}
    rows=parse_facts(p,'TEST');assert len(rows)==1 and rows[0]['value']==110 and rows[0]['accession']=='b'

def test_mismatched_periods_are_unavailable():
    prices=pd.DataFrame({'AAPL':np.arange(1,301),'SPY':np.arange(1,301)})
    facts=pd.DataFrame([dict(ticker='AAPL',metric='net_income',value=10,period='2025-12-31'),dict(ticker='AAPL',metric='assets',value=100,period='2024-12-31')])
    assert np.isnan(stock_metrics('AAPL',prices,facts,.04)['ROA (%)'])

def test_sec_prefers_diluted_to_basic():
    common=dict(start='2024-01-01',end='2024-12-31',filed='2025-02-01',form='10-K',accn='a')
    p={'cik':1,'facts':{'us-gaap':{name:{'units':{'USD/shares':[{**common,'val':value}]}} for name,value in [('EarningsPerShareDiluted',4),('EarningsPerShareBasic',5)]}}}
    assert parse_facts(p,'TEST')[0]['value']==4
