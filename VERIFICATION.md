# Verification record

Verified November 30, 2026 in the local GitHub Desktop checkout.

## Completed checkpoints

1. Home/workflow, five research pages, navigation, dark theme and shared disclaimer.
2. Manual Black-Scholes engine, five Greeks, Brent IV, expiry and strategy payoffs.
3. Yahoo adjusted daily prices for all 52 symbols, committed CSV and SQLite fallback.
4. All four sector signals, 11-sector ranking, component table, two charts and member selector.
5. Seven FRED series, macro charts and dated DGS3MO input to options.
6. Stock chart ranges, SPY and moving averages, 21 metric definitions, small-sector percentiles, annual SEC provenance.
7. Editable paper holdings, risk estimates, exposures, correlation and four rules badges.
8. README, submission copy and 90-second demo script.

## Executed checks

- Created a fresh Python 3.14 virtual environment and installed requirements. The SciPy pin was then changed to 1.16.3 for Python 3.11 compatibility and requirements were installed again.
- `pip check`: no broken requirements.
- `python scripts/setup_data.py`: populated SQLite from actual dated seeds, 1,255 trading dates × 52 symbols; all seven FRED series and annual SEC data are also hydrated.
- `pytest -q`: **21 passed**. Tests exercise textbook call/put/Greeks, parity, finite-difference delta, IV round trips, invalid premiums, spread payoff, risk, score weights, portfolio validation, SEC annual duration/restatement/concept preference, mismatched reporting periods, cache expiry, seed-only data and all pages.
- Clicked through Home, Options, Sectors, Stock, Macro and Portfolio in the running local browser. Verified tables/charts, displayed dates, metrics and disclaimer rendering. Options controls and stock ranges are additionally exercised by Streamlit AppTest.
- Edited AAPL weight from 20% to 30% in the browser. Verified cash changed to 10%, portfolio risk recalculated and the 25% concentration badge changed to FAIL. Restored the default allocation.
- Launched a separate process using `scripts/run_offline.py`, an empty temporary SQLite database, `DIG_OFFLINE=1`, and outgoing Python socket connections blocked. Opened all five research pages in that browser instance successfully. This blocks the app process's external connections; it does not modify the computer's network settings.
- Automated page checks also forbid socket connections and use an empty SQLite cache, proving committed CSV fallback independently of the included database.
- Inspected the options screen at a compact desktop width and corrected clipped input/metric values by arranging them in two rows.

## Scope and remaining limits

No entire feature page, sector component or documentation checkpoint was cut. Fundamentals use the permitted simplified annual-data route; unsupported concepts remain unavailable. SEC seeds cover 40 companies, but not every metric exists for every company.

The keyed FRED API branch was not live-tested because no FRED API key was supplied. The official no-key FRED CSV path was fetched and verified. Historical prices and filings have source dates; nothing is presented as a real-time quote. Market cap is an explicitly dated-share proxy and the peer universe is small.

The Product Design plugin was offered for installation, but no connection was confirmed. Existing local design guidance was applied. Koyfin was inspected as a visual reference through its public page; no account login was required. No private business documents were copied into the repository.

No public hosting or remote push was requested or performed. The larger production roadmap, authentication, alerts, forecasting and backtesting remain outside the lite brief. No known runtime failures remain in the verified local pages. Mobile layout was not fully verified.
