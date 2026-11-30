# 90-second screen recording

Before recording, run `streamlit run app.py`. Keep the default cached dataset. Open **Options** from the sidebar. No live refresh is necessary.

**0–25 seconds / Options**
Show the dated DGS3MO rate and editable spot, strike, expiry and volatility. Say: “This is our options lab. The Treasury rate comes from FRED; the assumptions remain visible.” Point to the theoretical premium and five Greeks. Change Option type to put. Scroll to implied volatility and the payoff chart. Select **Bull call spread** in Strategy preset and show the combined net-premium payoff. “These are European model values, not trade recommendations.”

**25–42 seconds / Sectors**
Click **Sectors**. Show the 11 ranked ETFs and component z-scores. “We combine momentum, relative strength, sample breadth and a volatility penalty.” Scroll to the sector selector and choose Technology (XLK). Point to the small member table. “Breadth is a demo-universe proxy, not every stock in the ETF.”

**42–58 seconds / Stock**
Click **Stock**, keep AAPL and choose 1Y. Show SPY and the moving averages. Scroll to the ratios and hover a metric help icon. “We retain annual reporting periods and show missing values honestly.” Open Filing provenance to show a source accession.

**58–72 seconds / Macro**
Click **Macro**. Show the latest-versus-prior-year Treasury curve and the inversion flag. “Each FRED series has its own observation date.”

**72–85 seconds / Portfolio**
Click **Portfolio**. Change AAPL's weight from 20 to 30. Point to the failed 25% position check, then restore 20. “The unused allocation is cash. These checks support a pitch; they do not place trades.”

**85–90 seconds / Close**
Point to the cached-data notice and disclaimer. “DIG is a research and learning tool. The data and calculations work offline, and the decision still requires our research and vote.”
