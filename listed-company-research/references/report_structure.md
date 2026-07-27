# Report structure

The report mirrors a commissioned initiation-of-coverage note. Follow this
skeleton **exactly** — every section stays in, even if some are short. Aim for
~15–20 pages of content: fuller than a one-pager, leaner than a 40-page broker
document. Where a section can't be filled from the available data, keep the
heading and state plainly what's missing and why.

Chart placeholders are marked `[FIGURE: name]`. Embed the matching PNG from the
`plots.py` manifest at that point. Tables are plain Markdown; in .docx/PDF they
render natively.

---

## 0. Header block (top of page 1)
A compact identity + provenance strip, then the headline.

```
# [Company name] ([TICKER]) — Equity Research
*Sector: [sector] · Exchange: [exchange] · Index: [home-market index & tier]*
*Data source: [yfinance | web search] · Currency: [reporting ccy] · As of: [date] · Prepared: [date]*
*This is research, not personalised investment advice.*
```

Then a **key-stats table**:

| Metric | Value | Metric | Value |
|---|---|---|---|
| Share price | … | Market cap | … |
| 52-week range | … | Enterprise value | … |
| P/E (trailing/fwd) | … | EV/EBITDA | … |
| Dividend yield | … | Net debt/EBITDA | … |
| ROE / ROIC | … | Fair value (base) | … |

## 1. Investment case (the thesis)
Open with a 2–3 sentence headline thesis, then 4–6 bullet thesis points — the
reasons to own or avoid the stock (proven model, margin trajectory, market
tailwind, balance-sheet risk, valuation gap, etc.). Close the section with the
one-line fair-value conclusion and the upside/downside vs the last price.

`[FIGURE: revenue_growth]`  ← net sales bars + growth line

## 2. Business overview
What the company does, its segments, geographies, how it makes money, and its
competitive position. A short "how it earns" paragraph plus a segment/geography
split. If revenue mix data exists:

`[FIGURE: revenue_mix]` or `[FIGURE: sales_vs_profit]`

## 3. Market & competition
The market the company plays in — size, growth rate, structure — and the main
competitors / reference group. Where peers are listed, a compact comparison
table earns its place:

| Peer | Mcap | Sales CAGR | EBITDA margin | EV/Sales | EV/EBITDA | P/E |
|---|---|---|---|---|---|---|
| … | … | … | … | … | … | … |
| **Median** | … | … | … | … | … | … |
| **[Company]** | … | … | … | … | … | … |

State whether the company trades at a premium or discount to the group and why.

## 4. Financial history & estimates
The revenue, margin, earnings and cash-flow trend over the available history,
then the forward view that feeds the DCF. Emphasise the *direction of travel*,
not just the latest number. Charts:

`[FIGURE: margin_bridge]`  ← EBITDA / margin trend
`[FIGURE: share_price]`    ← price vs home-market benchmark, rebased to 100

State the growth and margin assumptions that carry into the valuation here, so
the DCF section doesn't introduce them cold. If a clean growth decomposition is
available: `[FIGURE: sales_bridge]`.

## 5. Valuation
The heart of the note. Three legs:

**5a. DCF.** State the base-case assumptions from the model (revenue CAGR,
terminal FCF margin, WACC, terminal growth, net debt, share count) and the
resulting enterprise value, equity value and value per share. A short PV table
(explicit FCFF, terminal value) is helpful.

**5b. Multiples.** Cross-check against the peer group — what EV/Sales, EV/EBITDA
and P/E the base-case fair value implies, and how that sits vs the reference
median.

**5c. Scenarios.** The bull/base/bear table straight from the model:

| Scenario | Rev CAGR | Term. FCF margin | WACC | Value/share |
|---|---|---|---|---|
| Bull | … | … | … | … |
| Base | … | … | … | … |
| Bear | … | … | … | … |

`[FIGURE: valuation_range]`   ← fair-value football field (DCF, multiples, bull/bear, last price)
`[FIGURE: dcf_sensitivity]`   ← value/share vs WACC × terminal growth

Close with the fair-value conclusion and the implied upside/downside.

## 6. Risks & catalysts
The two or three things that would move the stock in each direction — company-
specific and sector-wide. Be concrete (a named customer concentration, a
refinancing wall, a regulatory catalyst), not generic.

## 7. Bottom line
A balanced synthesis: the bull case, the bear case, and what would have to be
true for each. This is characterisation, not a recommendation — present the
evidence and let the reader decide.

## 8. Financials appendix
The supporting tables an analyst expects. Include what the data supports:

- **Income statement** (historical + forecast): revenue, gross profit, EBITDA,
  EBIT, EBT, net profit, EPS, with growth and margin rows.
- **Balance sheet**: assets, equity, debt, net debt, key liquidity/leverage ratios.
- **Cash flow**: CFO, capex, FCF, financing, cash position.
- **Key figures**: per-share data and the valuation multiples across years.

Keep the tables tight; a leaner note shows the most recent 2–3 years of history
plus the forecast horizon rather than a decade of columns.

## 9. Disclaimer
A short, standard research disclaimer, e.g.:

> This report is for information only and is not a recommendation or an
> invitation to buy or sell any financial instrument. It has been prepared from
> sources believed reliable but accuracy is not guaranteed. Investments carry
> risk and past performance is not a guide to future returns. This is not
> personalised investment advice. Figures are as of the stated date; valuation
> outputs depend on the assumptions stated in the valuation section.

---

## Length discipline
Leaner than a full broker note means: tight prose, one strong chart per idea
(not three), the most decision-relevant tables, and a financials appendix
covering the recent history plus the forecast horizon rather than every year
available. If in doubt, cut a redundant chart before cutting a section.
