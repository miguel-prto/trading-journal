"""
QTC engine: multi-sleeve strategy for the Career26 Quant Trading Competition.

Colab usage (after running notebook Sections 1-4, untouched apart from API_KEY):

    # upload this file to /content, then in a 'Your Code' cell:
    %run qtc_engine.py
    broker = LiveBroker.from_notebook(globals())
    eng = Engine(broker, CONFIG_LIVE)
    run_live(eng)                      # Ctrl+M I (or the stop button) to interrupt safely

Design
------
Three orthogonal sleeves each output target dollar exposures; a risk layer scales and caps them;
an execution layer trades only the differences, and only in symbols whose quotes are healthy.

  trend   time-series momentum on ETFs / FX, vol-scaled (pays in persistent moves, crises)
  mr      beta-hedged residual mean reversion on stock-vs-sector and ETF pairs (pays in choppy tape)
  vol     options: sell defined-risk SPY condors when implied vol >> realised, buy straddles when
          implied << realised, delta-hedged with the underlying (pays from the vol risk premium)

Risk layer: portfolio vol target on the combined book, drawdown brakes, a stress-regime detector
(spreads, realised-vol jump, VIXX, halts) that cuts the sleeves that suffer in stress, gross/net/
per-name caps, spread and halt guards, order-reject blacklisting.

Every number that depends on the live server's unknown mechanics is in CONFIG and is checked by
probe_day1.py on the first day.
"""
from __future__ import annotations

import json
import math
import os
import pickle
import time
import traceback
from collections import defaultdict, deque

import numpy as np

# ---------------------------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------------------------

MINUTES_PER_YEAR = 252 * 390
CALENDAR_MINUTES_PER_YEAR = 365 * 24 * 60

CONFIG = {
    # --- clock -------------------------------------------------------------------------------
    "minutes_per_bar": 5.0,        # market minutes per engine tick (live: set from the probe)
    "bar_seconds": 60,             # live only: wall-clock seconds between ticks
    "history_bars": 3000,
    "warmup_bars": 30,             # no trading before this many bars of history

    # --- risk ---------------------------------------------------------------------------------
    "target_vol_ann": 0.08,        # combined-book volatility target
    "vol_est_minutes": 1950,       # covariance window (~5 days)
    "max_gross": 1.5,              # x equity
    "max_net": 0.5,
    "max_pos_frac": 0.20,          # per symbol, x equity
    "dd_soft": 0.015,              # drawdown at which de-risking starts
    "dd_hard": 0.05,               # drawdown at which multiplier reaches dd_floor_mult
    "dd_floor_mult": 0.25,
    "dd_kill": 0.08,               # flatten everything, sit out kill_cooldown_minutes
    "kill_cooldown_minutes": 390,
    "allow_short": True,

    # --- execution ----------------------------------------------------------------------------
    "min_trade_usd": 5000,
    "rebalance_band": 0.30,        # ignore changes smaller than this fraction of the target
    "max_order_usd": 300_000,      # slice bigger changes over several ticks
    "max_order_frac": 0.0,         # the cap grows to this share of equity once that is larger
    "max_spread_bps": 12,          # no new risk above this spread
    "max_spread_bps_exit": 80,     # reducing risk still allowed up to this spread
    "stale_bars": 8,               # unchanged mid for this long (while SPY moves) -> treat as halted
    "reject_blacklist_bars": 20,
    "integer_shares": True,
    "fx_lot": 1000,

    # --- sleeves ------------------------------------------------------------------------------
    "sleeve_weights": {"trend": 0.5, "mr": 1.0, "vol": 1.0},
    # sleeve risk multipliers move in steps: cuts apply when the raw value falls 20% below the
    # held one, increases only after a 25% rise (continuous multipliers churn the book)
    "mult_cut": 0.80,
    "mult_raise": 1.25,
    # how much each sleeve is cut in full stress (1 = cut to zero)
    "stress_sensitivity": {"trend": 0.3, "mr": 0.9, "vol": 1.0, "jump": 0.0},

    # jump trade (off unless sleeve_weights["jump"] > 0; the weight is its total size, x equity).
    # Names drift away from a calm level and snap back to it at the next market-wide jump.
    "jump_names": ["IWM", "EEM", "XLE", "XLF", "GLD", "TLT", "HYG", "USO",
                   "AMZN", "META", "GOOGL", "TSLA", "JPM"],   # the ones without options
    "jump_entry": 0.03,            # trade a name once it is this far from its calm level
    "jump_detect": 0.015,          # median move in one tick that counts as a market-wide jump
    "jump_learn_secs": 120,        # calm period used to measure the level
    "jump_calm_max": 0.0045,       # median net drift over that period; more = not calm, keep waiting
    "jump_max_loss": 0.08,         # stop for the day after losing this share of the trade's size
    "jump_bad_jump": 0.02,         # ... or this much in a single jump
    "jump_no_open_min": 25,        # no new positions this long before the close, all closed at 12
    "jump_close_min": 12,
    "jump_orders_per_tick": 3,     # spread its orders out so option hedges are never delayed

    "trend_universe": ["SPY", "QQQ", "IWM", "EEM", "XLE", "XLF", "GLD", "TLT", "HYG", "USO",
                       "EURUSD=X", "GBPUSD=X", "JPY=X"],
    "trend_lookbacks_min": [780, 1560, 3120],
    "trend_hysteresis": 0.25,      # signal must move this much before the position changes
    "trend_vol_target": 0.06,      # sleeve-level vol budget before the book-level target

    "mr_pairs": [  # (y, x): trade y's residual vs x, hedge with x
        ("AAPL", "QQQ"), ("MSFT", "QQQ"), ("NVDA", "QQQ"), ("AMZN", "QQQ"), ("META", "QQQ"),
        ("GOOGL", "QQQ"), ("TSLA", "QQQ"), ("JPM", "XLF"), ("QQQ", "SPY"), ("IWM", "SPY"),
        ("XLF", "SPY"), ("XLE", "USO"), ("EEM", "SPY"), ("HYG", "SPY"), ("GBPUSD=X", "EURUSD=X"),
    ],
    "mr_window_min": 780,
    "mr_entry_z": 2.5,
    "mr_exit_z": 0.0,
    "mr_stop_z": 4.5,
    "mr_pair_risk": 0.012,         # annualised residual-vol budget per pair (x equity)
    "mr_max_hold_min": 1170,
    "mr_min_bars": 390,            # start trading pairs after this much history (60 tested
                                   # worse: early z-scores on 1m bars are noise)
    "commission_bps": 1.0,         # live server: 0.01% of notional per fill (probe 2026-12-14)
    "mr_max_rt_cost_bps": 8.0,     # skip entries when crossing both legs costs more than this
                                   # (measured gross edge is ~12bp/trade on 5m history)

    # the simulator quotes one flat IV per underlying whatever realised vol does: sell premium
    # where realised < IV, buy gamma where realised > IV. Chains seen: SPY, AAPL, MSFT, NVDA.
    "vol_underlyings": ["SPY", "AAPL", "MSFT", "NVDA"],
    "chain_cache_minutes": 30,
    "vol_check_minutes": 15,
    "vol_rv_minutes": 780,
    "vol_rv_fast_minutes": 60,
    "vol_fast_mode": "block",      # "block": fast-vol spike only blocks condor sales; "max": also
                                   # triggers straddle buys; "off": slow window only
    "vol_sell_ratio": 1.35,        # IV / RV above this -> sell condor
    "vol_buy_ratio": 0.80,         # IV / RV below this -> buy straddle
    "vol_max_loss_frac": 0.010,    # max loss of a condor, x equity
    "vol_premium_frac": 0.004,     # premium of a straddle, x equity
    "vol_take_profit": 0.55,       # close condor at this fraction of credit captured
    "vol_stop_frac": 0.5,          # close condor when loss reaches this fraction of max loss
    "vol_min_T_minutes": 30,       # close everything this close to expiry
    "vol_short_mny": (0.985, 1.015),  # short strikes as moneyness (put, call)
    "vol_wing_mny": (0.95, 1.05),
    "option_multiplier": 100,
    # Option clock. "trading": options decay in market time (historical backtests).
    # "calendar": the live server prices options on wall-clock time while the replay runs
    # replay_speed market minutes per wall minute (measured ~60 on 2026-12-14): realised vol
    # per calendar year is then ~60x larger in variance than the quoted IV assumes.
    # Time to expiry. "implied": backed out of an option quote (backtests). "exact": real time left
    # to 00:00 UTC on the expiry date; immune to spot moving between the tape and option reads.
    "expiry_clock": "implied",
    "option_time_basis": "trading",
    "replay_speed": 1.0,
    # Close the option book before the US equity close (options keep decaying on the calendar
    # overnight while their underlyings are frozen). Times in New York time.
    "vol_flat_at_close": False,
    "session_close_et": "16:00",
    "vol_flat_before_close_min": 5,     # close straddles + hedges this long before the close
    "vol_no_open_before_close_min": 15, # no new structures this long before the close
    "option_quote_tol": 0.25,      # max relative deviation of a quote from Black-Scholes

    # --- stress detector ----------------------------------------------------------------------
    "stress_spread_ratio": (1.5, 4.0),   # (start, full) median-spread / its baseline
    "stress_vol_ratio": (1.6, 3.5),      # short / long realised vol of SPY
    "stress_vix_z": (1.5, 4.0),
    "stress_halt_frac": (0.05, 0.25),
    # correlation crisis (the server has a corr_mode switch): average pairwise |corr| of normally
    # unrelated assets, last 30 min vs last day; (start, full) on the increase
    "stress_corr_rise": (0.20, 0.45),
    "corr_basket": ["SPY", "TLT", "GLD", "EURUSD=X", "USO", "HYG", "NVDA", "JPM"],

    "manual_symbols": [],          # symbols the engine never trades (your discretionary trades)
    "episode_start": 0.30,         # stress level that opens a logged stress episode
    "episode_end": 0.10,

    "state_file": "qtc_state.pkl",
    "log_file": "qtc_log.jsonl",
    "events_file": "qtc_events.jsonl",
    "verbose": True,
}

# Live settings: one tick per wall minute. If the probe shows the replay runs faster than real
# time, set minutes_per_bar = market minutes elapsed per tick.
CONFIG_LIVE = dict(
    CONFIG,
    # measured 2026-12-14: the server replays ~1 market minute per wall second (60x) while options
    # decay on the calendar. One tick every 5 s = 5 market minutes, as in the 5-minute backtests.
    bar_seconds=5, minutes_per_bar=5.0, replay_speed=60.0, option_time_basis="calendar",
    history_bars=4000, warmup_bars=20,
    vol_underlyings=["SPY", "QQQ", "AAPL", "MSFT", "NVDA"],   # the five chains on the server
    vol_premium_frac=0.01,         # straddle premium per underlying (x equity); 5 names = 5% total
    expiry_clock="exact", option_quote_tol=0.5,   # prices jump ~40 bp/s: 0.25 rejected most good quotes
    max_order_usd=500_000, max_order_frac=0.5,   # single-order cap: 50% of equity, at least $500k
    session_close_et="12:00",      # the simulation closes at 17:00 UK time = 12:00 New York
    vol_check_minutes=30,          # option quotes every 30 s; delta hedge every tick
    vol_flat_at_close=True,        # close options 5 min before session_close_et, reopen next session
    # trend off since 15 Dec: overnight drifts snap back at each replay open, so it buys what reverses
    sleeve_weights={"trend": 0.0, "mr": 0.25, "vol": 1.0, "jump": 0.0},   # jump: see runner.jump()
)

