"""Replay 17 Dec with a server rollback: a filled straddle vanishes from the account and the cash comes back.
Checks that the bot forgets it instead of hedging it for hours. python test_rollback.py [engine.py]"""
import importlib.util, os, sys
import qtc_engine as q
import test_jump
if len(sys.argv) > 1:
    sp = importlib.util.spec_from_file_location("eng", sys.argv[1]); q = importlib.util.module_from_spec(sp); sp.loader.exec_module(q)
    test_jump.q = q


class RollbackTape(test_jump.Tape):
    def order(self, s, side, n, *a, **k):
        if q.is_option(s) and side == "sell" and self.pos.get(s, 0) < n - 1e-9:
            return {"status": "rejected", "reason": "short_options_disabled"}
        return super().order(s, side, n, *a, **k)


def run(mode, at=1500):
    b = RollbackTape("tape_2026-12-17.jsonl", "2026-12-24", delay=1)
    cfg = dict(q.CONFIG_LIVE, verbose=False, events_file=os.devnull, session_close_et="14:00",
               sleeve_weights={"trend": 0.0, "mr": 0.25, "vol": 1.0, "jump": 0.25})
    e = q.Engine(b, cfg); ghost = 0; lost = None
    for b.i in range(len(b.R) - 3):
        if mode != "none" and lost is None and b.i >= at and "QQQ" in e.sleeves["vol"].book:
            lost = [l["sym"] for l in e.sleeves["vol"].book["QQQ"]["legs"]]
            for s in lost:
                keep = b.pos[s] // 2 if mode == "half" else 0
                b.cash += (b.pos[s] - keep) * b.px(s) * 100
                b.pos[s] = keep
        e.step()
        book = {l["sym"]: l["qty"] for st in e.sleeves["vol"].book.values() for l in st["legs"]}
        ghost += any(abs(b.pos.get(s, 0) - n) > 1e-6 for s, n in book.items())
    e.flatten_all({"orders": [], "bar": e.bar})
    left = {s: n for s, n in b.pos.items() if abs(n) > 1e-9}
    print(f"rollback {mode}: ticks with a wrong book {ghost}, equity x{b.equity() / 4e7:.2f}, orders {len(b.log)}, "
          f"book after flatten {list(e.sleeves['vol'].book) or 'empty'}, account after flatten {left or 'flat'}")
    return b.log


if __name__ == "__main__":
    import pickle
    for m in ("none", "all", "half"):
        log = run(m)
        if m == "none" and os.environ.get("ORDERS_OUT"):
            pickle.dump(log, open(os.environ["ORDERS_OUT"], "wb"))
