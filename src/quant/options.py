"""European Black-Scholes pricing, with no dividends and continuous rates."""
from math import exp, log, sqrt, isfinite
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq

def price(s: float, k: float, t: float, r: float, v: float, kind: str = "call") -> float:
    """Price per share; t is years and rate/volatility are decimal fractions."""
    if kind not in {"call", "put"} or not all(isfinite(x) for x in (s,k,t,r,v)) or min(s,k)<=0 or min(t,v)<0:
        raise ValueError("Use positive spot/strike, nonnegative time/volatility, and call or put.")
    sign = 1 if kind == "call" else -1
    if t == 0 or v == 0:
        return max(sign*(s-k*exp(-r*t)),0.0)
    d1=(log(s/k)+(r+v*v/2)*t)/(v*sqrt(t)); d2=d1-v*sqrt(t)
    return float(sign*(s*norm.cdf(sign*d1)-k*exp(-r*t)*norm.cdf(sign*d2)))

def greeks(s: float, k: float, t: float, r: float, v: float, kind: str = "call") -> dict[str,float]:
    """Delta/gamma per dollar, vega/rho per percentage point, theta per day."""
    price(s,k,t,r,v,kind)
    if t<=0 or v<=0:
        raise ValueError("Greeks require positive time and volatility.")
    d1=(log(s/k)+(r+v*v/2)*t)/(v*sqrt(t)); d2=d1-v*sqrt(t)
    sign=1 if kind=="call" else -1
    return dict(delta=float(sign*norm.cdf(sign*d1)), gamma=float(norm.pdf(d1)/(s*v*sqrt(t))), vega=float(s*norm.pdf(d1)*sqrt(t)/100), theta=float((-s*norm.pdf(d1)*v/(2*sqrt(t))-sign*r*k*exp(-r*t)*norm.cdf(sign*d2))/365), rho=float(sign*k*t*exp(-r*t)*norm.cdf(sign*d2)/100))

def implied_vol(market: float, s: float, k: float, t: float, r: float, kind: str = "call") -> float:
    """Solve IV in [0.000001, 500%], rejecting invalid/arbitrage-boundary prices."""
    price(s,k,t,r,.2,kind)
    upper=s if kind=="call" else k*exp(-r*t)
    lower=price(s,k,t,r,0,kind)
    if t<=0 or not isfinite(market) or not lower<market<upper:
        raise ValueError(f"Market price must be strictly between {lower:.4f} and {upper:.4f}; expiry must be positive.")
    try:
        return float(brentq(lambda vol: price(s,k,t,r,vol,kind)-market,1e-6,5,xtol=1e-10))
    except ValueError as e:
        raise ValueError("No reliable IV in the 0–500% bracket. Check price and assumptions.") from e

def payoff(spots: np.ndarray, legs: list[dict], initial_spot: float) -> np.ndarray:
    """Expiry profit per share for signed option/stock legs, including premiums."""
    total=np.zeros_like(spots,dtype=float)
    for leg in legs:
        kind=leg['kind']; qty=float(leg['qty']); strike=float(leg['strike']); premium=float(leg['premium'])
        intrinsic=spots-initial_spot if kind=='stock' else np.maximum((spots-strike)*(1 if kind=='call' else -1),0)-premium
        total+=qty*intrinsic
    return total