ASSET_CLASS = {
    "SPY": "etf", "QQQ": "etf", "IWM": "etf", "EEM": "etf", "XLE": "etf", "XLF": "etf",
    "GLD": "etf", "TLT": "etf", "HYG": "etf", "USO": "etf",
    "AAPL": "stock", "MSFT": "stock", "NVDA": "stock", "AMZN": "stock", "META": "stock",
    "GOOGL": "stock", "TSLA": "stock", "JPM": "stock",
    "EURUSD=X": "fx", "GBPUSD=X": "fx", "JPY=X": "fx",
    "VIXX": "index", "VIXX_F1": "vol_future",
}
NON_TRADEABLE = {"VIXX"}


def is_option(sym: str) -> bool:
    return sym.count("_") == 3


def lin(x, lo_hi):
    lo, hi = lo_hi
    return float(min(1.0, max(0.0, (x - lo) / (hi - lo))))


# ---------------------------------------------------------------------------------------------
# Black-Scholes (r = 0, the simulator's chains are consistent with that)
# ---------------------------------------------------------------------------------------------

def _ncdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bs_price(S, K, T, vol, cp):
    if T <= 0 or vol <= 0:
        return max(0.0, S - K) if cp == "C" else max(0.0, K - S)
    sd = vol * math.sqrt(T)
    d1 = (math.log(S / K) + 0.5 * sd * sd) / sd
    d2 = d1 - sd
    if cp == "C":
        return S * _ncdf(d1) - K * _ncdf(d2)
    return K * _ncdf(-d2) - S * _ncdf(-d1)


def bs_delta(S, K, T, vol, cp):
    if T <= 0 or vol <= 0:
        if cp == "C":
            return 1.0 if S > K else 0.0
        return -1.0 if S < K else 0.0
    sd = vol * math.sqrt(T)
    d1 = (math.log(S / K) + 0.5 * sd * sd) / sd
    return _ncdf(d1) if cp == "C" else _ncdf(d1) - 1.0


def implied_T(price, S, K, vol, cp, T_max=0.25):
    """Time to expiry implied by an option price, given the (flat) quoted vol."""
    intrinsic = max(0.0, S - K) if cp == "C" else max(0.0, K - S)
    if price <= intrinsic + 1e-6:
        return None
    lo, hi = 1e-7, T_max
    if bs_price(S, K, hi, vol, cp) < price:
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if bs_price(S, K, mid, vol, cp) < price:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def parse_option(sym):
    und, exp, cp, k = sym.split("_")
    return und, exp, cp, float(k)


# ---------------------------------------------------------------------------------------------
# Brokers
# ---------------------------------------------------------------------------------------------

class LiveBroker:
    """Adapter over the notebook's own helper functions (Sections 2-3), with retries."""

    def __init__(self, get_tape, get_account, place_order, list_options, options_quote,
                 retries=3, backoff=1.0):
        self._tape, self._acct, self._order = get_tape, get_account, place_order
        self._chain, self._oq = list_options, options_quote
        self.retries, self.backoff = retries, backoff

    @classmethod
    def from_notebook(cls, g):
        return cls(g["get_tape"], g["get_account"], g["place_order"], g["list_options"],
                   g["options_quote"])

    def _call(self, fn, *a, **k):
        last = None
        for i in range(self.retries):
            try:
                return fn(*a, **k)
            except Exception as e:  # network blips, 5xx, JSON errors
                last = e
                time.sleep(self.backoff * (i + 1))
        raise last

    def now(self):
        return time.time()

    def tape(self):
        return self._call(self._tape)

    def account(self):
        return self._call(self._acct)

    def order(self, sym, side, qty, order_type="market", limit_price=None):
        # never retry an order blindly: it may have been filled
        try:
            return self._order(sym, side, qty, order_type, limit_price)
        except Exception as e:
            return {"error": repr(e)}

    def option_chain(self, und):
        df = self._call(self._chain, und)
        return list(df["symbol"]) if len(df) else []

    def option_quote(self, sym):
        return self._call(self._oq, sym)


def order_ok(resp):
    if not isinstance(resp, dict):
        return False
    if "error" in resp or "detail" in resp:
        return False
    if str(resp.get("status", "filled")).lower() in ("rejected", "error", "failed"):
        return False
    return True


# ---------------------------------------------------------------------------------------------
# Market state: a self-recorded bar history (the API exposes no history endpoint)
# ---------------------------------------------------------------------------------------------

class MarketState:
    def __init__(self, maxlen):
        self.maxlen = maxlen
        self.mid = defaultdict(lambda: deque(maxlen=maxlen))
        self.spread_bps = defaultdict(lambda: deque(maxlen=maxlen))
        self.quote = {}
        self.valid = {}
        self.unchanged = defaultdict(int)
        self.n = 0
        self.frozen_ticks = 0
        self.market_open = True
        self.reopen_n = -10 ** 9   # bar index of the first bar after a closed period (the gap)

    def _equity_frozen_frac(self, tape):
        """Share of stock/ETF quotes whose mid equals the last recorded one."""
        n = f = 0
        for sym, q in tape.items():
            if ASSET_CLASS.get(sym) not in ("etf", "stock") or not isinstance(q, dict):
                continue
            prev = self.mid[sym][-1] if self.mid.get(sym) else None
            b, a = q.get("bid"), q.get("ask")
            if prev is None or not b or not a:
                continue
            n += 1
            f += (0.5 * (b + a) == prev)
        return f / n if n else 0.0

    def update(self, tape):
        # Equity market closed (most stock/ETF quotes frozen for 3+ ticks): record nothing.
        # Flat bars would deflate realised vol and distort every signal, overnight especially.
        # A halt of a few names doesn't trigger this; it needs most of them frozen.
        frozen = self._equity_frozen_frac(tape)
        was_closed = not self.market_open
        self.frozen_ticks = self.frozen_ticks + 1 if frozen >= 0.75 else 0
        self.market_open = self.frozen_ticks < 3
        if not self.market_open:
            return
        self.n += 1
        if was_closed:
            self.reopen_n = self.n
        seen = set()
        for sym, q in tape.items():
            if is_option(sym) or not isinstance(q, dict):
                continue
            seen.add(sym)
            bid, ask = q.get("bid"), q.get("ask")
            ok = (bid is not None and ask is not None and bid > 0 and ask > 0 and ask >= bid
                  and np.isfinite(bid) and np.isfinite(ask))
            prev = self.mid[sym][-1] if self.mid[sym] else None
            if ok:
                m = 0.5 * (bid + ask)
                s = (ask - bid) / m * 1e4
                self.quote[sym] = q
            else:
                m, s = prev, (self.spread_bps[sym][-1] if self.spread_bps[sym] else np.nan)
            self.valid[sym] = ok
            if m is None:
                continue
            self.unchanged[sym] = self.unchanged[sym] + 1 if (prev is not None and m == prev) else 0
            self.mid[sym].append(m)
            self.spread_bps[sym].append(s)
        for sym in list(self.mid):
            if sym not in seen:  # vanished from the tape: carry forward, flag invalid
                self.valid[sym] = False
                self.unchanged[sym] += 1
                self.mid[sym].append(self.mid[sym][-1])
                self.spread_bps[sym].append(self.spread_bps[sym][-1])

    # --- accessors ---------------------------------------------------------------------------
    def bars_since_gap(self):
        """Normal returns recorded since the last reopen gap (large if no recent gap)."""
        return self.n - self.reopen_n

    def last(self, sym):
        d = self.mid.get(sym)
        return d[-1] if d else None

    def length(self, sym):
        d = self.mid.get(sym)
        return len(d) if d else 0

    def prices(self, sym, n):
        d = self.mid[sym]
        n = min(n, len(d))
        return np.fromiter((d[i] for i in range(len(d) - n, len(d))), float, n)

    def logrets(self, sym, n):
        p = self.prices(sym, n + 1)
        return np.diff(np.log(p))

    def ann_vol(self, sym, n, bars_per_year, floor=0.02):
        r = self.logrets(sym, n)
        if len(r) < 10:
            return None
        return max(floor, float(np.std(r) * math.sqrt(bars_per_year)))

    def spread(self, sym):
        d = self.spread_bps.get(sym)
        return d[-1] if d else np.inf

    def halted(self, sym, stale_bars):
        if not self.valid.get(sym, False):
            return True
        if ASSET_CLASS.get(sym) == "fx":
            return False  # FX mids can legitimately sit still
        spy_moving = self.unchanged.get("SPY", 0) == 0
        return spy_moving and self.unchanged.get(sym, 0) >= stale_bars


# ---------------------------------------------------------------------------------------------
# Sleeves
# ---------------------------------------------------------------------------------------------

class TrendSleeve:
    name = "trend"

    def __init__(self, cfg):
        self.cfg = cfg
        self.held = {}  # sym -> signal currently held (changes only beyond the hysteresis band)

    def targets(self, ms, ctx):
        cfg, bpy, mpb = self.cfg, ctx["bars_per_year"], ctx["minutes_per_bar"]
        lbs = [max(2, int(L / mpb)) for L in cfg["trend_lookbacks_min"]]
        vol_n = max(lbs[0], 20)
        syms = [s for s in cfg["trend_universe"] if ms.length(s) > min(lbs) + 1]
        out = {}
        if not syms:
            return out
        n_eff = math.sqrt(len(syms))
        for s in syms:
            lp = np.log(ms.prices(s, max(lbs) + 1))
            r1 = np.diff(lp)
            sd = np.std(r1[-vol_n:]) if len(r1) >= 10 else 0
            if sd <= 0:
                continue
            sigs = []
            for L in lbs:
                if len(lp) > L:
                    t = (lp[-1] - lp[-1 - L]) / (sd * math.sqrt(L))
                    sigs.append(math.tanh(t / 1.5))
            if not sigs:
                continue
            sig = float(np.mean(sigs))
            h = self.held.get(s, 0.0)
            if abs(sig - h) > cfg["trend_hysteresis"]:
                h = round(sig / cfg["trend_hysteresis"]) * cfg["trend_hysteresis"]
                self.held[s] = h
            sig = h
            vol = max(0.02, sd * math.sqrt(bpy))
            out[s] = sig * ctx["equity"] * cfg["trend_vol_target"] / (vol * n_eff)
        return out


