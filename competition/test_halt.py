"""Replay 17 Dec with SPY options rejected ('halted_underlying') for a window. Checks that the bot never
forgets an option it still holds (no orphaned, unhedged legs). python test_halt.py [engine.py]"""
import importlib.util, sys
import qtc_engine as q
from test_jump import Tape
if len(sys.argv) > 1:
    sp = importlib.util.spec_from_file_location("eng", sys.argv[1]); q = importlib.util.module_from_spec(sp); sp.loader.exec_module(q)
    import test_jump; test_jump.q = q


class HaltTape(Tape):
    def __init__(self, *a, halt=(0, 0), und="SPY", **k):
        super().__init__(*a, **k); self.halt, self.und, self.rejects = halt, und, 0

    def order(self, s, side, n, *a, **k):
        if q.is_option(s) and s.startswith(self.und + "_") and self.halt[0] <= self.i < self.halt[1]:
            self.rejects += 1
            return {"status": "rejected", "reason": "halted_underlying"}
        return super().order(s, side, n, *a, **k)


def orphans(b, e):
    known = {l["sym"] for st in e.sleeves["vol"].book.values() for l in st["legs"]}
    return {s: n for s, n in b.pos.items() if q.is_option(s) and abs(n) > 1e-9 and s not in known}


for halt in ((1500, 1860), (1500, 3380)):   # 12:30-13:30, and 12:30 to the end of the day (flatten included)
    b = HaltTape("tape_2026-12-17.jsonl", "2026-12-24", delay=1, halt=halt)
    cfg = dict(q.CONFIG_LIVE, verbose=False, events_file="nul", session_close_et="14:00",
               sleeve_weights={"trend": 0.0, "mr": 0.25, "vol": 1.0, "jump": 0.25})
    e = q.Engine(b, cfg); worst = {}
    for b.i in range(len(b.R) - 3):
        e.step()
        o = orphans(b, e)
        if o and not worst: worst = (b.i, o)
    ctx = {"orders": [], "bar": e.bar}
    e.flatten_all(ctx)
    print(f"halt snapshots {halt}: rejected orders {b.rejects}, equity x{e.equity / 4e7:.1f}, "
          f"first orphan: {worst or 'none'}, options left after flatten: "
          f"{ {s: n for s, n in b.pos.items() if q.is_option(s) and abs(n) > 1e-9} or 'none'}")
