---
name: listed-company-research
description: Produce a full commissioned-style equity research report on any publicly listed company from a name or ticker supplied at runtime — any market or exchange (US, UK, Europe, Nordics, Asia, etc.). Make sure to use this skill whenever the user asks to research, analyse, profile, value, or write up a listed company — e.g. "research Vodafone", "report on AAPL", "value Tencent" — even if they don't say "report". The company name or ticker is the input; the skill is NOT tied to any specific company or market. It gathers data via the yfinance library where the network allows and otherwise falls back to web search, builds a transparent DCF plus bull/base/bear scenarios, renders house-styled charts (net-sales bars with a growth line, a fair-value football field, a DCF sensitivity grid, a share-price-vs-benchmark line), and assembles a ~15–20 page report on the standard broker-note skeleton — thesis, business overview, market and competition, financials and estimates, valuation, risks, and a financials appendix.
---

# Listed Company Research

This skill turns a company name or ticker into a structured, commissioned-style equity research note — the kind a boutique broker publishes: a headline thesis, a bull/base/bear valuation, house-styled charts, and a financials appendix. It works for a company on **any exchange**; the company is always supplied by the user at runtime — **never hard-code one**.

The output format deliberately mirrors a professional initiation-of-coverage note. Keep the report leaner than a 40-page broker document (aim for ~15–20 pages of content), but keep **every section** in the skeleton so the structure is recognisable and complete.

## Workflow at a glance

1. Resolve the input to a ticker.
2. Gather data (yfinance first, web search fallback).
3. Run the factor lens.
4. Build the DCF + bull/base/bear scenario model.
5. Generate the charts.
6. Write the report against the fixed section skeleton.
7. Deliver in the requested format (Markdown / Word / PDF).

Read `references/report_structure.md` for the full section-by-section template and `references/factor_framework.md` for turning raw numbers into a defensible factor read. Read `references/data_sources.md` for exactly what the data script returns and for exchange/ticker conventions.

---

### 1. Resolve the input to a ticker
The user gives a name ("Vodafone", "Apple", "Volvo") or a ticker ("AAPL", "VOD.L", "VOLV-B.ST"). Resolve it to the correct Yahoo Finance ticker, which encodes the exchange via a suffix:
- **US** listings have **no suffix** (e.g. `AAPL`, `MSFT`).
- **Non-US** listings use an exchange suffix — e.g. `.L` London, `.ST` Stockholm, `.DE` Xetra, `.PA` Paris, `.HK` Hong Kong, `.TO` Toronto, `.AX` Australia, `.SW` Switzerland. See `references/data_sources.md` for a fuller list.
- If the user names an exchange or country, use the matching suffix. If they give a bare ticker that could exist on several exchanges, **confirm which listing** rather than guessing — a wrong ticker silently produces a report on the wrong company.
- Given a name, search for the correct ticker first. If genuinely unsure, ask.

Do not assume a home market. Infer it from the ticker suffix, an explicit user cue, or by asking.

### 2. Gather data — two paths, in priority order
Try the code path first; fall back to web search if the network blocks it.

**Path A — yfinance (preferred where the network allows it).**
Run `scripts/fetch_company.py <TICKER>`. It pulls price history, key statistics, valuation multiples, financial statements, and dividend history via `yfinance` and prints clean JSON to stdout. On a network/allowlist failure it exits non-zero with an `{"error": ...}` payload — that is the signal to fall back to Path B. The script reports the company's own reporting currency and price units; see `references/data_sources.md` for field-by-field detail and the unit conventions to watch per market.

**Path B — web search fallback (works everywhere).**
When yfinance is unreachable, gather the same picture via web search: current share price and market cap, latest annual and interim results, P/E, EV/EBITDA, dividend yield, revenue and margin trend, net debt, and recent regulatory filings/announcements. Use the venue appropriate to the market — SEC EDGAR (US), RNS (UK), the relevant national regulator or exchange news service elsewhere — plus the company's investor-relations pages. Prefer primary sources over aggregators. Cite figures and note the as-of date and currency — stale or mis-currencied prices mislead. Search each item separately; one combined query returns shallow results.

Whichever path is used, record the data source, currency, and timestamp in the report header so the reader can judge freshness.