class MeanReversionSleeve:
    """Rolling-beta residual z-score per pair; enter at |z|>entry, exit near 0, stop on breaks."""
    name = "mr"

    def __init__(self, cfg):
        self.cfg = cfg
        self.pos = {}       # pair -> (direction, entry_bar)
        self.cooldown = {}  # pair -> bar until which re-entry is blocked

    def targets(self, ms, ctx):
        cfg, bpy, mpb, n_bar = self.cfg, ctx["bars_per_year"], ctx["minutes_per_bar"], ctx["bar"]
        W = max(20, int(cfg["mr_window_min"] / mpb))
        max_hold = int(cfg["mr_max_hold_min"] / mpb)
        out = defaultdict(float)
        for pair in cfg["mr_pairs"]:
            y, x = pair
            n = min(ms.length(y), ms.length(x))
            if n < min(cfg["mr_min_bars"], W) + 2:
                continue
            m = min(W, n - 1)
            ry, rx = ms.logrets(y, m), ms.logrets(x, m)
            vx = np.var(rx)
            if vx <= 0:
                continue
            beta = float(np.cov(ry, rx, bias=True)[0, 1] / vx)
            e = ry - beta * rx
            spread = np.cumsum(e)
            sd = np.std(spread)
            if sd <= 0:
                continue
            z = float((spread[-1] - spread.mean()) / sd)
            resid_vol = float(np.std(e) * math.sqrt(bpy))
            d, t0, size, b0 = self.pos.get(pair, (0, 0, 0.0, 0.0))
            if d != 0:
                if abs(z) > cfg["mr_stop_z"] or (n_bar - t0) > max_hold:
                    d = 0
                    self.cooldown[pair] = n_bar + W // 2
                elif (d > 0 and z > -cfg["mr_exit_z"]) or (d < 0 and z < cfg["mr_exit_z"]):
                    d = 0
            elif self.cooldown.get(pair, -1) < n_bar and cfg["mr_entry_z"] < abs(z) < cfg["mr_stop_z"]                     and resid_vol > 0                     and ms.spread(y) + abs(beta) * ms.spread(x) \
                    + 2 * cfg.get("commission_bps", 0.0) * (1 + abs(beta)) <= cfg["mr_max_rt_cost_bps"]:
                # size and hedge ratio are fixed at entry: re-sizing every bar only pays spread
                d, t0, b0 = (-1 if z > 0 else 1), n_bar, beta
                size = ctx["equity"] * cfg["mr_pair_risk"] / max(resid_vol, 0.03)
            self.pos[pair] = (d, t0, size, b0)
            if d == 0:
                continue
            out[y] += d * size
            out[x] -= d * size * b0
        return dict(out)


