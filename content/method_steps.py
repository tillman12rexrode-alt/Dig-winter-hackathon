"""Editable teaching copy and input specifications for the Guided Method."""
DISCLAIMER = 'This is not investment advice. It is an educational walkthrough of a research process.'
ESTIMATES = 'Estimates required: analyst consensus is licensed data. Filing sources report actual results, not what analysts expect. Enter sourced estimates manually or leave this step Incomplete.'
PHASES = ['Market · How much risk should we take right now?', 'Sector · Which parts of the market are improving?', 'Stock · Which companies look strongest?', 'Company · Check the finalist in detail']
STEPS = []
def step(n, phase, page, title, do, shown, why, record_spec=None):
    STEPS.append(dict(id=n,phase=phase,page=page,title=title,do_this=do,whats_shown=shown,why_here=why,record_spec=record_spec or []))
step(1,0,'Home','How the method works',
'Follow Market → Sector → Stock → Price. First ask how much risk to take, then where to research, which business to study, and what price could justify the risk.',
'A screen is a set of filters that finds research candidates. Passing it does not mean buy. A calculated target depends on assumptions; it cannot promise a price or a date.',
'These thresholds are starting rules, not proven predictors. Track results before claiming an edge. This walkthrough reaches company research; the Price stage is not built yet.')
step(2,0,'Home','Set your dates',
'Choose the research date and the planned purchase and sale dates.',
'The holding period runs from purchase to sale. A catalyst is an event that could change expectations. An event after your sale date cannot support a price rise during that holding period.',
'Dates keep a story testable. Later events are compared with this sale date.',
[('research_date','date','Research date'),('purchase_date','date','Planned purchase date'),('sale_date','date','Planned sale date')])
step(3,0,'Macro','Is the market trending up or down?',
'Compare SPY with its 200-day simple moving average below. Confirm the observation.',
'SPY is an exchange-traded fund tracking the S&P 500, an index of large US companies. The simple moving average (SMA) is the average of 200 trading-day closes. Above suggests a stronger trend; below suggests a weaker one. Neither guarantees the next move.',
'Broad conditions come before individual ideas. The comparison uses the latest common SPY and VIX date available on or before your research date.')
step(4,0,'Macro','How much movement is expected?',
'Read and confirm VIX from the same trading day as SPY.',
'VIX reflects how much movement the options market expects in the S&P 500 over about 30 days. It does not predict direction or measure one company’s risk.',
'Trend and expected movement answer different questions. Both enter the next risk label.')
step(5,0,'Macro','Set the market label',
'Review the computed label and confirm the size adjustment.',
'SPY tracks large US companies; SMA is its 200-day average close; VIX measures expected broad-market movement over about 30 days. Green: SPY above its SMA and VIX below 20 → 100% of normal size. Yellow: mixed signals, equality at either threshold, or missing/stale data → 75%. Red: SPY below its SMA and VIX above 20 → 50%. Missing or stale observations can never be Green.',
'Normal size means a separately calculated position size, not the whole portfolio. The label changes research priorities and scales that normal size. Data more than five calendar days old, or dated after the research date, are treated as stale.')
step(6,0,'Portfolio','Check what you already hold',
'Inspect the current allocation and concentration checks below. Record whether research may continue and describe overlapping exposure.',
'A position is one holding; a sector is a broad type of business. No position should exceed 25% and no sector should exceed 50%. Cash is the unallocated percentage; record the cash reserve your plan needs. Two different sectors can still share a risk, such as interest rates or the same end market.',
'An attractive business can repeat a risk already held. A blocked review is saved; it is not permission to trade.',
[('exposure_decision','select','Exposure review',['Not reviewed','Confirmed','Blocked']),('cash_reserve','number','Required cash reserve (%)',0.,100.),('exposure_note','text','Existing exposure and shared risks')])
step(7,1,'Sectors','The eleven sectors',
'Explore the eleven sector funds and select a sector to investigate.',
'A sector is a broad type of business. XLK technology; XLF financials; XLV health care; XLE energy; XLI industrials; XLY consumer discretionary; XLP consumer staples; XLU utilities; XLB materials; XLRE real estate; XLC communication services.',
'These funds represent S&P 500 sectors. They do not cover every US business or perfectly represent smaller industries. The existing price-based ranking is separate from the forecast-based method score.')
step(8,1,'Sectors','Are forecasts being raised?',
'For each revision, enter the old and current estimates, matching fiscal years, observation dates and a source. Blank fields stay Incomplete.',
'An estimate revision is a change in expected earnings per share (EPS) or revenue (sales). Revision = current estimate ÷ old estimate − 1. Compare 30- and 90-day snapshots of the same fiscal year (the company’s accounting year). A rolling next-twelve-month period is not a fixed-year revision. If the old estimate is zero or negative, show the dollar change; the percentage is not meaningful.',
'Forecast direction comes before price performance. A period rolling forward can change a number without any upgrade. '+ESTIMATES)
step(9,1,'Sectors','Is the sector beating the market?',
'Compare the selected sector with SPY over one and three months.',
'SPY is the S&P 500 fund. Relative strength = sector return − SPY return, in percentage points. The app uses 21 and 63 trading intervals with identical dates and adjusted-close treatment for both funds. Adjusted closes reflect corporate actions and distributions.',
'This measures price performance only. It does not prove institutions are buying. It tests whether an improving business story is accompanied by stronger performance.')
step(10,1,'Sectors','Is it expensive versus its own history?',
'Enter current forward P/E and its five-year average using monthly observations and the same earnings definition. Keep the source and date.',
'Forward P/E is price divided by expected earnings per share. Premium = current forward P/E ÷ five-year average − 1. Negative or unavailable P/E does not mean cheap. This build also lacks five years of comparable trailing P/E; no historical substitute is invented.',
'A premium can reflect better growth, and a discount can reflect real problems. Read valuation together with forecasts. '+ESTIMATES)
step(11,1,'Sectors','Score it transparently',
'Review all seven measurements and their bands. A final score requires all seven valid inputs.',
'EPS means earnings per share; revenue means sales. A revision is a change in a forecast for the same accounting year. Each measurement earns 1–5 points. Forecast score averages four revisions; performance score averages two relative-strength readings; valuation uses the P/E premium score. Final = 40% forecast + 40% performance + 20% valuation. A percentage point (pp) is the difference between two percentages.',
'A blank is missing evidence, not a neutral score. An average must never quietly ignore it. '+ESTIMATES)
step(12,1,'Sectors','Decide what advances',
'Choose at most two qualifying sectors, or choose none. Record rejected alternatives and reasons. Add a possible catalyst and the main risk.',
'Advance needs a final score of at least 3.5, forecast score at least 3, and both relative-strength figures positive. Watch means 2.5–below 3.5 or mixed evidence. Avoid means below 2.5 or both 30-day revisions negative. A possible value trap looks cheap because the business is worsening: valuation score at least 4 with both 30-day revisions negative. Missing or inconsistent inputs mean Incomplete.',
'Do not force a selection when none qualify. Each sector must have its own complete evidence; a high price-based ranking cannot fill missing forecasts.',
[('sector_reason','text','Selected and rejected sectors: reasons'),('sector_catalyst','text','Possible sector catalyst'),('sector_catalyst_date','text','Sector catalyst date (YYYY-MM-DD, if known)'),('sector_catalyst_source','text','Sector catalyst source'),('sector_catalyst_asof','text','Sector catalyst source as-of (YYYY-MM-DD)'),('sector_catalyst_status','select','Sector catalyst date status',['Unverified','Confirmed','Estimated']),('sector_risk','text','Main sector risk')])
step(13,2,'Screener','Apply the starting filters',
'Use the Guided method preset below. Review the available price filters and enter the missing company measurements in the manual checks.',
'Market cap is the value of equity: above $2B. Share price: at least $5. Average daily dollar volume is average daily traded value: at least $10M over 20 trading days. Shares traded × current price is only an estimate; volume is unavailable here. Next-twelve-month (NTM) revenue growth: above 10%; same-year 30-day earnings-per-share (EPS) revision: above 2%; sales revision: at least 0%. Last-twelve-month (LTM) free cash flow (operating cash flow minus capital spending): positive. NTM EPS: positive. Net debt (debt minus cash) divided by positive EBITDA (earnings before interest, taxes, depreciation and amortization): at most 3×. Interest coverage (earnings relative to interest cost): at least 4×.',
'Liquidity helps you enter and exit; growth tests demand; cash and debt test resilience. Do not weaken a filter to fit a favourite. Any exception needs a written reason and stays visible. Annual filing ratios are not LTM or NTM measures. '+ESTIMATES)
step(14,2,'Screener','Adjust for the market label',
'Review the changed requirements based on the market label already recorded.',
'Green prefers NTM revenue growth above 15% and positive 90-day EPS and sales revisions. Yellow prefers positive free cash flow in each of the last two financial years and net debt/EBITDA at most 2×. Red requires beta below 0.8, steady demand and positive cash flow across several years. Beta measures how daily returns varied with SPY, using up to 252 aligned returns here.',
'Apply the same definitions to every candidate. Missing required fields remain Incomplete. Passing on a trade entirely is allowed; the market label is not a command to invest.')
step(15,2,'Screener','Some businesses need different measurements',
'Choose the framework appropriate for the business. The screener marks unsuitable metrics as not applicable.',
'Banks and insurers need capital strength, credit quality, book value (assets minus liabilities) and regulatory requirements. Real-estate investment trusts (REITs) need funds from operations (FFO), adjusted FFO (AFFO), occupancy and suitable debt measures. Pre-profit biotech needs cash runway, trial results, regulatory events and dilution (new shares reducing existing ownership). These specialist data are not supplied by this build.',
'Failing an unsuitable screen does not prove a business is bad. It means the measurement does not fit. A company with no positive earnings cannot use a P/E workflow.')
step(16,2,'Screener','Narrow to two or three finalists',
'Choose up to three research finalists, or none. Explain the ranking and the next task. Add dated, sourced events where available.',
'Compare improving forecasts first; performance versus the sector second; positive cash flow and manageable debt third; valuation versus similar businesses fourth; and a verified event before the sale date last. An estimated date is not a confirmed date.',
'This order puts business evidence before a persuasive price story. An incomplete candidate may be researched further, but is never presented as passing the method.',
[('ranking','text','Ranking and reasons'),('idea','text','Research idea'),('problems','text','Problems or conflicting evidence'),('next_task','text','Next research task'),('status','select','Research status',['Backlog','Researching','Finalist','Passed'])])
step(17,2,'Charts','Compare growth against price',
'Enter sourced NTM revenue growth and forward P/E for finalists. The guided comparison below uses those values, with bubble size from market cap.',
'NTM means next twelve months; forward P/E is price divided by expected earnings per share. The horizontal axis is expected sales growth; the vertical axis is price divided by expected earnings. Larger bubbles represent greater equity value. A fitted line only describes this tiny sample; a company below it is not automatically cheap.',
'The chart helps you ask why growth and price differ. It cannot resolve risk or justify a purchase. Missing forward estimates stay empty. '+ESTIMATES)
step(18,3,'Stock','Read the period labels first',
'Open Financials and Sources below before reading a ratio. Check each reporting period.',
'LTM means the last twelve months. An LTM column labelled Q3 means the twelve months ending in Q3, not that quarter alone. This build instead shows annual filing periods; it does not manufacture an LTM column.',
'A wrong period label corrupts every comparison built on it. Read the actual period and source first, every time.')
step(19,3,'Stock','Forecasts and earnings history',
'Enter NTM revenue growth and NTM EPS growth with a source and period. Record a short assessment of the earnings history below.',
'NTM means next twelve months; LTM means last twelve months; EPS means earnings per share. NTM revenue growth compares expected sales with LTM sales; above 10% is a starting rule. NTM EPS growth compares expected profit per share with LTM EPS; above 10% is a starting rule only when both periods are profitable. Falling sales, a near-zero base and unusual adjustments need explanation. An actual result, analyst estimate, management forecast and your own assumption are different kinds of claims.',
'Keep each claim labelled. Annual historical growth is shown separately, never substituted for expected growth. '+ESTIMATES,
[('ntm_revenue_growth','number','NTM revenue growth (%)'),('ntm_eps_growth','number','NTM EPS growth (%)'),('claim_kind','select','Kind of claim',['Analyst estimate','Management forecast','Own assumption','Actual result']),('estimate_period','text','Forecast and comparison periods'),('estimate_source','text','Estimate source'),('estimate_asof','date','Estimate as-of date'),('eps_profitable','select','Both EPS periods profitable?',['Not verified','Yes','No']),('assessment','text','Assessment and earnings-history concerns')])
step(20,3,'Stock','Review what you recorded',
'Review the dates, market label, sector evidence, finalists and company assessment. Download your summary.',
'All records keep observation dates and sources. Incomplete evidence remains visible. This walkthrough covered Market, Sector and Stock; it did not establish an entry price.',
'The fourth stage, Price—what price would make the trade worth considering—is not yet built. Completing this walkthrough does not complete an investment decision.')

