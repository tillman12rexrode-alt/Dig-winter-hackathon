"""Inspect the actual loaded history; statistical diagnostics are not provenance proof."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.data.prices import get_prices
from src.data.universe import STOCKS
from src.quant.metrics import risk,aligned_returns


def audit(prices,status):
    lines=['DIG PRICE AUDIT','Source reported by loader: '+status,f'History: {prices.index.min().date()} to {prices.index.max().date()} / {len(prices)} rows / {len(prices.columns)} symbols','Daily statistics and risk: latest 252 jointly observed return intervals; no forward fill.',f"SPY beta against SPY: {risk(prices.SPY,prices.SPY)['beta']:.12f}",'','Ticker  overlap_prices dropped_join valid_returns correlation    beta       mean        std        min        max']
    rows=[]
    for ticker in STOCKS:
        joined=pd.concat([prices[ticker].rename('stock'),prices.SPY.rename('spy')],axis=1)
        data=aligned_returns(prices[ticker],prices.SPY).tail(252)
        overlap=int(joined.notna().all(axis=1).sum());dropped=len(joined)-overlap
        row=dict(ticker=ticker,overlap=overlap,dropped=dropped,n=len(data),correlation=float(data.stock.corr(data.spy)),beta=risk(prices[ticker],prices.SPY)['beta'],mean=float(data.stock.mean()),std=float(data.stock.std()),min=float(data.stock.min()),max=float(data.stock.max()))
        rows.append(row)
        lines.append(f"{ticker:6} {overlap:14d} {dropped:12d} {len(data):13d} {row['correlation']:11.6f} {row['beta']:8.4f} {row['mean']:10.6f} {row['std']:10.6f} {row['min']:10.6f} {row['max']:10.6f}")
    frame=pd.DataFrame(rows);corr=frame.correlation
    lines+=['','Correlation distribution:',corr.describe(percentiles=[.1,.25,.5,.75,.9]).to_string(float_format=lambda n:f'{n:.6f}'),f'Near-zero correlations (absolute < 0.10): {int((corr.abs()<.1).sum())} / {len(corr)}',f'Positive correlations: {int((corr>0).sum())} / {len(corr)}',f'Median correlation > 0.2: {bool(corr.median()>.2)}']
    duplicate=frame[frame['std'].round(6).duplicated(keep=False)][['ticker','std']]
    lines+=['','Daily-return standard deviations identical to six decimals:',duplicate.to_string(index=False) if len(duplicate) else 'None','',f"Latest SPY adjusted close: {prices.SPY.iloc[-1]:.8f}",f"Latest TSLA adjusted close: {prices.TSLA.iloc[-1]:.8f}"]
    integers=np.isclose(prices.to_numpy(),np.round(prices.to_numpy()),rtol=0,atol=1e-8)
    lines +=[f'Exact whole-dollar prices: {int(integers.sum())} / {prices.size}', 'Whole-dollar counts by symbol: '+', '.join(f'{t}={int(integers[:,i].sum())}' for i,t in enumerate(prices.columns))]
    for ticker in ['SPY','TSLA']:
        whole=prices[ticker][np.isclose(prices[ticker],np.round(prices[ticker]),rtol=0,atol=1e-8)]
        lines.append(ticker+' latest whole-dollar observations: '+('; '.join(f'{d.date()}={v:.2f}' for d,v in whole.tail(5).items()) or 'None'))
    lines+=['','Seed numeric-value scan (identifiers and dates excluded):']
    seed=Path(__file__).resolve().parents[1]/'data/seed'
    for path in sorted(seed.glob('*.csv')):
        seed_frame=pd.read_csv(path)
        columns=['value'] if 'value' in seed_frame else [c for c in seed_frame if c!='date']
        for column in columns:
            values=pd.to_numeric(seed_frame[column],errors='coerce').dropna().to_numpy()
            whole=int(np.isclose(values,np.round(values),rtol=0,atol=1e-8).sum())
            matches={v:int(np.isclose(values,v,rtol=0,atol=.00001).sum()) for v in [728.32,400.]}
            lines.append(f'{path.name} / {column}: {len(values)} numeric observations; {whole} exact integers; suspect document matches '+str(matches))
    facts=pd.read_csv(seed/'fundamentals.csv')
    lines.append('Fundamental provenance fields populated (source, tag, accession, period, filed): '+str(bool(facts[['source','tag','accession','period','filed']].notna().all().all())))
    lines+=['','Interpretation: correlation/alignment/dispersion tests diagnose inconsistencies; they cannot establish whether a provider history is authentic. Whole-dollar observations are suspects to verify, not proof of fabrication.']
    return '\n'.join(lines),frame

if __name__=='__main__':
    prices,status=get_prices()
    if prices.empty:raise SystemExit('No price history available to audit.')
    print(audit(prices,status)[0])
