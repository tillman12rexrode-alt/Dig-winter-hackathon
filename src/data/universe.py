"""Fixed educational universe; not an index membership service."""
SECTORS={'XLK':'Technology','XLF':'Financials','XLV':'Health Care','XLE':'Energy','XLI':'Industrials','XLY':'Consumer Discretionary','XLP':'Consumer Staples','XLU':'Utilities','XLB':'Materials','XLRE':'Real Estate','XLC':'Communication Services'}
MEMBERS={'XLK':['AAPL','MSFT','NVDA','AVGO'],'XLF':['JPM','BAC','GS','V'],'XLV':['JNJ','UNH','LLY','MRK'],'XLE':['XOM','CVX','COP'],'XLI':['CAT','GE','HON','UPS'],'XLY':['AMZN','TSLA','HD','MCD'],'XLP':['WMT','PG','KO','COST'],'XLU':['NEE','DUK','SO'],'XLB':['LIN','APD','SHW'],'XLRE':['PLD','AMT','EQIX'],'XLC':['GOOGL','META','DIS','NFLX']}
STOCKS={s:etf for etf,members in MEMBERS.items() for s in members}
TICKERS=['SPY',*SECTORS,*STOCKS]
