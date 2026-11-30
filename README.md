# DIG

**Dig beneath the price.** A local fintech-style research workspace for Market → Sector → Stock → Price. Streamlit, SQLite and Plotly; actual dated seeds, no key needed to boot.

## Run

Python 3.11+ (verified on Python 3.14):

```bash
pip install -r requirements.txt
streamlit run app.py
```

This checkout has an installed `.venv314` environment:

```bash
.venv314/bin/python -m streamlit run app.py
```

Open the printed localhost URL. The app loads committed cached data without network calls. GitHub Desktop manages the source repository; Python runs the app.

## What to explore

- **Dashboard:** ticker cards, hypothetical basket performance, saved watchlist preview, sector returns and market movers. Customize visible panels and pinned tickers, then save a named layout.
- **Stock screener:** 40 stocks, 48 metrics plus price, editable numeric rules, All/Any logic, sector/name filters, selectable columns, scatter plots and saved screens. Add results to a watchlist.
- **Sector rotation:** seven-input method scorecard, 1–5 bands, sourced manual forecasts, complete-evidence verdicts, a separately labelled price-behaviour ranking, return chart and member drilldown.
- **Company snapshot:** searchable company profiles, valuation/growth/profitability/balance-sheet/risk groups, 27 technical/price metrics, annual fiscal-history table, peer comparisons, source links and PDF snapshots.
- **Watchlists:** named persistent lists of the existing stocks and ETFs; editable symbols, notes, columns and Above/Below conditions. Compare list performance and export tables or JSON.
- **Chart studio:** up to eight assets, adjusted prices/rebased prices/returns/relative-price ratios, SMA/EMA/Bollinger overlays, RSI/MACD, correlations, FRED comparison and a safe arithmetic formula builder with saved templates.
- **Portfolio:** saved target-weight allocations, an illustrative buy-and-hold comparison against SPY, exposure/correlations, risk measures and the four DIG rule checks.
- **Macro:** permanent SPY/SMA200 chart, latest dated inputs, market label and size adjustment, followed by Treasury curve, spread, CPI, unemployment, VIX and GDP.
- **Research notebook:** editable dates, market reads, sector evidence and rejections, finalists and passes, open questions, timestamped decision history and Markdown export.

**Cmd/Ctrl+K** opens company, ETF and function search from every page. The native Streamlit shortcut does not use `/`.

See [the item-by-item feature review](docs/FEATURE_REVIEW.md) for every request implemented, partially supported or deferred. No additional market-data provider, auth account or cloud pipeline was introduced.

## Local saved work

Lists, notes, conditions, screens, layouts, formulas and paper allocations are saved automatically on explicit save actions in `data/workspace.db`. This is separate from the committed market cache, ignored by Git and shared by users of this local installation. There are no individual accounts or cloud synchronisation.

Copy that database to back up the local workspace. `DIG_WORKSPACE_DB=/path/to/workspace.db` selects a separate workspace. Watchlists also have JSON exports. Refreshing market data does not erase saved research.

## Sources and dates

Prices: 1,254 daily observations across 52 symbols (40 stocks, 11 sector ETFs and SPY), through **2026-11-27**, from Yahoo Finance adjusted closes.

The [full price audit and bug-fix report](docs/PRICE_AUDIT_REPORT.md) includes all 40 correlations, SPY self-beta, joins, return statistics and the seed constant scan. The November 30 provider refetch reproduces the previous prices within floating-point precision; it is not independent second-provider certification.

Macro: eight FRED series. Treasury observations through **2026-11-25**, spread through **2026-11-27**, VIX through **2026-11-26**, CPI/unemployment through **2026-10-01**, and real GDP through **2026-07-01**. These are observation dates, not publication dates or claims of real-time availability.

Fundamentals: public SEC companyfacts annual observations for all 40 companies, with incomplete concept coverage preserved as N/A. Each observation retains its tag, fiscal-period end, filing date, accession and CIK. The seed has up to two annual observations per concept, not a complete financial-statement database.

