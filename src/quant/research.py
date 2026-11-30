"""Technical indicators, comparable research tables and flexible numeric filters."""
import numpy as np
import pandas as pd
from src.data.universe import STOCKS, SECTORS, TICKERS
from src.quant.fundamentals import stock_metrics
from src.quant.metrics import total_return

TECHNICAL_DEFINITIONS = {
'1D return (%)':'Adjusted-close change over one trading interval.',
'1W return (%)':'Adjusted-close change over 5 trading intervals.',
'1M return (%)':'Adjusted-close change over 21 trading intervals.',
'3M return (%)':'Adjusted-close change over 63 trading intervals.',
'6M return (%)':'Adjusted-close change over 126 trading intervals.',
'1Y return (%)':'Adjusted-close change over 252 trading intervals.',
'3Y CAGR (%)':'Annualised adjusted-price growth across 756 trading intervals.',
'3M vs SPY (pp)':'3-month return minus SPY return, in percentage points.',
'SMA 20 ($)':'Average of the last 20 adjusted daily closes.',
'SMA 50 ($)':'Average of the last 50 adjusted daily closes.',
'SMA 200 ($)':'Average of the last 200 adjusted daily closes.',
'Above SMA 50 (%)':'Latest adjusted close divided by its 50-day mean, minus one.',
'Above SMA 200 (%)':'Latest adjusted close divided by its 200-day mean, minus one.',
'RSI 14':'Wilder relative strength index over 14 periods; 0–100. Flat prices are 50.',
'MACD ($)':'12-day exponential moving average minus the 26-day exponential average.',
'MACD signal ($)':'9-day exponential moving average of MACD.',
'Bollinger upper ($)':'20-day moving average plus two population standard deviations.',
'Bollinger lower ($)':'20-day moving average minus two population standard deviations.',
'52W high ($)':'Maximum adjusted close in the last 252 observations, not an intraday high.',
'52W low ($)':'Minimum adjusted close in the last 252 observations, not an intraday low.',
'From 52W high (%)':'Latest adjusted close divided by the 252-observation maximum, minus one.',
'Correlation vs SPY':'Pearson correlation of up to 252 aligned daily stock and SPY returns.',
'Downside volatility (%)':'sqrt(mean(min(daily return,0)^2)) × sqrt(252), using all days.',
'Sortino':'Annual mean return minus the Treasury proxy, divided by downside deviation around zero.',
'Positive days (%)':'Share of the last 252 daily returns strictly above zero.',
'Best day (%)':'Largest daily adjusted return in the last 252 intervals.',
'Worst day (%)':'Smallest daily adjusted return in the last 252 intervals.',
}

def indicators(series: pd.Series) -> pd.DataFrame:
    """Compute indicators on adjusted closes; seed Wilder smoothing exactly."""
    s=series.dropna().astype(float)
    out=pd.DataFrame({'price':s})
    for n in [20,50,200]: out[f'SMA {n}']=s.rolling(n,min_periods=n).mean()
    out['EMA 20']=s.ewm(span=20,adjust=False,min_periods=20).mean()
    out['MACD']=s.ewm(span=12,adjust=False,min_periods=12).mean()-s.ewm(span=26,adjust=False,min_periods=26).mean()
    out['MACD signal']=out.MACD.ewm(span=9,adjust=False,min_periods=9).mean()
    std=s.rolling(20,min_periods=20).std(ddof=0)
    out['Bollinger upper']=out['SMA 20']+2*std
    out['Bollinger lower']=out['SMA 20']-2*std
    delta=s.diff().to_numpy();rsi=np.full(len(s),np.nan)
    if len(s)>14:
        gain=np.maximum(delta[1:15],0).mean();loss=np.maximum(-delta[1:15],0).mean()
        def value(g: float,l: float) -> float:
            return 50. if g==0 and l==0 else 100. if l==0 else 100-100/(1+g/l)
        rsi[14]=value(gain,loss)
        for i in range(15,len(s)):
            gain=(gain*13+max(delta[i],0))/14;loss=(loss*13+max(-delta[i],0))/14
            rsi[i]=value(gain,loss)
    out['RSI 14']=rsi
    return out

