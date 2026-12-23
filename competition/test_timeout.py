"""Replay 17 Dec with option orders timing out for a while (some fill anyway, some don't). Checks that no option
is left outside the bot's book. python test_timeout.py [engine.py] [swap_to.py]   (swap_to: hot-swap at mid-test)"""
import importlib.util, os, random, sys
import qtc_engine as q
import test_jump


def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


if len(sys.argv) > 1:
    q = load(sys.argv[1], "eng"); test_jump.q = q
SWAP = sys.argv[2] if len(sys.argv) > 2 else None


class SlowTape(test_jump.Tape):
    bad, fill_rate, errors = (0, 0), .5, 0

    def order(self, s, side, n, *a, **k):
        if not q.is_option(s):
            return super().order(s, side, n, *a, **k)
        if side == "sell" and self.pos.get(s, 0) < n - 1e-9:
            return {"status": "rejected", "reason": "short_options_disabled"}
        if self.bad[0] <= self.i < self.bad[1] and self.rnd.random() < .4:
            self.errors += 1
            if self.rnd.random() < self.fill_rate: super().order(s, side, n)
            return {"error": "ReadTimeout"}
        return super().order(s, side, n, *a, **k)


for bad, seed in (((0, 0), 0), ((1300, 2300), 1), ((1300, 2300), 2), ((1300, 2300), 3)):
    b = SlowTape("tape_2026-12-17.jsonl", "2026-12-24", delay=1); b.bad, b.rnd = bad, random.Random(seed)
    cfg = dict(q.CONFIG_LIVE, verbose=False, events_file=os.devnull, session_close_et="14:00",
               sleeve_weights={"trend": 0.0, "mr": 0.25, "vol": 1.0, "jump": 0.25})
    e = q.Engine(b, cfg); loose_ticks = run = longest = short = 0
    for b.i in range(len(b.R) - 3):
        if SWAP and b.i == 1200:
            m = load(SWAP, "qtc_new"); e.__class__ = m.Engine; e.sleeves["vol"].__class__ = m.VolSleeve
        e.step()
        known = {l["sym"] for st in e.sleeves["vol"].book.values() for l in st["legs"]}
        loose = any(q.is_option(s) and n > 1e-9 and s not in known for s, n in b.pos.items())
        short += any(q.is_option(s) and n < -1e-9 for s, n in b.pos.items())
        loose_ticks += loose; run = run + 1 if loose else 0; longest = max(longest, run)
    e.flatten_all({"orders": [], "bar": e.bar})
    print(f"timeouts {b.errors} (seed {seed}): ticks with an unmanaged option {loose_ticks}, longest {longest}, short options {short}, "
          f"equity x{b.equity() / 4e7:.1f}, orders {len(b.log)}, options left {sum(q.is_option(s) and abs(n) > 1e-9 for s, n in b.pos.items())}", flush=True)
