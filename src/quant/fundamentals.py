"""Annual-filing ratios with matching-period checks and honest missing values."""
import numpy as np
import pandas as pd
from src.quant.metrics import risk
METRICS={
'Valuation':{'Market cap proxy ($B)':'Latest adjusted price × last reported share count / 1 billion. Approximate, not a live market cap; splits and issuance may change it.','P/E':'Price divided by annual diluted EPS. Undefined for nonpositive earnings.','P/B':'Market cap proxy divided by annual book equity.','P/S':'Market cap proxy divided by annual revenue.','P/OCF':'Market cap proxy divided by annual operating cash flow.','Earnings yield (%)':'Annual diluted EPS divided by price, in percent.'},
'Growth':{'Revenue growth (%)':'Change between the two latest comparable annual revenues.','Net income growth (%)':'Annual profit growth, only when the prior year is positive.','EPS growth (%)':'Annual diluted EPS growth, only when the prior year is positive.','OCF growth (%)':'Annual operating cash flow growth, only when the prior year is positive.'},
'Profitability':{'Net margin (%)':'Annual net income / annual revenue.','ROA (%)':'Annual net income / year-end assets, not average assets.','ROE (%)':'Annual net income / year-end equity, not average equity.','OCF margin (%)':'Annual operating cash flow / annual revenue.'},
'Balance sheet':{'Liabilities / assets (%)':'Total liabilities divided by assets. Liabilities are not the same as interest-bearing debt.','Liabilities / equity':'Total liabilities divided by positive stockholders equity.','Equity / assets (%)':'Stockholders equity as a share of assets.'},
'Risk':{'Beta':'Covariance of daily stock and SPY returns / variance of SPY returns.','Annual volatility (%)':'Sample standard deviation of daily returns × sqrt(252).','Sharpe':'Annual arithmetic mean return minus the current Treasury proxy, divided by annual volatility.','Max drawdown (%)':'Worst peak-to-trough loss in the last 252 aligned daily returns.'}}

def stock_metrics(ticker: str,prices: pd.DataFrame,facts: pd.DataFrame,rf: float) -> dict[str,float]:
    """Compute 21 measures; mismatched annual periods never form a ratio."""
    f=facts[facts.ticker==ticker] if not facts.empty else pd.DataFrame()
    latest={};prev={};dates={}
    if not f.empty:
        for metric,rows in f.groupby('metric'):
            rows=rows.sort_values('period').drop_duplicates('period',keep='last')
            latest[metric]=float(rows.iloc[-1].value);dates[metric]=str(rows.iloc[-1].period)
            if len(rows)>1:
                gap=(pd.Timestamp(rows.iloc[-1].period)-pd.Timestamp(rows.iloc[-2].period)).days
                if 330<=gap<=400: prev[metric]=float(rows.iloc[-2].value)
    def ratio(a: str,b: str,scale: float=1.) -> float:
        if a not in latest or b not in latest or dates[a]!=dates[b] or latest[b]<=0: return np.nan
        return latest[a]/latest[b]*scale
    def growth(a: str) -> float:
        return (latest[a]/prev[a]-1)*100 if prev.get(a,0)>0 else np.nan
    spot=float(prices[ticker].iloc[-1]);cap=spot*latest.get('shares',np.nan)
    def multiple(a: str) -> float:
        return cap/latest[a] if latest.get(a,0)>0 else np.nan
    rr=risk(prices[ticker],prices.SPY,rf)
    return {'Market cap proxy ($B)':cap/1e9,'P/E':spot/latest['eps'] if latest.get('eps',0)>0 else np.nan,'P/B':multiple('equity'),'P/S':multiple('revenue'),'P/OCF':multiple('ocf'),'Earnings yield (%)':latest.get('eps',np.nan)/spot*100,
    'Revenue growth (%)':growth('revenue'),'Net income growth (%)':growth('net_income'),'EPS growth (%)':growth('eps'),'OCF growth (%)':growth('ocf'),
    'Net margin (%)':ratio('net_income','revenue',100),'ROA (%)':ratio('net_income','assets',100),'ROE (%)':ratio('net_income','equity',100),'OCF margin (%)':ratio('ocf','revenue',100),
    'Liabilities / assets (%)':ratio('liabilities','assets',100),'Liabilities / equity':ratio('liabilities','equity'),'Equity / assets (%)':ratio('equity','assets',100),
    'Beta':rr['beta'],'Annual volatility (%)':rr['volatility']*100,'Sharpe':rr['sharpe'],'Max drawdown (%)':rr['max_drawdown']*100}

def peer_percentile(value: float,peers: list[float]) -> tuple[float,int]:
    """Midrank percentile versus other valid sector members, with sample count."""
    valid=np.asarray([p for p in peers if np.isfinite(p)])
    if not np.isfinite(value) or len(valid)<2: return np.nan,len(valid)
    return float(((valid<value).sum()+.5*(valid==value).sum())/len(valid)*100),len(valid)
