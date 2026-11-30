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
step(2,0,'Home','Market first',
'Start with broad market conditions before individual companies.',
'The research plan has silent defaults. Dates are explained with catalysts in Phase 2 and remain editable in the notebook.',
'An order of questions keeps a compelling company story from skipping the risk review.')
step(3,0,'Macro','Is the market trending up or down?',
'Compare SPY with its 200-day simple moving average below. Confirm the observation.',
'SPY is an exchange-traded fund tracking the S&P 500, an index of large US companies. The simple moving average (SMA) is the average of 200 trading-day closes. Above suggests a stronger trend; below suggests a weaker one. Neither guarantees the next move.',
'Broad conditions come before individual ideas. The panel shows the latest available SPY and VIX observations on or before the research date, with their dates separately.')
step(4,0,'Macro','How much movement is expected?',
'Read and confirm the latest available VIX observation and its date.',
'VIX reflects how much movement the options market expects in the S&P 500 over about 30 days. It does not predict direction or measure one company’s risk.',
'Trend and expected movement answer different questions. Both enter the next risk label.')
step(5,0,'Macro','Set the market label',
'Review the computed label and confirm the size adjustment.',
'SPY tracks large US companies; SMA is its 200-day average close; VIX measures expected broad-market movement over about 30 days. Green: SPY above its SMA and VIX below 20 → 100% of normal size. Yellow: mixed signals or equality at either threshold → 75%. Missing or stale inputs mean Incomplete, with no size multiplier. Red: SPY below its SMA and VIX above 20 → 50%. Missing or stale observations can never be Green.',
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


# Douglas: editorial copy is kept here, never assembled from page logic.
OPENING = ["Hey. I'm Douglas. I'll be flying you through this.", "Before anything: I'm not going to tell you what to buy. Nobody here is. What I can do is show you how to look at this stuff in an order that makes sense, instead of opening nine screens and panicking.", "That's genuinely most of what this is. Not secret knowledge. An order.", 'Four questions, always in this order. How much risk makes sense right now. Which parts of the market are improving. Which companies look strongest in those parts. And what price would make it worth considering.', "Market, sector, stock, price. If you ever feel lost, you've skipped one. Usually the first.", "Three things before we start, and I'm going to be annoying about all three.", "One. Passing a screen doesn't mean buy. A screen is a filter. It makes a shorter list. A shorter list is not a decision.", "Two. A calculated price target is not a promise. It's arithmetic on top of assumptions. Change an assumption, get a different answer. That's not a flaw, it's just what it is.", "Three, and this one's about me. These thresholds are a starting point, not proven predictors. Track whether they work before believing they do.", "Right. Let's go look at the weather."]
DATES_MOMENT = ['Hold on. Before you get excited about that event — when are you planning to sell?', '*(exasperated pose)* You don\'t have a sale date. Of course you don\'t have a sale date. Nobody tells you about the sale date, they just start saying "catalyst" and assume it\'s obvious.', "Fine. Here's the thing nobody says out loud.", 'A catalyst is just an event that could change what investors expect. Earnings, a product launch, a regulatory decision. Fine. Useful.', "But an event that happens *after you've sold* does nothing for you. It doesn't matter how good it is. You won't be there.", "So you pick the date first. Then you only count the events that land before it. Otherwise you'll talk yourself into a stock because of something happening next autumn, while planning to sell in three weeks.", "I've picked sensible defaults. Change them whenever. But decide before you go looking, not after you've found something you like.", '*(pleased pose)* Also — take this.']
NOTEBOOK_HANDOFF = ["It's a notebook. I know. Revolutionary.", "Here's why it actually matters, and it's not because writing things down is tidy.", "You can't tell whether any of this works unless you wrote down what you decided *and why*, before you knew how it turned out.", "Because your memory will lie to you. Not deliberately. Everyone remembers being confident about the ones that worked out, and remembers the losses as bad luck. Everyone. It's not a character flaw, it's just how memory goes.", "Notes written before the outcome are the only honest record you'll have.", "And write down the ones you *passed on* too. That's the part people skip. A method that only remembers its wins can't be checked.", "It fills itself in as we go. Add anything you want. It's yours."]
ANCHORS = {'SPY vs its 200-day average': "This line is just the average closing price over the last 200 trading days. Above it, the trend's been stronger. Below, weaker. That's the whole idea. It doesn't predict tomorrow and anyone who tells you it does is selling something.", 'The VIX': "This one gets called the fear index, which is dramatic. It's how much movement the options market expects over the next month or so. Not which direction. Just how much. High VIX means people expect things to move, not that things will fall.", 'Estimate revisions': "Analysts publish what they think a company will earn. Sometimes they change their minds. We're measuring the changing, not the number. Direction over level — a mediocre forecast being revised up tells you more than a great one being quietly trimmed.", 'The same-year trap': "Careful here. Compare a 2027 estimate against a 2027 estimate. If you accidentally compare this year's to next year's, you get a big exciting number that means nothing at all. It's the most common way to fool yourself in this entire step.", 'Value trap': "Cheap is not the same as good value. Sometimes something is cheap because the business is deteriorating and the price is the first thing to notice. That's a value trap, and this is where you'd catch one — cheap, but forecasts going down.", 'When nothing qualifies': "Nothing passed. That's a real result, not a failure. The method is allowed to say 'not this round,' and the discipline is in actually accepting that instead of lowering a threshold until something squeaks through.", 'Missing estimates data': "I can't fill this one in. This needs analyst forecast data, which is licensed — the free sources carry what companies actually reported, not what analysts expect. I'd rather leave it blank and tell you than make something up. A number I invented would be worse than an empty box, because you'd trust it.", 'Business types': "Don't run a bank through this. The ratios won't mean what you think — a bank's debt is its raw material, not its financing. Failing a screen that doesn't fit the business doesn't tell you the business is bad. It tells you that you used the wrong ruler.", 'Closing': "That's market, sector and stock. The fourth one — what price makes it worth it — isn't built yet, and I'm not going to pretend otherwise. Your notebook's got everything. Go read it back in a month and see whether you were right for the reasons you thought."}
STEP_LINES = {2: ['We start with the market. It tells us how much risk to consider before a company gives us a compelling story.', 'Your research plan already has defaults. We’ll come back to the dates when an event makes them matter. No paperwork just yet.'], 5: ['Two inputs, one rule. Above the average and VIX below 20 is Green: normal size. Mixed signals or equality are Yellow: 75%. Below with VIX above 20 is Red: 50%.', 'Missing or stale inputs mean Incomplete. Not permission to guess. Check both readings and their dates, then record your judgement.'], 6: ['Before adding something, check what you already hold. Different company names can still mean the same risk.', 'Here the starting limits are 25% per position and 50% per sector. Decide how much cash you need, and record overlapping risks. A blocked review stays blocked.'], 7: ['Eleven sectors. Think broad business families, not eleven predictions. Choose one to investigate.', 'The main table uses forecasts, performance and valuation. The separate price ranking only describes price behaviour. It cannot supply missing forecasts.'], 9: ['Relative strength means the sector’s return minus SPY’s return. One month is 21 trading intervals; three months is 63. Both use identical dates.', 'Positive means it beat the market over that window. That is evidence about performance, not proof of who is buying.'], 10: ['Forward P/E compares price with expected earnings. We compare it with that sector’s own five-year average. Same earnings definition, monthly observations.', 'A premium can reflect stronger prospects. A discount can reflect trouble. Without a comparable history and a source, this stays Incomplete.'], 11: ['Seven measurements, 1–5 points each. Forecasts get 40%, performance 40%, valuation 20%. Every input must be present.'], 12: ['Advance needs at least 3.5 overall, at least 3 for forecasts, and both relative-strength readings positive. Other evidence can mean Watch, Avoid or a possible value trap.', 'Record what advances and what you rejected, with reasons. You are allowed to choose nothing.'], 13: ['The starting filters test liquidity, growth, cash generation and debt. The table shows each rule, including what is missing.', 'Actual annual results and forecasts are different things. Keep the source, date and period with every manual check. Any exception needs a reason you can read later.'], 14: ['The market label changes the requirements. Green asks for stronger growth and rising forecasts. Yellow asks for cash generation and less debt. Red asks for lower beta and resilient demand.', 'Apply the same definitions to every candidate. A missing required field means Incomplete. None of these labels commands you to invest.'], 16: ['Compare forecasts first, relative performance second, cash and debt third, valuation fourth. Then check a verified event inside your holding window.', 'Choose up to three finalists, or none. Record the ranking, the problems, the passes and the next research task. An estimated event date is not a confirmed one.'], 17: ['Growth versus valuation puts your finalists on the same chart. Forward P/E, expected growth and market value need dated, comparable sources.', 'Pick which company to examine first. The fitted line, when available, describes this small sample. It is not a fair-value calculator.'], 18: ['Check the financial periods before comparing the numbers. Annual actuals, last twelve months and next twelve months answer different questions.', 'Keep facts, forecasts and assumptions separate. A company reporting growth last year does not establish next year’s growth.'], 19: ['Now write the assessment. Expected sales growth and expected earnings growth need their own periods, sources and dates.', 'If earnings are not positive, a P/E workflow does not fit. Record conflicting evidence and missing inputs before giving yourself a convincing conclusion.']}


def lines_for_step(n):
    lines=OPENING if n==1 else STEP_LINES.get(n,[])
    if n==3:lines=[ANCHORS['SPY vs its 200-day average']]
    if n==4:lines=[ANCHORS['The VIX']]
    if n==8:lines=[ANCHORS['Estimate revisions'],ANCHORS['The same-year trap'],ANCHORS['Missing estimates data']]
    if n==8:lines=lines+["The missing estimates stay missing. Turn on ‘Show worked example with sample estimates’ to see the arithmetic. Every example input is labelled sample, and your real research verdict stays Incomplete."]
    if n==11:lines=lines+[ANCHORS['Value trap']]
    if n==12:lines=lines+[ANCHORS['When nothing qualifies']]
    if n==15:lines=[ANCHORS['Business types']]
    if n==16:lines=DATES_MOMENT+NOTEBOOK_HANDOFF+lines
    if n==20:lines=[ANCHORS['Closing']]
    result=[]
    for text in lines:
        pose='exasperated' if '*(exasperated pose)*' in text else 'pleased' if '*(pleased pose)*' in text else 'idle' if n==1 and text==OPENING[0] else 'pointing'
        text=text.replace('*(exasperated pose)* ','').replace('*(pleased pose)* ','')
        words=text.split()
        while len(words)>45:
            stops=[i+1 for i,w in enumerate(words[:45]) if w.endswith(('.', '?','!','—'))]
            cut=max(stops or [43]);result.append(dict(text=' '.join(words[:cut]),pose=pose));words=words[cut:]
        result.append(dict(text=' '.join(words),pose=pose))
    return result

DATE_EXPLANATIONS={'research_date':'The day you made this judgement, before knowing the outcome.','purchase_date':'The first day you intend to hold the position.','sale_date':'The last day an event can help this thesis while you still hold it.'}

FIND_IT_LINE = "Oh, let me just help you find it."