def technical_metrics(series: pd.Series, benchmark: pd.Series, rf: float) -> dict[str,float]:
    """Derive 27 price and risk metrics with missing-history checks."""
    s=series.dropna(); ind=indicators(s);last=ind.iloc[-1]
    returns=s.pct_change(fill_method=None).dropna().tail(252)
    aligned=pd.concat([s.rename('stock'),benchmark.rename('spy')],axis=1).dropna().pct_change(fill_method=None).dropna().tail(252)
    down=float(np.sqrt(np.mean(np.minimum(returns,0)**2))*np.sqrt(252)) if len(returns) else np.nan
    result={name:total_return(s,n)*100 for name,n in [('1D return (%)',1),('1W return (%)',5),('1M return (%)',21),('3M return (%)',63),('6M return (%)',126),('1Y return (%)',252)]}
    result['3Y CAGR (%)']=((s.iloc[-1]/s.iloc[-757])**(1/3)-1)*100 if len(s)>756 else np.nan
    result['3M vs SPY (pp)']=(total_return(s,63)-total_return(benchmark,63))*100
    for n in [20,50,200]: result[f'SMA {n} ($)']=float(last[f'SMA {n}'])
    for n in [50,200]: result[f'Above SMA {n} (%)']=(s.iloc[-1]/last[f'SMA {n}']-1)*100
    for name in ['MACD','MACD signal','Bollinger upper','Bollinger lower']: result[name+' ($)']=float(last[name])
    result['RSI 14']=float(last['RSI 14'])
    result['52W high ($)']=float(s.tail(252).max()) if len(s)>=252 else np.nan
    result['52W low ($)']=float(s.tail(252).min()) if len(s)>=252 else np.nan
    result['From 52W high (%)']=(s.iloc[-1]/result['52W high ($)']-1)*100
    result['Correlation vs SPY']=float(aligned.stock.corr(aligned.spy)) if len(aligned)>=30 else np.nan
    result['Downside volatility (%)']=down*100
    result['Sortino']=(returns.mean()*252-rf)/down if down>0 else np.nan
    result['Positive days (%)']=float((returns>0).mean()*100) if len(returns) else np.nan
    result['Best day (%)']=float(returns.max()*100) if len(returns) else np.nan
    result['Worst day (%)']=float(returns.min()*100) if len(returns) else np.nan
    return result

def research_table(prices: pd.DataFrame, facts: pd.DataFrame, rf: float, include_etfs: bool = False) -> pd.DataFrame:
    """Combine SEC ratios and technicals; optionally include cached benchmark ETFs."""
    rows=[]
    for ticker in TICKERS if include_etfs else STOCKS:
        sector = STOCKS.get(ticker, ticker)
        company = COMPANIES[ticker][0] if ticker in COMPANIES else 'S&P 500 ETF' if ticker == 'SPY' else SECTORS[ticker]+' ETF'
        sector_name = SECTORS.get(sector, 'Benchmark')
        if ticker not in prices or prices[ticker].dropna().empty: continue
        rows.append({'Ticker':ticker,'Company':company,'Sector':sector_name,'Price ($)':float(prices[ticker].dropna().iloc[-1]),**stock_metrics(ticker,prices,facts,rf),**technical_metrics(prices[ticker],prices.SPY,rf)})
    return pd.DataFrame(rows).set_index('Ticker')

def filter_table(frame: pd.DataFrame, rules: list[dict], mode: str='All') -> pd.DataFrame:
    """Apply AND/OR numeric conditions; missing values never pass a condition."""
    if mode not in {'All','Any'}: raise ValueError('Choose All or Any conditions.')
    masks=[]
    for rule in rules:
        metric=rule.get('Metric');op=rule.get('Operator');threshold=rule.get('Value')
        if metric not in frame.select_dtypes(include='number').columns or op not in ['>','>=','<','<=','==']:
            raise ValueError('Each filter needs a supported numeric metric and operator.')
        try: number=float(threshold)
        except (ValueError,TypeError): raise ValueError('Each filter needs a numeric value.')
        if not np.isfinite(number): raise ValueError('Filter thresholds must be finite.')
        s=frame[metric]
        tests={'>':s>number,'>=':s>=number,'<':s<number,'<=':s<=number,'==':s==number}
        masks.append(tests[op]&s.notna())
    if not masks: return frame.copy()
    combined=pd.concat(masks,axis=1)
    return frame.loc[combined.all(axis=1) if mode=='All' else combined.any(axis=1)]

