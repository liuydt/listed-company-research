# Listed Company Research

Generate professional, commissioned-style equity research reports on any publicly listed company from a name or ticker — automated, reproducible, and ready to present.

## Overview

This Python-based framework transforms a company name or ticker into a structured equity research note in the style of a boutique investment bank's initiation-of-coverage report. It combines market data, financial analysis, valuation modeling, and professional charting to produce ~15–20 pages of research-grade output.

**Output formats:** Markdown (default), Word (.docx), or PDF

## Key Features

- **Universal ticker resolution** — supports any exchange (US, UK, Europe, Nordics, APAC, etc.) with automatic suffix encoding
- **Dual data pathways** — yfinance for speed, web search fallback for network-restricted environments
- **Factor-based analysis** — systematic assessment across Value, Quality, Growth, and Momentum
- **DCF + scenario valuation** — transparent bull/base/bear modeling with sensitivity analysis
- **Broker-house charting** — professional visualizations with configurable house style
- **Structured report output** — fixed-skeleton framework ensuring consistency and completeness
- **Full audit trail** — every valuation traces back to stated assumptions and data sources

## Workflow

```
1. Resolve input to ticker
   ↓
2. Gather company data (yfinance or web search)
   ↓
3. Run factor lens analysis
   ↓
4. Build DCF + bull/base/bear valuation model
   ↓
5. Generate charts and visualizations
   ↓
6. Write structured report
   ↓
7. Export in requested format (Markdown/Word/PDF)
```

## Quick Start

### Prerequisites
- Python 3.7+
- Dependencies listed in project requirements
- (Optional) yfinance access for direct market data; web search capability as fallback

### Basic Usage

#### 1. Resolve a Company to its Ticker
```bash
# Start with a company name or ticker
# The framework resolves it to the correct Yahoo Finance format
# Example: "Vodafone" → "VOD.L" (London), "Apple" → "AAPL" (US)
```

#### 2. Fetch Company Data
```bash
python scripts/fetch_company.py AAPL
```
Returns clean JSON with:
- Price history and valuation multiples
- Financial statements (income, balance sheet, cash flow)
- Dividend history and key statistics

#### 3. Set Up Valuation Assumptions
Create an `assumptions.json` file:
```json
{
  "base": {
    "base_revenue": 2515.0,
    "base_fcf_margin": 0.06,
    "terminal_fcf_margin": 0.08,
    "net_debt": 712.0,
    "shares_out": 36.6,
    "horizon_years": 5,
    "revenue_cagr": 0.05,
    "terminal_growth": 0.02,
    "wacc": 0.095,
    "currency": "USD"
  },
  "sensitivity": {
    "waccs": [0.075, 0.085, 0.095, 0.105, 0.115],
    "growths": [0.01, 0.02, 0.03, 0.04]
  }
}
```

#### 4. Run the Valuation Model
```bash
python scripts/valuation_model.py assumptions.json
```
See a demo with no arguments:
```bash
python scripts/valuation_model.py
```

#### 5. Generate Charts
Create a `figures_spec.json`:
```json
{
  "figures": [
    {"type": "bar_line", "title": "Revenue & Growth"},
    {"type": "valuation_range", "title": "Fair Value Football Field"},
    {"type": "sensitivity_table", "title": "DCF Sensitivity Analysis"}
  ]
}
```

Then render:
```bash
python scripts/plots.py figures_spec.json --outdir figures/
```

#### 6. Assemble the Report
Combine analysis, tables, and charts into the final report following the standard section structure.

## Core Components

### Data Collection (`scripts/fetch_company.py`)
- Pulls price, fundamentals, and multiples via yfinance
- Falls back to web search if network unavailable
- Returns standardized JSON for downstream processing
- Records source, currency, and timestamp for audit trail

### Valuation Model (`scripts/valuation_model.py`)
- Free cash flow-based DCF framework
- Three scenarios (bull/base/bear) with independent assumptions
- WACC-driven discount rate
- Sensitivity analysis across WACC and terminal growth rates
- All outputs trace directly to input assumptions

### Charting Library (`scripts/plots.py`)
**Available chart types:**
- `bar_line` — revenues/margins with growth overlay
- `stacked_bar` — segment or revenue mix
- `grouped_bar` — multi-series comparisons
- `indexed_line` — relative performance vs benchmark index
- `valuation_range` — bull/base/bear football field with current price
- `sensitivity_table` — DCF value sensitivity grid
- `waterfall` — bridge analysis for growth drivers

**House style:**
- Navy bars, red growth lines, gold accents
- Configurable palette in `charts.py`
- matplotlib-based rendering to PNG

### Report Structure (`references/report_structure.md`)
Fixed sections ensure completeness:
1. **Headline thesis** — one-line investment case
2. **Investment case** — bull/bear summary
3. **Business overview** — what the company does
4. **Market & competition** — TAM, share, positioning
5. **Financial history & estimates** — P&L, margins, cash flow trends
6. **Valuation** — DCF model, scenarios, multiples check
7. **Risks** — bull and bear case risks
8. **Appendix** — model detail, data sources

