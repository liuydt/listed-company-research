#!/usr/bin/env python3
"""Carlsquare-styled equity-research chart library (matplotlib).

Produces the distinctive chart types used in commissioned equity research
notes: dual-axis bar+line, stacked bars, horizontal valuation-range bars,
indexed share-price-vs-benchmark lines, waterfalls, and grouped bars.

Every function saves a PNG and returns its path. Import and call from a
plotting driver (see `plots.py`), or run this file directly to render a
self-test gallery into ./_chart_selftest/.

matplotlib is the default and only hard dependency. A Plotly variant is
noted at the bottom of this file for anyone who wants interactive output;
it is intentionally NOT imported so the library works in a bare sandbox.

House style
-----------
Colours, fonts and spacing approximate the look of a Carlsquare note:
navy bars, a red "growth" line, a gold accent, muted gridlines. Tune the
PALETTE dict in one place to restyle every chart at once.
"""
from __future__ import annotations

import os
from typing import Sequence

import matplotlib

matplotlib.use("Agg")  # headless: no display needed
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

# --------------------------------------------------------------------------- #
# House style
# --------------------------------------------------------------------------- #
PALETTE = {
    "navy": "#12284b",       # primary bars
    "blue": "#2e6db4",       # secondary series
    "midblue": "#5a8fce",    # tertiary stack segment
    "lightblue": "#a9c8e8",  # quaternary stack segment / fills
    "gold": "#f0b429",       # accent stack segment
    "red": "#d1495b",        # growth / thesis line, "last price" marker
    "grey": "#9aa5b1",       # reference series, gridlines
    "darkgrey": "#52606d",   # axis text
    "green": "#2f8f5b",      # positive deltas
    "bg": "#ffffff",
}

DIMS = {"w": 7.2, "h": 3.4, "dpi": 150}  # default figure size (inches) & dpi


def _apply_base_style():
    plt.rcParams.update({
        "figure.facecolor": PALETTE["bg"],
        "axes.facecolor": PALETTE["bg"],
        "axes.edgecolor": PALETTE["grey"],
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": "#e6e9ec",
        "grid.linewidth": 0.8,
        "axes.axisbelow": True,
        "font.size": 9.5,
        "font.family": "DejaVu Sans",
        "text.color": PALETTE["darkgrey"],
        "axes.labelcolor": PALETTE["darkgrey"],
        "xtick.color": PALETTE["darkgrey"],
        "ytick.color": PALETTE["darkgrey"],
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.5,
        "legend.frameon": False,
    })


def _new_fig(w: float | None = None, h: float | None = None):
    _apply_base_style()
    fig, ax = plt.subplots(figsize=(w or DIMS["w"], h or DIMS["h"]))
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax


def _title(ax, title: str | None):
    if title:
        ax.set_title(title, loc="left", fontsize=10.5, color=PALETTE["navy"],
                     fontweight="bold", pad=10)


def _finish(fig, out_path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=DIMS["dpi"], bbox_inches="tight",
                facecolor=PALETTE["bg"])
    plt.close(fig)
    return out_path


def _pct(ax):
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))