# Static company labels and short descriptions, not a live company-information feed.
COMPANIES={
'AAPL':('Apple','Consumer devices, software and services.'),'MSFT':('Microsoft','Enterprise software, cloud services and computing platforms.'),'NVDA':('NVIDIA','Graphics and accelerated-computing hardware and software.'),'AVGO':('Broadcom','Semiconductors and infrastructure software.'),
'JPM':('JPMorgan Chase','Banking, payments and financial services.'),'BAC':('Bank of America','Consumer and commercial banking and financial services.'),'GS':('Goldman Sachs','Investment banking, markets and asset management.'),'V':('Visa','Electronic payments network and related services.'),
'JNJ':('Johnson & Johnson','Medicines and medical technology.'),'UNH':('UnitedHealth Group','Health insurance and health services.'),'LLY':('Eli Lilly','Research, development and sale of medicines.'),'MRK':('Merck','Medicines, vaccines and animal health products.'),
'XOM':('Exxon Mobil','Energy production, refining and chemical products.'),'CVX':('Chevron','Oil, natural gas and energy operations.'),'COP':('ConocoPhillips','Exploration and production of oil and natural gas.'),
'CAT':('Caterpillar','Construction and mining equipment and engines.'),'GE':('GE Aerospace','Aircraft engines and aerospace services.'),'HON':('Honeywell','Industrial technologies, automation and aerospace systems.'),'UPS':('UPS','Package delivery and logistics.'),
'AMZN':('Amazon','Online commerce, cloud computing and other services.'),'TSLA':('Tesla','Electric vehicles and energy products.'),'HD':('Home Depot','Home-improvement retail products and services.'),'MCD':("McDonald's",'Restaurant operations and franchising.'),
'WMT':('Walmart','Retail stores, e-commerce and related services.'),'PG':('Procter & Gamble','Branded household and personal-care products.'),'KO':('Coca-Cola','Beverage brands and concentrates.'),'COST':('Costco','Membership warehouse retail.'),
'NEE':('NextEra Energy','Electric utilities and energy generation.'),'DUK':('Duke Energy','Electric and natural gas utilities.'),'SO':('Southern Company','Energy utilities and electricity generation.'),
'LIN':('Linde','Industrial gases and related engineering services.'),'APD':('Air Products','Industrial gases and equipment.'),'SHW':('Sherwin-Williams','Paints, coatings and related products.'),
'PLD':('Prologis','Logistics real estate.'),'AMT':('American Tower','Communications infrastructure real estate.'),'EQIX':('Equinix','Data centres and interconnection services.'),
'GOOGL':('Alphabet','Internet platforms, advertising and cloud services.'),'META':('Meta Platforms','Social platforms and related advertising.'),'DIS':('Walt Disney','Entertainment, media and experiences.'),'NFLX':('Netflix','Streaming entertainment and content production.')}

def check_conditions(frame: pd.DataFrame,conditions: list[dict],tickers: list[str]) -> pd.DataFrame:
    """Evaluate explicit snapshot conditions; missing observations are never hits."""
    rows=[]
    for row in conditions:
        try:
            ticker=row['Ticker'];metric=row['Metric'];threshold=float(row['Threshold']);direction=row['Condition']
            if ticker not in tickers or ticker not in frame.index or metric not in frame.select_dtypes(include='number').columns or direction not in ['Above','Below'] or not np.isfinite(threshold): raise ValueError()
            value=float(frame.loc[ticker,metric])
            hit=value>threshold if direction=='Above' else value<threshold
            rows.append({'Ticker':ticker,'Metric':metric,'Latest':value,'Threshold':threshold,'Status':'N/A' if not np.isfinite(value) else 'Triggered' if hit else 'Not triggered'})
        except (ValueError,TypeError,KeyError) as e:
            raise ValueError('Complete each condition with a list member, numeric metric and finite threshold.') from e
    return pd.DataFrame(rows)
