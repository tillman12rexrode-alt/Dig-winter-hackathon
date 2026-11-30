"""FRED API adapter and dated, public FRED CSV fallback."""
import os
from io import StringIO
import requests
import pandas as pd
from dotenv import load_dotenv
from src.data import cache
load_dotenv(cache.ROOT/'.env')
SERIES={'DGS3MO':'3-month Treasury (%)','DGS2':'2-year Treasury (%)','DGS10':'10-year Treasury (%)','T10Y2Y':'10Y–2Y spread (pp)','CPIAUCSL':'Consumer Price Index','UNRATE':'Unemployment (%)','VIXCLS':'VIX','GDPC1':'Real GDP (billions of chained dollars)'}

def get_fred(series: str, refresh: bool=False) -> tuple[pd.Series,str]:
    """Read cache on boot; refresh API with a key or public FRED CSV without one."""
    if series not in SERIES: raise ValueError('Unsupported FRED series')
    payload,fresh=cache.read('fred_'+series)
    if refresh and not fresh and not cache.offline():
        try:
            key=os.getenv('FRED_API_KEY','')
            if key and key!='your_key_here':
                response=requests.get('https://api.stlouisfed.org/fred/series/observations',params={'series_id':series,'api_key':key,'file_type':'json','observation_start':'2020-01-01'},timeout=12)
                response.raise_for_status();frame=pd.DataFrame(response.json()['observations'])[['date','value']]
                source='FRED API'
            else:
                # Use the official graph CSV endpoint, not scraped graph HTML.
                response=requests.get('https://fred.stlouisfed.org/graph/fredgraph.csv',params={'id':series,'cosd':'2020-01-01'},timeout=12)
                response.raise_for_status();frame=pd.read_csv(StringIO(response.text));frame.columns=['date','value'];source='FRED public CSV'
            frame['value']=pd.to_numeric(frame.value,errors='coerce');frame=frame.dropna()
            if frame.empty: raise ValueError('Empty series')
            payload={'rows':frame.to_dict('records'),'source':source};cache.write('fred_'+series,payload)
            out=pd.Series(frame.value.to_numpy(),index=pd.to_datetime(frame.date),name=series).sort_index()
            return out,f'Refreshed {source} / {out.index[-1].date()}'
        except Exception: pass
    if payload:
        frame=pd.DataFrame(payload['rows']);out=pd.Series(frame.value.to_numpy(),index=pd.to_datetime(frame.date),name=series).sort_index()
        return out,f'Using cached data from {out.index[-1].date()} / {payload["source"]}'
    try:
        frame=pd.read_csv(cache.SEED/f'{series}.csv');out=pd.Series(frame.value.to_numpy(),index=pd.to_datetime(frame.date),name=series)
        return out,f'Using seed data from {out.index[-1].date()} / FRED'
    except (OSError,ValueError): return pd.Series(dtype=float,name=series),'FRED observations unavailable'

def risk_free() -> tuple[float,str]:
    """Return Treasury quote as a decimal model proxy, with provenance."""
    data,status=get_fred('DGS3MO')
    return (float(data.iloc[-1])/100,status) if len(data) else (.04,'Manual assumption: 4%; FRED unavailable')