BANDS = {
'EPS revision 30d (%)':[-2,0,2,5], 'EPS revision 90d (%)':[-5,0,3,8],
'Revenue revision 30d (%)':[-1,0,1,3], 'Revenue revision 90d (%)':[-3,0,2,5],
'Relative strength 1M (pp)':[-3,0,2,5], 'Relative strength 3M (pp)':[-5,0,3,8],
'Forward P/E premium (%)':[-15,0,15,30]}
REVISION_NAMES=list(BANDS)[:4]
BUSINESS_TYPES=['General profitable business','Banks and insurers','REITs','Pre-profit biotech']
SCREEN_FIELDS=[('Market cap ($B)',2,'>'),('Share price ($)',5,'>='),('Average daily dollar volume ($M)',10,'>='),('NTM revenue growth (%)',10,'>'),('EPS revision 30d (%)',2,'>'),('Revenue revision 30d (%)',0,'>='),('LTM free cash flow ($M)',0,'>'),('NTM EPS ($)',0,'>'),('Net debt / EBITDA',3,'<='),('EBITDA ($M)',0,'>'),('Interest coverage',4,'>=')]
ADJUSTMENTS={'Green':[('NTM revenue growth (%)',15,'>'),('EPS revision 90d (%)',0,'>'),('Revenue revision 90d (%)',0,'>')], 'Yellow':[('FCF previous financial year ($M)',0,'>'),('FCF latest financial year ($M)',0,'>'),('Net debt / EBITDA',2,'<=')], 'Red':[('Beta',.8,'<'),('Positive cash flow across several years',1,'=='),('Steady demand reviewed',1,'==')]}
UNSUITABLE={'General profitable business':[], 'Banks and insurers':['P/OCF','OCF growth (%)','OCF margin (%)','Liabilities / assets (%)','Liabilities / equity'], 'REITs':['P/E','P/OCF','Earnings yield (%)','Net income growth (%)','EPS growth (%)','Net margin (%)','ROA (%)','ROE (%)'], 'Pre-profit biotech':['P/E','P/OCF','Earnings yield (%)','EPS growth (%)','Net income growth (%)','Net margin (%)','ROA (%)','ROE (%)']}

# Supplemental teaching copy used alongside the structured steps.
NOTES = {
'proxy_checks':'Available separately: adjusted-price and dated-share proxies; these do not verify the manual method requirements.',
'specialist':'The screener below masks unsuitable metrics for this framework. Specialist data still need separate verification.',
'no_sector':'No sector qualified. Any company retained is an incomplete research task, not an advancing candidate.',
'no_finalists':'No finalists recorded. Continue with an incomplete research summary, or go Back to select candidates.',
'annual_substitute':'Separate annual reported growth; not LTM or NTM growth.',
'no_score':'Estimates required · No final score is produced from partial evidence.',
'price_unbuilt':'The price that would make a trade worth considering has not been established. This is an unfinished research process, not a recommendation.',
'chart_missing':'Estimates required · Add comparable sourced forward values in the coach panel. No trailing numbers are substituted.',
'chart_period':'Incomplete comparison: use the same forward period for every company.',
'chart_caveat':'User-entered estimates; check matching periods and sources. A point below the fitted line is not automatically cheap.',
'stale':'Missing or stale observations: Green is disabled.',
}
