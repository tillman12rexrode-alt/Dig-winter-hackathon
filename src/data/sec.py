"""SEC annual fundamental observations with concept/period provenance."""
import os
import time
import requests
import pandas as pd
from src.data import cache
from src.data.universe import STOCKS
TAGS={
'revenue':['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet','RevenueFromContractWithCustomerIncludingAssessedTax'],
'net_income':['NetIncomeLoss','ProfitLoss'],
'eps':['EarningsPerShareDiluted','EarningsPerShareBasic'],
'assets':['Assets'],
'liabilities':['Liabilities'],
'equity':['StockholdersEquity','StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest'],
'ocf':['NetCashProvidedByUsedInOperatingActivities'],
'shares':['CommonStockSharesOutstanding','EntityCommonStockSharesOutstanding']}

def parse_facts(payload: dict,ticker: str) -> list[dict]:
    """Select latest two comparable annual periods per concept, keeping sources."""
    rows=[]
    for metric,tags in TAGS.items():
        candidates=[]
        for priority,tag in enumerate(tags):
            concept=payload.get('facts',{}).get('us-gaap',{}).get(tag) or payload.get('facts',{}).get('dei',{}).get(tag,{})
            unit='USD/shares' if metric=='eps' else 'shares' if metric=='shares' else 'USD'
            facts=concept.get('units',{}).get(unit,[])
            valid=[]
            for f in facts:
                if f.get('form') not in ['10-K','10-K/A'] or not f.get('end'): continue
                if metric in ['revenue','net_income','eps','ocf']:
                    if 'start' not in f: continue
                    duration=(pd.Timestamp(f['end'])-pd.Timestamp(f['start'])).days
                    if not 330<=duration<=380: continue
                valid.append(f)
            if valid:
                for f in valid: candidates.append({**f,'tag':tag,'priority':priority})
        if not candidates: continue
        frame=pd.DataFrame(candidates).sort_values(['end','priority','filed'],ascending=[True,False,True]).drop_duplicates('end',keep='last').tail(2)
        for f in frame.to_dict('records'):
            rows.append(dict(ticker=ticker,metric=metric,value=float(f['val']),period=f['end'],filed=f['filed'],tag=f['tag'],accession=f['accn'],cik=str(payload['cik']),source='SEC companyfacts'))
    return rows

def get_fundamentals(refresh: bool=False) -> tuple[pd.DataFrame,str]:
    """Refresh at fewer than ten requests/sec; preserve partial valid fallback."""
    payload,fresh=cache.read('fundamentals')
    if refresh and not fresh and not cache.offline():
        try:
            headers={'User-Agent':os.getenv('SEC_USER_AGENT','DIG Research (student@ucsc.edu)')}
            response=requests.get('https://www.sec.gov/files/company_tickers.json',headers=headers,timeout=15);response.raise_for_status()
            mapping={v['ticker']:str(v['cik_str']).zfill(10) for v in response.json().values()}
            rows=[]
            for ticker in STOCKS:
                try:
                    time.sleep(.15)
                    response=requests.get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{mapping[ticker]}.json',headers=headers,timeout=12);response.raise_for_status()
                    rows.extend(parse_facts(response.json(),ticker))
                except Exception: continue
            if rows:
                new=pd.DataFrame(rows)
                old=pd.DataFrame(payload['rows']) if payload else pd.read_csv(cache.SEED/'fundamentals.csv') if (cache.SEED/'fundamentals.csv').exists() else pd.DataFrame()
                if not old.empty: new=pd.concat([old[~old.ticker.isin(new.ticker.unique())],new],ignore_index=True)
                payload={'rows':new.to_dict('records')};cache.write('fundamentals',payload)
                return new,'SEC filings refreshed / annual data, not LTM'
        except Exception: pass
    if payload: return pd.DataFrame(payload['rows']),'Using cached SEC annual filings; see each metric’s period and filing date'
    try: return pd.read_csv(cache.SEED/'fundamentals.csv',dtype={'cik':str}),'Using seeded SEC annual filings; see each metric’s period and filing date'
    except (OSError,ValueError): return pd.DataFrame(),'SEC fundamentals unavailable; price-derived metrics remain available'
