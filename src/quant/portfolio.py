"""Long-only portfolio validation and IPS checks."""
import numpy as np
import pandas as pd
from src.data.universe import STOCKS

def validate_holdings(holdings: pd.DataFrame) -> pd.DataFrame:
    """Reject invalid symbols, duplicates and negative or overallocated weights."""
    h=holdings.copy().dropna(how='all')
    if h.empty or h.isna().any().any(): raise ValueError('Enter at least one complete holding.')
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
