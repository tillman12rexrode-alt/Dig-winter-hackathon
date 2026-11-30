import numpy as np
import pandas as pd
import pytest
from src.quant.metrics import risk,total_return
from src.quant.sector_score import zscore,score_sectors
from src.data.universe import TICKERS

def test_beta_self_and_drawdown():
    p=pd.Series(100*np.exp(np.cumsum(np.random.default_rng(7).normal(0,.01,300))))
    r=risk(p,p)
    assert r['beta']==pytest.approx(1)
    assert r['volatility']>0
    assert -1<r['max_drawdown']<0
    assert np.isnan(total_return(p,400))

def test_zscore_and_weights():
    assert zscore(pd.Series([1.,1.,1.])).tolist()==[0,0,0]
    rng=np.random.default_rng(9)
    p=pd.DataFrame(100*np.exp(np.cumsum(rng.normal(.0002,.01,(300,len(TICKERS))),axis=0)),columns=TICKERS)
    s=score_sectors(p)
    assert len(s)==11 and s.Composite.notna().all()
    assert np.allclose(s.Composite,.4375*s.Momentum_z+.3125*s.Relative_strength_z-.25*s.Volatility_z)

from src.quant.portfolio import validate_holdings,compliance
from src.quant.fundamentals import peer_percentile

def test_portfolio_rules_and_validation():
    h=pd.DataFrame({'ticker':['AAPL','MSFT','NVDA'],'weight':[25.,25.,10.]})
    valid=validate_holdings(h)
    assert compliance(valid,{'AAPL':3,'MSFT':3,'NVDA':3})['Sector ≤50%']=='FAIL'
    assert compliance(valid,{})['Market cap ≥$2B (proxy)']=='UNKNOWN'
    with pytest.raises(ValueError): validate_holdings(pd.DataFrame({'ticker':['AAPL','AAPL'],'weight':[20,20]}))
    with pytest.raises(ValueError): validate_holdings(pd.DataFrame({'ticker':['AAPL'],'weight':[101]}))
    assert peer_percentile(10,[5,15])[0]==50


def test_seed_beta_independent_reference_and_positive_large_caps():
    p=pd.read_csv('data/seed/prices.csv',index_col='date',parse_dates=True)
    for ticker in ['SPY','XOM','CVX','COP','AAPL','MSFT','TSLA']:
        r=p[[ticker]].rename(columns={ticker:'stock'}).join(p.SPY.rename('market')).pct_change(fill_method=None).dropna().tail(252)
        reference=np.linalg.lstsq(np.column_stack([np.ones(len(r)),r.market]),r.stock,rcond=None)[0][1]
        assert risk(p[ticker],p.SPY)['beta']==pytest.approx(reference,abs=1e-10)
    for ticker in ['AAPL','MSFT','TSLA']:
        assert risk(p[ticker],p.SPY)['beta']>0
    # A negative observed relationship must never be silently made positive.
    assert risk(p.XOM,p.SPY)['beta']<0


def test_missing_daily_prices_do_not_create_bridged_returns():
    from src.quant.metrics import aligned_returns,relative_return
    p=pd.Series([100.,110.,np.nan,121.,133.1])
    b=pd.Series([100.,101.,102.,103.,104.])
    assert aligned_returns(p,b).index.tolist()==[1,4]
    assert relative_return(p,b,2)==pytest.approx((133.1/110-1)-(104/101-1))


def test_seed_joint_history_diagnostic_gates():
    from src.data.universe import STOCKS
    from src.quant.metrics import aligned_returns
    p=pd.read_csv('data/seed/prices.csv',index_col='date',parse_dates=True)
    returns={t:aligned_returns(p[t],p.SPY).tail(252) for t in STOCKS}
    assert np.median([r.stock.corr(r.spy) for r in returns.values()])>.2
    standard_deviations=p.pct_change(fill_method=None).tail(252).std(ddof=1).round(6)
    assert standard_deviations.nunique()==len(p.columns)
    assert risk(p.SPY,p.SPY)['beta']==pytest.approx(1.,abs=1e-10)


def test_price_audit_reports_actual_join_and_all_seed_columns():
    from scripts.audit_prices import audit
    p=pd.read_csv('data/seed/prices.csv',index_col='date',parse_dates=True)
    output,rows=audit(p,'test seed')
    assert len(rows)==40 and rows.dropped.eq(0).all()
    assert rows.overlap.eq(len(p)).all() and rows.n.eq(252).all()
    assert 'SPY beta against SPY: 1.000000000000' in output
    assert 'fundamentals.csv / value:' in output and 'prices.csv / TSLA:' in output
