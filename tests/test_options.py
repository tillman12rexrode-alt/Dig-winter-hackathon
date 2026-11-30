import pytest
import numpy as np
from src.quant.options import price,greeks,implied_vol,payoff

def test_textbook():
    assert price(100,100,1,.05,.2)==pytest.approx(10.45058357)
    assert price(100,100,1,.05,.2,'put')==pytest.approx(5.57352602)
    g=greeks(100,100,1,.05,.2)
    assert g['delta']==pytest.approx(.63683065)
    assert g['gamma']==pytest.approx(.018762017)
    assert g['vega']==pytest.approx(.37524035)
    assert g['theta']==pytest.approx(-.01757268,abs=1e-8)
    assert g['rho']==pytest.approx(.53232482)

@pytest.mark.parametrize('kind',['call','put'])
def test_iv_and_finite_difference(kind):
    s,k,t,r,v=110,100,.7,.03,.31
    assert implied_vol(price(s,k,t,r,v,kind),s,k,t,r,kind)==pytest.approx(v)
    eps=.001;g=greeks(s,k,t,r,v,kind)
    assert g['delta']==pytest.approx((price(s+eps,k,t,r,v,kind)-price(s-eps,k,t,r,v,kind))/(2*eps),rel=1e-6)

def test_parity_and_boundaries():
    for s in [20,100,300]:
        assert price(s,100,.5,-.01,.4)-price(s,100,.5,-.01,.4,'put')==pytest.approx(s-100*np.exp(.005))
    assert price(110,100,0,.05,.2)==10
    assert price(100,100,1,.05,0)==pytest.approx(100-100*np.exp(-.05))
    with pytest.raises(ValueError): implied_vol(200,100,100,1,.05)
    with pytest.raises(ValueError): price(-1,100,1,.05,.2)

def test_spread_payoff():
    legs=[dict(kind='call',qty=1,strike=100,premium=10),dict(kind='call',qty=-1,strike=110,premium=6)]
    assert np.allclose(payoff(np.array([90,105,120]),legs,100),[-4,1,6])