### 3. Run the factor lens
Characterise the company across the standard factors, explaining the *evidence* not just a label: **Value** (P/E, P/B, EV/EBITDA, FCF yield vs sector and own history), **Quality** (ROE/ROIC, margins, earnings stability, net debt/EBITDA, interest cover), **Momentum** (6–12m price trend, position vs moving averages, revision direction), **Size** (market cap and the company's index membership on its home market — e.g. S&P 500, FTSE 100/250, DAX, OMX, Hang Seng), **Yield** (dividend yield, payout, cover, buybacks). See `references/factor_framework.md`.

### 4. Build the DCF + scenario model
Run `scripts/valuation_model.py` to produce a transparent DCF with directly comparable bull/base/bear cases. Two ways to call it:
- Quick demo (no inputs): `python scripts/valuation_model.py` prints a worked example so you can see the output shape.
- Real company: write an assumptions JSON and run `python scripts/valuation_model.py assumptions.json`.

The assumptions file drives everything and its shape is:
```json
{
  "base": {
    "base_revenue": 2515.0,        // report currency, millions
    "base_fcf_margin": 0.06,       // FCFF / revenue
    "terminal_fcf_margin": 0.08,   // margin at the terminal year (optional)
    "net_debt": 712.0,             // positive = net debt
    "shares_out": 36.6,            // millions
    "horizon_years": 5,
    "revenue_cagr": 0.05,
    "terminal_growth": 0.02,       // must be < wacc
    "wacc": 0.095,
    "currency": "USD"              // the company's reporting currency
  },
  "sensitivity": {
    "waccs":  [0.075, 0.085, 0.095, 0.105, 0.115],
    "growths": [0.01, 0.02, 0.03, 0.04]
  }
}
```
Set `currency` to the company's own reporting currency and keep every figure in that currency (or note any conversion). Match `terminal_growth` and `wacc` to the company's market — a mature-market discount rate differs from an emerging-market one. If you omit the `scenarios` key, the model auto-generates a sensible bull/bear tilt (±2pp revenue CAGR, ±3pp terminal FCF margin) around your base. The output JSON echoes every assumption back — **state those assumptions in the report** so the reader can audit the arithmetic. Derive the base drivers from the gathered data (historical revenue growth, FCF margin, net debt, share count); where a driver can't be grounded, say so and pick a clearly-labelled placeholder rather than inventing precision.

Every valuation number in the report must trace back to this model or to a cited multiple — never a bare assertion.

### 5. Generate the charts
The chart library reproduces the broker-note house style (navy bars, a red growth line, gold accents, a fair-value football field). Two ways to use it:
- **One-shot:** assemble a `figures_spec.json` and run `python scripts/plots.py figures_spec.json --outdir figures/`. It draws only the blocks you supply and prints a manifest of `{figure_name: path}`. The spec shape is documented at the top of `scripts/plots.py`.
- **À la carte:** `import charts` and call individual functions (`bar_line`, `stacked_bar`, `grouped_bar`, `valuation_range`, `indexed_line`, `waterfall`, `sensitivity_table`).

Aim for a focused set of figures — quality over quantity in a leaner note:
- **Net sales + growth** (`bar_line`) — the signature revenue chart.
- **Margin / EBITDA trend** (`bar_line` or `grouped_bar`).
- **Revenue mix or segment split** (`stacked_bar` / `grouped_bar`) where the data supports it.
- **Share price vs a market benchmark** (`indexed_line`, rebased to 100) — use the company's home-market index as the comparator (e.g. S&P 500, FTSE All-Share, STOXX 600, OMX, Nikkei, Hang Seng).
- **Fair value football field** (`valuation_range`) — plot the DCF cases, any multiple-based values, and the bull/bear, with `last_price` as the dashed marker and `fair_value` highlighted.
- **DCF sensitivity grid** (`sensitivity_table`) — value/share vs WACC and terminal growth, straight from the model's `sensitivity` block.
- Optional: a **sales bridge** (`waterfall`) if there's a clean growth decomposition.

Feed the model's own numbers into the charts so text, tables and figures reconcile. Colours live in one `PALETTE` dict in `charts.py` — restyle everything at once there. matplotlib is the default; the foot of `charts.py` notes the Plotly mapping for anyone who wants interactive output.

### 6. Write the report
Follow the section skeleton in `references/report_structure.md` exactly — cover thesis, investment case, business overview, market & competition, financial history & estimates, valuation (DCF + multiples + scenarios), risks & catalysts, and a financials appendix, plus the standard research disclaimer. Adapt depth to the data available, but keep every section; if a section can't be filled, say so explicitly rather than dropping it.

### 7. Deliver in the requested format
Honour what the user asked for, or ask: **Markdown** (default, fastest), **Word (.docx)**, or **PDF**. For .docx use the `docx` skill; for PDF use the `pdf` skill. Embed the generated PNGs at the points marked in the structure template. If format is unspecified, produce Markdown and offer to convert.

---

## Important guardrails
- **Research, not advice.** State briefly that this is not personalised investment advice; avoid "buy/sell" calls. Present the bull and bear case and let the reader decide. The scenario model exists to frame a range, not to issue a verdict.
- **Never fabricate figures.** If a number isn't available from either data path, say so rather than estimating silently. Every valuation output must trace to the model (with stated assumptions) or a cited multiple. An honest gap is more useful to an analyst than a confident wrong number.
- **Always show provenance.** The header states the data source, currency, and as-of date; the valuation section states its assumptions. A report that can't be reproduced or dated can't be trusted.
- **Mind the market.** Currency, price units, disclosure venue, index membership, and typical discount rates vary by exchange — infer them from the ticker/market rather than assuming a default.
- **The company comes from the user every time.** There is no default company and no default market.
