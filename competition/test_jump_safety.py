"""Safety tests for the jump trade. python test_jump_safety.py [old_engine.py to compare with]"""
import contextlib, importlib.util, io, math, os, random, sys, time
import numpy as np
import qtc_engine as q
import test_jump as tj
D15, D16 = tj.DAYS[0][1:], tj.DAYS[1][1:]
NAMES = q.CONFIG["jump_names"]
hm = lambda t: time.strftime("%H:%M", time.gmtime(t))

if len(sys.argv) > 1:
    print("== off = same orders as the old engine")
    sp = importlib.util.spec_from_file_location("old_engine", sys.argv[1]); old = importlib.util.module_from_spec(sp); sp.loader.exec_module(old)
    logs = []
    for mod in (q, old):
        b = tj.Tape(*D16); cfg = dict(mod.CONFIG_LIVE, verbose=False, events_file=os.devnull); e = mod.Engine(b, cfg)
        for b.i in range(len(b.R) - 3): e.step()
        logs.append(b.log)
    assert logs[0] == logs[1]; print("OK", len(logs[0]), "orders identical")

print("== slow server: one tick every ~15 s and ~30 s")
for n in (3, 6):
    for d in (D15, D16):
        e, b, eq, r, dd = tj.run(*d, .25, False, warp=lambda R: R[::n]); print(f"  1 in {n}: {r:+.2%} max DD {dd:.2%} stopped {e.sleeves['jump'].stopped}")

print("== bot started at different times (mid-drift must not be mistaken for calm)")
for d in (D15, D16):
    for k in range(0, 3000, 250):
        e, b, eq, r, dd = tj.run(*d, .25, False, warp=lambda R: R[k:]); J = e.sleeves["jump"].jumps
        print(f"  start {hm(b.R[0][0])}: {r:+.2%} max DD {dd:.2%}, first jump result {J[0][2] * .25 if J else 0:+.2%}, stopped {e.sleeves['jump'].stopped}")

print("== every jump lands on new random levels")
def newlevels(seed, size):
    def w(R):
        rnd = random.Random(seed); out, off, prev = [], {s: 0. for s in R[0][1]}, None
        for t, p in R:
            if prev and np.median([abs(math.log(p[s] / prev[s])) for s in q.ASSET_CLASS if s in p and q.ASSET_CLASS[s] in ("etf", "stock")]) > .03:
                # cancel the snap-back, then jump somewhere random instead
                for s in off: off[s] += math.log(prev.get(s, p[s]) / p[s]) + rnd.gauss(0, size)
            out.append((t, {s: v * math.exp(off.get(s, 0.)) for s, v in p.items()})); prev = p
        return out
    return w
for d in (D15, D16):
    res = [tj.run(*d, .25, False, warp=newlevels(s, .08)) for s in range(5)]
    print("  results", [f"{x[3]:+.2%}" for x in res], "worst DD", f"{min(x[4] for x in res):.2%}", "stopped", sum(x[0].sleeves["jump"].stopped is not None for x in res), "of 5")
print("== jumps push prices FURTHER away (worst case)")
def away(R):
    out, off, prev = [], {s: 0. for s in R[0][1]}, None
    for t, p in R:
        if prev:
            mv = {s: math.log(p[s] / prev.get(s, p[s])) for s in p}
            if np.median([abs(mv[s]) for s in NAMES]) > .03:
                for s in off: off[s] -= 2 * mv[s]
        out.append((t, {s: v * math.exp(off.get(s, 0.)) for s, v in p.items()})); prev = p
    return out
for d in (D15, D16):
    e, b, eq, r, dd = tj.run(*d, .25, False, warp=away); print(f"  {r:+.2%} max DD {dd:.2%} stopped: {e.sleeves['jump'].stopped}"); assert e.sleeves["jump"].stopped and dd > -.05

print("== end of session closes the trades"); b = tj.Tape(*D15); cfg = dict(q.CONFIG_LIVE, verbose=False, events_file=os.devnull, vol_underlyings=[], session_close_et="10:10", sleeve_weights={"trend": 0., "mr": 0., "vol": 0., "jump": .25})
e = q.Engine(b, cfg); held = {}
for b.i in range(len(b.R) - 3):
    e.step(); held[b.R[b.i][0]] = sum(1 for n in b.pos.values() if n)
end = tj.Tape(*D15).R[0][0] // 86400 * 86400 + 15 * 3600 + 600
before, after = [v for t, v in held.items() if end - 2400 < t < end - 1500], [v for t, v in held.items() if t > end - 600]
print("  most held before", max(before), "| held from 10 min before the close", max(after)); assert max(before) > 0 and max(after) == 0

print("== switch on, restart, switch off, status"); b = tj.Tape(*D16); sf = os.path.join(os.environ.get("TEMP", "."), "tj_state.pkl")
cfg = dict(q.CONFIG_LIVE, verbose=False, events_file=os.devnull, state_file=sf); e = q.Engine(b, cfg); r = q.Runner(e)
i0 = next(i for i, (t, _) in enumerate(b.R) if hm(t) == "10:10")
jn = lambda: {s for s, n in b.pos.items() if n and s in NAMES}
for b.i in range(i0): e.step()
r.jump(.25)
for b.i in range(i0, i0 + 30):
    n = len(b.log); e.step(); new = [x[1] for x in b.log[n:]]; jo = [s for s in new if s in NAMES]
    assert len(jo) <= 3 and not any(s in NAMES for s in new[:len(new) - len(jo)]), new   # hedges first, 3 at most
assert len(jn()) > 5; print("  holding", len(jn()), "after switching on"); e.save_state()
e2 = q.Engine(b, dict(cfg, sleeve_weights=dict(e.cfg["sleeve_weights"]))); e2.load_state(); m = e2.reconcile()
assert e2.sleeves["jump"].pos == e.sleeves["jump"].pos and e2.sleeves["jump"].level; print("  restart keeps its trades")
r2 = q.Runner(e2)
for b.i in range(i0 + 30, i0 + 60): e2.step()
r2.status(); r2.jump(0)
for b.i in range(i0 + 60, i0 + 110): e2.step()
mr = {x for pair, st in e2.sleeves["mr"].pos.items() if st[0] for x in pair}
print("  left after switching off", {s: round(b.pos[s] * b.px(s) / b.equity(), 4) for s in jn()}, "| mean reversion is trading", sorted(mr)); assert jn() <= mr
r2.jump(.25); r2.flatten(); assert not any(n for n in b.pos.values()); print("  flatten closes everything"); os.remove(sf)
for bad in (25, -1):
    try: r2.jump(bad); raise SystemExit("bad size accepted")
    except ValueError: pass
print("\nALL JUMP SAFETY TESTS PASSED")
