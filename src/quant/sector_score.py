"""Cross-sectional sector ranking, not a forecast or a recommendation."""
import numpy as np
import pandas as pd
from src.data.universe import SECTORS
from src.quant.metrics import total_return,relative_return

def zscore(series: pd.Series) -> pd.Series:
    """Population z-score; identical observations receive zero."""
    std=series.std(ddof=0)
    return (series-series.mean())/std if std>0 else series*0

def score_sectors(prices: pd.DataFrame) -> pd.DataFrame:
    """43.75% momentum, 31.25% RS, minus 25% volatility; breadth unavailable."""
    rows=[]
    for etf,sector in SECTORS.items():
        s=prices[etf].dropna()
        mom=s.iloc[-22]/s.iloc[-253]-1 if len(s)>=253 else np.nan
        rs=np.mean([relative_return(prices[etf],prices.SPY,n) for n in [63,126]])
        breadth=np.nan  # Small demo member sets are not sector breadth.
        vol=prices[etf].sort_index().pct_change(fill_method=None).tail(252).std()*np.sqrt(252)
        rows.append(dict(ETF=etf,Sector=sector,Momentum=mom,Relative_strength=rs,Breadth=breadth,Volatility=vol))
    frame=pd.DataFrame(rows).set_index('ETF')
    for name in ['Momentum','Relative_strength','Breadth','Volatility']: frame[name+'_z']=zscore(frame[name])
    frame['Composite']=.4375*frame.Momentum_z+.3125*frame.Relative_strength_z-.25*frame.Volatility_z
    frame['Rank']=frame.Composite.rank(ascending=False,method='min').astype('Int64')
    return frame.sort_values('Composite',ascending=False)