For the [FRED API](https://fred.stlouisfed.org/docs/api/fred/series_observations.html), copy `.env.example` to `.env` and set `FRED_API_KEY`. Without a key, refresh uses the official FRED graph CSV endpoint. The no-key CSV path was verified live; a user key was not supplied for a live keyed-API test.

SEC calls use a contact User-Agent, ordered tag fallbacks, annual-duration checks and 150ms spacing. Set `SEC_USER_AGENT` to your own research contact for regular use. Data providers' terms need review before commercial deployment.

```bash
python scripts/setup_data.py           # hydrate SQLite from committed seeds
python scripts/setup_data.py --refresh # request prices when cache is expired
python scripts/seed_fred.py            # refresh/export FRED seeds when expired
python scripts/seed_sec.py             # refresh/export annual SEC seeds
python scripts/audit_prices.py         # inspect covariance, joins and seed constants
pytest -q
```

External requests have timeouts and dated fallbacks. A 24-hour cache window limits refreshes. `DIG_OFFLINE=1` disables source requests; `DIG_DB=/tmp/dig-offline.db` selects an empty market cache to test committed CSV fallback. `python scripts/run_offline.py` runs a separate seed-only localhost instance with outbound Python socket connections blocked.

## Calculation limits

- Prices are adjusted daily closes, not executable quotes. All screens and watchlist conditions refer to the cached observation date.
- Annual financial ratios are not LTM, consensus or forecasts. Matching fiscal-period ends are required for accounting ratios. Market cap and related multiples are proxies using adjusted price × dated reported shares; splits/issuance can distort them. Missing metrics stay N/A.
- Breadth is unavailable with the small demo member sets and has zero weight. The separate price-behaviour composite redistributes the remaining weights: 43.75% momentum +31.25% relative strength −25% volatility. The primary method score uses 40% forecast +40% performance +20% valuation and requires all seven inputs for a final verdict. Complete groups still display while other groups are pending. An off-by-default, visibly labelled sample mode teaches all four verdicts without saving sample evidence as research. Peer percentiles still use small comparison groups and are descriptive only.
- Technical returns use 1/5/21/63/126/252 trading intervals. RSI 14 uses Wilder smoothing. MACD is EMA12−EMA26 with EMA9 signal. Bollinger bands use 20 days and two population standard deviations. Range highs/lows are adjusted closes, not intraday extremes. Tooltips define the remaining metrics.
- Risk uses up to 252 aligned simple returns. Sharpe applies the latest Treasury proxy to historical mean returns. Downside deviation uses all days with negative returns clipped below zero; Sortino uses that zero target.
- Dashboard watchlist baskets are hypothetical and equal-weight rebalanced daily. Portfolio history is a separate buy-and-hold illustration: starting target weights turn into fixed positions, cash earns zero and weights drift. Neither is actual account performance, a trade ledger, a strategy backtest or a future-return estimate.
- Watchlist conditions are evaluated when the page opens. No background worker, notifications, news triggers or streaming feed exists.
- Formulas accept approved metric names, finite numbers, parentheses and + − * / only. No Python execution, functions, powers or imports are permitted. Formula inputs use displayed units; zero denominators and missing inputs give N/A. Formulas describe the current snapshot, not historical valuation series.
- No analyst-consensus data, dividend history, actual ETF holding exposure, news/transcript aggregation, global multi-asset feeds, auth/subscriptions, broker connections or actual-account P&L is claimed. See the feature review for why each is deferred.

## Exports and design

Table exports are CSV or styled workbook with a source-notes sheet. Company PDFs contain a one-year price plot, 48 metrics and filing provenance. Charts include Plotly PNG export. Formula-like text is kept as text in spreadsheet exports.

The light interface follows the supplied fintech dashboard reference with white panels and blue accents. Manrope and IBM Plex Mono are bundled with their font licenses for offline use. The earlier mining artwork remains in `assets/dig-mine.webp`; the current dashboard uses real data panels instead of a hero illustration. Asset history is in `docs/DESIGN.md`.

## Verification and screenshots

Tests include financial math, period matching, indicator calculations, filtering/missing values, formula restrictions, saved workspace round trips, workbook/PDF outputs, portfolio history, and every page with network blocked and an empty market cache. Test workspaces are isolated from the user's saved research. See `VERIFICATION.md` for the current result.

Suggested screenshots: Dashboard, Stock screener with a preset, Watchlists, Company snapshot technicals, Chart studio, Research notebook, Portfolio and Macro.

Research and educational tool. Not investment advice. Not a recommendation to buy or sell any security.

### DIG opening experience

Home begins with an original spinning auger over textured earth, drilling into the light workspace and revealing “Research like an analyst” and the Market → Sector → Stock → Price process. It plays once per tab session. Use Replay intro to watch again, or Skip/Escape to enter immediately. The static home page links into the research dashboard. Motion preferences are respected. The drill keeps turning slowly on the home screen and pauses off-screen, in hidden tabs and for reduced motion. The same original drill mark brands the compact 128px sidebar.


### Guided Method

Choose **Start the guided method** on Home. Douglas, an original spherical SVG robot, introduces Market → Sector → Stock → Price through short speech bubbles and real spotlight cutouts on the actual pages. Back preserves entries and Skip to workspace is always available. Continue resumes the saved step and bubble.

Five number callouts can animate per walkthrough: SMA200, VIX, position-size multiplier, one-month relative strength and its individual point score. Each flight lasts 600 ms. The first has a one-time “Oh, let me just help you find it” bubble; later callouts move directly on Next. Returning to an already visited number does not add a flight. Other lessons remain docked. Reduced motion disables travel, hover bob and propeller rotation.

Research date defaults to today, purchase to the next regular US equity trading day, and sale to 30 calendar days out. The opening has no date form. Douglas teaches the holding window with catalysts in Phase 2; dates are always editable in the notebook. The calendar includes regular exchange holidays, not unforeseen exchange closures.

The notebook keeps dated, sourced evidence and the reasoning behind choices and rejections. Its append-only timeline survives Replay and app restarts. Exports include the complete timestamped history. Personal research stays in the ignored `data/workspace.db`; testing uses isolated workspaces. Existing watchlists and saved formulas remain intact.

Missing forecasts are never inferred from annual results. Manual estimate inputs require comparable periods, dates and sources. An incomplete sector has no weighted final score. Price remains explicitly unbuilt, and the Options page and navigation have been removed.

Teaching copy is in `content/douglas_script.py`; `content/method_steps.py` is a compatibility import. Logic, records and native controls remain in `src/tour/`, with the SVG and browser positioning code in `assets/`.
