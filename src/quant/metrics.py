"""Price-derived measures with explicit sampling conventions."""
import numpy as np
import pandas as pd

def aligned_returns(prices, benchmark):
    """Match daily return intervals, without bridging a missing price observation."""
    data=pd.concat([prices.rename('stock'),benchmark.rename('spy')],axis=1).sort_index()
    return data.pct_change(fill_method=None).replace([np.inf,-np.inf],np.nan).dropna()


def relative_return(prices, benchmark, days):
    data=pd.concat([prices.rename('stock'),benchmark.rename('spy')],axis=1).sort_index().dropna()
    if len(data)<=days:return np.nan
    return float((data.stock.iloc[-1]/data.stock.iloc[-days-1]-1)-(data.spy.iloc[-1]/data.spy.iloc[-days-1]-1))


def risk(prices: pd.Series, benchmark: pd.Series, rf: float=0.) -> dict[str,float]:
    """Use up to 252 aligned daily simple returns, annualised with 252 days."""
    data=aligned_returns(prices,benchmark).tail(252)
    if len(data)<30: return dict(beta=np.nan,volatility=np.nan,sharpe=np.nan,max_drawdown=np.nan)
    std=data.stock.std(ddof=1);var=data.spy.var(ddof=1)
    wealth=(1+data.stock).cumprod();wealth=pd.concat([pd.Series([1.]),wealth.reset_index(drop=True)],ignore_index=True)
    return dict(beta=float(data.stock.cov(data.spy)/var) if var>0 else np.nan,volatility=float(std*np.sqrt(252)),sharpe=float((data.stock.mean()*252-rf)/(std*np.sqrt(252))) if std>0 else np.nan,max_drawdown=float((wealth/wealth.cummax()-1).min()))

def total_return(series: pd.Series, days: int) -> float:
    """Return across an exact count of trading intervals, or NaN if too short."""
    s=series.dropna()
    return float(s.iloc[-1]/s.iloc[-days-1]-1) if len(s)>days else np.nan
