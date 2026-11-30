# DIG Research

## Elevator pitch
DIG Research turns scattered market data into a hands-on research desk: price options, compare sectors, inspect company filings and test portfolio rules, even offline.

## Inspiration
We are three UC Santa Cruz students building DIG around monthly stock pitches, 2-of-3 votes and written exit rules. Our research was scattered across free websites and spreadsheets. We wanted a place to understand the numbers behind a pitch and question the assumptions together.

## What it does
The options laboratory prices European calls and puts, explains all five Greeks, solves implied volatility and plots multi-leg expiry profit. A dated FRED Treasury rate feeds the model, and every assumption stays editable.

The sector screener compares 11 sectors with a transparent weighted z-score. Stock research combines price charts with annual SEC filing ratios and a small peer comparison. The macro page shows rates, inflation, unemployment and volatility. The portfolio page checks concentration and estimates historical risk for a hypothetical allocation. The home dashboard explains our Market → Sector → Stock → Price workflow and shows a research basket, sector performance and saved watchlists. A configurable stock screener exposes 48 metrics plus price, while Chart studio compares assets, technical indicators, macro series and safe arithmetic formulas. Named watchlists, screens, layouts and paper portfolios persist locally. Company tables export to CSV/Excel and snapshots export to branded PDFs.

## How we built it
We used Python, Streamlit, Plotly and SQLite. The options formulas are pure Python functions using SciPy's normal distribution and Brent root solver. Sector scores combine momentum, relative strength, sample breadth and a volatility penalty.

SEC EDGAR companyfacts supplies annual fundamentals with concept fallbacks, duration checks and source accession IDs. FRED supplies the risk-free rate: the API adapter accepts a key, while this verified build fetched official public CSVs without one. Yahoo Finance supplies adjusted daily price histories through one replaceable adapter.

We committed a populated SQLite database and dated CSV seeds deliberately. A first launch does not depend on an API responding. Refresh is explicit and the app tells the viewer when it is using cached observations.

## Challenges we ran into
The same financial concept appears under different XBRL tags. Annual filings can also contain quarterly and year-to-date numbers, so selecting the newest value alone is wrong. We filter duration facts, preserve reporting periods and leave unsupported values unavailable.

SEC requests need a contact User-Agent and throttling. One company failed the first download and succeeded on a targeted retry. Some concepts still have incomplete coverage. We chose visible missing values over invented fundamentals.

An implied-volatility solver needs a valid bracket. Prices at arbitrage boundaries and extreme options can have no stable answer, so the lab reports that condition instead of returning a misleading number. We also tested the whole app with network connections forbidden and an empty cache.

## Accomplishments that we're proud of
The options engine passes textbook-value and put-call-parity tests. The demo has real dated prices, all eight FRED series, and annual SEC observations for 40 companies. Filing-backed values retain their tags, periods and accession IDs. We also expose the limits: small peer samples, a breadth proxy, annual rather than LTM metrics, and dated-share market-cap estimates.

## What we learned
A number without its period and definition is easy to misuse. A good research interface needs to show uncertainty and missing coverage as clearly as it shows a score. We also learned that an offline dataset is part of the product, not just a backup for the presentation.

## What's next for DIG
Point-in-time fundamentals from SEC bulk quarterly datasets, a 15-year test of the sector ranking, more complete sector membership, news sentiment and row-level security for multiple users. Those are future work, not capabilities claimed by this submission.

## Built-with tags
python, streamlit, sqlite, pandas, numpy, scipy, plotly, sec-edgar-api, fred-api, yfinance, black-scholes, pytest, reportlab, openpyxl
