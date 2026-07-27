#!/usr/bin/env python3
"""Generate the standard set of report figures from one JSON spec.

This is the single entry point the report-writer calls to turn assembled
data into the charts that go into the note. It maps each block of the spec
onto a function in `charts.py`, writes PNGs into an output directory, and
prints a JSON manifest of {figure_name: path} so the writer knows exactly
what to embed and where.

Every block is optional — only the charts you provide data for are drawn,
so a data-light company simply gets fewer figures rather than broken ones.

Usage
-----
    python plots.py figures_spec.json --outdir figures/

Spec shape (all keys optional)
------------------------------
{
  "outdir": "figures",
  "revenue_growth": {
      "categories": ["2022","2023","2024E", ...],
      "bars": [46, 61, 82, ...],
      "line": [18, 33, 35, ...],
      "bar_label": "Net sales", "line_label": "Growth",
      "title": "Net sales (SEKm) and growth (%)"
  },
  "margin_bridge": {...},           # -> bar_line (EBITDA + margin)
  "revenue_mix": {                  # -> stacked_bar
      "categories": [...],
      "series": {"Segment A":[...], "Segment B":[...]},
      "line": [...], "title": "..."
  },
  "sales_vs_profit": {...},         # -> grouped_bar
  "share_price": {                  # -> indexed_line
      "dates": [...],
      "series": {"Company":[...], "Benchmark":[...]},
      "title": "Share price vs benchmark (rebased)"
  },
  "valuation_range": {              # -> valuation_range
      "rows": [["DCF (perpetuity)", 0.9], ["Fair value per share", 1.0], ...],
      "last_price": 0.69, "fair_value": 1.0, "unit": "per share"
  },
  "sales_bridge": {...},            # -> waterfall
  "dcf_sensitivity": {              # -> sensitivity_table
      "row_values": ["7.5%", ...], "col_values": ["1.0%", ...],
      "grid": [[...], ...], "highlight": [2, 1]
  }
}
"""
from __future__ import annotations

import json
import os
import sys

import charts


def _p(outdir: str, name: str) -> str:
    return os.path.join(outdir, name)


def generate(spec: dict) -> dict:
    outdir = spec.get("outdir", "figures")
    os.makedirs(outdir, exist_ok=True)
    manifest: dict[str, str] = {}

    if "revenue_growth" in spec:
        s = spec["revenue_growth"]
        manifest["revenue_growth"] = charts.bar_line(
            s["categories"], s["bars"], s["line"],
            _p(outdir, "revenue_growth.png"),
            title=s.get("title", "Net sales and growth"),
            bar_label=s.get("bar_label", "Net sales"),
            line_label=s.get("line_label", "Growth"),
            line_axis_label=s.get("line_axis_label", "%"))

    if "margin_bridge" in spec:
        s = spec["margin_bridge"]
        manifest["margin_bridge"] = charts.bar_line(
            s["categories"], s["bars"], s["line"],
            _p(outdir, "margin_bridge.png"),
            title=s.get("title", "EBITDA and margin"),
            bar_label=s.get("bar_label", "EBITDA"),
            line_label=s.get("line_label", "Margin"))

    if "revenue_mix" in spec:
        s = spec["revenue_mix"]
        manifest["revenue_mix"] = charts.stacked_bar(
            s["categories"], s["series"], _p(outdir, "revenue_mix.png"),
            title=s.get("title", "Revenue mix"),
            line_values=s.get("line"),
            line_label=s.get("line_label", "Growth"))

    if "sales_vs_profit" in spec:
        s = spec["sales_vs_profit"]
        manifest["sales_vs_profit"] = charts.grouped_bar(
            s["categories"], s["series"], _p(outdir, "sales_vs_profit.png"),
            title=s.get("title", "Sales and profitability"))

    if "share_price" in spec:
        s = spec["share_price"]
        manifest["share_price"] = charts.indexed_line(
            s["dates"], s["series"], _p(outdir, "share_price.png"),
            title=s.get("title", "Share price vs benchmark"),
            rebase=s.get("rebase", True))

    if "valuation_range" in spec:
        s = spec["valuation_range"]
        rows = [tuple(r) for r in s["rows"]]
        manifest["valuation_range"] = charts.valuation_range(
            rows, _p(outdir, "valuation_range.png"),
            title=s.get("title", "Fair value within a range"),
            last_price=s.get("last_price"),
            fair_value=s.get("fair_value"),
            unit=s.get("unit", ""))

    if "sales_bridge" in spec:
        s = spec["sales_bridge"]
        manifest["sales_bridge"] = charts.waterfall(
            s["labels"], s["deltas"], _p(outdir, "sales_bridge.png"),
            title=s.get("title", "Sales bridge"),
            start_label=s.get("start_label", "Start"),
            end_label=s.get("end_label", "End"),
            start_value=s.get("start_value", 0.0))

    if "dcf_sensitivity" in spec:
        s = spec["dcf_sensitivity"]
        hl = tuple(s["highlight"]) if s.get("highlight") else None
        manifest["dcf_sensitivity"] = charts.sensitivity_table(
            s.get("row_label", "WACC"), s.get("col_label", "Terminal growth"),
            s["row_values"], s["col_values"], s["grid"],
            _p(outdir, "dcf_sensitivity.png"),
            title=s.get("title", "DCF sensitivity — value per share"),
            highlight=hl)

    return manifest


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: plots.py <spec.json> [--outdir DIR]"}))
        sys.exit(2)
    with open(sys.argv[1]) as f:
        spec = json.load(f)
    if "--outdir" in sys.argv:
        spec["outdir"] = sys.argv[sys.argv.index("--outdir") + 1]
    manifest = generate(spec)
    print(json.dumps({"figures": manifest}, indent=2))


if __name__ == "__main__":
    main()
