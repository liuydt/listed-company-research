# Data sources

## Ticker & exchange conventions
Yahoo Finance encodes the exchange in a ticker suffix. US listings have **no
suffix**; everything else appends one. Common suffixes:

| Suffix | Exchange / market | Example |
|---|---|---|
| *(none)* | US (NYSE / Nasdaq) | `AAPL`, `MSFT` |
| `.L` | London (LSE / AIM) | `VOD.L`, `RR.L` |
| `.ST` | Stockholm (OMX) | `VOLV-B.ST` |
| `.HE` / `.CO` / `.OL` | Helsinki / Copenhagen / Oslo | `NOKIA.HE` |
| `.DE` / `.F` | Xetra / Frankfurt | `SAP.DE` |
| `.PA` | Paris (Euronext) | `AIR.PA` |
| `.AS` / `.BR` / `.MC` / `.MI` | Amsterdam / Brussels / Madrid / Milan | `ASML.AS` |
| `.SW` | SIX Swiss | `NESN.SW` |
| `.TO` / `.V` | Toronto / TSX Venture | `SHOP.TO` |
| `.AX` | Australia (ASX) | `BHP.AX` |
| `.HK` | Hong Kong | `0700.HK` |
| `.T` | Tokyo | `7203.T` |
| `.SS` / `.SZ` | Shanghai / Shenzhen | `600519.SS` |
| `.NS` / `.BO` | India (NSE / BSE) | `RELIANCE.NS` |
| `.SA` | Brazil (B3) | `PETR4.SA` |

This is not exhaustive — if a market isn't listed, search for the correct Yahoo
suffix rather than guessing. When a bare ticker could exist on several
exchanges, confirm the intended listing with the user.

## Path A — yfinance (`scripts/fetch_company.py`)
Requires `yfinance` (`pip install yfinance --break-system-packages`) and network access to Yahoo's hosts (`query1.finance.yahoo.com`, `query2.finance.yahoo.com`). In sandboxed environments these are often **not** on the egress allowlist, in which case the script exits non-zero with an `{"error": ...}` payload — that is the signal to fall back to Path B.

The script prints a JSON object with these top-level keys:
- `profile` — name, sector, industry, country, currency, business summary, employees.
- `price` — current price, market cap, enterprise value, 52-week high/low, 50-/200-day averages.
- `valuation` — trailing & forward P/E, P/B, EV/EBITDA, EV/Revenue, PEG.
- `quality` — ROE, ROA, margins (gross/operating/net), total debt, total cash, debt/equity, EBITDA.
- `dividend` — yield, rate, payout ratio, ex-dividend date.
- `momentum` — 52-week change, beta.
- `price_history_6mo_weekly` — list of weekly closes for the trend read.
- `income_statement_recent` — up to three most recent reporting periods.

Notes on Yahoo conventions (vary by market — always check `profile.currency`):
- **Currency** differs by listing. Use the company's own reporting currency throughout the report, and note any FX conversion you make. `market_cap` and `enterprise_value` are in the listing currency.
- **Price units.** Most markets quote price in the major currency unit, but a few quote in the minor unit — notably **UK prices are in pence (GBp)** while market cap is in **GBP** (a "price" near 5000 is likely 5000p = £50). South Africa (ZAc) and a few others do the same. Sanity-check price × shares against market cap to catch a unit mismatch.
- `dividendYield` may be returned as a decimal (0.05) or a percentage (5.0) depending on the field; cross-check against `dividendRate / price`.
- Margins and returns are decimals (0.42 = 42%).

## Path B — web search fallback
When Path A is blocked, reconstruct the same picture from public sources. Priority order:
1. **Company investor-relations pages** and **regulatory filings** — primary, authoritative. Use the disclosure venue for the company's market, e.g. **SEC EDGAR** (US), **RNS / National Storage Mechanism** (UK), **BaFin / company ad-hoc disclosures** (Germany), **TDnet / EDINET** (Japan), **HKEXnews** (Hong Kong), or the relevant national regulator / stock-exchange news service elsewhere.
2. **Reputable financial data sites** for current price and multiples.
3. **Broker/analyst commentary** for context — attribute it, don't present as fact.

Always capture the **as-of date and currency** for any price or multiple, and name the source. Search separately for: current price & market cap; latest annual results; latest interim/quarterly update; dividend; net debt; recent regulatory filings. Combining everything into one query returns shallow results — search each item.

## Feeding the model and charts
The gathered data is the raw material for two downstream steps:
- **`scripts/valuation_model.py`** needs base-year revenue, an FCF margin (FCFF/revenue), net debt, share count, and your growth/WACC assumptions. Derive these from the fetched figures — historical revenue growth for the CAGR, historical FCF/revenue for the margin, latest net debt and share count from the balance sheet. Keep everything in the company's reporting currency. Where a driver isn't grounded in data, label it as a placeholder rather than implying precision.
- **`scripts/plots.py`** needs the historical/forecast series for the charts (net sales, margins, price history vs a benchmark, the valuation-range rows, the sensitivity grid). Use the *same* numbers you put in the tables so text, tables and figures reconcile.

## Provenance
Whichever path is used, the report header must state the data source, currency, and as-of date, and the valuation section must state its assumptions. Research that can't be reproduced or dated can't be trusted.
