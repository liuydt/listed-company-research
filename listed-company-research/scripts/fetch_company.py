#!/usr/bin/env python3
"""Fetch company data from Yahoo Finance via yfinance and print clean JSON.

Usage:
    python fetch_company.py <TICKER>

Example:
    python fetch_company.py VOD.L

Exits non-zero with a JSON {"error": ...} message on failure so the caller
can detect a network/allowlist block and fall back to web search.
"""
import json
import sys


def safe(d, *keys):
    """Return the first present, non-None key from a dict."""
    for k in keys:
        v = d.get(k)
        if v is not None:
            return v
    return None


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: fetch_company.py <TICKER>"}))
        sys.exit(2)

    ticker = sys.argv[1].strip().upper()

    try:
        import yfinance as yf
    except ImportError:
        print(json.dumps({"error": "yfinance not installed; run: pip install yfinance --break-system-packages"}))
        sys.exit(3)

    try:
        t = yf.Ticker(ticker)
        info = t.info or {}

        # A near-empty info dict usually means the request was blocked or the
        # ticker is invalid — signal a fallback rather than emitting junk.
        if not info or info.get("regularMarketPrice") is None and info.get("currentPrice") is None:
            print(json.dumps({"error": f"no data returned for {ticker} (network block or invalid ticker)"}))
            sys.exit(4)

        out = {
            "ticker": ticker,
            "source": "yfinance",
            "profile": {
                "name": safe(info, "longName", "shortName"),
                "sector": info.get("sector"),
                "industry": info.get("industry"),
                "country": info.get("country"),
                "currency": info.get("currency"),
                "summary": info.get("longBusinessSummary"),
                "website": info.get("website"),
                "employees": info.get("fullTimeEmployees"),
            },
            "price": {
                "current": safe(info, "currentPrice", "regularMarketPrice"),
                "market_cap": info.get("marketCap"),
                "enterprise_value": info.get("enterpriseValue"),
                "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
                "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
                "fifty_day_avg": info.get("fiftyDayAverage"),
                "two_hundred_day_avg": info.get("twoHundredDayAverage"),
            },
            "valuation": {
                "trailing_pe": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "price_to_book": info.get("priceToBook"),
                "ev_to_ebitda": info.get("enterpriseToEbitda"),
                "ev_to_revenue": info.get("enterpriseToRevenue"),
                "peg_ratio": info.get("pegRatio"),
            },
            "quality": {
                "return_on_equity": info.get("returnOnEquity"),
                "return_on_assets": info.get("returnOnAssets"),
                "gross_margins": info.get("grossMargins"),
                "operating_margins": info.get("operatingMargins"),
                "profit_margins": info.get("profitMargins"),
                "total_debt": info.get("totalDebt"),
                "total_cash": info.get("totalCash"),
                "debt_to_equity": info.get("debtToEquity"),
                "ebitda": info.get("ebitda"),
            },
            "dividend": {
                "yield": info.get("dividendYield"),
                "rate": info.get("dividendRate"),
                "payout_ratio": info.get("payoutRatio"),
                "ex_dividend_date": info.get("exDividendDate"),
            },
            "momentum": {
                "fifty_two_week_change": info.get("52WeekChange"),
                "beta": info.get("beta"),
            },
        }

        # Recent price history (last ~6 months of weekly closes, compact).
        try:
            hist = t.history(period="6mo", interval="1wk")
            if not hist.empty:
                closes = hist["Close"].dropna()
                out["price_history_6mo_weekly"] = [
                    {"date": str(idx.date()), "close": round(float(val), 4)}
                    for idx, val in closes.items()
                ]
        except Exception as e:
            out["price_history_error"] = str(e)

        # Financial statement snapshots (most recent columns).
        try:
            fin = t.financials
            if fin is not None and not fin.empty:
                out["income_statement_recent"] = {
                    str(col.date()): {
                        str(idx): (None if v != v else float(v))  # NaN check
                        for idx, v in fin[col].items()
                    }
                    for col in fin.columns[:3]
                }
        except Exception as e:
            out["financials_error"] = str(e)

        print(json.dumps(out, indent=2, default=str))

    except Exception as e:
        print(json.dumps({"error": f"{type(e).__name__}: {e}"}))
        sys.exit(5)


if __name__ == "__main__":
    main()
