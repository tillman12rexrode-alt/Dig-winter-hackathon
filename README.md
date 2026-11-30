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
- **Sector rotation:** the original 11-sector weighted z-score table, component values, return chart and member drilldown.
- **Company snapshot:** searchable company profiles, valuation/growth/profitability/balance-sheet/risk groups, 27 technical/price metrics, annual fiscal-history table, peer comparisons, source links and PDF snapshots.
- **Watchlists:** named persistent lists of the existing stocks and ETFs; editable symbols, notes, columns and Above/Below conditions. Compare list performance and export tables or JSON.
- **Chart studio:** up to eight assets, adjusted prices/rebased prices/returns/relative-price ratios, SMA/EMA/Bollinger overlays, RSI/MACD, correlations, FRED comparison and a safe arithmetic formula builder with saved templates.
- **Portfolio:** saved target-weight allocations, an illustrative buy-and-hold comparison against SPY, exposure/correlations, risk measures and the four DIG rule checks.
- **Macro:** Treasury curve, spread/inversion, CPI, unemployment, VIX and real GDP growth, with FRED series IDs and observation dates.
- **Options lab:** European Black-Scholes, five Greeks, implied volatility, dated FRED Treasury input, historical volatility, parity and editable 2–4-leg payoff strategies.

**Cmd/Ctrl+K** opens company, ETF and function search from every page. The native Streamlit shortcut does not use `/`.

See [the item-by-item feature review](docs/FEATURE_REVIEW.md) for every request implemented, partially supported or deferred. No additional market-data provider, auth account or cloud pipeline was introduced.

## Local saved work

Lists, notes, conditions, screens, layouts, formulas and paper allocations are saved automatically on explicit save actions in `data/workspace.db`. This is separate from the committed market cache, ignored by Git and shared by users of this local installation. There are no individual accounts or cloud synchronisation.

Copy that database to back up the local workspace. `DIG_WORKSPACE_DB=/path/to/workspace.db` selects a separate workspace. Watchlists also have JSON exports. Refreshing market data does not erase saved research.

## Sources and dates

Prices: 1,255 daily observations across 52 symbols (40 stocks, 11 sector ETFs and SPY), through **2026-11-27**, from Yahoo Finance adjusted closes.

Macro: eight FRED series. Treasury observations through **2026-11-25**, spread through **2026-11-27**, VIX through **2026-11-26**, CPI/unemployment through **2026-10-01**, and real GDP through **2026-07-01**. These are observation dates, not publication dates or claims of real-time availability.

Fundamentals: public SEC companyfacts annual observations for all 40 companies, with incomplete concept coverage preserved as N/A. Each observation retains its tag, fiscal-period end, filing date, accession and CIK. The seed has up to two annual observations per concept, not a complete financial-statement database.