# --------------------------------------------------------------------------- #
# 1. Bar + line, dual axis  (e.g. "Net sales (SEKm) and growth (%)")
# --------------------------------------------------------------------------- #
def bar_line(
    categories: Sequence[str],
    bar_values: Sequence[float],
    line_values: Sequence[float],
    out_path: str,
    title: str | None = None,
    bar_label: str = "Net sales",
    line_label: str = "Growth",
    bar_axis_label: str = "",
    line_axis_label: str = "%",
    line_is_pct: bool = True,
    value_labels: bool = True,
) -> str:
    """Navy bars on the left axis, a red line on the right axis.

    The workhorse chart of a research note: revenue/EBITDA/EBIT bars with a
    growth or margin line overlaid.
    """
    fig, ax = _new_fig()
    x = np.arange(len(categories))

    bars = ax.bar(x, bar_values, width=0.62, color=PALETTE["navy"],
                  label=bar_label, zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel(bar_axis_label)
    ax.grid(axis="x", visible=False)

    if value_labels:
        for b, v in zip(bars, bar_values):
            ax.annotate(f"{v:,.0f}", (b.get_x() + b.get_width() / 2, v),
                        textcoords="offset points", xytext=(0, 3),
                        ha="center", fontsize=7.5, color=PALETTE["darkgrey"])

    ax2 = ax.twinx()
    ax2.spines[["top"]].set_visible(False)
    ax2.plot(x, line_values, color=PALETTE["red"], marker="o", markersize=3.5,
             linewidth=1.8, label=line_label, zorder=4)
    ax2.grid(False)
    if line_is_pct:
        _pct(ax2)
    ax2.set_ylabel(line_axis_label)

    _title(ax, title)
    # merged legend beneath the plot
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper center",
              bbox_to_anchor=(0.5, -0.12), ncol=2)
    return _finish(fig, out_path)


# --------------------------------------------------------------------------- #
# 2. Stacked bar (+ optional line)  (e.g. revenue by type, OPEX/COGS mix)
# --------------------------------------------------------------------------- #
def stacked_bar(
    categories: Sequence[str],
    series: dict[str, Sequence[float]],
    out_path: str,
    title: str | None = None,
    colors: Sequence[str] | None = None,
    line_values: Sequence[float] | None = None,
    line_label: str = "Growth",
    line_is_pct: bool = True,
    total_labels: bool = True,
) -> str:
    """Stacked navy→gold segments; optional red growth line on a right axis."""
    fig, ax = _new_fig()
    x = np.arange(len(categories))
    default_cols = [PALETTE["navy"], PALETTE["blue"], PALETTE["midblue"],
                    PALETTE["lightblue"], PALETTE["gold"], PALETTE["grey"]]
    cols = list(colors) if colors else default_cols

    bottom = np.zeros(len(categories), dtype=float)
    for i, (name, vals) in enumerate(series.items()):
        vals = np.asarray(vals, dtype=float)
        ax.bar(x, vals, bottom=bottom, width=0.62,
               color=cols[i % len(cols)], label=name, zorder=3)
        bottom += vals

    if total_labels:
        for xi, tot in zip(x, bottom):
            ax.annotate(f"{tot:,.0f}", (xi, tot), textcoords="offset points",
                        xytext=(0, 3), ha="center", fontsize=7.5,
                        color=PALETTE["darkgrey"])

    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.grid(axis="x", visible=False)
    _title(ax, title)

    handles, labels = ax.get_legend_handles_labels()
    if line_values is not None:
        ax2 = ax.twinx()
        ax2.spines[["top"]].set_visible(False)
        ax2.plot(x, line_values, color=PALETTE["red"], marker="o",
                 markersize=3.5, linewidth=1.8, label=line_label, zorder=4)
        ax2.grid(False)
        if line_is_pct:
            _pct(ax2)
        h2, l2 = ax2.get_legend_handles_labels()
        handles += h2
        labels += l2

    ncol = min(len(labels), 3)
    ax.legend(handles, labels, loc="upper center",
              bbox_to_anchor=(0.5, -0.12), ncol=ncol)
    return _finish(fig, out_path)


