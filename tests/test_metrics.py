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
    assert np.allclose(s.Composite,.35*s.Momentum_z+.25*s.Relative_strength_z+.2*s.Breadth_z-.2*s.Volatility_z)
