"""Method calculations: complete evidence, comparable periods and dated prices."""
from datetime import date
import math
import re
import pandas as pd
from content.method_steps import BANDS, REVISION_NAMES, SCREEN_FIELDS, ADJUSTMENTS, UNSUITABLE


def finite(value):
    try: return value is not None and math.isfinite(float(value))
    except (TypeError,ValueError): return False


def figure(value, source, as_of, kind='Actual result', period=''):
    return dict(value=float(value) if finite(value) else None,source=str(source),as_of=str(as_of),kind=kind,period=str(period))


def market_label(close,sma,vix,stale=False):
    if stale or not all(finite(x) for x in (close,sma,vix)): return 'Incomplete',None
    if close<sma and vix>20: return 'Red',.5
    if close>sma and vix<20 and not stale: return 'Green',1.
    return 'Yellow',.75


def market_snapshot(prices,vix,research_date):
    cut=pd.Timestamp(research_date)
    spy=prices.SPY.dropna().loc[:cut] if 'SPY' in prices else pd.Series(dtype=float)
    vv=vix.dropna().loc[:cut]
    stamp=spy.index[-1] if len(spy) else None;vstamp=vv.index[-1] if len(vv) else None
    close=float(spy.iloc[-1]) if len(spy) else None
    sma=float(spy.tail(200).mean()) if len(spy)>=200 else None
    value=float(vv.iloc[-1]) if len(vv) else None
    stale=stamp is None or vstamp is None or (cut-stamp).days>5 or (cut-vstamp).days>5
    label,mult=market_label(close,sma,value,stale)
    return dict(close=close,sma=sma,vix=value,as_of=str(stamp.date()) if stamp is not None else '',vix_as_of=str(vstamp.date()) if vstamp is not None else '',stale=stale,label=label,multiplier=mult,trend='Unavailable' if sma is None or close is None else 'Above' if close>sma else 'Below' if close<sma else 'Equal')


def relative_strength(prices,sector,research_date):
    data=prices[[sector,'SPY']].loc[:pd.Timestamp(research_date)].dropna()
    out={}
    for n,name in [(21,'Relative strength 1M (pp)'),(63,'Relative strength 3M (pp)')]:
        value=((data[sector].iloc[-1]/data[sector].iloc[-n-1]-1)-(data.SPY.iloc[-1]/data.SPY.iloc[-n-1]-1))*100 if len(data)>n else None
        period=f'{data.index[-n-1].date()} to {data.index[-1].date()}' if len(data)>n else 'Insufficient history'
        out[name]=figure(value,'Yahoo adjusted closes / same dates and dividend treatment',data.index[-1].date() if len(data) else '',period=period)
    return out


def valid_source(row):
    try:
        date.fromisoformat(str(row.get('As-of','')))
        return all(isinstance(row.get(k),str) and row[k].strip() for k in ['Source','Period'])
    except ValueError:return False


def revisions(rows,research_date=None):
    out={}
    for row in rows:
        name=row['Measurement'];old=row.get('Old estimate');current=row.get('Current estimate')
        old=float(old) if finite(old) else None;current=float(current) if finite(current) else None
        old_year=re.fullmatch(r'(?:FY\s*)?(\d{4})',str(row.get('Old FY','')).strip(),re.I)
        current_year=re.fullmatch(r'(?:FY\s*)?(\d{4})',str(row.get('Current FY','')).strip(),re.I)
        same=bool(old_year and current_year and old_year[1]==current_year[1])
        dated=False
        try:
            delta=(date.fromisoformat(str(row.get('As-of','')))-date.fromisoformat(str(row.get('Old date','')))).days
            target=30 if '30d' in name else 90;dated=delta==target and (research_date is None or str(row.get('As-of'))<=str(research_date))
        except ValueError: pass
        meaningful=finite(old) and finite(current) and old>0
        value=(current/old-1)*100 if meaningful and same and dated and isinstance(row.get('Source'),str) and row['Source'].strip() else None
        out[name]={**figure(value,row.get('Source',''),row.get('As-of',''),'Analyst estimate','FY'+current_year[1] if current_year else row.get('Current FY','')), 'dollar_change':current-old if finite(old) and finite(current) else None,'comparison_valid':bool(same and dated), 'percentage_status':'Comparable' if value is not None else 'Not meaningful' if finite(old) and old<=0 else 'Incomplete'}
    return out


