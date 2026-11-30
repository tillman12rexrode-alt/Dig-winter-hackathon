# DIG

**Dig beneath the price.**

A compact, local research desk for learning Market → Sector → Stock → Price. Built in Streamlit with SQLite and Plotly. The options laboratory is the centrepiece; no brokerage integration, trading signals, or buy/sell recommendations are included.

## Run

Python 3.11+ (verified on Python 3.14). From the repository:

```bash
pip install -r requirements.txt
streamlit run app.py
```

For an isolated environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

This checkout also has a verified `.venv314` environment. Run `.venv314/bin/python -m streamlit run app.py` to use it. Open the local URL printed in the terminal. GitHub Desktop manages the repository; Python runs the application.

No key or setup command is required to boot. The committed database and CSV seeds contain actual public observations, not synthetic market data. Boot makes no network calls. Refresh is explicit, with a 24-hour cache window.

## Pages

- **Home:** the analyst workflow, source status, and explicit market-data refresh.
- **Options:** European Black-Scholes, five Greeks, Brent IV, historical volatility, price/Greek/payoff charts, put-call parity and editable 2–4-leg strategies. Covered calls and protective puts include a stock leg.
- **Sectors:** all 11 sector ETFs; 35% 12–1 momentum, 25% 3M/6M relative strength versus SPY, 20% sample breadth, minus 20% volatility, using cross-sectional population z-scores. The table is sortable and the sector picker shows members.
- **Stock:** five chart ranges, independently rebased SPY, 50/200-day moving averages, 21 metrics with definitions and peer percentiles, and SEC observation provenance.
- **Macro:** seven FRED series, three-maturity Treasury curve versus one year earlier, inversion status, CPI year-over-year, unemployment and VIX.
- **Portfolio:** editable long-only hypothetical weights, cash remainder, covariance volatility, weighted beta, sector exposure, correlations and four DIG rule checks. Edits remain in the current browser session and are not saved as a real portfolio.

## Sources and refresh

Price seeds cover 1,255 daily observations for 52 symbols (40 stocks, 11 sector ETFs and SPY), through **2026-11-27**. Prices are Yahoo Finance adjusted closes. FRED seed observation dates vary: daily Treasury series through **2026-11-25**, spread through **2026-11-27**, VIX through **2026-11-26**, and monthly CPI/unemployment through **2026-10-01**. SEC seeds cover all 40 companies, with individual missing concepts preserved as unavailable.

Copy `.env.example` to `.env` and set `FRED_API_KEY` to use the [FRED observations API](https://fred.stlouisfed.org/docs/api/fred/series_observations.html). Without a key, refresh uses the official FRED graph CSV endpoint. No key was supplied during verification, so the keyed API branch is implemented but was not exercised against the live API.

SEC refresh uses [companyfacts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) with a contact User-Agent, ordered concept candidates and a 150ms pause between companies. Set `SEC_USER_AGENT` to your own research contact before regular use. Source tags, accession IDs, fiscal periods and filing dates are visible in the stock page.

```bash
python scripts/setup_data.py          # hydrate SQLite from committed seeds
python scripts/setup_data.py --refresh # fetch prices if cache is expired
python scripts/seed_fred.py           # refresh/export FRED seeds if expired
python scripts/seed_sec.py            # refresh/export SEC seeds if expired
pytest -q
```

All requests have timeouts and failure fallbacks. Network failure retains dated cached observations or CSV seeds. The UI never labels an old observation as current live data. `DIG_OFFLINE=1` disables external calls; `DIG_DB=/tmp/dig-offline.db` can select an empty temporary cache to exercise seed fallback.

## Definitions and limitations

- Options use continuous rates, constant volatility and no dividends. The FRED 3-month Treasury yield is used directly as an editable rate proxy, not a bootstrapped continuous zero rate. US equity options may permit early exercise; this model does not. Greeks: delta/gamma per dollar, vega/rho per one percentage point, theta per calendar day. Profit plots exclude fees and financing. IV can be unavailable at arbitrage boundaries or outside 0–500% volatility.
- Spot defaults to the latest daily adjusted close, not an executable live quote. Override it for a specific contract. Historical volatility uses 252 simple daily returns.
- Sector breadth uses only 3–4 selected stocks, not full ETF membership. The small fixed universe has selection and survivorship bias. This price-based composite is different from the forecast-revision scorecard in the full analyst workflow. It has no claimed predictive edge or backtest.
- SEC ratios use full fiscal years, not LTM or estimates. Quarter/YTD duration observations are excluded; revised annual observations supersede earlier filings. Ratios between filing concepts require matching period ends. ROA/ROE use year-end, not average, balances. Missing concepts are `N/A`, never zero.
- Market cap is a **proxy** from latest adjusted close × dated reported common shares. Split adjustments, changes in shares and differing fiscal dates can distort market-cap multiples. The $2B portfolio badge is therefore preliminary and must be independently verified. No live market-cap claim is made.
- Percentiles compare only 2–3 other stocks in a sector, with at least two valid peers required. Green/red marks magnitude above/below the median, not desirability. Banks and REITs need specialised metrics beyond this demo.
- Beta, volatility, Sharpe and drawdown use up to 252 aligned daily returns; 252 trading days annualise risk. Sharpe applies the latest Treasury proxy to the historical window. Portfolio cash has zero beta/volatility; weights are treated as constant.
- No authentication, cloud deployment, decision log, broker connection, alerts, news sentiment or production backtesting. These belong to the larger plan and are outside `codexmd.md`.
- Data-provider terms must be reviewed before commercial deployment. Yahoo usage here is an educational, non-commercial prototype.

## Verification

See `VERIFICATION.md` for the exact checks and limitations. Tests cover textbook prices, parity, finite-difference delta, IV round trips, strategy payoff, sector weights, risk, portfolio validation, SEC annual parsing, mismatched periods, cache expiry, and every page with network sockets forbidden and an empty cache.

## Screenshot checklist

1. Options: default at-the-money inputs, dated FRED rate, theoretical price and Greeks.
2. Sectors: ranked component table and performance charts.
3. Stock: AAPL chart, grouped ratios, and filing provenance.
4. Macro: Treasury curve and inversion flag.
5. Portfolio: default holdings, concentration checks and correlations.

Research and educational tool. Not investment advice. Not a recommendation to buy or sell any security.

## DIG design

The app opens on a branded home page with direct research entry points. The shared design uses dark neutral surfaces, a restrained sage accent, Manrope typography and IBM Plex Mono for numbers. Fonts and the original mining illustration are bundled locally, including font licenses, so the presentation also works offline. See `docs/DESIGN.md` for the asset prompt and design decisions.
