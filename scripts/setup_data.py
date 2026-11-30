"""Populate SQLite from committed seeds; --refresh obtains new public data."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.data import cache
from src.data.prices import get_prices

def main() -> None:
    """Build offline cache and optionally refresh source datasets."""
    parser=argparse.ArgumentParser();parser.add_argument('--refresh',action='store_true');args=parser.parse_args()
    if args.refresh:
        data,status=get_prices(True)
        if not data.empty: data.to_csv(cache.SEED/'prices.csv',index_label='date')
    else: data,status=get_prices()
    if not data.empty:
        cache.write('prices',{'rows':data.reset_index(names='date').assign(date=lambda d:d.date.dt.strftime('%Y-%m-%d')).to_dict('records'),'source':'Yahoo Finance / adjusted close'})
    from src.data.fred import get_fred, SERIES
    from src.data.sec import get_fundamentals
    for name in SERIES:
        series,_=get_fred(name)
        if len(series): cache.write('fred_'+name,{'rows':series.rename('value').rename_axis('date').reset_index().assign(date=lambda d:d.date.dt.strftime('%Y-%m-%d')).to_dict('records'),'source':'FRED seed observations'})
    facts,_=get_fundamentals()
    if not facts.empty: cache.write('fundamentals',{'rows':facts.to_dict('records')})
    print(status);print(f'Price coverage: {len(data)} dates × {len(data.columns)} tickers')
    if data.empty: raise SystemExit('No price data could be loaded')
if __name__=='__main__': main()
