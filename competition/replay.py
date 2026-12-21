"""Historical replay broker with the same interface as LiveBroker, for offline testing.

Prices: real intraday bars (fetch_history.py). Quotes: mid +/- half a per-symbol spread.
Options: generated like the simulator's chains (flat IV per underlying, strikes on a moneyness
grid around the day's open, next-day expiry, r = 0), settled at intrinsic at expiry.
Stress events can be injected: spread widening, halts, IV jumps, price shocks.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from qtc_engine import MINUTES_PER_YEAR, bs_price, is_option, parse_option

DATA = Path(__file__).resolve().parent.parent / "data" / "raw" / "qtc"

SPREAD_BPS = {"SPY": 1.5, "QQQ": 1.5, "IWM": 2, "EEM": 3, "XLE": 3, "XLF": 3, "GLD": 2, "TLT": 2,
              "HYG": 2, "USO": 5, "AAPL": 2, "MSFT": 2, "NVDA": 2, "AMZN": 2, "META": 3,
              "GOOGL": 2, "TSLA": 3, "JPM": 3, "EURUSD=X": 2, "GBPUSD=X": 2, "JPY=X": 2,
              "VIXX": 100, "VIXX_F1": 10}
IV = {"SPY": 0.20, "QQQ": 0.24, "AAPL": 0.28, "MSFT": 0.24, "NVDA": 0.30}
MNY_GRID = [0.80, 0.85, 0.90, 0.95, 0.98, 0.99, 1.00, 1.01, 1.02, 1.05, 1.10, 1.15, 1.20]


def load(interval="5m"):
    px = pd.read_csv(DATA / f"px_{interval}.csv", index_col=0)
    px.index = pd.to_datetime(px.index, utc=True).tz_convert("America/New_York")
    return px


def bootstrap(px: pd.DataFrame, seed=0) -> pd.DataFrame:
    """Same marginal returns, time order destroyed: a no-edge control for the signals."""
    rng = np.random.default_rng(seed)
    r = np.log(px).diff().iloc[1:].to_numpy()
    r = r[rng.permutation(len(r))]
    lp = np.vstack([np.log(px.iloc[0].to_numpy()), np.log(px.iloc[0].to_numpy()) + np.cumsum(r, axis=0)])
    return pd.DataFrame(np.exp(lp), index=px.index, columns=px.columns)


class ReplayBroker:
    def __init__(self, px: pd.DataFrame, cash=1_000_000.0, events=None, commission_per_share=0.005,
                 min_commission=1.0, option_commission=0.65, option_half_spread=0.02,
                 spread_mult=1.0, multiplier=100, iv_mode="flat", iv_premium=1.1, iv_window=78,
                 wall_seconds_per_bar=None, opt_days=7.0, commission_bps=None, flat_spread_bps=None):
        """wall_seconds_per_bar: live-server mode. Each bar arrives every N wall seconds and options
        decay on the calendar (expiry opt_days ahead), as measured on the competition server.
        commission_bps / flat_spread_bps: the server's cost model (1 bp per fill, 2 bp spreads)."""
        self.wall, self.opt_days = wall_seconds_per_bar, opt_days
        self.comm_bps, self.flat_spread = commission_bps, flat_spread_bps
        self.px = px
        self.syms = list(px.columns)
        self.P = px.to_numpy(dtype=float).copy()
        self.idx = px.index
        self.days = pd.Index(self.idx.date)
        self.i = 0
        self.cash = cash
        self.pos = {}       # sym -> qty
        self.cost = {}      # sym -> avg cost
        self.comm_ps, self.min_comm, self.opt_comm = commission_per_share, min_commission, option_commission
        self.opt_hs, self.mult = option_half_spread, multiplier
        self.spread_mult = spread_mult
        self.events = events or []
        self.commissions = 0.0
        self.turnover = 0.0
        self.n_orders = 0
        self.rejects = 0
        self.day_open = {}
        self._apply_shocks()
        # iv_mode="tracking": IV follows trailing realised vol x premium, like a real market
        # (the "mispricing fixed" scenario); "flat": one constant IV per underlying, as observed
        self.iv_mode, self.iv_premium = iv_mode, iv_premium
        if iv_mode == "tracking":
            lr = np.diff(np.log(self.P), axis=0, prepend=np.log(self.P[:1]))
            bpy = MINUTES_PER_YEAR / ((self.idx[1] - self.idx[0]).total_seconds() / 60)
            rv = pd.DataFrame(lr).rolling(iv_window, min_periods=10).std().bfill().to_numpy() * math.sqrt(bpy)
            self.rv = np.maximum(rv, 0.05)
        uniq = sorted(set(self.days))
        self.next_day = {d: uniq[k + 1] if k + 1 < len(uniq) else None for k, d in enumerate(uniq)}
        self.day_last_i = {d: int(np.where(self.days == d)[0][-1]) for d in uniq}

    # --- events -------------------------------------------------------------------------------
    def _apply_shocks(self):
        betas = {s: (1.0 if s not in ("TLT", "GLD", "JPY=X", "EURUSD=X", "GBPUSD=X", "VIXX", "VIXX_F1") else 0.0)
                 for s in self.syms}
        betas.update({"TLT": -0.3, "GLD": -0.1, "VIXX": -6.0, "VIXX_F1": -3.0, "HYG": 0.4,
                      "NVDA": 1.6, "TSLA": 1.8, "QQQ": 1.2, "IWM": 1.2})
        for e in self.events:
            if e["type"] == "shock":
                k = e["bar"]
                for j, s in enumerate(self.syms):
                    self.P[k:, j] *= math.exp(betas.get(s, 0.0) * e["size"])

    def _active(self, typ):
        return [e for e in self.events if e["type"] == typ and e["start"] <= self.i < e["start"] + e["bars"]]

    def _smult(self):
        m = self.spread_mult
        for e in self._active("spread"):
            m *= e["mult"]
        return m

    def _halted(self, sym):
        und = parse_option(sym)[0] if is_option(sym) else sym
        return any(und in e["syms"] for e in self._active("halt"))

    def _iv(self, und):
        base = IV.get(und, 0.25)
        if self.iv_mode == "tracking":
            base = float(self.rv[self.i, self.syms.index(und)]) * self.iv_premium
        return base + sum(e["add"] for e in self._active("iv"))

    # --- clock --------------------------------------------------------------------------------
    def now(self):
        return self.idx[self.i]

    def advance(self):
        prev_day = self.days[self.i]
        self.i += 1
        if self.i < len(self.idx) and self.days[self.i] != prev_day:
            self._settle(prev_day)
        return self.i < len(self.idx)

    def _settle(self, day):
        """Expire options whose expiry is `day` at intrinsic."""
        if self.wall:
            return
        for s in [s for s in self.pos if is_option(s)]:
            und, exp, cp, K = parse_option(s)
            if pd.Timestamp(exp).date() <= day:
                S = self._mid(und, self.i - 1)
                val = max(0.0, S - K) if cp == "C" else max(0.0, K - S)
                self.cash += self.pos[s] * val * self.mult
                del self.pos[s]

    # --- quotes -------------------------------------------------------------------------------
    def _mid(self, sym, i=None):
        return float(self.P[self.i if i is None else i, self.syms.index(sym)])

    def _quote(self, sym):
        if is_option(sym):
            return self.option_quote(sym)
        m = self._mid(sym)
        bps = self.flat_spread if (self.flat_spread and sym not in ("VIXX", "VIXX_F1")) else SPREAD_BPS.get(sym, 3)
        hs = 0.5 * bps * 1e-4 * m * self._smult()
        return {"bid": m - hs, "ask": m + hs, "mid": m, "volume": 0.0, "adv": 0.0}

    def tape(self):
        out = {}
        for s in self.syms:
            q = self._quote(s)
            if self._halted(s):  # halted: frozen at the halt-start price
                e = [e for e in self._active("halt") if s in e["syms"]][0]
                m = float(self.P[e["start"], self.syms.index(s)])
                q = {"bid": m * 0.9999, "ask": m * 1.0001, "mid": m, "volume": 0.0, "adv": 0.0}
            out[s] = q
        return out

    def _T(self, exp):
        """Trading-minutes to the close of the expiry day, in years (calendar time in wall mode)."""
        if self.wall:
            return max(0.0, self.opt_days * 86400 - self.i * self.wall) / (365 * 86400)
        today = self.days[self.i]
        mins_today = (self.day_last_i[today] - self.i + 1) * self._bar_minutes()
        d, extra = self.next_day.get(today), 0
        while d is not None and d <= pd.Timestamp(exp).date():
            extra += 390
            d = self.next_day.get(d)
        if pd.Timestamp(exp).date() < today:
            return 0.0
        return (mins_today + extra) / MINUTES_PER_YEAR

    def _bar_minutes(self):
        return (self.idx[1] - self.idx[0]).total_seconds() / 60

    def option_chain(self, und):
        today = self.days[self.i]
        if today not in self.day_open:
            self.day_open[today] = {s: self._mid(s) for s in self.syms}
        nd = self.next_day.get(today)
        if nd is None:
            return []
        S0 = self.day_open[today][und]
        return [f"{und}_{nd}_{cp}_{round(S0 * m, 2)}" for cp in ("C", "P") for m in MNY_GRID]

    def option_quote(self, sym):
        und, exp, cp, K = parse_option(sym)
        S = self.tape()[und]["mid"]
        iv = self._iv(und)
        fair = bs_price(S, K, self._T(exp), iv, cp)
        hs = self.opt_hs * self._smult()
        return {"bid": max(0.0, fair - hs), "ask": fair + hs, "mid": fair, "iv": iv}

    # --- account & orders ---------------------------------------------------------------------
    def _value(self, sym, q):
        if is_option(sym):
            return q * self.option_quote(sym)["mid"] * self.mult
        return q * self.tape()[sym]["mid"]

    def account(self):
        eq = self.cash + sum(self._value(s, q) for s, q in self.pos.items())
        return {"cash": self.cash, "equity": eq,
                "positions": {s: {"qty": q, "avg_cost": self.cost.get(s, 0.0)} for s, q in self.pos.items()}}

    def order(self, sym, side, qty, order_type="market", limit_price=None):
        if self._halted(sym) or sym == "VIXX":
            self.rejects += 1
            return {"error": "halted"}
        q = self._quote(sym)
        sgn = 1 if side == "buy" else -1
        px = q["ask"] if sgn > 0 else q["bid"]
        if is_option(sym):
            comm = self.opt_comm * qty
            notional = px * qty * self.mult
        else:
            comm = 0.0 if "=X" in sym else max(self.min_comm, self.comm_ps * qty)
            notional = px * qty
        if self.comm_bps is not None:
            comm = notional * self.comm_bps * 1e-4
        self.cash -= sgn * notional + comm
        self.commissions += comm
        self.turnover += notional
        self.n_orders += 1
        old = self.pos.get(sym, 0.0)
        new = old + sgn * qty
        if abs(new) < 1e-9:
            self.pos.pop(sym, None)
            self.cost.pop(sym, None)
        else:
            if old == 0 or old * sgn > 0:
                self.cost[sym] = (self.cost.get(sym, 0) * abs(old) + px * qty) / abs(new)
            self.pos[sym] = new
        return {"status": "filled", "symbol": sym, "side": side, "qty": qty, "price": px, "commission": comm}