# --------------------------------------------------------------------------- #
# 3. Grouped bars  (e.g. "Net sales and adj. EBITDA")
# --------------------------------------------------------------------------- #
def grouped_bar(
    categories: Sequence[str],
    series: dict[str, Sequence[float]],
    out_path: str,
    title: str | None = None,
    colors: Sequence[str] | None = None,
    value_labels: bool = True,
) -> str:
    """Two or more bar series side by side (positive and negative supported)."""
    fig, ax = _new_fig()
    x = np.arange(len(categories))
    n = len(series)
    width = 0.8 / n
    default_cols = [PALETTE["navy"], PALETTE["blue"], PALETTE["gold"],
                    PALETTE["grey"]]
    cols = list(colors) if colors else default_cols

    for i, (name, vals) in enumerate(series.items()):
        offset = (i - (n - 1) / 2) * width
        bars = ax.bar(x + offset, vals, width=width * 0.95,
                      color=cols[i % len(cols)], label=name, zorder=3)
        if value_labels:
            for b, v in zip(bars, vals):
                va = "bottom" if v >= 0 else "top"
                dy = 3 if v >= 0 else -3
                ax.annotate(f"{v:,.0f}",
                            (b.get_x() + b.get_width() / 2, v),
                            textcoords="offset points", xytext=(0, dy),
                            ha="center", va=va, fontsize=7,
                            color=PALETTE["darkgrey"])

    ax.axhline(0, color=PALETTE["grey"], linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.grid(axis="x", visible=False)
    _title(ax, title)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12),
              ncol=min(n, 3))
    return _finish(fig, out_path)


# --------------------------------------------------------------------------- #
# 4. Horizontal valuation-range bar  (the fair-value "football field")
# --------------------------------------------------------------------------- #
def valuation_range(
    rows: Sequence[tuple[str, float]],
    out_path: str,
    title: str | None = None,
    last_price: float | None = None,
    fair_value: float | None = None,
    unit: str = "",
) -> str:
    """Each method plotted as a marker on a shared value axis.

    `rows` is an ordered list of (label, value). Pass `last_price` to draw a
    dashed marker line, and `fair_value` to highlight the base-case point.
    """
    fig, ax = _new_fig(w=DIMS["w"], h=max(2.6, 0.42 * len(rows) + 1.0))
    labels = [r[0] for r in rows]
    values = [r[1] for r in rows]
    y = np.arange(len(rows))[::-1]  # first row on top

    for yi, (lab, val) in zip(y, rows):
        is_fv = fair_value is not None and abs(val - fair_value) < 1e-9 \
            and "fair" in lab.lower()
        color = PALETTE["red"] if is_fv else PALETTE["blue"]
        ax.plot([0, val], [yi, yi], color="#dfe3e8", linewidth=1.0, zorder=1)
        ax.scatter([val], [yi], s=46, color=color, zorder=3)
        ax.annotate(f"{val:,.1f}", (val, yi), textcoords="offset points",
                    xytext=(8, 0), va="center", fontsize=8,
                    color=PALETTE["darkgrey"])

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(left=0)
    if unit:
        ax.set_xlabel(unit)

    if last_price is not None:
        ax.axvline(last_price, color=PALETTE["red"], linestyle="--",
                   linewidth=1.1, zorder=2)
        ax.annotate("Last", (last_price, y.max()),
                    textcoords="offset points", xytext=(2, 8),
                    fontsize=7.5, color=PALETTE["red"])

    _title(ax, title)
    return _finish(fig, out_path)


# --------------------------------------------------------------------------- #
# 5. Indexed line vs benchmark  (share price vs market index, rebased to 100)
# --------------------------------------------------------------------------- #
def indexed_line(
    dates: Sequence[str],
    series: dict[str, Sequence[float]],
    out_path: str,
    title: str | None = None,
    rebase: bool = True,
    colors: Sequence[str] | None = None,
) -> str:
    """Line chart, optionally rebased so every series starts at 100."""
    fig, ax = _new_fig()
    x = np.arange(len(dates))
    default_cols = [PALETTE["red"], PALETTE["navy"], PALETTE["grey"],
                    PALETTE["blue"]]
    cols = list(colors) if colors else default_cols

    for i, (name, vals) in enumerate(series.items()):
        vals = np.asarray(vals, dtype=float)
        if rebase and vals[0] not in (0, None):
            vals = vals / vals[0] * 100.0
        ax.plot(x, vals, color=cols[i % len(cols)], linewidth=1.8, label=name)

    # show ~6 evenly spaced date ticks to avoid clutter
    step = max(1, len(dates) // 6)
    ax.set_xticks(x[::step])
    ax.set_xticklabels([dates[i] for i in range(0, len(dates), step)],
                       rotation=0)
    ax.grid(axis="x", visible=False)
    if rebase:
        ax.set_ylabel("Index (start = 100)")
    _title(ax, title)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12),
              ncol=min(len(series), 3))
    return _finish(fig, out_path)