class JumpSleeve:
    """Return to the calm level. After a market-wide jump prices sit still, then drift; the next jump
    brings them back. Learn each name's level while calm, bet on the return once it is jump_entry
    away, close at the jump. Follows the market even when its weight is 0 (results are then "on paper")."""
    name = "jump"

    def __init__(self, cfg):
        self.cfg = cfg
        self.reset()

    def reset(self):
        self.level = None              # name -> calm log price
        self.window = []               # recent (time, {name: log price}) while looking for calm
        self.pos = {}                  # name -> signed share of the trade's size
        self.t = self.px = None
        self.after_jump = False
        self.pnl = self.peak = self.cycle = 0.0   # per 1.0 of trade size, before costs
        self.jumps = []                # [time, result of the jump, result of the whole cycle, positions]
        self.stopped = None

    def names(self):
        return self.cfg["jump_names"]

    def update(self, ms, t):
        """Call once per open-market tick, also while paused. t = epoch seconds."""
        cfg = self.cfg
        syms = [s for s in ASSET_CLASS if ASSET_CLASS[s] in ("etf", "stock")]
        px = {s: math.log(ms.last(s)) for s in syms if ms.last(s)}
        if len(px) < 10:
            return
        prev, t0 = self.px, self.t
        self.px, self.t = px, t
        if prev is None:
            self.window = [(t, px)]
            return
        common = [s for s in px if s in prev]
        move = float(np.median([abs(px[s] - prev[s]) for s in common]))
        step = sum(w * (math.exp(px[s] - prev[s]) - 1) for s, w in self.pos.items() if s in px and s in prev)
        self.pnl += step
        self.cycle += step
        gap = t - t0
        away = lambda p: float(np.median([abs(p[s] - self.level[s]) for s in self.level if s in p]))
        if gap > 1800:                                  # long outage: the old level means nothing now
            self._new_cycle(t, px, False)
            return
        if gap > 60:                                    # short outage: a jump only if prices are back home
            jumped = self.level is not None and away(prev) > 0.025 and away(px) < 0.015
        else:
            jumped = move > cfg["jump_detect"] * (2 if gap > 20 else 1)
        if jumped:
            if self.pos:
                self.jumps.append([t, step, self.cycle, len(self.pos)])
                if step < -cfg["jump_bad_jump"]:
                    self.stopped = f"a jump went against it ({step:+.1%} of its size)"
            self._new_cycle(t, px, True)
            return
        self.peak = max(self.peak, self.pnl)
        if self.pnl < self.peak - cfg["jump_max_loss"] and not self.stopped:
            self.stopped = f"lost {self.peak - self.pnl:.1%} of its size"
        if self.level is None:
            self._learn(t, px)

    def _new_cycle(self, t, px, after_jump):
        self.level, self.pos, self.cycle = None, {}, 0.0
        self.window, self.after_jump = [(t, px)], after_jump

    def _learn(self, t, px):
        # right after a jump the calm spell is certain; otherwise ask for twice as long
        need = self.cfg["jump_learn_secs"] * (1 if self.after_jump else 2)
        self.window.append((t, px))
        while len(self.window) > 2 and t - self.window[1][0] >= need:
            self.window.pop(0)
        if t - self.window[0][0] < need or len(self.window) < 4:
            return
        W = [p for _, p in self.window]
        k = max(2, len(W) // 3)
        names = [s for s in px if all(s in p for p in W)]
        avg = lambda ps, s: sum(p[s] for p in ps) / len(ps)
        drift = float(np.median([abs(avg(W[-k:], s) - avg(W[:k], s)) for s in names]))
        if drift <= self.cfg["jump_calm_max"]:
            self.level, self.window = {s: avg(W, s) for s in names}, []

    def targets(self, ms, ctx):
        """Dollar targets for a weight of 1.0."""
        cfg, left = self.cfg, ctx.get("session_min_left")
        if self.stopped or self.level is None or (left is not None and left <= cfg["jump_close_min"]):
            self.pos = {}
            return {}
        can_open = left is None or left > cfg["jump_no_open_min"]
        for s in self.names():
            if s not in self.level or s not in (self.px or {}):
                continue
            d = self.px[s] - self.level[s]
            if s in self.pos:
                if d * self.pos[s] > -cfg["jump_entry"] / 3 / len(self.names()):
                    self.pos.pop(s)                     # drifted home by itself: take it
            elif can_open and abs(d) > cfg["jump_entry"]:
                self.pos[s] = -math.copysign(1.0 / len(self.names()), d)
        return {s: w * ctx["equity"] for s, w in self.pos.items()}

    def state(self):
        return {k: getattr(self, k) for k in ("level", "window", "pos", "t", "px", "after_jump", "pnl", "peak",
                                              "cycle", "jumps", "stopped")}

    def restore(self, st, now):
        """Pick up where a bot stopped a few minutes ago; anything older starts fresh."""
        if st and st.get("t") and 0 <= now - st["t"] < 1800:
            for k, v in st.items():
                setattr(self, k, v)


class VolSleeve:
    """SPY options: defined-risk condors when IV >> RV, long straddles when IV << RV.

    The simulator prices options with a flat IV per underlying, so the edge is IV vs realised vol.
    Quotes are sanity-checked against Black-Scholes before any trade (the chain has shown
    internally inconsistent prices), and positions are delta-hedged through the linear book.
    """
    name = "vol"

    def __init__(self, cfg):
        self.cfg = cfg
        self.book = {}          # und -> structure dict
        self.last_check = -10 ** 9
        self.log = []
        self.chains = {}        # und -> (bar fetched, list of symbols)
        self.missing = {}       # und -> ticks in a row the account has held fewer options than the book
        self.unmanaged = {}     # option held but not in the book -> ticks in a row
        self.alerts = []        # warnings the Runner forwards to the phone

    # --- helpers ------------------------------------------------------------------------------
    def _clock(self, mpb):
        """(option-years elapsed per bar, option-minutes per year) for the configured basis."""
        if self.cfg["option_time_basis"] == "calendar":
            wall_min = mpb / self.cfg["replay_speed"]
            return wall_min / CALENDAR_MINUTES_PER_YEAR, CALENDAR_MINUTES_PER_YEAR
        return mpb / MINUTES_PER_YEAR, MINUTES_PER_YEAR

    def _quotes(self, broker, syms):
        out = {}
        for s in syms:
            try:
                q = broker.option_quote(s)
            except Exception:
                return None
            if not q or q.get("bid") is None or q.get("ask") is None:
                return None
            out[s] = q
        return out

    def _pick(self, chain, und, S):
        """Nearest expiry; strikes closest to the configured moneyness."""
        rows = [parse_option(s) + (s,) for s in chain]
        if not rows:
            return None
        exp = sorted({r[1] for r in rows})[0]
        rows = [r for r in rows if r[1] == exp]

        def nearest(cp, target):
            c = [r for r in rows if r[2] == cp]
            return min(c, key=lambda r: abs(r[3] - target)) if c else None

        lo, hi = self.cfg["vol_short_mny"]
        wlo, whi = self.cfg["vol_wing_mny"]
        legs = {
            "sp": nearest("P", S * lo), "sc": nearest("C", S * hi),
            "lp": nearest("P", S * wlo), "lc": nearest("C", S * whi),
            "atm_c": nearest("C", S), "atm_p": nearest("P", S),
        }
        if any(v is None for v in legs.values()):
            return None
        return exp, legs

    def exact_T(self, exp, broker):
        """Years to expiry from the date in the symbol, or None in "implied" mode."""
        if self.cfg["expiry_clock"] != "exact":
            return None
        import datetime as dt
        end = dt.datetime.fromisoformat(exp + "T00:00:00+00:00").timestamp()
        return max(0.0, end - broker.now()) / (365 * 86400)

    def _T(self, q_atm, S, K, cp, iv, exp, broker):
        x = self.exact_T(exp, broker)
        if x is not None:
            return x
        mid = q_atm.get("mid") or 0.5 * (q_atm["bid"] + q_atm["ask"])
        return implied_T(mid, S, K, iv, cp)

    def _sane(self, q, S, K, T, iv, cp):
        fair = bs_price(S, K, T, iv, cp)
        mid = 0.5 * (q["bid"] + q["ask"])
        tol = max(self.cfg["option_quote_tol"] * fair, 3 * (q["ask"] - q["bid"]), 0.05)
        return abs(mid - fair) <= tol

    def _mark(self, broker, st):
        qs = self._quotes(broker, [l["sym"] for l in st["legs"]])
        if qs is None:
            return None
        # liquidation value: sell longs at bid, buy back shorts at ask
        return sum(l["qty"] * (qs[l["sym"]]["bid"] if l["qty"] > 0 else qs[l["sym"]]["ask"])
                   for l in st["legs"]) * self.cfg["option_multiplier"], qs

    def _trade_legs(self, broker, legs, sign, ctx):
        ok = True
        for l in legs:
            q = l["qty"] * sign
            if q == 0:
                continue
            r = broker.order(l["sym"], "buy" if q > 0 else "sell", abs(q))
            ctx["orders"].append({"sym": l["sym"], "qty": q, "resp": r})
            ok &= order_ok(r)
        return ok

    # --- main ---------------------------------------------------------------------------------
    def step(self, ms, ctx, broker):
        cfg = self.cfg
        mpb, bar = ctx["minutes_per_bar"], ctx["bar"]
        hedge = {}
        due = (bar - self.last_check) * mpb >= cfg["vol_check_minutes"]
        left = ctx.get("session_min_left")
        closing = left is not None and left <= cfg["vol_flat_before_close_min"]
        no_open = left is not None and left <= cfg["vol_no_open_before_close_min"]
        for und in cfg["vol_underlyings"]:
            S = ms.last(und)
            if S is None:
                continue
            st = self.book.get(und)
            if st is not None:
                # advance the time estimate; hedge every bar
                x = self.exact_T(parse_option(st["legs"][0]["sym"])[1], broker)
                st["T"] = x if x is not None else max(
                    0.0, st["T0"] - (bar - st["bar0"]) * self._clock(mpb)[0])
                if closing:
                    self._close(broker, und, st, ctx, "session_close")
                elif due:
                    self._manage(broker, und, st, S, ctx)
                st = self.book.get(und)
            if st is None and due and not no_open and ctx["vol_mult"] > 0.05 and ctx["bar"] >= ctx["warmup"]:
                self._maybe_open(broker, ms, und, S, ctx)
                st = self.book.get(und)
            if st is not None:
                d = sum(l["qty"] * bs_delta(S, l["K"], st["T"], st["iv"], l["cp"]) for l in st["legs"])
                hedge[und] = -d * cfg["option_multiplier"] * S
        if due:
            self.last_check = bar
        return hedge

    def _maybe_open(self, broker, ms, und, S, ctx):
        cfg = self.cfg
        dt_bar, opt_min_per_year = self._clock(ctx["minutes_per_bar"])
        bpy = 1.0 / dt_bar  # bars per option-year: realised vol on the option's own clock
        mpb = ctx["minutes_per_bar"]
        rv_slow = ms.ann_vol(und, max(20, int(cfg["vol_rv_minutes"] / mpb)), bpy)
        rv_fast = ms.ann_vol(und, max(10, int(cfg["vol_rv_fast_minutes"] / mpb)), bpy)
        if rv_slow is None or ms.halted(und, cfg["stale_bars"]):
            return
        # asymmetric: a fast vol spike blocks selling premium into a shock, but buying gamma
        # needs the slow window to agree (opening-minute vol always fades and IV is fixed)
        rv_sell = max(rv_slow, rv_fast or 0.0) if cfg["vol_fast_mode"] in ("block", "max") else rv_slow
        rv_buy = max(rv_slow, rv_fast or 0.0) if cfg["vol_fast_mode"] == "max" else rv_slow
        rv = rv_slow
        cached = self.chains.get(und)
        if cached and (ctx["bar"] - cached[0]) * ctx["minutes_per_bar"] < cfg["chain_cache_minutes"]:
            chain = cached[1]
        else:
            try:
                chain = broker.option_chain(und)
            except Exception:
                chain = []
            self.chains[und] = (ctx["bar"], chain)
        # drop expired / too-short expiries: nearest remaining is picked in _pick
        pick = self._pick(chain, und, S)
        if pick is None:
            return
        exp, legs = pick
        qs = self._quotes(broker, [legs[k][4] for k in legs])
        if qs is None:
            return
        iv = float(qs[legs["atm_c"][4]].get("iv") or 0)
        if iv <= 0:
            return
        T = self._T(qs[legs["atm_c"][4]], S, legs["atm_c"][3], "C", iv, exp, broker)
        if T is None or T * opt_min_per_year < 2 * cfg["vol_min_T_minutes"]:
            return
        for k, r in legs.items():
            if not self._sane(qs[r[4]], S, r[3], T, iv, r[2]):
                return  # inconsistent chain: do nothing rather than trade a bad print
        ratio = iv / rv
        eq, mult = ctx["equity"], cfg["option_multiplier"]
        scale = ctx["vol_mult"]
        if iv / rv_sell > cfg["vol_sell_ratio"]:
            credit = (qs[legs["sp"][4]]["bid"] + qs[legs["sc"][4]]["bid"]
                      - qs[legs["lp"][4]]["ask"] - qs[legs["lc"][4]]["ask"])
            width = max(legs["sp"][3] - legs["lp"][3], legs["lc"][3] - legs["sc"][3])
            max_loss = (width - credit) * mult
            if credit <= 0.05 * width or max_loss <= 0:
                return
            n = int(cfg["vol_max_loss_frac"] * eq * scale / max_loss)
            if n < 1:
                return
            st_legs = [
                {"sym": legs["sp"][4], "K": legs["sp"][3], "cp": "P", "qty": -n},
                {"sym": legs["sc"][4], "K": legs["sc"][3], "cp": "C", "qty": -n},
                {"sym": legs["lp"][4], "K": legs["lp"][3], "cp": "P", "qty": n},
                {"sym": legs["lc"][4], "K": legs["lc"][3], "cp": "C", "qty": n},
            ]
            kind, entry = "condor", -credit * mult * n
            risk = max_loss * n
        elif iv / rv_buy < cfg["vol_buy_ratio"]:
            prem = qs[legs["atm_c"][4]]["ask"] + qs[legs["atm_p"][4]]["ask"]
            n = int(cfg["vol_premium_frac"] * eq * scale / (prem * mult))
            if n < 1:
                return
            st_legs = [
                {"sym": legs["atm_c"][4], "K": legs["atm_c"][3], "cp": "C", "qty": n},
                {"sym": legs["atm_p"][4], "K": legs["atm_p"][3], "cp": "P", "qty": n},
            ]
            kind, entry = "straddle", prem * mult * n
            risk = entry
        else:
            return
        # buy wings first so the book is never naked short
        st_legs.sort(key=lambda l: -l["qty"])
        ok = self._trade_legs(broker, st_legs, +1, ctx)
        st = {"kind": kind, "legs": st_legs, "entry": entry, "risk": risk, "iv": iv,
              "T0": T, "T": T, "bar0": ctx["bar"], "exp": exp, "ratio": ratio}
        self.book[und] = st
        self.log.append({"bar": ctx["bar"], "event": "open", "und": und, "kind": kind,
                         "n": abs(st_legs[0]["qty"]), "ratio": round(ratio, 2), "ok": ok})
        if not ok:
            self._close(broker, und, st, ctx, "partial_fill")

    def _manage(self, broker, und, st, S, ctx):
        cfg = self.cfg
        if st.get("close_failed"):     # a sale timed out: finish it, whatever the price does now
            self._close(broker, und, st, ctx, "retry")
            return
        mk = self._mark(broker, st)
        if mk is None:
            return
        value, _ = mk
        pnl = value - st["entry"]
        reason = None
        if st["T"] * self._clock(ctx["minutes_per_bar"])[1] < cfg["vol_min_T_minutes"]:
            reason = "expiry"
        elif st["kind"] == "condor":
            credit = -st["entry"]
            if pnl >= cfg["vol_take_profit"] * credit:
                reason = "take_profit"
            elif -pnl >= cfg["vol_stop_frac"] * st["risk"]:
                reason = "stop"
            elif ctx["vol_mult"] < 0.3:
                reason = "stress"
        else:
            if pnl >= 0.6 * st["entry"]:
                reason = "take_profit"
            elif -pnl >= 0.5 * st["entry"]:
                reason = "stop"
        if reason:
            self._close(broker, und, st, ctx, reason, pnl)

    def _close(self, broker, und, st, ctx, reason, pnl=None):
        """Close every leg. A leg the server plainly rejects (e.g. halted_underlying) stays in the book
        and is retried, so it is never left unmanaged and unhedged. A sale that times out or errors is kept
        and retried too: the server refuses to sell options we don't hold, and sync() forgets the leg if the
        first order did fill. Not retried: rejected legs of a partial open, and failed buy-backs of shorts."""
        retry, failed = [], False
        for l in sorted(st["legs"], key=lambda l: l["qty"]):  # buy back shorts first
            r = broker.order(l["sym"], "sell" if l["qty"] > 0 else "buy", abs(l["qty"]))
            ctx["orders"].append({"sym": l["sym"], "qty": -l["qty"], "resp": r})
            rejected = isinstance(r, dict) and str(r.get("status", "")).lower() == "rejected"
            if rejected and reason != "partial_fill":
                retry.append(l)
            elif not rejected and not order_ok(r) and l["qty"] > 0:
                retry.append(l)
                failed = True
        if retry:
            st["legs"] = retry
            st["close_failed"] = failed or st.get("close_failed", False)
            if not st.get("close_rejected"):
                st["close_rejected"] = True
                self.log.append({"bar": ctx["bar"], "event": "close_rejected", "und": und,
                                 "reason": reason, "why": r.get("reason") if isinstance(r, dict) else None})
            return
        self.book.pop(und, None)
        self.log.append({"bar": ctx["bar"], "event": "close", "und": und, "reason": reason,
                         "pnl": None if pnl is None else round(pnl, 2)})

    def _warn(self, text):
        print(f"{time.strftime('%H:%M:%S', time.gmtime())} WARNING: {text}", flush=True)
        self.alerts.append((time.time(), text))

    def sync(self, positions, ctx, ticks=3, broker=None):
        """Compare the book with the account (the server can roll back confirmed fills when it crashes).
        After `ticks` mismatches in a row: forget options that are gone, so they are no longer hedged, and
        sell options held but not in the book (only warn if broker is None). Symbols or underlyings in
        manual_symbols are left alone."""
        held = {s: p.get("qty", 0.0) for s, p in positions.items() if is_option(s)}
        for und, st in list(self.book.items()):
            have = []
            for l in st["legs"]:
                h = held.get(l["sym"], 0.0)
                have.append(math.copysign(min(abs(h), abs(l["qty"])), l["qty"]) if h * l["qty"] > 0 else 0.0)
            if all(abs(h - l["qty"]) < 1e-6 for h, l in zip(have, st["legs"])):
                self.missing.pop(und, None)
                continue
            self.missing[und] = self.missing.get(und, 0) + 1
            if self.missing[und] < ticks:
                continue
            del self.missing[und]
            frac = sum(map(abs, have)) / sum(abs(l["qty"]) for l in st["legs"])
            st["legs"] = [dict(l, qty=h) for l, h in zip(st["legs"], have) if h]
            st["entry"], st["risk"] = st["entry"] * frac, st["risk"] * frac
            if not st["legs"]:
                self.book.pop(und)
            self.log.append({"bar": ctx["bar"], "event": "book_fixed", "und": und, "kept": round(frac, 4)})
            self._warn(f"the account holds {frac:.0%} of the {und} {st['kind']} in the bot's book. Book corrected.")
        known = {l["sym"] for st in self.book.values() for l in st["legs"]}
        self.unmanaged = {s: self.unmanaged.get(s, 0) + 1 for s in held if s not in known}
        manual = set(self.cfg.get("manual_symbols", []))
        for s, n in list(self.unmanaged.items()):
            sell = broker is not None and held[s] > 0 and s not in manual and parse_option(s)[0] not in manual
            if n < ticks or (not sell and n > ticks) or (sell and (n - ticks) % 6):
                continue
            what = "not managed or hedged by the bot"
            if sell:
                r = broker.order(s, "sell", held[s])
                ctx["orders"].append({"sym": s, "qty": -held[s], "resp": r})
                what += ". Sold it" if order_ok(r) else f". Sale failed, will retry: {str(r)[:120]}"
            self.log.append({"bar": ctx["bar"], "event": "unmanaged_option", "sym": s, "qty": held[s], "sold": sell})
            self._warn(f"{s} x{held[s]:g} is in the account but {what}.")

    def flatten(self, broker, ctx):
        for und, st in list(self.book.items()):
            self._close(broker, und, st, ctx, "flatten")


# ---------------------------------------------------------------------------------------------
# Engine: regime, risk, execution
# ---------------------------------------------------------------------------------------------

class Engine:
    def __init__(self, broker, cfg=None, sleeves=None):
        self.cfg = dict(CONFIG if cfg is None else cfg)
        self.broker = broker
        self.ms = MarketState(self.cfg["history_bars"])
        self.sleeves = sleeves or {"trend": TrendSleeve(self.cfg), "mr": MeanReversionSleeve(self.cfg),
                                   "jump": JumpSleeve(self.cfg), "vol": VolSleeve(self.cfg)}
        self.bar = 0
        self.peak = None
        self.kill_until = -1
        self.blacklist = {}
        self.equity_curve = []
        self.last_targets = {}
        self.diag = {}
        self.spread_base = {}
        self.held_mult = {}
        self.trading = True             # False = keep recording the tape, place no orders
        self.sleeve_pnl = defaultdict(float)  # paper PnL per sleeve, before costs
        self._attr_prev, self._attr_px = {}, {}
        self.episode = None
        self.equity0 = None
        self.equity = None              # set by reconcile() and by every tick

    @property
    def mpb(self):
        return self.cfg["minutes_per_bar"]

    @property
    def bpy(self):
        return MINUTES_PER_YEAR / self.mpb

    def wall_time(self):
        """Broker time as epoch seconds (the replay broker returns pandas timestamps)."""
        now = self.broker.now()
        return now.timestamp() if hasattr(now, "timestamp") else float(now)

    # --- regime -------------------------------------------------------------------------------
    def stress_level(self):
        ms, cfg = self.ms, self.cfg
        syms = [s for s in ms.mid if s in ASSET_CLASS and s not in NON_TRADEABLE]
        if not syms or ms.n < 20:
            return 0.0, {}
        # spread vs its own slow baseline
        ratios = []
        for s in syms:
            sp = ms.spread(s)
            if not np.isfinite(sp) or sp <= 0:
                continue
            b = self.spread_base.get(s, sp)
            ratios.append(sp / b if b > 0 else 1.0)
            if sp < 3 * b:  # don't let a stress episode drag the baseline up quickly
                self.spread_base[s] = 0.995 * b + 0.005 * sp
        spread_ratio = float(np.median(ratios)) if ratios else 1.0
        n_short = max(6, int(30 / self.mpb))
        n_long = max(60, int(1950 / self.mpb))
        vol_ratio = 1.0
        k = ms.bars_since_gap()  # a reopen gap is not stress: keep it out of the short windows
        if ms.length("SPY") > n_short + 10 and k >= 3:
            rs, rl = ms.logrets("SPY", n_short), ms.logrets("SPY", n_long)
            if k < n_short:
                rs = rs[-k:]
            if np.std(rl) > 0:
                vol_ratio = float(np.std(rs) / np.std(rl))
        vix_z = 0.0
        if ms.length("VIXX") > 30:
            v = ms.prices("VIXX", n_long)
            if np.std(v) > 0:
                vix_z = float((v[-1] - v.mean()) / np.std(v))
        halted = np.mean([ms.halted(s, cfg["stale_bars"]) for s in syms])
        corr_rise = 0.0
        n_cs = max(30, int(30 / self.mpb))        # >= 30 samples: fewer give noise, not signal
        n_cl = max(4 * n_cs, int(390 / self.mpb))  # one-day baseline
        basket = [s for s in cfg["corr_basket"] if ms.length(s) > 2 * n_cs]
        if len(basket) >= 4:
            m = min(n_cl, min(ms.length(s) for s in basket) - 1)
            R = np.column_stack([ms.logrets(s, m) for s in basket])

            def avg_corr(X):
                sd = X.std(axis=0)
                X = X[:, sd > 0]
                if X.shape[1] < 3:
                    return None
                C = np.corrcoef(X, rowvar=False)
                return float(np.abs(C[np.triu_indices_from(C, 1)]).mean())
            Rs = R[-min(n_cs, k):] if k < n_cs else R[-n_cs:]
            c_short = avg_corr(Rs) if len(Rs) >= 10 else None
            c_long = avg_corr(R)
            if c_short is not None and c_long is not None:
                corr_rise = c_short - c_long
        comps = {
            "spread": lin(spread_ratio, cfg["stress_spread_ratio"]),
            "vol": lin(vol_ratio, cfg["stress_vol_ratio"]),
            "vix": lin(vix_z, cfg["stress_vix_z"]),
            "halt": lin(halted, cfg["stress_halt_frac"]),
            "corr": lin(corr_rise, cfg["stress_corr_rise"]),
        }
        lvl = max(comps.values())
        info = {"spread_ratio": round(spread_ratio, 2), "vol_ratio": round(vol_ratio, 2),
                "vix_z": round(vix_z, 2), "halted_frac": round(float(halted), 2),
                "corr_rise": round(corr_rise, 2), "stress": round(lvl, 2)}
        return lvl, info

    def dd_mult(self, equity):
        cfg = self.cfg
        self.peak = equity if self.peak is None else max(self.peak, equity)
        dd = 1 - equity / self.peak
        if dd >= cfg["dd_kill"]:
            self.kill_until = self.bar + int(cfg["kill_cooldown_minutes"] / self.mpb)
            self.peak = equity  # restart the ladder after the cooldown
            return 0.0, dd
        if self.bar < self.kill_until:
            return 0.0, dd
        if dd <= cfg["dd_soft"]:
            return 1.0, dd
        f = min(1.0, (dd - cfg["dd_soft"]) / (cfg["dd_hard"] - cfg["dd_soft"]))
        return 1.0 - f * (1.0 - cfg["dd_floor_mult"]), dd

    # --- portfolio construction ---------------------------------------------------------------
    def vol_scale(self, targets):
        """Scale the combined book to the target vol using recent realised covariance."""
        syms = [s for s, v in targets.items() if abs(v) > 0 and self.ms.length(s) > 30]
        if not syms:
            return 1.0, 0.0
        n = min(int(self.cfg["vol_est_minutes"] / self.mpb), min(self.ms.length(s) for s in syms) - 1)
        R = np.column_stack([self.ms.logrets(s, n) for s in syms])
        w = np.array([targets[s] for s in syms])
        var = float(w @ np.cov(R, rowvar=False, bias=True).reshape(len(syms), len(syms)) @ w)
        est = math.sqrt(max(var, 0.0) * self.bpy) / max(self.equity, 1.0)
        if est <= 0:
            return 1.0, 0.0
        return min(2.0, self.cfg["target_vol_ann"] / est), est

    def caps(self, targets):
        cfg, eq = self.cfg, self.equity
        out = {}
        for s, v in targets.items():
            if not cfg["allow_short"] and v < 0:
                v = 0.0
            out[s] = float(np.clip(v, -cfg["max_pos_frac"] * eq, cfg["max_pos_frac"] * eq))
        gross = sum(abs(v) for v in out.values())
        if gross > cfg["max_gross"] * eq:
            k = cfg["max_gross"] * eq / gross
            out = {s: v * k for s, v in out.items()}
        net = sum(out.values())
        if abs(net) > cfg["max_net"] * eq:
            # trim the side that is in excess, proportionally
            excess = net - math.copysign(cfg["max_net"] * eq, net)
            side = [s for s, v in out.items() if v * net > 0]
            tot = sum(abs(out[s]) for s in side)
            for s in side:
                out[s] -= excess * abs(out[s]) / tot
        return out

    def session_minutes_left(self):
        """Minutes to today's US equity close (wall clock, New York), or None if unknown/disabled."""
        if not self.cfg.get("vol_flat_at_close"):
            return None
        try:
            import datetime as dt
            now = self.broker.now()
            if hasattr(now, "tz_convert"):          # replay: pandas Timestamp
                t = now.tz_convert("America/New_York").to_pydatetime()
            else:                                    # live: epoch seconds
                from zoneinfo import ZoneInfo
                t = dt.datetime.fromtimestamp(float(now), ZoneInfo("America/New_York"))
            h, m = map(int, self.cfg["session_close_et"].split(":"))
            return (t.replace(hour=h, minute=m, second=0, microsecond=0) - t).total_seconds() / 60
        except Exception:
            return None

    def _hold_mult(self, k, raw):
        h = self.held_mult.get(k)
        if raw <= 1e-6:
            h = 0.0
        elif h is None or h == 0.0 or raw < h * self.cfg["mult_cut"] or raw > h * self.cfg["mult_raise"]:
            h = raw
        self.held_mult[k] = h
        return h

    # --- execution ----------------------------------------------------------------------------
    def tradeable(self, sym, reducing):
        if sym in NON_TRADEABLE or self.blacklist.get(sym, -1) > self.bar:
            return False
        if self.ms.halted(sym, self.cfg["stale_bars"]):
            return False
        lim = self.cfg["max_spread_bps_exit"] if reducing else self.cfg["max_spread_bps"]
        return self.ms.spread(sym) <= lim

    def round_qty(self, sym, qty):
        if ASSET_CLASS.get(sym) == "fx":
            return float(int(qty / self.cfg["fx_lot"]) * self.cfg["fx_lot"])
        if self.cfg["integer_shares"]:
            return float(int(qty))
        return round(qty, 4)

    def execute(self, targets, positions, ctx, no_slice=False):
        cfg = self.cfg
        orders = []
        cap = max(cfg["max_order_usd"], cfg["max_order_frac"] * (getattr(self, "equity", None) or 0.0))
        manual = set(cfg.get("manual_symbols", []))
        for s in set(targets) | {s for s in positions if not is_option(s)}:
            if s in manual:
                continue
            px = self.ms.last(s)
            if px is None or px <= 0:
                continue
            cur_q = positions.get(s, {}).get("qty", 0.0)
            cur, tgt = cur_q * px, targets.get(s, 0.0)
            diff = tgt - cur
            reducing = abs(tgt) < abs(cur) and tgt * cur >= 0
            full_exit = tgt == 0 and cur != 0
            if not full_exit and (abs(diff) < cfg["min_trade_usd"]
                                  or abs(diff) < cfg["rebalance_band"] * abs(tgt)):
                continue
            if not self.tradeable(s, reducing or full_exit):
                continue
            diff = float(np.clip(diff, -cap, cap))
            if full_exit and (no_slice or abs(cur) <= cap):
                qty = -cur_q  # close the whole position in one order
            else:
                qty = self.round_qty(s, diff / px)
            if qty == 0:
                continue
            orders.append((0 if (reducing or full_exit) else 1, s, qty))
        orders = sorted(orders)  # risk-reducing orders first
        if not no_slice and ctx.get("slow"):
            # option hedges before anything else, and only a few jump-trade orders per tick
            slow = [o for o in orders if o[1] in ctx["slow"]]
            rest = [o for o in orders if o[1] not in ctx["slow"]]
            orders = sorted(rest, key=lambda o: (o[1] not in ctx["hedged"], o)) + slow[:cfg["jump_orders_per_tick"]]
        for _, s, qty in orders:
            r = self.broker.order(s, "buy" if qty > 0 else "sell", abs(qty))
            ok = order_ok(r)
            ctx["orders"].append({"sym": s, "qty": qty, "ok": ok, "resp": r if not ok else None})
            if not ok:
                self.blacklist[s] = self.bar + cfg["reject_blacklist_bars"]

    def flatten_all(self, ctx):
        self.sleeves["vol"].flatten(self.broker, ctx) if "vol" in self.sleeves else None
        # unsliced, and repeated in case a fill was partial or a symbol was briefly untradeable
        for _ in range(3):
            pos = {s: p for s, p in self.broker.account().get("positions", {}).items()
                   if abs(p.get("qty", 0)) > 0 and not is_option(s)
                   and s not in self.cfg.get("manual_symbols", [])}
            if not pos:
                break
            self.execute({}, pos, ctx, no_slice=True)

    # --- main tick ----------------------------------------------------------------------------
    def step(self):
        cfg = self.cfg
        tape = self.broker.tape()
        self.ms.update(tape)
        self.bar += 1
        acct = self.broker.account()
        self.equity = float(acct["equity"])
        positions = {s: p for s, p in acct.get("positions", {}).items() if abs(p.get("qty", 0)) > 0}
        ctx = {"bar": self.bar, "equity": self.equity, "bars_per_year": self.bpy,
               "minutes_per_bar": self.mpb, "orders": [], "warmup": cfg["warmup_bars"],
               "session_min_left": self.session_minutes_left()}

        if "vol" in self.sleeves:
            self.sleeves["vol"].sync(positions, ctx, broker=self.broker if self.trading and self.ms.market_open else None)
        if self.equity0 is None:
            self.equity0 = self.equity
        self._attribute()
        stress, sinfo = self.stress_level()
        ddm, dd = self.dd_mult(self.equity)
        self.equity_curve.append((self.bar, self.equity))
        self._track_episode(stress, sinfo)

        if not self.ms.market_open:
            # The replay can be in a historical "night" when the real session ends: run the
            # end-of-session option close anyway (orders fill at the frozen quotes).
            left = ctx["session_min_left"]
            vol = self.sleeves.get("vol")
            if (vol is not None and vol.book and left is not None
                    and left <= cfg["vol_flat_before_close_min"]):
                for und, st in list(vol.book.items()):
                    vol._close(self.broker, und, st, ctx, "session_close")
                self.execute(getattr(self, "last_linear", {}), positions, ctx, no_slice=True)
                self._orders = ctx["orders"]
            self.diag = {"bar": self.bar, "equity": round(self.equity, 2), "dd": round(dd, 4),
                         "state": "market_closed"}
            return self.diag

        if "jump" in self.sleeves:
            self.sleeves["jump"].update(self.ms, self.wall_time())
        if not self.trading:
            self._attr_prev = {}
            self.diag = {"bar": self.bar, "equity": round(self.equity, 2), "dd": round(dd, 4),
                         "state": "paused", **sinfo}
            return self.diag

        if ddm == 0.0:
            if positions:
                self.flatten_all(ctx)
            self.diag = {"bar": self.bar, "equity": self.equity, "dd": dd, "state": "killed", **sinfo}
            return self.diag

        sens, w = cfg["stress_sensitivity"], cfg["sleeve_weights"]
        raw = {k: w.get(k, 0) * ddm * (1 - sens.get(k, 0.5) * stress) for k in self.sleeves}

        sleeve_out = {}
        if self.bar >= cfg["warmup_bars"]:
            for k in ("trend", "mr"):
                if k in self.sleeves:
                    sleeve_out[k] = self.sleeves[k].targets(self.ms, ctx)
        jump_on = "jump" in self.sleeves and w.get("jump", 0) > 0
        if "jump" in self.sleeves:          # also when off, to keep its on-paper record
            t = self.sleeves["jump"].targets(self.ms, ctx)
            if jump_on and self.bar >= cfg["warmup_bars"]:
                sleeve_out["jump"] = t
        # book-level vol scale, measured on the weight-only book (no regime/drawdown multipliers)
        unscaled = defaultdict(float)
        for k, t in sleeve_out.items():
            if k == "jump":                 # sized directly as a share of equity
                continue
            for s, v in t.items():
                unscaled[s] += v * w.get(k, 0)
        vs, est = self.vol_scale(unscaled)
        for k in ("trend", "mr"):
            if k in raw:
                raw[k] *= vs
        mults = {k: self._hold_mult(k, v) for k, v in raw.items()}
        ctx["vol_mult"] = mults.get("vol", 0.0)

        combined = defaultdict(float)
        for k, t in sleeve_out.items():
            for s, v in t.items():
                combined[s] += v * mults[k]
        hedge = {}
        if "vol" in self.sleeves:
            hedge = self.sleeves["vol"].step(self.ms, ctx, self.broker)

        targets = self.caps(dict(combined))
        # the book without option hedges; jump trades are left out too, so they close with the session
        self.last_linear = {s: v for s, v in targets.items() if s not in sleeve_out.get("jump", {})}
        for s, v in hedge.items():  # option hedges are exempt from vol scaling
            targets[s] = targets.get(s, 0.0) + v
        self.last_targets = targets
        if jump_on or getattr(self, "_jump_was_on", False):
            ctx["hedged"], ctx["slow"] = set(hedge), set(cfg["jump_names"]) - set(hedge)
            self._jump_was_on = jump_on or any(s in ctx["slow"] for s in positions)
        self.execute(targets, positions, ctx)

        # remember each sleeve's share of the book for next tick's attribution
        self._attr_prev = {}
        for k, t in sleeve_out.items():
            self._attr_prev[k] = {}
            for s, v in t.items():
                c = combined.get(s, 0.0)
                f = targets.get(s, 0.0) / c if c else 0.0
                self._attr_prev[k][s] = v * mults[k] * f if s not in hedge else v * mults[k]
        if hedge:
            self._attr_prev["vol_hedge"] = dict(hedge)
        self._attr_px = {s: self.ms.last(s) for t in self._attr_prev.values() for s in t}

        self.diag = {"bar": self.bar, "equity": round(self.equity, 2), "dd": round(dd, 4),
                     "dd_mult": round(ddm, 2), "vol_scale": round(vs, 2), "est_vol": round(est, 4),
                     "mults": {k: round(v, 2) for k, v in mults.items()},
                     "gross": round(sum(abs(v) for v in targets.values()) / self.equity, 3),
                     "n_orders": len(ctx["orders"]), "vol_book": list(self.sleeves["vol"].book) if "vol" in self.sleeves else [],
                     **sinfo}
        self._orders = ctx["orders"]
        return self.diag

    # --- attribution and stress episodes (what made / lost money, and during which events) -----
    def _attribute(self):
        for k, t in self._attr_prev.items():
            for s, v in t.items():
                p0, p1 = self._attr_px.get(s), self.ms.last(s)
                if p0 and p1:
                    self.sleeve_pnl[k] += v * (p1 / p0 - 1)

    def pnl_breakdown(self):
        """Approximate PnL by sleeve. 'other' = costs, open-option MTM, manual trades."""
        out = {k: round(v, 2) for k, v in self.sleeve_pnl.items()}
        if "vol" in self.sleeves:
            out["vol_options_closed"] = round(sum(e.get("pnl") or 0 for e in self.sleeves["vol"].log
                                                  if e["event"] == "close"), 2)
        total = (self.equity - self.equity0) if self.equity0 and self.equity else 0.0
        out["total"] = round(total, 2)
        out["other"] = round(total - sum(v for k, v in out.items() if k != "total"), 2)
        return {k: float(v) for k, v in out.items()}

    def _track_episode(self, stress, sinfo):
        cfg = self.cfg
        if self.episode is None and stress >= cfg["episode_start"]:
            self.episode = {"start_bar": self.bar, "start_time": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "equity0": self.equity, "pnl0": self.pnl_breakdown(), "max_stress": stress,
                            "peak_info": sinfo}
        elif self.episode is not None:
            if stress > self.episode["max_stress"]:
                self.episode["max_stress"], self.episode["peak_info"] = stress, sinfo
            if stress < cfg["episode_end"]:
                ep, self.episode = self.episode, None
                p1 = self.pnl_breakdown()
                rec = {"start": ep["start_time"], "end": time.strftime("%Y-%m-%d %H:%M:%S"),
                       "bars": self.bar - ep["start_bar"], "max_stress": round(ep["max_stress"], 2),
                       "trigger": {k: v for k, v in ep["peak_info"].items() if k != "stress"},
                       "equity_change": round(self.equity - ep["equity0"], 2),
                       "by_sleeve": {k: round(p1.get(k, 0) - ep["pnl0"].get(k, 0), 2) for k in p1}}
                try:
                    with open(cfg["events_file"], "a") as f:
                        f.write(json.dumps(rec) + "\n")
                except OSError:
                    pass
                if cfg.get("verbose"):
                    print("STRESS EPISODE ENDED:", json.dumps(rec))

    # --- persistence (survive a Colab restart without losing the recorded history) ------------
    def save_state(self, path=None):
        path = path or self.cfg["state_file"]
        st = {"mid": {k: list(v) for k, v in self.ms.mid.items()},
              "spread": {k: list(v) for k, v in self.ms.spread_bps.items()},
              "peak": self.peak, "spread_base": self.spread_base,
              "equity0": self.equity0, "sleeve_pnl": dict(self.sleeve_pnl),
              "mr_pos": self.sleeves["mr"].pos if "mr" in self.sleeves else {},
              "vol_book": self.sleeves["vol"].book if "vol" in self.sleeves else {},
              "vol_log": self.sleeves["vol"].log if "vol" in self.sleeves else [],
              "jump": self.sleeves["jump"].state() if "jump" in self.sleeves else None,
              "equity": getattr(self, "equity", None)}
        with open(path + ".tmp", "wb") as f:  # never leave a half-written state file behind
            pickle.dump(st, f)
        os.replace(path + ".tmp", path)

    def load_state(self, path=None):
        path = path or self.cfg["state_file"]
        if not os.path.exists(path):
            return False
        with open(path, "rb") as f:
            st = pickle.load(f)
        for k, v in st["mid"].items():
            self.ms.mid[k].extend(v)
        for k, v in st["spread"].items():
            self.ms.spread_bps[k].extend(v)
        self.ms.n = max((len(v) for v in st["mid"].values()), default=0)
        self.peak, self.spread_base = st["peak"], st["spread_base"]
        self.equity0 = st.get("equity0")
        self.sleeve_pnl.update(st.get("sleeve_pnl", {}))
        if "mr" in self.sleeves:
            self.sleeves["mr"].pos = {}  # bar indices restart; let positions re-establish
        if "vol" in self.sleeves:
            self.sleeves["vol"].book = st.get("vol_book", {})
            self.sleeves["vol"].log = list(st.get("vol_log", []))
            for b in self.sleeves["vol"].book.values():
                b["bar0"] = 0  # time estimate re-derived from T at restart
                b["T0"] = b["T"]
        if "jump" in self.sleeves:
            self.sleeves["jump"].restore(st.get("jump"), self.wall_time())
        self.saved_equity = st.get("equity")
        return True

    def reconcile(self):
        """Make the saved option book match what the account really holds. Returns messages.
        Places no orders: leftover hedges are unwound by the normal loop."""
        acct = self.broker.account()
        eq = self.equity = float(acct["equity"])
        held = {s: p for s, p in acct.get("positions", {}).items() if abs(p.get("qty", 0)) > 0}
        msgs = []
        vol = self.sleeves.get("vol")
        if vol is not None:
            for und, b in list(vol.book.items()):
                if any(abs(held.get(l["sym"], {}).get("qty", 0) - l["qty"]) > 1e-6 for l in b["legs"]):
                    vol.book.pop(und)
                    msgs.append(f"dropped saved {und} {b['kind']}: the account doesn't hold it")
                else:
                    msgs.append(f"kept {und} {b['kind']} x{abs(b['legs'][0]['qty']):g}")
            known = {l["sym"] for b in vol.book.values() for l in b["legs"]}
            loose = {s for s in held if is_option(s) and s not in known}
            for c in sorted(loose):
                und, exp, cp, k = parse_option(c)
                put = c.replace(f"_{exp}_C_", f"_{exp}_P_")
                if (cp != "C" or put not in loose or und in vol.book
                        or und not in self.cfg["vol_underlyings"]
                        or held[c]["qty"] <= 0 or held[c]["qty"] != held[put]["qty"]):
                    continue
                n, q = held[c]["qty"], self.broker.option_quote(c)
                S = self.broker.tape()[und]["mid"]
                T = vol._T(q, S, k, "C", q["iv"], exp, self.broker)
                if not T:
                    continue
                cost = (held[c]["avg_cost"] + held[put]["avg_cost"]) * n * self.cfg["option_multiplier"]
                vol.book[und] = {"kind": "straddle", "entry": cost, "risk": cost, "iv": q["iv"],
                                 "legs": [{"sym": c, "K": k, "cp": "C", "qty": n},
                                          {"sym": put, "K": k, "cp": "P", "qty": n}],
                                 "T0": T, "T": T, "bar0": self.bar, "exp": exp, "ratio": float("nan")}
                loose -= {c, put}
                msgs.append(f"adopted {und} straddle x{n:g} found in the account")
            for s in sorted(loose):
                msgs.append(f"WARNING: {s} x{held[s]['qty']:g} is not managed or hedged. Close it by hand.")
        old = getattr(self, "saved_equity", None)
        if old and not held and abs(eq / old - 1) > 0.005:
            # flat account with a different balance: the organisers reset it
            self.equity0, self.peak = eq, eq
            self.sleeve_pnl.clear()
            if vol is not None:
                vol.log.clear()
            msgs.append(f"account was reset (${old:,.0f} -> ${eq:,.0f}): profit and drawdown restart here")
        self.saved_equity = None
        n_opt = sum(is_option(s) for s in held)
        msgs.append(f"account: ${eq:,.0f} equity, {len(held) - n_opt} stock/FX and {n_opt} option positions")
        return msgs


# ---------------------------------------------------------------------------------------------
# Live loop
# ---------------------------------------------------------------------------------------------

def run_live(eng, max_bars=None, save_every=5, print_every=1):
    """Tick forever (or max_bars). Interrupt with the stop button: the loop exits cleanly."""
    cfg = eng.cfg
    if eng.load_state():
        print(f"Loaded saved history: {eng.ms.n} bars")
    n = 0
    try:
        while max_bars is None or n < max_bars:
            t0 = time.time()
            try:
                d = eng.step()
                if cfg["verbose"] and n % print_every == 0:
                    print(time.strftime("%H:%M:%S"), json.dumps(d, default=str))
                with open(cfg["log_file"], "a") as f:
                    f.write(json.dumps({"t": time.time(), **d,
                                        "orders": getattr(eng, "_orders", [])}, default=str) + "\n")
                if n % save_every == 0:
                    eng.save_state()
            except Exception:
                print("tick failed:\n" + traceback.format_exc(limit=3))
            n += 1
            time.sleep(max(0.0, cfg["bar_seconds"] - (time.time() - t0)))
    except KeyboardInterrupt:
        print("Stopped by user. Positions are left as they are; call eng.flatten_all({'orders': []}) to exit.")
    finally:
        eng.save_state()


# ---------------------------------------------------------------------------------------------
# Background runner: the engine ticks in a thread, the notebook stays free for monitoring
# ---------------------------------------------------------------------------------------------

import threading


class Runner:
    """
        runner = Runner(eng); runner.start()
        runner.status()                 # equity, drawdown, stress, sleeve PnL, positions, errors
        runner.pause() / runner.resume()   # pause = keep recording prices, place no orders
        runner.set_weight("mr", 0.5)    # change a sleeve's weight on the fly (0 = switch off)
        runner.flatten()                # pause and close everything the engine trades
        runner.stop()
    Manual trades: add the symbol to eng.cfg["manual_symbols"] first, or the engine will trade
    it back to its own target.
    """

    def __init__(self, eng, save_every=5, heartbeat_url=None, heartbeat_token=None, heartbeat_every=5):
        """heartbeat_url: your watchdog (watchdog.py), e.g. "http://<server-ip>:8787/hb".
        Every heartbeat_every ticks a small status JSON is POSTed there; if they stop arriving,
        the watchdog alerts you. Failures to send never affect trading."""
        self.eng, self.save_every = eng, save_every
        self.hb_url, self.hb_token, self.hb_every = heartbeat_url, heartbeat_token, heartbeat_every
        self.lock = threading.RLock()
        self._stop = threading.Event()
        self.thread = None
        self.ticks, self.errors, self.last_error, self.last_tick = 0, 0, None, None
        self.warnings = deque(maxlen=8)     # sent with every heartbeat, so a lost one is sent again

    def warn(self, text):
        """Print a warning and send it to the phone through the watchdog."""
        print(f"{time.strftime('%H:%M:%S', time.gmtime())} WARNING: {text}", flush=True)
        self.warnings.append((time.time(), text))
        if self.hb_url:
            self.heartbeat()

    def _forward_alerts(self):
        """Queue the option sleeve's new warnings. True if there were any."""
        alerts = getattr(self.eng.sleeves.get("vol"), "alerts", None)
        if not alerts:
            return False
        self.warnings.extend(alerts)
        alerts.clear()
        return True

    def start(self):
        if self.thread and self.thread.is_alive():
            print("already running")
            return
        if self.eng.ms.n == 0:
            try:
                if self.eng.load_state():
                    print(f"  history   {self.eng.ms.n} saved ticks loaded")
                else:
                    print("  history   none saved, warming up for about 2 minutes")
            except Exception as e:
                print(f"  history   saved file unreadable ({e!r}), starting fresh")
        for m in self.eng.reconcile():
            print("  positions", m)
        self._stop.clear()
        self.thread = threading.Thread(target=self._loop, daemon=True, name="qtc-engine")
        self.thread.start()
        print("  engine    running in the background")

    def _loop(self):
        eng, cfg = self.eng, self.eng.cfg
        while not self._stop.is_set():
            t0 = time.time()
            try:
                with self.lock:
                    d = eng.step()
                    orders = getattr(eng, "_orders", [])
                with open(cfg["log_file"], "a") as f:
                    f.write(json.dumps({"t": t0, **d, "pnl": eng.pnl_breakdown(), "orders": orders},
                                       default=str) + "\n")
                self.ticks += 1
                self.last_tick = time.time()
                if (self._forward_alerts() or self.ticks % self.hb_every == 0) and self.hb_url:
                    self.heartbeat()
                if self.ticks % self.save_every == 0:
                    with self.lock:
                        eng.save_state()
            except Exception:
                self.errors += 1
                self.last_error = (time.strftime("%H:%M:%S"), traceback.format_exc(limit=3))
            self._stop.wait(max(0.0, cfg["bar_seconds"] - (time.time() - t0)))
        with self.lock:
            eng.save_state()

    def heartbeat_payload(self):
        eng = self.eng
        d = eng.diag or {}
        return {"sent": time.time(), "ticks": self.ticks, "errors": self.errors,
                "last_error": self.last_error[1][-400:] if self.last_error else None,
                "trading": eng.trading, "equity": d.get("equity"), "dd": d.get("dd"),
                "stress": d.get("stress"), "state": d.get("state", "running"),
                "mults": d.get("mults"), "pnl": eng.pnl_breakdown(),
                "episode": bool(eng.episode), "warnings": [list(w) for w in self.warnings],
                "option_book": {u: st["kind"] for u, st in eng.sleeves["vol"].book.items()}
                if "vol" in eng.sleeves else {}}

    def heartbeat(self):
        """POST status to the watchdog in a side thread (3 s timeout, errors ignored)."""
        import urllib.request
        body = json.dumps(self.heartbeat_payload(), default=str).encode()
        req = urllib.request.Request(self.hb_url, data=body, method="POST",
                                     headers={"Content-Type": "application/json",
                                              "X-Token": self.hb_token or ""})

        def send():
            try:
                urllib.request.urlopen(req, timeout=3).read()
            except Exception:
                pass
        threading.Thread(target=send, daemon=True).start()

    def pause(self):
        self.eng.trading = False
        print("paused: still recording prices, no orders (option hedges stop too)")

    def resume(self):
        self.eng.trading = True
        print("resumed")

    def set_weight(self, sleeve, w):
        with self.lock:
            self.eng.cfg["sleeve_weights"] = dict(self.eng.cfg["sleeve_weights"], **{sleeve: w})
        print("weights:", self.eng.cfg["sleeve_weights"])

    def jump(self, size=None):
        """Jump trade: runner.jump(0.25) = on at 25% of equity, runner.jump(0) = off (closes its trades),
        runner.jump() = show it."""
        sl = self.eng.sleeves["jump"]
        if size is not None:
            if not 0 <= size <= 0.5:
                raise ValueError("size is a share of equity between 0 and 0.5, e.g. 0.25")
            with self.lock:
                if size > 0 and sl.stopped:
                    print(f"it had stopped itself: {sl.stopped}. Starting it again.")
                    sl.stopped, sl.peak = None, sl.pnl
                self.eng.cfg["sleeve_weights"] = dict(self.eng.cfg["sleeve_weights"], jump=float(size))
        print(self._jump_text())

    def _jump_text(self):
        eng = self.eng
        sl, w = eng.sleeves["jump"], eng.cfg["sleeve_weights"].get("jump", 0)
        out = [f"  JUMP TRADE: {'ON at ' + format(w, '.0%') + ' of equity' if w else 'OFF (results below are on paper)'}"]
        if sl.stopped:
            out.append(f"  stopped for the day: {sl.stopped}")
        elif sl.level is None:
            out.append("  learning the calm level" if sl.after_jump else "  waiting for a calm spell or a jump")
        else:
            lo = [s for s, v in sl.pos.items() if v > 0]
            sh = [s for s, v in sl.pos.items() if v < 0]
            out.append(f"  long {', '.join(lo) or 'none'} | short {', '.join(sh) or 'none'}")
        size = w or 0.25
        for t, j, c, n in sl.jumps[-4:]:
            out.append(f"  {time.strftime('%H:%M', time.gmtime(t))} jump: {n} positions, {c * size:+.2%} of equity"
                       + ("" if w else " if on at 25%"))
        return "\n".join(out)

    def flatten(self):
        self.pause()
        with self.lock:
            ctx = {"orders": [], "bar": self.eng.bar}
            self.eng.flatten_all(ctx)
        print(f"flatten sent {len(ctx['orders'])} orders; engine paused (runner.resume() to restart)")

    def stop(self):
        self._stop.set()
        if self.thread:
            self.thread.join(timeout=self.eng.cfg["bar_seconds"] + 30)
        print("stopped; positions left as they are")

    def _money(self, x):
        return f"{'-' if x < 0 else '+'}${abs(x):,.0f}"

    def watch(self, every_min=5):
        """Keep a cell running (Colab counts a running cell as activity, a background thread alone
        may not) and print one line per check. Stop button = stop watching; the engine keeps going."""
        print("UTC     equity        profit     %      drawdown  market   straddles  stress  errors")
        try:
            while True:
                alive = bool(self.thread and self.thread.is_alive())
                d, p = self.eng.diag or {}, self.eng.pnl_breakdown()
                if d:
                    eq, n = d["equity"], len(self.eng.sleeves["vol"].book) if "vol" in self.eng.sleeves else 0
                    pct = p["total"] / (eq - p["total"]) if eq != p["total"] else 0.0
                    mk = {"market_closed": "closed", "paused": "PAUSED", "killed": "KILLED"}.get(d.get("state"), "open")
                    print(f"{time.strftime('%H:%M', time.gmtime())}  ${eq:>11,.0f}  {self._money(p['total']):>10}  "
                          f"{pct:>+6.1%}  {d['dd']:>7.2%}   {mk:<7}  {n:>5}      {d.get('stress') or 0:>5.2f}  "
                          f"{self.errors:>5}", flush=True)
                if not alive:
                    print(">>> BOT IS NOT RUNNING. Run: runner.start()", flush=True)
                time.sleep(60 * every_min if d else 5)
        except KeyboardInterrupt:
            alive = self.thread and self.thread.is_alive()
            print("Stopped watching." + (" The bot is still running." if alive else ""))

    def status(self):
        eng, d, p, bar = self.eng, self.eng.diag or {}, self.eng.pnl_breakdown(), "-" * 74
        alive = bool(self.thread and self.thread.is_alive())
        state = "NOT RUNNING" if not alive else "PAUSED" if not eng.trading else "RUNNING"
        age = "never" if self.last_tick is None else f"{time.time() - self.last_tick:.0f}s ago"
        print(bar)
        print(f"  QTC BOT: {state:<14} {time.strftime('%a %d %b %H:%M:%S', time.gmtime())} UTC    last tick {age}")
        print(bar)
        if d:
            eq = d["equity"]
            pct = p["total"] / (eq - p["total"]) if eq != p["total"] else 0.0
            print(f"  Equity    ${eq:,.0f}     Profit {self._money(p['total'])} ({pct:+.1%})     Drawdown {d['dd']:.2%}")
            print(f"  Market    {'closed' if d.get('state') == 'market_closed' else 'open':<10}  "
                  f"Stress {d.get('stress') or 0:.2f}     Stock exposure {d.get('gross') or 0:.2f}x     Errors {self.errors}")
        if "vol" in eng.sleeves:
            book = dict(eng.sleeves["vol"].book)
            print(f"\n  STRADDLES ({len(book)} of {len(eng.cfg['vol_underlyings'])}, {eng.cfg['vol_premium_frac']:.1%} of equity each)")
            if book:
                print(f"  {'':<6}{'size':>6}{'strike':>10}{'price':>10}{'expires':>9}{'cost':>11}{'value':>11}{'gain':>11}")
            for und, st in book.items():
                try:
                    val = eng.sleeves["vol"]._mark(eng.broker, st)[0]
                    tail = f"{val:>11,.0f}{self._money(val - st['entry']):>11}"
                except Exception:
                    tail = f"{'n/a':>11}{'n/a':>11}"
                l = st["legs"][0]
                print(f"  {und:<6}{abs(l['qty']):>6g}{l['K']:>10.2f}{eng.ms.last(und) or 0:>10.2f}"
                      f"{parse_option(l['sym'])[1][5:]:>9}{st['entry']:>11,.0f}{tail}")
        names = {"vol_options_closed": "Closed option trades", "vol_hedge": "Option hedging", "trend": "Trend",
                 "mr": "Mean reversion", "jump": "Jump trade", "other": "Open options, costs, slippage", "total": "Total"}
        if "jump" in eng.sleeves:
            print("\n" + self._jump_text())
        print("\n  PROFIT BY SOURCE (estimates, the total is exact)")
        for k, label in names.items():
            if k in p:
                print(f"  {label:<32}{self._money(p[k]):>12}")
        if eng.episode:
            print(f"\n  STRESS EPISODE since {eng.episode['start_time']}, max {eng.episode['max_stress']:.2f}")
        if self.last_error:
            print(f"\n  LAST ERROR at {self.last_error[0]}\n{self.last_error[1]}")
        if not alive:
            print("\n  >>> Run runner.start() to restart the bot")
        print(bar)

    def plot(self, symbols=None, last=None):
        """Equity this session, and recorded prices rebased to 100 (market-open ticks only)."""
        import matplotlib.pyplot as plt
        with self.lock:
            eq = [e for _, e in self.eng.equity_curve]
            px = {s: list(self.eng.ms.mid.get(s, []))[-(last or 0):]
                  for s in (symbols or self.eng.cfg["vol_underlyings"])}
        fig, (a, b) = plt.subplots(2, 1, figsize=(12, 8))
        a.plot(eq[-(last or 0):], color="#1f6f54", lw=1.5)
        a.set_title("Equity since the bot started", loc="left")
        a.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}")
        for s, y in px.items():
            if y:
                b.plot([100 * v / y[0] for v in y], lw=1, label=s)
        b.set_title("Prices, rebased to 100", loc="left")
        b.legend(ncol=6, frameon=False)
        for ax in (a, b):
            ax.grid(alpha=0.25)
            ax.spines[["top", "right"]].set_visible(False)
            ax.set_xlabel("tick (5 s)")
        plt.tight_layout()
        plt.show()


