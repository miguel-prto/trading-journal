"""Run the engine over historical replays and stress scenarios.

    python backtest.py                 # full scenario table
    python backtest.py --quick         # base scenario only
"""
from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np
import pandas as pd

from qtc_engine import CONFIG, Engine, MeanReversionSleeve, TrendSleeve, VolSleeve
from replay import ReplayBroker, bootstrap, load


def metrics(eq: pd.Series, bars_per_day: float) -> dict:
    r = eq.pct_change().dropna()
    daily = eq.groupby(eq.index.date).last().pct_change().dropna()
    dd = (eq / eq.cummax() - 1).min()
    return {
        "pnl": eq.iloc[-1] - eq.iloc[0],
        "ret_%": 100 * (eq.iloc[-1] / eq.iloc[0] - 1),
        "maxdd_%": 100 * dd,
        "sharpe_bar": r.mean() / r.std() * math.sqrt(252 * bars_per_day) if r.std() > 0 else 0,
        "sharpe_daily": daily.mean() / daily.std() * math.sqrt(252) if daily.std() > 0 else 0,
        "pct_pos_days": 100 * (daily > 0).mean(),
    }


def run(px, cfg=None, sleeves=("trend", "mr", "vol"), events=None, spread_mult=1.0, verbose=False,
        **broker_kw):
    cfg = dict(CONFIG if cfg is None else cfg)
    cfg["minutes_per_bar"] = (px.index[1] - px.index[0]).total_seconds() / 60
    cfg["verbose"], cfg["events_file"] = False, os.devnull
    br = ReplayBroker(px, events=events, spread_mult=spread_mult, **broker_kw)
    mk = {"trend": TrendSleeve, "mr": MeanReversionSleeve, "vol": VolSleeve}
    eng = Engine(br, cfg, sleeves={k: mk[k](cfg) for k in sleeves})
    eqs, diags = [], []
    while True:
        d = eng.step()
        eqs.append(d["equity"])
        diags.append(d)
        if verbose and eng.bar % 500 == 0:
            print(d)
        if not br.advance():
            break
    eq = pd.Series(eqs, index=px.index[: len(eqs)])
    bpd = 390 / cfg["minutes_per_bar"]
    m = metrics(eq, bpd)
    m.update({"orders": br.n_orders, "comm": br.commissions, "rejects": br.rejects, "turnover_x": br.turnover / 1e6,
              "avg_gross": float(np.mean([d.get("gross", 0) for d in diags]))})
    return m, eq, eng, pd.DataFrame(diags)


def stress_events(n):
    return [
        {"type": "spread", "start": int(n * 0.25), "bars": 78, "mult": 6.0},
        {"type": "halt", "start": int(n * 0.40), "bars": 40, "syms": ["NVDA", "TSLA", "QQQ"]},
        {"type": "iv", "start": int(n * 0.55), "bars": 78, "add": 0.15},
        {"type": "shock", "bar": int(n * 0.70), "size": -0.04},
        {"type": "spread", "start": int(n * 0.70), "bars": 30, "mult": 4.0},
        {"type": "shock", "bar": int(n * 0.85), "size": 0.03},
    ]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--interval", default="5m")
    a = ap.parse_args()
    px = load(a.interval)
    n = len(px)
    rows = {}

    def add(name, **kw):
        m, *_ = run(kw.pop("data", px), **kw)
        rows[name] = m
        print(f"{name:28s} " + "  ".join(f"{k}={v:,.2f}" if isinstance(v, float) else f"{k}={v}" for k, v in m.items()),
              flush=True)

    add("base")
    if not a.quick:
        for s in ("trend", "mr", "vol"):
            add(f"only_{s}", sleeves=(s,))
        add("first_half", data=px.iloc[: n // 2])
        add("second_half", data=px.iloc[n // 2:])
        add("stress_events", events=stress_events(n))
        add("spreads_x3", spread_mult=3.0)
        add("bootstrap_no_edge", data=bootstrap(px, 1))
        add("bootstrap_no_edge_2", data=bootstrap(px, 2))
    pd.DataFrame(rows).T.round(3).to_csv("backtest_results.csv")
