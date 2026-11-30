"""Comparable-IPO base rates.

All price data is truncated at CUTOFF to avoid look-ahead.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CUTOFF = "2026-11-03"
HORIZONS = {"d5": 5, "d21": 21, "d63": 63, "d126": 126, "d252": 252}  # trading days after day 1


def load_history(ticker: str, start: str, end: str = CUTOFF) -> tuple[pd.DataFrame, float]:
    """Daily OHLC (split-adjusted, not dividend-adjusted) and cumulative split factor since start."""
    import yfinance as yf

    t = yf.Ticker(ticker)
    end_excl = (pd.Timestamp(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    h = t.history(start=start, end=end_excl, auto_adjust=False)
    h.index = h.index.tz_localize(None)
    splits = t.splits
    if len(splits):
        splits.index = splits.index.tz_localize(None)
        factor = float(splits[splits.index > pd.Timestamp(start)].prod())
    else:
        factor = 1.0
    return h, factor


def ipo_path(ticker: str, ipo_date: str, offer: float, bench: pd.Series | None = None) -> dict:
    """Returns from offer and from day-1 close, plus excess vs benchmark."""
    h, split = load_history(ticker, ipo_date)
    h = h[h.index >= pd.Timestamp(ipo_date)]
    if h.empty:
        return {"ticker": ticker, "error": "no data"}
    offer_adj = offer / split
    c, o = h["Close"], h["Open"]
    out = {
        "ticker": ticker,
        "first_bar": h.index[0].date(),
        "day1_open_vs_offer": o.iloc[0] / offer_adj - 1,
        "day1_close_vs_offer": c.iloc[0] / offer_adj - 1,
        "n_days": len(c),
    }
    for k, n in HORIZONS.items():
        if len(c) > n:
            out[f"{k}_vs_day1"] = c.iloc[n] / c.iloc[0] - 1
            out[f"{k}_vs_offer"] = c.iloc[n] / offer_adj - 1
            if bench is not None:
                b = bench.reindex(c.index).ffill()
                out[f"{k}_excess_vs_day1"] = out[f"{k}_vs_day1"] - (b.iloc[n] / b.iloc[0] - 1)
    out["_close"] = c / c.iloc[0]  # normalised path, kept for plotting
    return out


def event_window(close: pd.Series, ipo_date: str, cal_days: int, pre: int = 5, post: int = 5) -> float | None:
    """Return from `pre` trading days before to `post` trading days after IPO + cal_days (calendar)."""
    target = pd.Timestamp(ipo_date) + pd.Timedelta(days=cal_days)
    idx = close.index.searchsorted(target)
    if idx - pre < 0 or idx + post >= len(close):
        return None
    return close.iloc[idx + post] / close.iloc[idx - pre] - 1


def bootstrap_ci(x, stat=np.median, n=5000, alpha=0.1, seed=0) -> tuple[float, float, float]:
    """Point estimate and (1-alpha) bootstrap percentile interval."""
    x = np.asarray(pd.Series(x).dropna())
    rng = np.random.default_rng(seed)
    boots = np.array([stat(rng.choice(x, len(x), replace=True)) for _ in range(n)])
    return float(stat(x)), float(np.quantile(boots, alpha / 2)), float(np.quantile(boots, 1 - alpha / 2))
