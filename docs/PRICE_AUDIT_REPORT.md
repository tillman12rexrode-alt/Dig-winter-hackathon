# Follow-up bug report — November 30, 2026

## Price diagnosis and action

The requested audit does **not identify a beta formula or date-alignment error**, and it does **not support the specific claim that all 40 stocks are independent random walks**. SPY against itself is **1.000000000000**. All 40 stocks have 1,254 overlapping prices, zero rows dropped at the date join, and 252 valid daily return intervals in the risk window. Median correlation is **0.255200**; six of 40 correlations are within ±0.10, 30 are positive. Betas span **−0.6246 to 2.4054**, rather than all lying between −0.6 and +0.3. Independent least-squares regression reproduces the calculated betas. No pair among all 52 price series has identical return standard deviation at six decimals.

These are diagnostic gates, **not authenticity tests**. The median correlation is lower than the report's suggested typical range; passing 0.2 does not certify market data. Similar sector-level chart shapes also do not mathematically require every constituent's 252-day beta to be positive. Negative observations remain unchanged.

To resolve the provenance concern, the actual adapter was forced to fetch all 52 adjusted-close histories again on **2026-11-30 at 15:52:14 UTC**, excluding the unfinished current session. The resulting five-year window has 1,254 rows, November 30, 2021–November 27, 2026. It was written through the existing loader to SQLite and exported to the committed seed CSV. Against the prior seed's 1,254 common dates, the maximum difference was **$0.00030517578125**. The rolling five-year window dropped the oldest prior observation. Fetch metadata and SHA-256 are in `data/seed/price_audit.json`.

The fresh provider response still gives SPY **728.32000732** and TSLA **400.00000000** on November 27. No replacement constant or sign adjustment was made. The seed scan flags 77 exact whole-dollar cells out of 65,208 price cells and explicitly checks the reported document figures 728.32 and 400. All price flags were covered by the full-history refetch comparison. For the other seeded CSVs, the script scans every numeric observation and prints whole-number/document-match counts. The 610 SEC observations include 532 integers, with populated source, tag, accession, period and filing metadata; integer dollar/share values are common in reported accounts. The FRED files also contain some exact integers. Those metadata checks flag suspects; they do not independently verify those releases. SEC/FRED were not refetched in this change.

**Conclusion:** neither a mathematics defect nor the asserted synthetic-data diagnosis was demonstrated by this audit. The price snapshot has been replaced with a fresh, reproducible response from the configured real-data adapter. This is single-provider provenance evidence, **not independent second-provider certification**. The “source-verified seed history” label was removed and remains absent. The synthetic-data fallback was not used because the source fetch succeeded. No new provider or pipeline was added.

## Interface changes and executed verification

- Removed the duplicate step card. Douglas supplies the heading and narration; recording inputs appear directly beneath his speech, with bounded scrolling and persistent Back/Next/Skip controls.
- Used the **real positioned spotlight**, with the requested single cutout element and `rgba(15,18,30,0.45)` shadow. Each lesson targets an actual page element. Large targets are clipped to the unobstructed visible region on compact screens. A CSS elevation fallback remains available when the positioning component fails, but it was not used in the browser checks.
- Preserved the user's maximum of **five unique number flights**, each 600 ms with ease-out: SMA200, VIX, normal size, 1M sector relative strength, performance group score. The first “Oh, let me just help you find it” line appears once. Subsequent bubbles and Back revisits do not replay a flight. The separate robot picks a clear side of the target; controls remain in their own lane. Propeller motion and pointing pose are retained.
- Completed the full **20-step browser walkthrough** in the isolated offline QA workspace, including required exposure/sector/assessment records, one explicitly incomplete finalist, and an actual summary download. Checked one narration surface and one spotlight at each observed lesson. Completion removed all robot/spotlight elements. Back and Skip were also exercised. SQLite retained exactly the five unique flight targets in the completed run.
- Checked desktop 1280×900 and compact 850×1050 layouts. After finding a compact-table overlap, changed placement to use a clear target margin. The screenshot below shows the final desktop number callout. On very small screens, long recording tables still need scrolling; this is not a full mobile redesign.
- Enabled actual macOS Reduce Motion for the merged guide: no flight transition, no propeller animation, no bob, immediate readable speech; Next, summary download and Finish remained usable. Restored the original system preference afterward.
- On the first QA home visit, observed the cinematic reach its exit state. Reloaded `/` **twice**: neither reload replayed it. Explicit Replay intro reopened it and Skip intro dismissed it. Persistence now uses localStorage, marked when playback begins so an interrupted reload does not restart it. Browser storage denial remains a normal platform limitation.
- Real sector rows populate 1M/3M relative strength and 1–5 bands. The performance group completes independently. XLK showed −10.46 pp / −8.56 pp and 1.00/5 performance; forecast and valuation stayed pending, overall **Incomplete**.
- The worked-example toggle is off by default. Exercised Advance, Watch, Avoid and Possible value trap in the browser. Every example row is marked SAMPLE, and each verdict says “based on sample estimates, not live data.” All seven example inputs are synthetic teaching inputs, including the example performance readings; they are kept separate from real measurements. Real group scores and the Incomplete verdict stayed unchanged. No SAMPLE source was saved in the completed research records.
- The existing shared line-axis handling uses finite data bounds with 5% padding; bars keep zero. Browser inspection confirmed **two basket traces**, Starter list and SPY, with visible y-axis ticks $9k/$10k/$11k rather than a zero baseline. SPY is rebased to the same starting $10,000.
- **77 tests pass**. Dependency checks and `git diff --check` pass. Tests cover every tour step/Skip, independent beta reference, the three requested fixed-snapshot diagnostics, audit output, partial-group scoring, and isolation of all four sample scenarios. QA data is in `/tmp/dig-followup-qa.db`, separate from user watchlists and research.