### Factor Framework (`references/factor_framework.md`)
Systematic characterization across:
- **Value** — P/E, P/B, EV/EBITDA, FCF yield
- **Quality** — ROE/ROIC, margins, cash conversion
- **Growth** — revenue/earnings trajectory, visibility
- **Momentum** — relative strength, analyst consensus

## Important Guardrails

✓ **Research, not advice** — Present analysis objectively; avoid "buy/sell" calls; let the reader decide  
✓ **Never fabricate figures** — State when data unavailable; never estimate silently  
✓ **Show provenance** — Every number traces to a source, assumption, or model  
✓ **Mind the market** — Currency, price units, indices, and discount rates vary by exchange  
✓ **Company from the user** — No defaults; every report is fresh from user input

## Project Structure

```
listed-company-research/
├── README.md                          # This file
├── SKILL.md                           # Detailed skill specification
├── scripts/
│   ├── fetch_company.py               # Data retrieval (yfinance/web)
│   ├── valuation_model.py             # DCF & scenario analysis
│   └── plots.py                       # Chart generation
├── references/
│   ├── report_structure.md            # Report section template
│   ├── factor_framework.md            # Factor analysis guide
│   ├── data_source_mapping.md         # Exchange ticker suffix reference
│   └── discount_rates_by_market.md    # WACC guidance by region/sector
└── figures/                           # Generated charts (output)
```

## Ticker Suffix Reference

The framework uses Yahoo Finance exchange suffixes:

| Market | Suffix | Example |
|--------|--------|---------|
| US | (none) | `AAPL` |
| UK | `.L` | `VOD.L` |
| Sweden | `.ST` | `VOLV-B.ST` |
| Germany | `.DE` | `SAP.DE` |
| France | `.PA` | `MC.PA` |
| Hong Kong | `.HK` | `0700.HK` |
| Canada | `.TO` | `RY.TO` |
| Australia | `.AX` | `WBC.AX` |
| Switzerland | `.SW` | `NESN.SW` |

See `references/data_source_mapping.md` for the complete list.

## Typical Output Size & Time

- **Report length:** ~15–20 pages of content
- **Number of figures:** 5–8 (quality over quantity)
- **Execution time:** 5–15 minutes (depending on data availability and chart complexity)
- **File size:** 2–5 MB (Markdown), 5–10 MB (Word with embedded images)

## Use Cases

- **Investor due diligence** — Quick, reproducible research on an unfamiliar name
- **Market scans** — Batch-generate initiation reports across a watchlist
- **Client decks** — Professional research backing for investment meetings
- **Idea development** — Systematic comparison of bull/base/bear scenarios
- **Portfolio monitoring** — Refresh valuations periodically on core holdings

## Example: Apple Inc. (AAPL)

```bash
# User supplies: "Apple" or "AAPL"
# Framework outputs:
# - Resolved ticker: AAPL (US exchange)
# - Financial data: last 5 years of P&L, balance sheet, FCF
# - Fair values: bull $195, base $165, bear $140 (example)
# - Charts: revenue trend, margin analysis, valuation range, DCF sensitivity
# - Report: 18-page equity note in markdown/docx/pdf format
```

## Data Sources & Fallbacks

| Primary | Fallback | When Used |
|---------|----------|-----------|
| yfinance | Web search | Network unavailable |
| Company filings | Broker consensus | Interim data missing |
| Reuters/Yahoo | Business press | Recent guidance announced |

All sources recorded in the report header for transparency.

## Contributing & Customization

The framework is designed for extension:
- **Add factors:** Update `references/factor_framework.md` and the analysis module
- **Restyle charts:** Modify the `PALETTE` dict in `scripts/plots.py`
- **Adjust DCF logic:** Edit assumptions handling in `scripts/valuation_model.py`
- **Extend report sections:** Add to the template in `references/report_structure.md`

## Limitations & Known Constraints

- **Data availability:** Smaller, less-liquid names may have incomplete financial history
- **Emerging markets:** Coverage varies; some exchanges have limited yfinance support
- **Real-time pricing:** Data refreshed on script run; not suitable for live trading feeds
- **Multi-currency:** Conversions supported but always noted; keep numbers in company's reporting currency

## License

See LICENSE file (if present) for terms.

## Support & Resources

- `SKILL.md` — Detailed specification and workflow guidance
- `references/` — Templates, frameworks, and reference data
- `scripts/` — Self-documenting Python modules with example usage

---

**Report Quality Checklist:**
- [ ] Ticker correctly resolved to the company's listing
- [ ] Data source, currency, and as-of date recorded
- [ ] All valuation figures trace to assumptions or cited multiples
- [ ] Bull/base/bear scenarios differ meaningfully in key drivers
- [ ] Charts embed directly in output; no broken image links
- [ ] Risk section covers both bull and bear case scenarios
- [ ] Report reads as unbiased research, not sales
- [ ] Ready for distribution to investment committee or clients
