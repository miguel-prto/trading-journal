"""Shared helpers for the trading journal notebooks."""
from __future__ import annotations

import numpy as np
import pandas as pd


def load_prices(tickers, start, end=None) -> pd.DataFrame:
    """Adjusted close prices for tickers via yfinance (requires internet)."""
    import yfinance as yf

    import time

    df = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    px = df["Close"]
    px = px.to_frame(tickers) if isinstance(px, pd.Series) else px
    if isinstance(tickers, (list, tuple)):  # retry tickers that failed (yfinance is flaky)
        for t in tickers:
            for _ in range(3):
                if t in px.columns and px[t].notna().any():
                    break
                time.sleep(2)
                h = yf.Ticker(t).history(start=start, end=end, auto_adjust=True)
                if not h.empty:
                    h.index = h.index.tz_localize(None)
                    px[t] = h["Close"].reindex(px.index)
        px = px[list(tickers)]
    return px


def ipo_returns(px: pd.Series, offer_price: float, horizons=(1, 5, 30, 90, 180)) -> dict:
    """Returns from offer price and from first close at given trading-day horizons.

    px: daily closes starting on the first trading day.
    """
    out = {"day1_pop_vs_offer": px.iloc[0] / offer_price - 1}
    for h in horizons:
        if len(px) > h:
            out[f"d{h}_vs_day1_close"] = px.iloc[h] / px.iloc[0] - 1
    return out


def rolling_beta(y: pd.Series, x: pd.Series, window: int = 60) -> pd.Series:
    """Rolling OLS beta of y on x using daily returns."""
    r = pd.concat([y.pct_change(), x.pct_change()], axis=1).dropna()
    r.columns = ["y", "x"]
    return r["y"].rolling(window).cov(r["x"]) / r["x"].rolling(window).var()


def hedge_ratio(y: pd.Series, x: pd.Series) -> float:
    """Minimum-variance hedge ratio (units of x per unit of y)."""
    r = pd.concat([y.pct_change(), x.pct_change()], axis=1).dropna()
    return float(np.cov(r.iloc[:, 0], r.iloc[:, 1])[0, 1] / r.iloc[:, 1].var())


def straddle_payoff(spot: np.ndarray, strike: float, premium: float) -> np.ndarray:
    return np.abs(spot - strike) - premium


def binary_ev(prob: float, price: float, payout: float = 1.0, fee: float = 0.0) -> float:
    """Expected value per contract of a binary prediction-market contract.

    prob: your probability; price: cost of YES share (0-1).
    """
    return prob * payout - price - fee


def spv_net_multiple(gross_multiple: float, mgmt_fee_pct: float, years: float, carry_pct: float, upfront_fee_pct: float = 0.0) -> float:
    """Investor's net multiple after upfront fee, annual management fee and carry on gains."""
    invested = 1.0
    deployed = invested * (1 - upfront_fee_pct)
    gross_value = deployed * gross_multiple
    fees = invested * mgmt_fee_pct * years
    gain = max(gross_value - invested, 0.0)
    return gross_value - fees - carry_pct * gain