# ---------------------------------------------------------------------------------------------
# One-call start
# ---------------------------------------------------------------------------------------------

def option_clock_speed(broker, unds=("SPY", "QQQ", "AAPL"), secs=40):
    """How fast options age relative to real time, from call/put pairs. Read-only.
    About 1 = priced on the real calendar (our edge). About 60 = priced at replay speed.
    None = could not be measured."""
    def straddle_T(c, p, K):
        c1, p1, c2 = (broker.option_quote(x) for x in (c, p, c))
        if abs(c1["mid"] - c2["mid"]) > 1e-4 * c1["mid"]:
            return None  # spot moved between the reads
        S, px, iv, lo, hi = K + c1["mid"] - p1["mid"], c1["mid"] + p1["mid"], c1["iv"], 1e-7, 20.0
        for _ in range(60):
            m = 0.5 * (lo + hi)
            if bs_price(S, K, m, iv, "C") + bs_price(S, K, m, iv, "P") < px:
                lo = m
            else:
                hi = m
        return broker.now(), lo

    legs, hist = {}, {}
    tape = broker.tape()
    for u in unds:
        try:
            rows = [parse_option(x) + (x,) for x in broker.option_chain(u)]
            exp = min(r[1] for r in rows)
            K = min((r[3] for r in rows if r[1] == exp), key=lambda k: abs(k - tape[u]["mid"]))
            pair = {r[2]: r[4] for r in rows if r[1] == exp and r[3] == K}
            legs[u], hist[u] = (pair["C"], pair["P"], K), []
        except Exception:
            continue
    t0 = time.time()
    while legs and time.time() - t0 < secs:
        for u, l in legs.items():
            try:
                x = straddle_T(*l)
                if x:
                    hist[u].append(x)
            except Exception:
                pass
        time.sleep(0.5)
    sp = [(h[0][1] - h[-1][1]) * 365 * 86400 / (h[-1][0] - h[0][0])
          for h in hist.values() if len(h) >= 3 and h[-1][0] - h[0][0] > 0.4 * secs]
    return float(np.median(sp)) if sp else None


