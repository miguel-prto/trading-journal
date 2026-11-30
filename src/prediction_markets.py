"""Polymarket price histories, truncated at a cutoff (no look-ahead)."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import numpy as np
import pandas as pd

UA = {"User-Agent": "research-client"}


def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return json.load(r)


def event_history(slug: str, start: str, cutoff: str = "2026-11-03", hour_utc: int = 20) -> pd.DataFrame:
    """Daily YES price (sampled at `hour_utc`, ~3-4pm ET) for each market in a Polymarket event.

    Columns = market question, index = date. Only data at or before cutoff+hour is used.
    """
    ev = _get("https://gamma-api.polymarket.com/events?slug=" + slug)[0]
    t0 = int(pd.Timestamp(start, tz="UTC").timestamp())
    t1 = int(pd.Timestamp(cutoff, tz="UTC").timestamp()) + hour_utc * 3600
    out = {}
    for m in ev["markets"]:
        tok = json.loads(m.get("clobTokenIds") or "[]")
        if not tok:
            continue
        chunks = []
        for a in range(t0, t1, 14 * 86400):  # API rejects long ranges at hourly fidelity
            q = urllib.parse.urlencode({"market": tok[0], "startTs": a, "endTs": min(a + 14 * 86400, t1), "fidelity": 60})
            try:
                chunks += _get("https://clob.polymarket.com/prices-history?" + q).get("history", [])
            except Exception:
                pass
        h = pd.DataFrame(chunks).drop_duplicates("t") if chunks else pd.DataFrame()
        if h.empty:
            continue
        h = h[h.t <= t1]
        s = pd.Series(h.p.values, index=pd.to_datetime(h.t, unit="s", utc=True))
        s = s[s.index.hour <= hour_utc]  # last print at/before the sampling hour each day
        out[m["question"]] = s.groupby(s.index.date).last()
    df = pd.DataFrame(out)
    df.index = pd.to_datetime(df.index)
    return df.sort_index()


def kalshi_candles(series: str, ticker: str, start: str, cutoff: str = "2026-11-03", hour_utc: int = 21,
                   interval: int = 60) -> pd.DataFrame:
    """Kalshi candlesticks (close, yes bid/ask close, volume, open interest) up to cutoff+hour_utc.

    interval in minutes (1, 60 or 1440). Timestamps are candle *end* times (UTC).
    """
    t0 = int(pd.Timestamp(start, tz="UTC").timestamp())
    t1 = int(pd.Timestamp(cutoff, tz="UTC").timestamp()) + hour_utc * 3600
    step = (4000 * interval * 60) if interval < 1440 else 400 * 86400
    rows = []
    for a in range(t0, t1, step):
        q = urllib.parse.urlencode({"start_ts": a, "end_ts": min(a + step, t1), "period_interval": interval})
        c = _get(f"https://api.elections.kalshi.com/trade-api/v2/series/{series}/markets/{ticker}/candlesticks?{q}")
        for x in c.get("candlesticks", []):
            if x["end_period_ts"] > t1:
                continue
            f = lambda d, k="close_dollars": float(d[k]) if d and d.get(k) is not None else np.nan
            rows.append(dict(ts=pd.to_datetime(x["end_period_ts"], unit="s", utc=True), close=f(x.get("price")),
                             bid=f(x.get("yes_bid")), ask=f(x.get("yes_ask")),
                             volume=float(x.get("volume_fp") or 0), oi=float(x.get("open_interest_fp") or 0)))
    return pd.DataFrame(rows).drop_duplicates("ts").set_index("ts").sort_index()


def kalshi_fee(p: float, contracts: int = 1) -> float:
    """Kalshi taker fee: ceil-to-cent of 0.07 * C * P * (1-P)."""
    return np.ceil(0.07 * contracts * p * (1 - p) * 100 - 1e-9) / 100


def polymarket_fee(p: float, rate: float = 0.05) -> float:
    """Approximate Polymarket taker fee per share for fee-enabled markets.

    ASSUMPTION: rate * p * (1-p) (conservative; exact 2026 formula not verified).
    """
    return rate * p * (1 - p)


def implied_mean_from_brackets(df: pd.DataFrame, mids: list[float], exclude: list[str] = ()) -> pd.Series:
    """Normalised bracket probabilities -> implied mean (rows with missing brackets dropped)."""
    cols = [c for c in df.columns if c not in exclude]
    p = df[cols].dropna()
    p = p.div(p.sum(axis=1), axis=0)
    return pd.Series(p.values @ np.asarray(mids), index=p.index)
