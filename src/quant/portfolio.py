"""Long-only portfolio validation and IPS checks."""
import numpy as np
import pandas as pd
from src.data.universe import STOCKS

def validate_holdings(holdings: pd.DataFrame) -> pd.DataFrame:
    """Reject invalid symbols, duplicates and negative or overallocated weights."""
    h=holdings.copy().dropna(how='all')
    if not {'ticker','weight'}.issubset(h.columns): raise ValueError('Holdings need ticker and weight columns.')
    if h.empty: return h
    if h.isna().any().any(): raise ValueError('Complete each holding or remove the unfinished row.')
    h['ticker']=h.ticker.astype(str).str.strip().str.upper()
    h['weight']=pd.to_numeric(h.weight,errors='coerce')
    if not h.ticker.isin(STOCKS).all(): raise ValueError('Choose tickers from the demo stock universe.')
    if h.ticker.duplicated().any(): raise ValueError('Combine duplicate tickers into one holding.')
    if not np.isfinite(h.weight).all() or (h.weight<0).any() or h.weight.sum()>100+1e-8: raise ValueError('Weights must be nonnegative and sum to at most 100%. The remainder is cash.')
    return h[h.weight>0].reset_index(drop=True)

def compliance(holdings: pd.DataFrame,caps: dict[str,float]) -> dict[str,str]:
    """Return pass/fail/unknown; unavailable capitalization never passes."""
    sectors=holdings.assign(sector=holdings.ticker.map(STOCKS)).groupby('sector').weight.sum()
    vals=[caps.get(t,np.nan) for t in holdings.ticker]
    cap_status='FAIL' if any(np.isfinite(v) and v<2 for v in vals) else 'UNKNOWN' if any(not np.isfinite(v) for v in vals) else 'PASS'
    return {'Position ≤25%':'PASS' if (holdings.weight<=25).all() else 'FAIL','Sector ≤50%':'PASS' if (sectors<=50).all() else 'FAIL','Maximum 5 holdings':'PASS' if len(holdings)<=5 else 'FAIL','Market cap ≥$2B (proxy)':cap_status}

def portfolio_history(prices: pd.DataFrame,holdings: pd.DataFrame,initial: float=10000.) -> pd.Series:
    """Illustrate buy-and-hold wealth from starting weights, with zero-yield cash."""
    h=validate_holdings(holdings)
    if not np.isfinite(initial) or initial<=0: raise ValueError('Starting value must be positive and finite.')
    if prices.empty: raise ValueError('Select a price window with at least one observation.')
    if h.empty: return pd.Series(initial,index=prices.index,name='Paper portfolio')
    data=prices[h.ticker].dropna()
    if data.empty or (data.iloc[0]<=0).any(): raise ValueError('No complete positive starting prices are available.')
    weights=h.set_index('ticker').weight/100
    cash=1-weights.sum()
    return ((data/data.iloc[0]).mul(weights,axis=1).sum(axis=1)+cash).mul(initial).rename('Paper portfolio')