def option_price_ratio(broker, unds=("SPY", "QQQ", "AAPL", "MSFT", "NVDA"), tries=3):
    """Straddle price divided by its real-calendar value, median over names (1 = our edge is there).
    Backup for option_clock_speed: needs two quotes per name, so it works on a slow server. Read-only."""
    import datetime as dt
    out = []
    tape = broker.tape()
    for u in unds:
        got = []
        for _ in range(tries):
            try:
                rows = [parse_option(x) + (x,) for x in broker.option_chain(u)]
                exp = min(r[1] for r in rows)
                K = min((r[3] for r in rows if r[1] == exp), key=lambda k: abs(k - tape[u]["mid"]))
                pair = {r[2]: r[4] for r in rows if r[1] == exp and r[3] == K}
                c, p = broker.option_quote(pair["C"]), broker.option_quote(pair["P"])
                T = (dt.datetime.fromisoformat(exp + "T00:00:00+00:00").timestamp() - broker.now()) / (365 * 86400)
                S = K + c["mid"] - p["mid"]
                fair = bs_price(S, K, T, c["iv"], "C") + bs_price(S, K, T, c["iv"], "P")
                got.append((c["mid"] + p["mid"]) / fair)
            except Exception:
                continue
        if got:
            out.append(float(np.median(got)))
    return float(np.median(out)) if len(out) >= 3 else None


