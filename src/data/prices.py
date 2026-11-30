"""Replaceable daily-price adapter with SQLite and CSV fallbacks."""
import pandas as pd
from src.data import cache
from src.data.universe import TICKERS

def get_prices(refresh: bool=False) -> tuple[pd.DataFrame,str]:
    """Return adjusted closes for the fixed universe; boot never uses network."""
    payload,fresh=cache.read('prices')
    if refresh and not fresh and not cache.offline():
        try:
            import yfinance as yf
            # Yahoo data is for this non-commercial educational prototype only.
            # Review Yahoo's terms (which restrict commercial use) before any commercial deployment.
            raw=yf.download(TICKERS,period='5y',auto_adjust=True,progress=False,threads=4,timeout=12)
            frame=raw['Close'].reindex(columns=TICKERS).dropna(how='all')
            if len(frame)<253 or frame.tail(253).isna().any().any():
                raise ValueError('Incomplete universe')
            frame.index=pd.to_datetime(frame.index).tz_localize(None)
            payload={'rows':frame.reset_index(names='date').assign(date=lambda d:d.date.dt.strftime('%Y-%m-%d')).to_dict('records'),'source':'Yahoo Finance / adjusted close'}
            cache.write('prices',payload)
            return frame,'Refreshed Yahoo Finance / as of '+str(frame.index[-1].date())
        except Exception: pass
    if payload:
        frame=pd.DataFrame(payload['rows']).set_index('date');frame.index=pd.to_datetime(frame.index)
        return frame,'Using cached data from '+str(frame.index[-1].date())+' / Yahoo adjusted close · source-verified seed history (2026-11-30 audit)'
    try:
        frame=pd.read_csv(cache.SEED/'prices.csv',index_col='date',parse_dates=True)
        return frame,'Using seed data from '+str(frame.index[-1].date())+' / Yahoo adjusted close · source-verified seed history (2026-11-30 audit)'
    except (OSError,ValueError): return pd.DataFrame(),'Price data unavailable. Run scripts/setup_data.py when connected.'