![Merged Douglas guide with actual SMA spotlight](screenshots/douglas-merged-guide.png)

## Remaining limits

There is no independent second-provider certification, licensed consensus feed, real-time pricing or new pipeline. Forward forecasts/valuation still require sourced manual inputs; the sample toggle only teaches mechanics. The Price phase remains explicitly unbuilt. The statistical thresholds are regression checks for this fixed committed snapshot, not universal acceptance rules for future markets. This change does not certify all pre-existing SEC/FRED seeds merely because they have metadata.

## Full audit stdout

Command: `.venv314/bin/python scripts/audit_prices.py` (outbound source requests disabled; reads the freshly populated local cache).

```text
DIG PRICE AUDIT
Source reported by loader: Using cached data from 2026-11-27 / Yahoo adjusted close
History: 2021-11-30 to 2026-11-27 / 1254 rows / 52 symbols
Daily statistics and risk: latest 252 jointly observed return intervals; no forward fill.
SPY beta against SPY: 1.000000000000

Ticker  overlap_prices dropped_join valid_returns correlation    beta       mean        std        min        max
AAPL             1254            0           252    0.343058   0.5703   0.001162   0.015692  -0.073539   0.053058
MSFT             1254            0           252    0.410576   0.9317   0.000388   0.021421  -0.099932   0.155067
NVDA             1254            0           252    0.690694   2.4054  -0.000143   0.032875  -0.140088   0.314825
AVGO             1254            0           252    0.632003   2.0794  -0.000312   0.031058  -0.125869   0.087814
JPM              1254            0           252    0.499129   0.7706   0.000435   0.014575  -0.046636   0.041807
BAC              1254            0           252    0.495935   0.7456  -0.000082   0.014192  -0.051364   0.039670
GS               1254            0           252    0.713873   1.6104   0.000355   0.021294  -0.074736   0.089960
V                1254            0           252    0.211469   0.3280   0.001130   0.014640  -0.044960   0.082638
JNJ              1254            0           252   -0.034924  -0.0501   0.001316   0.013536  -0.057331   0.039938
UNH              1254            0           252    0.113838   0.2778   0.000675   0.023037  -0.196053   0.093723
LLY              1254            0           252    0.119452   0.2812   0.001167   0.022218  -0.077932   0.103302
MRK              1254            0           252    0.110724   0.2204   0.001443   0.018793  -0.038990   0.125990
XOM              1254            0           252   -0.276185  -0.5049   0.001585   0.017256  -0.052340   0.044106
CVX              1254            0           252   -0.286937  -0.4756   0.001686   0.015646  -0.045867   0.050994
COP              1254            0           252   -0.295306  -0.6246   0.002127   0.019965  -0.061464   0.050884
CAT              1254            0           252    0.635137   1.8127   0.000361   0.026940  -0.092503   0.098833
GE               1254            0           252    0.495778   1.1526   0.000654   0.021946  -0.073783   0.067429
HON              1254            0           252    0.425602   0.7822   0.000738   0.017349  -0.064608   0.064309
UPS              1254            0           252    0.349067   0.6904   0.001113   0.018669  -0.104676   0.057516
AMZN             1254            0           252    0.542773   1.2554   0.000635   0.021834  -0.055548   0.153206
TSLA             1254            0           252    0.668852   2.1087   0.000257   0.029760  -0.145237   0.114626
HD               1254            0           252    0.318596   0.5733   0.000377   0.016985  -0.035383   0.065276
MCD              1254            0           252    0.030226   0.0417  -0.000188   0.013015  -0.048053   0.065313
WMT              1254            0           252    0.003979   0.0069   0.001035   0.016367  -0.091514   0.041296
PG               1254            0           252   -0.026439  -0.0369   0.000803   0.013191  -0.035622   0.055789
KO               1254            0           252   -0.177593  -0.2250   0.001341   0.011957  -0.039567   0.049958
COST             1254            0           252   -0.116026  -0.1574   0.001029   0.012810  -0.042135   0.037084
NEE              1254            0           252    0.057064   0.0811   0.000210   0.013421  -0.046273   0.069444
DUK              1254            0           252   -0.213542  -0.2407   0.000505   0.010642  -0.029315   0.039198
SO               1254            0           252   -0.150441  -0.1808   0.000440   0.011346  -0.032808   0.044047
LIN              1254            0           252    0.125576   0.1604   0.001186   0.012057  -0.059492   0.032085
APD              1254            0           252    0.159702   0.2691   0.001060   0.015906  -0.094518   0.080450
SHW              1254            0           252    0.384585   0.7587   0.000440   0.018622  -0.039862   0.082501
PLD              1254            0           252    0.308201   0.4296   0.000195   0.013158  -0.035450   0.046298
AMT              1254            0           252   -0.048357  -0.0928   0.000433   0.018110  -0.040970   0.093025
EQIX             1254            0           252    0.428786   0.7810   0.001317   0.017193  -0.053828   0.104147
GOOGL            1254            0           252    0.557941   1.2498  -0.000410   0.021145  -0.126412   0.099617
META             1254            0           252    0.490514   1.3963   0.000325   0.026870  -0.085500   0.114285
DIS              1254            0           252    0.298931   0.5297   0.001023   0.016726  -0.074025   0.075438
NFLX             1254            0           252    0.145973   0.3495  -0.001881   0.022602  -0.097226   0.137723

Correlation distribution:
count   40.000000
mean     0.228557
std      0.297677
min     -0.295306
10%     -0.181188
25%     -0.003625
50%      0.255200
75%      0.491830
90%      0.632316
max      0.713873
Near-zero correlations (absolute < 0.10): 6 / 40
Positive correlations: 30 / 40
Median correlation > 0.2: True

Daily-return standard deviations identical to six decimals:
None

Latest SPY adjusted close: 728.32000732
Latest TSLA adjusted close: 400.00000000
Exact whole-dollar prices: 77 / 65208
Whole-dollar counts by symbol: SPY=1, XLK=2, XLF=0, XLV=0, XLE=0, XLI=0, XLY=1, XLP=0, XLU=1, XLB=0, XLRE=1, XLC=0, AAPL=0, MSFT=0, NVDA=1, AVGO=1, JPM=0, BAC=2, GS=2, V=1, JNJ=0, UNH=1, LLY=0, MRK=1, XOM=0, CVX=0, COP=0, CAT=0, GE=1, HON=0, UPS=0, AMZN=28, TSLA=16, HD=1, MCD=0, WMT=0, PG=0, KO=1, COST=1, NEE=0, DUK=0, SO=1, LIN=1, APD=1, SHW=0, PLD=0, AMT=1, EQIX=0, GOOGL=0, META=1, DIS=1, NFLX=8
SPY latest whole-dollar observations: 2026-11-05=733.00
TSLA latest whole-dollar observations: 2025-12-05=455.00; 2026-05-11=445.00; 2026-06-05=391.00; 2026-10-08=375.00; 2026-11-27=400.00

Seed numeric-value scan (identifiers and dates excluded):
CPIAUCSL.csv / value: 81 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
DGS10.csv / value: 1726 numeric observations; 8 exact integers; suspect document matches {728.32: 0, 400.0: 0}
DGS2.csv / value: 1726 numeric observations; 12 exact integers; suspect document matches {728.32: 0, 400.0: 0}
DGS3MO.csv / value: 1726 numeric observations; 6 exact integers; suspect document matches {728.32: 0, 400.0: 0}
GDPC1.csv / value: 27 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
T10Y2Y.csv / value: 1727 numeric observations; 8 exact integers; suspect document matches {728.32: 0, 400.0: 0}
UNRATE.csv / value: 81 numeric observations; 3 exact integers; suspect document matches {728.32: 0, 400.0: 0}
VIXCLS.csv / value: 1769 numeric observations; 17 exact integers; suspect document matches {728.32: 0, 400.0: 0}
fundamentals.csv / value: 610 numeric observations; 532 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / SPY: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 1, 400.0: 0}
prices.csv / XLK: 1254 numeric observations; 2 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLF: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLV: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLE: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLI: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLY: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLP: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLU: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLB: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLRE: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XLC: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / AAPL: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / MSFT: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / NVDA: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / AVGO: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / JPM: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / BAC: 1254 numeric observations; 2 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / GS: 1254 numeric observations; 2 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / V: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / JNJ: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / UNH: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / LLY: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / MRK: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / XOM: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / CVX: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / COP: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / CAT: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / GE: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / HON: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / UPS: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / AMZN: 1254 numeric observations; 28 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / TSLA: 1254 numeric observations; 16 exact integers; suspect document matches {728.32: 0, 400.0: 1}
prices.csv / HD: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / MCD: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / WMT: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / PG: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / KO: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / COST: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / NEE: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / DUK: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / SO: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / LIN: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / APD: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / SHW: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / PLD: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / AMT: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / EQIX: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / GOOGL: 1254 numeric observations; 0 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / META: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / DIS: 1254 numeric observations; 1 exact integers; suspect document matches {728.32: 0, 400.0: 0}
prices.csv / NFLX: 1254 numeric observations; 8 exact integers; suspect document matches {728.32: 0, 400.0: 0}
Fundamental provenance fields populated (source, tag, accession, period, filed): True

Interpretation: correlation/alignment/dispersion tests diagnose inconsistencies; they cannot establish whether a provider history is authentic. Whole-dollar observations are suspects to verify, not proof of fabrication.
```
