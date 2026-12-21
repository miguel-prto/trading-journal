"""Replay study of the bot's settings on the three recorded days (15, 16, 17 Dec).

Full engine, orders fill at the NEXT recorded snapshot, options priced with the server's formula.
Each variant changes one setting from the live baseline. Scored on return, max drawdown and Sharpe
(1-minute returns, scaled to the day). Read-only: no server, no trades.

    python study_settings.py            (all variants, about 10-20 minutes on 4+ cores)
    python study_settings.py --quick    (baseline only, to check it runs)
"""
import json, sys, time
from multiprocessing import Pool
import numpy as np
import qtc_engine as q
from test_jump import Tape

# day, tape file, option expiry that day, New York close used by the live bot that day
DAYS = (("15 Dec", "tape_2026-12-15_from_bot.jsonl", "2026-12-22", "12:00"),
        ("16 Dec", "tape_2026-12-16.jsonl", "2026-12-23", "12:00"),
        ("17 Dec", "tape_2026-12-17.jsonl", "2026-12-24", "14:00"))

BASE = dict(premium=0.01, tp=0.6, sl=0.5, jump=0.25, every=1, dd_soft=0.015)
VARIANTS = {
    "baseline (live)": {},
    "straddles 1.5%": dict(premium=0.015),
    "exit +40%": dict(tp=0.4),
    "exit +80%": dict(tp=0.8),
    "exit +100%": dict(tp=1.0),
    "stop -35%": dict(sl=0.35),
    "stop -70%": dict(sl=0.7),
    "jump 0.35": dict(jump=0.35),
    "ticks 2x slower": dict(every=2),
    "ticks 3x slower": dict(every=3),
    "drawdown ladder from 1%": dict(dd_soft=0.01),
}

def _patch_exits(tp, sl):
    """Straddle exits are fixed at +60% / -50% in the engine; override them for this process only."""
    cls = q.VolSleeve

    def _manage(self, broker, und, st, S, ctx):
        if st["kind"] != "straddle":
            return cls._orig_manage(self, broker, und, st, S, ctx)
        mk = self._mark(broker, st)
        if mk is None:
            return
        pnl = mk[0] - st["entry"]
        reason = None
        if st["T"] * self._clock(ctx["minutes_per_bar"])[1] < self.cfg["vol_min_T_minutes"]:
            reason = "expiry"
        elif pnl >= tp * st["entry"]:
            reason = "take_profit"
        elif -pnl >= sl * st["entry"]:
            reason = "stop"
        if reason:
            self._close(broker, und, st, ctx, reason, pnl)

    if not hasattr(cls, "_orig_manage"):
        cls._orig_manage = cls._manage
    cls._manage = _manage


def score(T, E):
    """Return, max drawdown and Sharpe of 1-minute returns scaled to the length of the day."""
    T, E = np.asarray(T), np.asarray(E)
    mins = np.arange(T[0], T[-1], 60.0)
    e1 = E[np.searchsorted(T, mins, side="right") - 1]
    r = np.diff(np.log(np.append(e1, E[-1])))
    sharpe = r.mean() / r.std() * np.sqrt(len(r)) if r.std() > 0 else 0.0
    return E[-1] / E[0] - 1, (E / np.maximum.accumulate(E) - 1).min(), sharpe


def run(job):
    name, day = job
    v = dict(BASE, **VARIANTS[name])
    _, path, exp, close = next(d for d in DAYS if d[0] == day)
    _patch_exits(v["tp"], v["sl"])
    b = Tape(path, exp, delay=1)
    cfg = dict(q.CONFIG_LIVE, verbose=False, events_file="nul" if sys.platform == "win32" else "/dev/null",
               vol_premium_frac=v["premium"], dd_soft=v["dd_soft"], session_close_et=close,
               sleeve_weights={"trend": 0.0, "mr": 0.25, "vol": 1.0, "jump": v["jump"]})
    e = q.Engine(b, cfg)
    T, E = [], []
    t0 = time.time()
    for b.i in range(0, len(b.R) - 3, v["every"]):
        e.step()
        T.append(b.now()); E.append(e.equity)
    ret, dd, sh = score(T, E)
    opens = sum(1 for x in e.sleeves["vol"].log if x["event"] == "open")
    return dict(variant=name, day=day, ret=ret, dd=dd, sharpe=sh, straddles=opens, orders=len(b.log),
                pnl={k: round(x) for k, x in e.pnl_breakdown().items()}, secs=round(time.time() - t0))


if __name__ == "__main__":
    names = ["baseline (live)"] if "--quick" in sys.argv else list(VARIANTS)
    jobs = [(n, d[0]) for n in names for d in DAYS]
    with Pool() as pool:
        res = pool.map(run, jobs, chunksize=1)
    json.dump(res, open("study_settings_results.json", "w"), indent=1)
    R = {(r["variant"], r["day"]): r for r in res}
    print(f"{'variant':<26}" + "".join(f"{d[0]:>30}" for d in DAYS) + "   wins on all 3 days?")
    print(" " * 26 + "".join(f"{'return':>12}{'max DD':>9}{'Sharpe':>9}" for _ in DAYS))
    for n in names:
        row, better = f"{n:<26}", []
        for d in DAYS:
            r, b0 = R[(n, d[0])], R[("baseline (live)", d[0])]
            row += f"{r['ret']:>+11.1%} {r['dd']:>8.2%} {r['sharpe']:>8.1f}"
            better.append((r["ret"] > b0["ret"], r["dd"] >= b0["dd"], r["sharpe"] > b0["sharpe"]))
        if n != "baseline (live)":
            row += "   " + " ".join("".join("RDS"[i] if w[i] else "." for i in range(3)) for w in better)
            if all(all(w) for w in better):
                row += "  <- better on return, drawdown and Sharpe every day"
        print(row)
    print("\nRDS = beat the baseline that day on Return, Drawdown, Sharpe ('.' = not).")
