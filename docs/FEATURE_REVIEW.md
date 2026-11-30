# Your feature list, reviewed one item at a time

The screenshot is the visual reference: a light gray workspace, white financial panels, blue emphasis, a narrow sidebar, searchable navigation, ticker cards, a main performance chart and a watchlist panel. DIG keeps its own name and tagline, “Dig beneath the price.”

All additions operate on the existing Yahoo daily-price, SEC and FRED adapters. No new market-data provider, credentials, cloud backend or user-maintained pipeline was introduced. GDP is one additional series through the existing FRED adapter. PDF and Excel exports are local libraries.

## 1. Core data & asset coverage

| Requested capability | Decision | What exists and its limit |
| --- | --- | --- |
| Multi-asset market data | Keep existing coverage; defer new asset classes | 40 US stocks, 11 sector ETFs and SPY have five years of cached adjusted daily closes. FRED supplies Treasury yields and VIX. These are dated observations, not real-time quotes. Global securities, mutual funds, currencies, commodities and crypto would need additional coverage and provider/usage checks. |
| Historical financial statements | Add the available annual-history view | Standardised revenue, net income, EPS, assets, liabilities, equity, operating cash flow and reported shares are shown with tags and fiscal periods. The seed stores up to two annual periods per concept. This is a subset of annual statements, not a full historical statement database; debt, EBITDA, capex and full FCF cannot be invented from it. |
| Analyst estimates & ratings | Defer | Consensus forecasts, price targets and revisions are not in the current data. SEC reported results are not substitutes for forward-looking estimates. A licensed estimates dataset would be needed. |
| Macroeconomic indicators | Add GDP; expand exploration | Eight FRED series: DGS3MO, DGS2, DGS10, T10Y2Y, CPIAUCSL, UNRATE, VIXCLS and GDPC1. The macro page adds quarterly real-GDP growth, and Chart studio compares cached series. Economic calendars, actual-vs-consensus release surprises and expected-release data are not available. |
| Qualitative documents | Keep source filing links; defer feeds | Company snapshots and PDFs link the actual SEC filing accession for each annual observation. Searchable news aggregation and earnings transcripts require additional document feeds and are not implemented. |

## 2. Essential user-facing features

| Requested capability | Decision | What you can do now |
| --- | --- | --- |
| Company snapshots | Expand | Open a company from command search, screener results or a watchlist. Read its static business description, 21 annual/risk ratios plus 27 price/technical metrics, price performance, moving averages, fiscal history, peer table and source links. Export a two-page PDF. Dividend history, analyst targets and actual ETF-holding exposure remain unavailable. Sector classification is not an ETF exposure calculation. |
| Advanced graphing | Add Chart studio | Compare up to eight cached stocks/ETFs. Choose adjusted prices, rebased values, returns or a first/second relative-price ratio. Overlay SMA 20/50/200, EMA 20 and Bollinger bands; add RSI or MACD; inspect correlations. Compare FRED series on their original release calendars. Historical P/E curves would require point-in-time shares/EPS and corporate-action treatment beyond the current seed. |
| Screener engine | Add | Screen the 40-stock universe using any of 49 numeric fields (48 metrics plus price). Combine editable rules with All/Any logic, narrow sectors, search company names, choose table columns, inspect a scatter plot, save screens and turn matches into a watchlist. Presets: all stocks, profitable quality, positive momentum, lower volatility and value ratios. This does not claim thousands of securities. |
| Custom dashboards | Add modular saved layouts | The home page has four configurable ticker cards plus performance, watchlist, sector-return and mover panels. Show/hide panels and save named local layouts. No drag-and-drop library or new service is needed. Performance baskets are explicitly hypothetical. |
| Watchlists & alerts | Add lists and snapshot conditions | Create named stock/ETF lists, edit members, notes and columns, compare performance, save them across restarts, export CSV/Excel/JSON and add candidates directly from a screen or company. Save numeric Above/Below conditions; statuses are evaluated when the page opens. No background monitoring, price streaming, news triggers or notifications are claimed. |
| Portfolio analytics | Expand manual paper allocations | Save named target-weight allocations. Inspect beta, covariance volatility, cash, sector exposure, correlations and DIG rules. Plot an illustrative buy-and-hold starting allocation against SPY and export its history. These are not actual account P&L, a transaction ledger, a strategy backtest or a brokerage integration. |

## 3. Technical & UX architecture

| Requested capability | Decision | What exists and its limit |
| --- | --- | --- |
| Command-line navigation | Add keyboard-driven command search | Cmd/Ctrl+K opens searchable company, ETF and function navigation on every page. Selected stock tickers open the matching company snapshot; ETF searches open Chart studio. The native shortcut uses Cmd/Ctrl+K rather than a punctuation key. |
| Custom formula builder | Add safe arithmetic on snapshot metrics | Use named metrics such as `revenue_growth / pe`, `return_3m / volatility` or `net_margin / ps`. Save named formulas, rank results, chart and export them. Only numbers, approved metric names, parentheses and + − * / are allowed. Arbitrary code, function calls and imports are rejected. Missing inputs and zero denominators produce N/A. This is not a historical custom-series engine. |
| Data export & reporting | Add CSV, Excel and PDF | Research tables export as CSV or styled Excel; watchlists also export JSON. Company snapshots export a branded PDF containing prices, all 48 metrics and actual filing provenance. Charts also have Plotly's PNG export. No slide-deck/reporting service was added. |
| Tiered access & authentication | Defer | This remains a local installation without accounts, paid tiers, billing or entitlements. Saved lists are shared by users of this installation. Multi-user auth and subscriptions need product/security architecture and a hosting decision. |

## 4. Build phases

| Phase in your notes | Result in this local version |
| --- | --- |
| Data + snapshots | Existing offline-capable source adapters retained; company search, broader snapshots and filing history are implemented. |
| Analytics layer | Existing Plotly charts expanded; technical overlays, comparisons, formula calculations and a configurable stock screener are implemented. |
| Workflow & customization | Local watchlists, saved screens, formula templates, dashboard layouts and paper portfolios are implemented. Accounts, brokerage connections and background services are deferred. |

## Metric conventions

Technical metrics use adjusted closes and trading-day windows: 1D=1 interval, 1W=5, 1M=21, 3M=63, 6M=126 and 1Y=252. RSI uses a 14-interval simple seed followed by Wilder smoothing. MACD uses 12/26-day EMA with a 9-day EMA signal. Bollinger bands use a 20-day mean ±2 population standard deviations. The 52-week range uses closing observations rather than intraday highs/lows. Financial ratios remain annual, dated and missing where a required concept is absent. See the in-app metric help and README for valuation and share-count caveats.

## Reference scope

The supplied [Koyfin feature overview](https://www.koyfin.com/features/), [company snapshots](https://www.koyfin.com/features/company-snapshots/), and [workflow documentation](https://www.koyfin.com/help/getting-started-with-koyfin/) informed this capability review. Their coverage is not presented as DIG's data coverage. The attached screenshot informed the visual layout; its example prices and account figures were not copied.
