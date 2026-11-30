"""Indicator definitions, filtering, safe formulas and durable user state."""
import json
import numpy as np
import pandas as pd
import pytest
from src.data import workspace
from src.quant.research import indicators,technical_metrics,filter_table,TECHNICAL_DEFINITIONS,research_table
from src.quant.formulas import calculate_formula
from src.quant.portfolio import portfolio_history

def test_rsi_wilder_seed_and_flat_market():
    up=pd.Series(np.arange(1.,61.));down=up.iloc[::-1].reset_index(drop=True);flat=pd.Series(10.,index=up.index)
    assert indicators(up)['RSI 14'].iloc[-1]==100
    assert indicators(down)['RSI 14'].iloc[-1]==0
    assert indicators(flat)['RSI 14'].iloc[-1]==50
    assert indicators(up)['RSI 14'].iloc[:14].isna().all()
    assert indicators(flat)['MACD'].iloc[-1]==pytest.approx(0)
    assert indicators(flat)['Bollinger upper'].iloc[-1]==10

def test_price_metrics_exact_intervals_and_coverage():
    s=pd.Series(np.arange(100.,500.))
    m=technical_metrics(s,s,.04)
    assert set(m)==set(TECHNICAL_DEFINITIONS)
    assert m['1D return (%)']==pytest.approx((499/498-1)*100)
    assert m['3M vs SPY (pp)']==pytest.approx(0)
    assert m['SMA 200 ($)']==pytest.approx(s.tail(200).mean())
    assert np.isnan(m['3Y CAGR (%)'])
    assert m['Correlation vs SPY']==pytest.approx(1)

def test_filter_missing_values_and_boolean_mode():
    frame=pd.DataFrame({'P/E':[10.,30.,np.nan],'Beta':[1.5,.5,.8]},index=['A','B','C'])
    rules=[{'Metric':'P/E','Operator':'<','Value':20},{'Metric':'Beta','Operator':'<','Value':1}]
    assert filter_table(frame,rules,'All').empty
    assert filter_table(frame,rules,'Any').index.tolist()==['A','B','C']
    assert filter_table(frame,rules[:1]).index.tolist()==['A']
    with pytest.raises(ValueError): filter_table(frame,[{'Metric':'P/E','Operator':'>','Value':np.nan}])
    with pytest.raises(ValueError): filter_table(frame,[{'Metric':'Unknown','Operator':'>','Value':0}])

def test_formulas_no_execution_and_zero_denominators():
    frame=pd.DataFrame({'P/E':[10.,0.,np.nan],'Revenue growth (%)':[20.,10.,5.]},index=['A','B','C'])
    result=calculate_formula(frame,'(revenue_growth + 10) / pe')
    assert result.iloc[0]==3 and result.iloc[1:].isna().all()
    assert calculate_formula(frame,'1 / 0').isna().all()
    for malicious in ['__import__("os").system("id")','pe.__class__','pe[0]','2 ** 100','[x for x in pe]']:
        with pytest.raises(ValueError): calculate_formula(frame,malicious)

def test_workspace_roundtrip_and_delete_does_not_reseed():
    assert 'Starter list' in workspace.load_items('watchlist')
    payload={'tickers':['AAPL','MSFT'],'columns':['P/E'],'notes':'Check earnings','conditions':[]}
    workspace.save_item('watchlist','My research',payload)
    assert workspace.load_items('watchlist')['My research']==payload
    workspace.save_item('screen','Quality',{'rules':[{'Metric':'P/E','Operator':'<','Value':20}]})
    assert 'Quality' in workspace.load_items('screen')
    workspace.delete_item('watchlist','Starter list')
    assert 'Starter list' not in workspace.load_items('watchlist')
    with pytest.raises(ValueError): workspace.save_item('watchlist',' ',{})

def test_buy_and_hold_uses_starting_weights_and_cash():
    p=pd.DataFrame({'AAPL':[100.,200.],'MSFT':[100.,50.],'SPY':[100.,110.]})
    h=pd.DataFrame({'ticker':['AAPL','MSFT'],'weight':[25.,25.]})
    assert portfolio_history(p,h,10000).tolist()==[10000.,11250.]
    assert portfolio_history(p,h.iloc[:0],10000).tolist()==[10000.,10000.]

def test_exports_are_real_workbook_and_pdf():
    from io import BytesIO
    from openpyxl import load_workbook
    from src.ui.research import workbook_bytes
    from src.ui.reports import snapshot_pdf
    frame=pd.DataFrame({'Note':['=1+1'],'Metric':[2.]},index=['AAPL'])
    book=load_workbook(BytesIO(workbook_bytes(frame)))
    assert book['Research data']['B2'].data_type=='s'
    assert book['Research data']['B2'].value=='=1+1'
    assert 'Read me' in book.sheetnames
    p=pd.Series([100.,101.,102.],index=pd.date_range('2025-01-01',periods=3))
    pdf=snapshot_pdf('AAPL','Apple','Consumer devices and services.',{'P/E':20.,'Missing':np.nan},p,pd.DataFrame())
    assert pdf.startswith(b'%PDF-') and len(pdf)>5000

def test_conditions_unknown_values_and_invalid_rows():
    from src.quant.research import check_conditions
    frame=pd.DataFrame({'P/E':[12.,np.nan]},index=['AAPL','MSFT'])
    rows=[{'Ticker':'AAPL','Metric':'P/E','Condition':'Below','Threshold':15},{'Ticker':'MSFT','Metric':'P/E','Condition':'Above','Threshold':1}]
    checked=check_conditions(frame,rows,['AAPL','MSFT'])
    assert checked.Status.tolist()==['Triggered','N/A']
    with pytest.raises(ValueError):check_conditions(frame,[{'Ticker':'AAPL','Metric':'P/E','Condition':'Above','Threshold':np.inf}],['AAPL'])
    with pytest.raises(ValueError):calculate_formula(frame,'9'*200)