def valuation(current,average,source,asof,definition,comparable,research_date=None):
    value=(current/average-1)*100 if all(finite(x) and x>0 for x in (current,average)) and source and asof and definition and comparable and (research_date is None or str(asof)<=str(research_date)) else None
    return figure(value,source,asof,'Analyst estimate',definition)


def score_sector(measurements):
    values={name:measurements.get(name,{}).get('value') for name in BANDS}
    periods={measurements.get(n,{}).get('period') for n in REVISION_NAMES if measurements.get(n,{}).get('period')}
    scores={}
    for name,bands in BANDS.items():
        v=values[name]
        if finite(v):scores[name]=(5-sum(v>b for b in bands)) if name=='Forward P/E premium (%)' else 1+sum(v>=b for b in bands)
    forecast=sum(scores[n] for n in REVISION_NAMES)/4 if all(n in scores for n in REVISION_NAMES) and len(periods)<=1 else None
    performance=(scores['Relative strength 1M (pp)']+scores['Relative strength 3M (pp)'])/2 if all(n in scores for n in ['Relative strength 1M (pp)','Relative strength 3M (pp)']) else None
    val=scores.get('Forward P/E premium (%)')
    if any(not finite(x) for x in values.values()) or len(periods)>1: return dict(verdict='Incomplete',scores=scores,forecast=forecast,performance=performance,valuation=val,final=None)
    val=scores['Forward P/E premium (%)'];final=.4*forecast+.4*performance+.2*val
    negative=values['EPS revision 30d (%)']<0 and values['Revenue revision 30d (%)']<0
    verdict='Possible value trap' if val>=4 and negative else 'Avoid' if final<2.5 or negative else 'Advance' if final>=3.5 and forecast>=3 and values['Relative strength 1M (pp)']>0 and values['Relative strength 3M (pp)']>0 else 'Watch'
    return dict(verdict=verdict,scores=scores,forecast=forecast,performance=performance,valuation=val,final=final)


def requirements(label):
    result={name:(threshold,op) for name,threshold,op in SCREEN_FIELDS}
    result.update({name:(threshold,op) for name,threshold,op in ADJUSTMENTS.get(label,ADJUSTMENTS['Yellow'])})
    return result


def screen_checks(rows,label,business,research_date=None):
    by_name={r['Measurement']:r for r in rows};out=[]
    for name,(threshold,op) in requirements(label).items():
        row=by_name.get(name,{});v=row.get('Value')
        status='Incomplete'
        unsuitable=business!='General profitable business' and name not in ['Market cap ($B)','Share price ($)','Average daily dollar volume ($M)','Beta']
        if unsuitable: status='Not applicable to this business type'
        elif finite(v) and valid_source(row) and (research_date is None or row['As-of']<=str(research_date)):
            status='Pass' if {'>':v>threshold,'>=':v>=threshold,'<':v<threshold,'<=':v<=threshold,'==':v==threshold}[op] else 'Fail'
        out.append({'Measurement':name,'Rule':f'{op} {threshold:g}','Value':v,'Status':status})
    return out


def band_table():
    rows=[]
    for name,b in BANDS.items():
        labels=[f'< {b[0]:g}',*[f'{b[i-1]:g} to < {b[i]:g}' for i in range(1,4)],f'≥ {b[3]:g}']
        if name=='Forward P/E premium (%)': labels=[f'> {b[3]:g}',f'> {b[2]:g} to {b[3]:g}',f'> {b[1]:g} to {b[2]:g}',f'> {b[0]:g} to {b[1]:g}',f'≤ {b[0]:g}']
        rows.append({'Measurement':name,**{f'{i+1} point(s)':label for i,label in enumerate(labels)}})
    return rows


def catalyst_check(event_date,purchase_date,sale_date):
    try:
        event=date.fromisoformat(str(event_date));purchase=date.fromisoformat(str(purchase_date));sale=date.fromisoformat(str(sale_date))
        return 'After planned sale — outside thesis horizon' if event>sale else 'Before planned purchase' if event<purchase else 'Within planned holding period'
    except ValueError: return 'Dates required'
