"""Proxy-basket analytics: market-model event study, residual correlations."""
from __future__ import annotations

import numpy as np
import pandas as pd


def market_model_residuals(rets: pd.DataFrame, mkt: pd.Series, window: int = 120) -> pd.DataFrame:
    """Residuals from a rolling (trailing, lagged one day) OLS of each column on the market."""
    out = {}
    for c in rets.columns:
        y, x = rets[c], mkt.reindex(rets.index)
        beta = y.rolling(window).cov(x) / x.rolling(window).var()
        alpha = y.rolling(window).mean() - beta * x.rolling(window).mean()
        out[c] = y - (alpha.shift(1) + beta.shift(1) * x)
    return pd.DataFrame(out)


def event_study(rets: pd.DataFrame, mkt: pd.Series, events: dict[str, str], est: int = 120, gap: int = 10,
                win: tuple[int, int] = (0, 1)) -> pd.DataFrame:
    """CAR over `win` (trading days relative to event) using a market model estimated on
    [-gap-est, -gap). Returns long table: event, ticker, CAR, t-stat."""
    rows = []
    for name, d in events.items():
        i0 = rets.index.searchsorted(pd.Timestamp(d))
        if i0 - gap - est < 0 or i0 + win[1] >= len(rets):
            continue
        est_idx = rets.index[i0 - gap - est:i0 - gap]
        ev_idx = rets.index[i0 + win[0]:i0 + win[1] + 1]
        x_e = mkt.reindex(est_idx)
        for c in rets.columns:
            y_e = rets.loc[est_idx, c]
            ok = y_e.notna() & x_e.notna()
            if ok.sum() < est * 0.8:
                continue
            b, a = np.polyfit(x_e[ok], y_e[ok], 1)
            sd = (y_e[ok] - (a + b * x_e[ok])).std(ddof=2)
            ar = rets.loc[ev_idx, c] - (a + b * mkt.reindex(ev_idx))
            car = ar.sum()
            rows.append(dict(event=name, date=rets.index[i0].date(), ticker=c, CAR=car,
                             t=car / (sd * np.sqrt(len(ev_idx)))))
    return pd.DataFrame(rows)