# --------------------------------------------------------------------------- #
# 6. Waterfall  (sales bridge, growth-component decomposition)
# --------------------------------------------------------------------------- #
def waterfall(
    labels: Sequence[str],
    deltas: Sequence[float],
    out_path: str,
    title: str | None = None,
    start_label: str = "Start",
    end_label: str = "End",
    start_value: float = 0.0,
) -> str:
    """Bridge chart. First and last bars are absolute totals; the middle bars
    are increments (green up / red down) stacked from the running total.
    """
    fig, ax = _new_fig()
    running = start_value
    xs, heights, bottoms, colors, totals = [], [], [], [], []

    # start bar
    xs.append(start_label)
    heights.append(start_value)
    bottoms.append(0.0)
    colors.append(PALETTE["navy"])
    totals.append(start_value)

    for lab, d in zip(labels, deltas):
        xs.append(lab)
        bottoms.append(running if d >= 0 else running + d)
        heights.append(abs(d))
        colors.append(PALETTE["green"] if d >= 0 else PALETTE["red"])
        running += d
        totals.append(running)

    # end bar
    xs.append(end_label)
    heights.append(running)
    bottoms.append(0.0)
    colors.append(PALETTE["navy"])
    totals.append(running)

    x = np.arange(len(xs))
    ax.bar(x, heights, bottom=bottoms, width=0.6, color=colors, zorder=3)
    for xi, b, h, tot, col in zip(x, bottoms, heights, totals, colors):
        top = b + h
        ax.annotate(f"{tot:,.0f}" if col == PALETTE["navy"] else f"{tot:,.0f}",
                    (xi, top), textcoords="offset points", xytext=(0, 3),
                    ha="center", fontsize=7.5, color=PALETTE["darkgrey"])

    ax.set_xticks(x)
    ax.set_xticklabels(xs, rotation=0, fontsize=8)
    ax.grid(axis="x", visible=False)
    ax.axhline(0, color=PALETTE["grey"], linewidth=0.8)
    _title(ax, title)
    return _finish(fig, out_path)


# --------------------------------------------------------------------------- #
# 7. Simple sensitivity heat-table  (DCF sensitivity grid)
# --------------------------------------------------------------------------- #
def sensitivity_table(
    row_label: str,
    col_label: str,
    row_values: Sequence[str],
    col_values: Sequence[str],
    grid: Sequence[Sequence[float]],
    out_path: str,
    title: str | None = None,
    highlight: tuple[int, int] | None = None,
) -> str:
    """Render a coloured DCF sensitivity grid (value/share vs WACC & g)."""
    fig, ax = _new_fig(w=DIMS["w"], h=0.5 * len(row_values) + 1.4)
    data = np.asarray(grid, dtype=float)
    im = ax.imshow(data, cmap="Blues", aspect="auto")

    ax.set_xticks(np.arange(len(col_values)))
    ax.set_yticks(np.arange(len(row_values)))
    ax.set_xticklabels(col_values)
    ax.set_yticklabels(row_values)
    ax.set_xlabel(col_label)
    ax.set_ylabel(row_label)
    ax.grid(False)

    thresh = data.max() * 0.6
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            color = "white" if data[i, j] > thresh else PALETTE["darkgrey"]
            weight = "bold" if highlight == (i, j) else "normal"
            ax.text(j, i, f"{data[i, j]:,.1f}", ha="center", va="center",
                    color=color, fontsize=8, fontweight=weight)
    if highlight is not None:
        i, j = highlight
        ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False,
                                   edgecolor=PALETTE["red"], linewidth=2))
    _title(ax, title)
    return _finish(fig, out_path)