For the [FRED API](https://fred.stlouisfed.org/docs/api/fred/series_observations.html), copy `.env.example` to `.env` and set `FRED_API_KEY`. Without a key, refresh uses the official FRED graph CSV endpoint. The no-key CSV path was verified live; a user key was not supplied for a live keyed-API test.

SEC calls use a contact User-Agent, ordered tag fallbacks, annual-duration checks and 150ms spacing. Set `SEC_USER_AGENT` to your own research contact for regular use. Data providers' terms need review before commercial deployment.

```bash
python scripts/setup_data.py           # hydrate SQLite from committed seeds
python scripts/setup_data.py --refresh # request prices when cache is expired
python scripts/seed_fred.py            # refresh/export FRED seeds when expired
python scripts/seed_sec.py             # refresh/export annual SEC seeds
pytest -q
```

External requests have timeouts and dated fallbacks. A 24-hour cache window limits refreshes. `DIG_OFFLINE=1` disables source requests; `DIG_DB=/tmp/dig-offline.db` selects an empty market cache to test committed CSV fallback. `python scripts/run_offline.py` runs a separate seed-only localhost instance with outbound Python socket connections blocked.

## Calculation limits

- Prices are adjusted daily closes, not executable quotes. All screens and watchlist conditions refer to the cached observation date.
- Annual financial ratios are not LTM, consensus or forecasts. Matching fiscal-period ends are required for accounting ratios. Market cap and related multiples are proxies using adjusted price × dated reported shares; splits/issuance can distort them. Missing metrics stay N/A.
- Sector breadth and percentiles use only the 3–4 selected stocks per sector, with selection/survivorship bias. The sector composite is 35% 12–1 momentum +25% 3M/6M relative strength +20% sample breadth −20% volatility, using population z-scores. It is not the guide's forecast-revision scorecard and has no claimed predictive edge.
- Technical returns use 1/5/21/63/126/252 trading intervals. RSI 14 uses Wilder smoothing. MACD is EMA12−EMA26 with EMA9 signal. Bollinger bands use 20 days and two population standard deviations. Range highs/lows are adjusted closes, not intraday extremes. Tooltips define the remaining metrics.
- Risk uses up to 252 aligned simple returns. Sharpe applies the latest Treasury proxy to historical mean returns. Downside deviation uses all days with negative returns clipped below zero; Sortino uses that zero target.
- Dashboard watchlist baskets are hypothetical and equal-weight rebalanced daily. Portfolio history is a separate buy-and-hold illustration: starting target weights turn into fixed positions, cash earns zero and weights drift. Neither is actual account performance, a trade ledger, a strategy backtest or a future-return estimate.
- Watchlist conditions are evaluated when the page opens. No background worker, notifications, news triggers or streaming feed exists.
- Formulas accept approved metric names, finite numbers, parentheses and + − * / only. No Python execution, functions, powers or imports are permitted. Formula inputs use displayed units; zero denominators and missing inputs give N/A. Formulas describe the current snapshot, not historical valuation series.
- Options are European/no-dividend Black-Scholes with constant rates and volatility. DGS3MO is an editable continuous-rate proxy, not a bootstrapped zero curve. Delta/gamma are per dollar, vega/rho per percentage point, theta per calendar day. IV is bracketed between 0 and 500%; premiums at arbitrage boundaries have no stable implied-volatility answer. Payoffs omit fees/financing; stock legs use the entered spot as cost basis.
- No analyst-consensus data, dividend history, actual ETF holding exposure, news/transcript aggregation, global multi-asset feeds, auth/subscriptions, broker connections or actual-account P&L is claimed. See the feature review for why each is deferred.

## Exports and design

Table exports are CSV or styled workbook with a source-notes sheet. Company PDFs contain a one-year price plot, 48 metrics and filing provenance. Charts include Plotly PNG export. Formula-like text is kept as text in spreadsheet exports.

The light interface follows the supplied fintech dashboard reference with white panels and blue accents. Manrope and IBM Plex Mono are bundled with their font licenses for offline use. The earlier mining artwork remains in `assets/dig-mine.webp`; the current dashboard uses real data panels instead of a hero illustration. Asset history is in `docs/DESIGN.md`.

## Verification and screenshots

Tests include financial math, period matching, indicator calculations, filtering/missing values, formula restrictions, saved workspace round trips, workbook/PDF outputs, portfolio history, and every page with network blocked and an empty market cache. Test workspaces are isolated from the user's saved research. See `VERIFICATION.md` for the current result.

Suggested screenshots: Dashboard, Stock screener with a preset, Watchlists, Company snapshot technicals, Chart studio, Options lab, Portfolio and Macro.

Research and educational tool. Not investment advice. Not a recommendation to buy or sell any security.

### DIG opening experience

Home begins with an original spinning auger over textured earth, drilling into the light workspace and revealing “Research like an analyst” and the Market → Sector → Stock → Price process. It plays once per tab session. Use Replay intro to watch again, or Skip/Escape to enter immediately. The static home page links into the research dashboard. Motion preferences are respected. The drill keeps turning slowly on the home screen and pauses off-screen, in hidden tabs and for reduced motion. The same original drill mark brands the compact 128px sidebar.


### Guided Method

Choose **Start the guided method** on Home. The 20-step coach moves through the actual dashboard, Macro, Portfolio, Sectors, Screener, Charts and Company screens. Each step has an action, definitions, the reason for its place in the process, and a small record form. Back preserves entries; Skip ends the coach on the current page. Use Continue method to resume a saved draft, or Replay the guided method after completion or skipping.

The coach teaches Market → Sector → Stock. Price is explicitly marked as not built. Estimate revisions, forward valuation, NTM figures, traded-volume checks and specialist-business measures need sourced manual inputs; missing evidence stays Incomplete. A sector score requires all seven comparable inputs. The existing price-based sector ranking remains separately labelled.

Local SQLite tables `rotation_log`, `sector_heat_list`, `watchlist_backlog` and `catalyst_calendar` store phase records with research dates and source/as-of details. `tour_progress` stores resumable drafts. These tables live in the ignored personal workspace database. Saved method records and research-run history are available from Home, with a Markdown summary download. No additional feed, account or spreadsheet tracker is needed.

Teaching copy and input specifications are in `content/method_steps.py`; calculations, navigation, records and the native coach panel are in `src/tour/`.
