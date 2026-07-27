#!/usr/bin/env python3
"""Transparent DCF + bull/base/bear scenario model for an equity note.

This is deliberately simple and fully auditable: every assumption is an
explicit input, and the output JSON echoes the assumptions back so the
report can state them. It is a valuation *aid*, not a black box — the
analyst supplies the drivers and the reader can check the arithmetic.

Two ways to use it:

1. CLI with a JSON assumptions file:
       python valuation_model.py assumptions.json > valuation.json

2. Import and call `run_scenarios(...)` from a driver script.

Model summary
-------------
Free cash flow to firm (FCFF) is grown from a base year over an explicit
forecast horizon, discounted at the WACC, plus a Gordon-growth terminal
value. Enterprise value -> equity value (less net debt) -> value per share.
Bull / base / bear apply different growth and margin assumptions to the
SAME engine, so the three cases are directly comparable.

Nothing here is investment advice; it is a sensitivity framework whose
only job is to make the assumptions legible.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, asdict, field


# --------------------------------------------------------------------------- #
# Assumptions
# --------------------------------------------------------------------------- #
@dataclass
class Assumptions:
    # base-year fundamentals (report currency, millions)
    base_revenue: float
    base_fcf_margin: float          # FCFF as a fraction of revenue, e.g. 0.12
    net_debt: float                 # positive = net debt, negative = net cash
    shares_out: float               # millions

    # forecast drivers
    horizon_years: int = 5
    revenue_cagr: float = 0.05      # explicit-period revenue growth
    terminal_growth: float = 0.02   # Gordon g (must be < wacc)
    wacc: float = 0.09

    # optional margin drift over the horizon (fcf margin at terminal year)
    terminal_fcf_margin: float | None = None

    # bookkeeping
    currency: str = "USD"
    label: str = "base"


# --------------------------------------------------------------------------- #
# Core DCF
# --------------------------------------------------------------------------- #
def _dcf(a: Assumptions) -> dict:
    if a.terminal_growth >= a.wacc:
        raise ValueError("terminal_growth must be < wacc for a finite TV")

    end_margin = a.terminal_fcf_margin if a.terminal_fcf_margin is not None \
        else a.base_fcf_margin

    rows = []
    pv_fcff = 0.0
    rev = a.base_revenue
    for yr in range(1, a.horizon_years + 1):
        rev *= (1.0 + a.revenue_cagr)
        # linearly interpolate the margin from base to terminal
        frac = yr / a.horizon_years
        margin = a.base_fcf_margin + (end_margin - a.base_fcf_margin) * frac
        fcff = rev * margin
        disc = (1.0 + a.wacc) ** yr
        pv = fcff / disc
        pv_fcff += pv
        rows.append({
            "year": yr, "revenue": round(rev, 1),
            "fcf_margin": round(margin, 4), "fcff": round(fcff, 1),
            "discount_factor": round(1 / disc, 4), "pv_fcff": round(pv, 1),
        })

    terminal_fcff = rev * (1.0 + a.terminal_growth) * end_margin
    tv = terminal_fcff / (a.wacc - a.terminal_growth)
    pv_tv = tv / ((1.0 + a.wacc) ** a.horizon_years)

    ev = pv_fcff + pv_tv
    equity = ev - a.net_debt
    per_share = equity / a.shares_out if a.shares_out else float("nan")

    return {
        "label": a.label,
        "assumptions": asdict(a),
        "forecast": rows,
        "pv_explicit_fcff": round(pv_fcff, 1),
        "terminal_value": round(tv, 1),
        "pv_terminal_value": round(pv_tv, 1),
        "enterprise_value": round(ev, 1),
        "net_debt": a.net_debt,
        "equity_value": round(equity, 1),
        "value_per_share": round(per_share, 2),
    }


# --------------------------------------------------------------------------- #
# Scenarios
# --------------------------------------------------------------------------- #
def run_scenarios(base: dict, scenarios: dict[str, dict] | None = None) -> dict:
    """Run base plus optional bull/bear overrides.

    `base` is a dict of Assumptions fields. `scenarios` maps a label to a dict
    of field overrides applied on top of base. If omitted, sensible default
    bull/bear tilts are generated (±2pp growth, ±3pp terminal FCF margin).
    """
    base_a = Assumptions(**{**base, "label": "base"})
    base_out = _dcf(base_a)

    if scenarios is None:
        tm = base_a.terminal_fcf_margin or base_a.base_fcf_margin
        scenarios = {
            "bull": {"revenue_cagr": base_a.revenue_cagr + 0.02,
                     "terminal_fcf_margin": tm + 0.03},
            "bear": {"revenue_cagr": max(0.0, base_a.revenue_cagr - 0.02),
                     "terminal_fcf_margin": max(0.0, tm - 0.03)},
        }

    results = {"base": base_out}
    for label, ov in scenarios.items():
        a = Assumptions(**{**base, **ov, "label": label})
        results[label] = _dcf(a)

    # tidy summary table for the report
    summary = {
        lbl: {"value_per_share": r["value_per_share"],
              "enterprise_value": r["enterprise_value"],
              "revenue_cagr": r["assumptions"]["revenue_cagr"],
              "terminal_fcf_margin": (
                  r["assumptions"]["terminal_fcf_margin"]
                  if r["assumptions"]["terminal_fcf_margin"] is not None
                  else r["assumptions"]["base_fcf_margin"]),
              "wacc": r["assumptions"]["wacc"]}
        for lbl, r in results.items()
    }
    return {"scenarios": results, "summary": summary}


# --------------------------------------------------------------------------- #
# Sensitivity grid (value/share vs WACC and terminal growth)
# --------------------------------------------------------------------------- #
def sensitivity(base: dict, waccs: list[float], growths: list[float]) -> dict:
    grid = []
    for w in waccs:
        row = []
        for g in growths:
            a = Assumptions(**{**base, "wacc": w, "terminal_growth": g,
                               "label": "sens"})
            try:
                row.append(_dcf(a)["value_per_share"])
            except ValueError:
                row.append(float("nan"))
        grid.append(row)
    return {"waccs": waccs, "growths": growths, "grid": grid}


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main():
    if len(sys.argv) < 2:
        # demo run so the script is never a dead end
        demo = {
            "base_revenue": 2515.0, "base_fcf_margin": 0.06,
            "terminal_fcf_margin": 0.08, "net_debt": 712.0,
            "shares_out": 36.6, "horizon_years": 5,
            "revenue_cagr": 0.05, "terminal_growth": 0.02, "wacc": 0.095,
            "currency": "SEK",
        }
        out = run_scenarios(demo)
        out["sensitivity"] = sensitivity(
            demo, [0.075, 0.085, 0.095, 0.105, 0.115],
            [0.01, 0.02, 0.03, 0.04])
        print(json.dumps(out, indent=2))
        print("\n[demo run — pass an assumptions.json to value a real company]",
              file=sys.stderr)
        return

    with open(sys.argv[1]) as f:
        payload = json.load(f)
    base = payload["base"]
    scenarios = payload.get("scenarios")
    out = run_scenarios(base, scenarios)
    if "sensitivity" in payload:
        s = payload["sensitivity"]
        out["sensitivity"] = sensitivity(base, s["waccs"], s["growths"])
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