# --------------------------------------------------------------------------- #
# Self-test gallery
# --------------------------------------------------------------------------- #
def _selftest(outdir: str = "_chart_selftest"):
    os.makedirs(outdir, exist_ok=True)
    yrs = ["2022", "2023", "2024E", "2025E", "2026E", "2027E", "2028E"]

    bar_line(yrs, [46, 61, 82, 118, 175, 232, 294],
             [18, 33, 35, 44, 48, 33, 27],
             f"{outdir}/01_bar_line.png",
             title="Net sales (SEKm) and growth (%)",
             bar_label="Net sales", line_label="Growth")

    stacked_bar(yrs,
                {"Non-SaaS RR": [12, 10, 9, 8, 7, 6, 5],
                 "SaaS licenses": [14, 13, 12, 11, 10, 9, 8],
                 "Non-SaaS API": [11, 12, 13, 14, 15, 16, 17],
                 "SaaS API": [9, 26, 48, 60, 66, 70, 74]},
                f"{outdir}/02_stacked_bar.png",
                title="Recurring revenue distribution",
                line_values=[18, 33, 35, 44, 48, 33, 27])

    grouped_bar(yrs,
                {"Net sales": [46, 61, 82, 118, 175, 232, 294],
                 "Adj. EBITDA": [-78, -51, -27, -3, 35, 62, 90]},
                f"{outdir}/03_grouped_bar.png",
                title="Net sales and adj. EBITDA (SEKm)")

    valuation_range(
        [("DCF (perpetuity)", 0.9), ("DCF (exit multiple)", 1.2),
         ("EV/EBITDA 2028E", 1.3), ("EV/Sales NTM", 0.6),
         ("Fair value per share", 1.0), ("Bear case", 0.5),
         ("Bull case", 1.8)],
        f"{outdir}/04_valuation_range.png",
        title="Fair value within a range (per share)",
        last_price=0.69, fair_value=1.0, unit="per share")

    dates = [f"M{i}" for i in range(1, 25)]
    base = 100 + np.cumsum(np.random.default_rng(1).normal(0, 2, 24))
    bench = 100 + np.cumsum(np.random.default_rng(2).normal(0, 1, 24))
    indexed_line(dates, {"Company": list(base), "Market index": list(bench)},
                 f"{outdir}/05_indexed_line.png",
                 title="Share price development (rebased to 100)")

    waterfall(["Acquisitions", "Exit", "Volume/Price/FX"],
              [1560, -350, 420],
              f"{outdir}/06_waterfall.png",
              title="Growth components (SEKm)",
              start_label="2011", end_label="2021", start_value=1000)

    grid = [[66.4, 75.8, 89.4, 110.6],
            [54.5, 60.9, 69.5, 82.0],
            [45.4, 49.9, 55.8, 63.8],
            [38.2, 41.5, 45.7, 51.1],
            [32.5, 34.9, 38.0, 41.8]]
    sensitivity_table("WACC", "Terminal growth",
                      ["7.5%", "8.5%", "9.5%", "10.5%", "11.5%"],
                      ["1.0%", "2.0%", "3.0%", "4.0%"], grid,
                      f"{outdir}/07_sensitivity.png",
                      title="DCF sensitivity — value per share",
                      highlight=(2, 1))

    print(f"Self-test gallery written to {outdir}/")


if __name__ == "__main__":
    _selftest()

# --------------------------------------------------------------------------- #
# Plotly note (optional, not imported)
# --------------------------------------------------------------------------- #
# For interactive HTML output, the same charts map cleanly onto Plotly:
#   * bar_line / grouped_bar  -> go.Bar (+ secondary_y go.Scatter)
#   * stacked_bar             -> go.Bar with barmode="stack"
#   * valuation_range         -> go.Scatter(mode="markers") on a category axis
#   * indexed_line            -> go.Scatter(mode="lines")
#   * waterfall               -> go.Waterfall (native!)
#   * sensitivity_table       -> go.Heatmap
# Reuse the PALETTE dict for identical colours, then fig.write_image(png) for a
# static export (needs `kaleido`) or fig.write_html(...) for interactivity.
# Kept out of the default path so the library runs in a bare sandbox.
