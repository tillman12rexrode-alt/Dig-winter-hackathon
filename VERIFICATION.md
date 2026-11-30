# Current verification — follow-up bug report, November 30, 2026

See [the full report, including unabridged audit stdout](docs/PRICE_AUDIT_REPORT.md).

- **77 tests pass**, dependency checks and whitespace checks pass.
- Forced a fresh 52-symbol adjusted-price fetch through the existing loader; committed 1,254 dates to CSV/SQLite. SPY self-beta is 1.0, median stock correlation 0.255200, zero dropped join rows, no six-decimal standard-deviation duplicates across all 52 series. Removed the blanket source-verification label. Reproducibility from one provider is not independent certification.
- Completed all 20 lessons with the merged speech/input surface. Checked real spotlight targets, five 600 ms number flights, the single helper line, Back/Skip, saved records and summary download. Actual reduced-motion setting disabled flight/spin/bob; restored after testing. No duplicate narration card or cumulative overlays.
- Reloaded home twice without automatic intro replay; explicit Replay/Skip still work. localStorage now persists first playback.
- Browser checked real RS readings and complete performance with pending forecasts/valuation; overall stays Incomplete. Exercised all four labelled sample verdicts; real evidence stayed unchanged and no sample source entered saved research.
- Browser confirmed two basket chart traces (Starter list and SPY) and a bounded data-range axis. Existing shared 5% line-axis padding retained.
- Final screenshot: `docs/screenshots/douglas-merged-guide.png`. User workspace preserved; QA research is separate. No new dependency, pipeline, push or deployment.

---

## Earlier verification before this follow-up

# Current verification — November 30, 2026

- **73 tests pass**, including all pages with outbound networking blocked, every tour step and Skip, Back/resume, complete-evidence sector scoring, missing-value filters, notebook history/export, and the five-flight cap. Dependency checks pass.
- Fresh Yahoo adjusted-price downloads were compared with all 52 seed symbols across 1,255 dates: no missing source observations; maximum difference $0.000367 from precision. `data/seed/price_audit.json` records the timestamp and seed hash. The local market cache also matches the seed. Tesla's 2026-11-27 adjusted close is exactly $400, not a fallback.
- An independent least-squares regression reproduces the energy betas. Negative historical observations are preserved rather than forced positive. SPY against itself is 1.0; AAPL/MSFT/TSLA test positive on this fixed snapshot. Daily risk returns no longer bridge missing prices, and relative strength uses common start/end dates. Volatility, momentum and population z-score conventions were reviewed.
- The permanent Macro panel shows SPY $728.32 versus SMA200 $730.98 on 2026-11-27, VIX 26.80 on 2026-11-26, Red and 50% of normal size. Missing/stale inputs produce Incomplete without a multiplier. Latest observation dates are separate and visible.
- The primary sector table shows all seven measurements and their individual bands, the three group scores, weighted final and verdict. Missing forecasts leave the final Incomplete. The separate price ranking gives breadth zero weight and redistributes the other weights.
- Line-chart axes use finite data bounds plus 5% padding. Dashboard baskets always show SPY rebased to the same start. Tooltips have an SVG plot-area clip; browser checks observed six hover SVG children on the sector chart and zero after leaving it. The legend occupies a separate lower row.
- Ran all 20 lessons end to end in the browser, including an explicitly incomplete finalist and the no-finalist path. Verified Back preserves the assessment, real summary downloads, completion cleanup, notebook persistence across reload, a sourced open question and a real notebook download. A candidate-decision export crash found in this run was fixed and covered by a regression test.
- Ran all 20 lessons with actual macOS Reduce Motion enabled. Every step had one real spotlight and no overlap between spotlight and speech controls. Bob, propeller and flight styles were disabled. Restored the original system setting afterward.
- Following the character revision, browser-verified the five 600 ms number callouts: SMA200, VIX, normal size, one-month relative strength and its individual points. Each robot landing had zero overlap with its target. The first help line appeared once; Back revisits had zero-second transitions. SQLite retained exactly five unique flight targets. Skip removed both robot and spotlight. Rechecked the new independent avatar with actual Reduce Motion enabled: no bob/spin, zero-second transition and immediately readable bubble. Restored the original setting again.
- **Real geometry-based spotlight used**, not the fallback. Stable Streamlit container keys identify targets. Component rerenders explicitly dispose prior overlays/listeners, preventing cumulative dimming. Compact and desktop layouts were checked; screenshot: `docs/screenshots/douglas-number-callout.png`.
- Test research lives only in `/tmp/dig-douglas-qa.db`. User watchlists, formulas and saved research are preserved. No new dependency, data pipeline, push or deployment was introduced. Forward estimates still require sourced manual entry; Price is not built.

---

## Earlier verification history

# Verification record

Verified November 30, 2026 in the local GitHub Desktop checkout.

## Guided Method verification

