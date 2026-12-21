"""Replay a recorded day through the full bot with the simulator's implied volatility changed for a while.
python test_iv_shock.py DAY EXPIRY MULTIPLIER MINUTES   (MINUTES 0 = until the end of the day)"""
import os, sys
import numpy as np
import qtc_engine as q
import test_jump as tj

day, exp, mult, mins = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
BASE = dict(tj.IV)
b = tj.Tape(f"tape_{day}.jsonl", exp, delay=1)
cfg = dict(q.CONFIG_LIVE, verbose=False, events_file=os.devnull,
           sleeve_weights={"trend": 0.0, "mr": 0.25, "vol": 1.0, "jump": 0.25})
e = q.Engine(b, cfg); eq = []; start = None; on = False; marks = []
for b.i in range(len(b.R) - 3):
    t = b.R[b.i][0]
    if start is None and b.i >= len(b.R) // 3 and len(e.sleeves["vol"].book) >= 4:
        start = t
    want = start is not None and mult != 1 and (mins == 0 or t < start + 60 * mins)
    if want != on:
        before = b.equity()
        for k in BASE: tj.IV[k] = BASE[k] * (mult if want else 1)
        marks.append(f"{'on' if want else 'off'} {b.equity() / before - 1:+.2%} ({len(e.sleeves['vol'].book)} straddles)")
        on = want
    e.step(); eq.append(b.equity())
eq = np.array(eq); dd = (eq / np.maximum.accumulate(eq) - 1).min()
r = np.diff(np.log(eq[::60]))
print(f"{day} IV x{mult:g} for {mins:g} min | end x{eq[-1] / eq[0]:.1f} | worst drawdown {dd:.2%} | 10-min mean/sd {r.mean() / r.std():.2f} | instant effect: {', '.join(marks) or 'none'}", flush=True)