def start_bot(g, token=None, url=None, state_file=None, premium=None,
              close_et=None, check_secs=40, **overrides):
    """Check the server, account and option pricing, then start trading. Use from the notebook:
        runner = start_bot(globals(), token="...")
    token, url: your watchdog, e.g. url="http://<server-ip>:8787/hb". premium: straddle size per name (0.01 = 1%). close_et: session end in New York time, "HH:MM"."""
    if any(t.name == "qtc-engine" and t.is_alive() for t in threading.enumerate()):
        raise RuntimeError("A bot is already running. Run runner.stop() first: two bots would double-trade.")
    if token and ("<" in token or ">" in token):
        raise ValueError("Remove the < > around the token.")
    if token and not url:
        raise ValueError('Give the watchdog address too: url="http://<server-ip>:8787/hb".')
    cfg = dict(CONFIG_LIVE, **overrides)
    for k, v in (("state_file", state_file), ("vol_premium_frac", premium), ("session_close_et", close_et)):
        if v is not None:
            cfg[k] = v
    print("STARTING QTC BOT")
    broker = LiveBroker.from_notebook(g)
    try:
        n = len(broker.tape())
        acct = broker.account()
    except Exception as e:
        raise RuntimeError("Can't reach the server. Check BACKEND in Section 1. If the address is right, the "
                           "server may be closed or its port private (ask the organisers).") from e
    print(f"  server    connected, {n} symbols")
    if any(is_option(s) and p.get("qty") for s, p in acct.get("positions", {}).items()):
        print("  pricing   check skipped: options are open and need hedging now")
    else:
        print(f"  pricing   checking option pricing ({check_secs}s) ...")
        speed = option_clock_speed(broker, secs=check_secs)
        ratio = option_price_ratio(broker) if speed is None else None
        if ratio is not None and 0.8 < ratio < 1.25:
            print(f"  pricing   unchanged (straddles at {ratio:.2f}x their real-calendar value): straddles ON")
        elif speed is not None and speed < 3:
            print(f"  pricing   unchanged (option clock x{speed:.1f}): straddles ON")
        else:
            cfg["vol_underlyings"] = []
            why = (("could not be measured" if ratio is None else f"CHANGED ({ratio:.2f}x calendar value)")
                   if speed is None else f"CHANGED (option clock x{speed:.0f})")
            print(f"  pricing   {why}: straddles OFF, only trend and mean reversion will trade")
    runner = Runner(Engine(broker, cfg), heartbeat_url=url if token else None, heartbeat_token=token,
                    heartbeat_every=20, save_every=24)
    g["runner"], g["eng"] = runner, runner.eng   # set first, so a later error can't leave a bot nobody controls
    runner.start()
    if token:
        try:
            runner.heartbeat()
        except Exception as e:
            print("  watchdog  first heartbeat failed, the next one follows in a few minutes:", repr(e))
    print(f"  sizing    {cfg['vol_premium_frac']:.1%} of equity per straddle")
    left = runner.eng.session_minutes_left()
    when = "" if left is None else f" ({left:.0f} min from now)" if left > 0 else " (already passed today)"
    print(f"  close     options closed 5 min before {cfg['session_close_et']} New York time{when}")
    print("READY. Next: runner.watch()")
    return runner