- **66 tests pass** across the financial engines, all original pages and the new method. New checks cover all 20 coach steps and Skip at each step, Back and draft resume, market equality/staleness boundaries, common-date observations, exact score bands, missing inputs, nonpositive estimate bases, mismatched fiscal years, specialist-business masking, calendar cutoffs, record replacement and Markdown output.
- Started the guide using the actual home button and navigated through **steps 1–20 in the browser** on Home, Macro, Portfolio, Sector rotation, Stock screener, Chart studio and Company snapshot. The real screens remained available below the coach.
- Confirmed same-day SPY/SMA/VIX observations; the test snapshot used November 25, 2026. Confirmed the resulting Red label and 0.50 normal-size multiplier.
- Left unavailable forward data blank. Confirmed “Estimates required”, an Incomplete sector verdict and no final score; recorded that no sector advanced. The available screener preset applied the Red beta requirement separately from missing manual requirements.
- Retained one clearly labelled incomplete research example, recorded a company assessment, and downloaded a real Markdown summary. Read the downloaded file back: dates, source/as-of stamps, formatted observations, missing inputs and the unfinished Price stage are present. Empty draft event rows are excluded from calendar records and the readable summary.
- Restarted the application, resumed at step 20 with the assessment intact, used Skip and confirmed the URL stayed on Company snapshot, resumed again and finished. Checked the saved rotation log, heat list and backlog directly in SQLite. Verified completion persisted and no phantom calendar events were saved.
- Checked the coach's bordered layout in the browser. New steps scroll to the coach header below the fixed application header; editing does not force a scroll. The sidebar continuation control was adjusted to wrap by words. Source and teaching copy were searched for external-workflow and organisational references; library API names and legitimate sector constituents remain code/data concepts.
- The verification-only method runs are removed after checks so the user starts with the new primary entry; existing watchlists, formulas and market data remain intact.
- `pip check` reports no broken requirements. No new data pipeline or package dependency was introduced.

## Process message and compact sidebar update

- All 35 tests pass. The home page now leads with “Research like an analyst” and Market → Sector → Stock → Price.
- Browser confirmed the sidebar measures 128px and all nine destinations retain full accessible names.
- Visually checked two distinct frames of the slowly rotating home drill after the intro was dismissed.
- Checked the updated hero at 850px desktop and 390px mobile; no horizontal page overflow at 390px.

## Cinematic home update

- 35 tests pass after adding the entrance, original drill mark and smaller sidebar, including the command palette rerun and all nine offline page checks.
- Browser verified replay, full-screen coverage, the earth-to-white transition, headline reveal, automatic dismissal, Skip, Escape, scroll unlock and the research-desk anchor.
- The hero fits 850px desktop and 390px mobile views; mobile navigation collapse was checked and document width remains 390px.
- Reduced-motion handling is implemented in JavaScript and CSS; it was not separately emulated in the browser.

## Executed checks

- `pytest -q`: **35 passed**. Coverage includes options values, Greeks, parity and IV; SEC annual periods and provenance; price windows, Wilder RSI, filters with missing values, safe formulas and invalid inputs; portfolio cash and buy-and-hold calculations; SQLite workspace persistence; CSV/workbook/PDF output; and all nine Streamlit pages.
- Automated page checks forbid outgoing socket connections and start with an empty market cache. Committed seeds hydrate 1,255 trading dates × 52 symbols, eight FRED series and annual SEC observations for 40 companies.
- `pip check`: no broken requirements.
- Launched `scripts/run_offline.py` with an empty temporary market cache and outbound Python connections blocked. The updated dashboard and 40-stock screener loaded in the browser; all nine pages also pass the automated blocked-network check.
- Opened all nine pages in the running browser: Dashboard, Options, Sectors, Stock, Macro, Portfolio, Screener, Watchlists and Charts. Checked tables, charts, dates and research disclaimer.
- Selected the Lower volatility screen: 15 matches. Created the persistent “Lower-volatility research” watchlist from those matches, saved notes, and checked its dashboard preview.
- Used native Cmd+K to search MSFT and open Microsoft's company snapshot.
- Compared AAPL and SPY in Chart studio, added SMA 50 and RSI 14, and saved the custom formula “Growth versus valuation”.
- Restarted the main app process. Independently reopened SQLite and confirmed the 15-stock list, notes and custom formula survived; the restarted dashboard also displayed the saved list.
- Read exported workbook files back with openpyxl and checked data, provenance notes and formula-like strings stored as text. Generated and visually inspected both pages of a branded company PDF, including the metric table and SEC source page.
- Inspected the final light dashboard and Chart studio in the browser. Screenshots are in `docs/screenshots/dashboard-light.jpg` and `docs/screenshots/chart-studio-light.jpg`.

## Scope and limits

The feature-by-feature disposition is in `docs/FEATURE_REVIEW.md`. The expansion reuses Yahoo, SEC and FRED adapters; GDP is one additional series through the existing FRED adapter. Watchlists, layouts, screens, formulas, conditions and paper portfolios are local SQLite settings, separate from committed market data.

Prices are dated daily closes, not live quotes. Fundamentals have at most two annual observations per company and incomplete tag coverage; missing values remain unavailable. Market cap is a dated-share proxy. Peer groups and breadth use the small demonstration universe. Watchlist conditions evaluate the current snapshot when opened; they do not send background notifications. Portfolio and basket performance are explicitly hypothetical.

The keyed FRED branch was not live-tested because no key was supplied. Official public FRED CSVs were verified. No public hosting, remote push, broker connection or subscription system was performed. Mobile layout was not fully verified. The offline browser run logged an upstream Streamlit/Starlette static-response ASGI warning during reload; the screener still rendered through its footer with all 40 stocks. This framework warning is recorded rather than treated as a failed financial calculation or silently omitted.

Designly's Taste Engine and Visual QA guidance were available for the final review and applied to the supplied light fintech reference. Earlier artwork remains documented as design history. No private business documents were copied into the repository.
