"""Offline tests of start_bot: stale book, account reset, adopted positions, pricing change, double start."""
import math, os, random, threading, time
import pandas as pd
import qtc_engine as q

EXP = time.strftime("%Y-%m-%d", time.gmtime(time.time() + 7 * 86400))
UND = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]


class Fake:
    """Moving prices; options aged at `speed` x real time; fills at mid."""
    def __init__(self, speed=1.0, cash=1_000_000.0):
        self.speed, self.cash, self.pos, self.t0 = speed, cash, {}, time.time()
        self.S = {u: 300.0 for u in UND}
        self.lock = threading.Lock()

    def px(self, s):
        if not q.is_option(s):
            return self.S[s]
        u, exp, cp, k = q.parse_option(s)
        end = pd.Timestamp(exp, tz="UTC").timestamp()
        T = (end - self.t0 - self.speed * (time.time() - self.t0)) / 31536000
        return q.bs_price(self.S[u], k, T, 0.2, cp)

    def globals(self):
        def get_tape():
            for u in UND:
                self.S[u] *= math.exp(random.gauss(0, 0.003))
            return {u: dict(bid=s * .9999, ask=s * 1.0001, mid=s, volume=1, adv=1e7) for u, s in self.S.items()}

        def get_account():
            eq = self.cash + sum(p["qty"] * self.px(s) * (100 if q.is_option(s) else 1) for s, p in self.pos.items())
            return dict(cash=self.cash, equity=eq, positions={s: dict(p) for s, p in self.pos.items()})

        def place_order(s, side, n, *a, **k):
            n = n if side == "buy" else -n
            self.cash -= n * self.px(s) * (100 if q.is_option(s) else 1)
            self.pos.setdefault(s, dict(qty=0.0, avg_cost=self.px(s)))["qty"] += n
            return dict(status="filled")

        def list_options(u):
            return pd.DataFrame(dict(symbol=[f"{u}_{EXP}_{c}_{k}" for c in "CP" for k in range(240, 361, 2)]))

        def options_quote(s):
            m = self.px(s)
            return dict(bid=m * .9999, ask=m * 1.0001, mid=m, iv=0.2)
        return dict(get_tape=get_tape, get_account=get_account, place_order=place_order,
                    list_options=list_options, options_quote=options_quote)


KW = dict(token="test", url="http://127.0.0.1:9/hb", check_secs=3, bar_seconds=0.02, state_file="ss.pkl", log_file="ss.jsonl", events_file="ss_ev.jsonl",
          verbose=False, vol_flat_at_close=False, max_net=1.0)


def clean():
    for f in ("ss.pkl", "ss.jsonl", "ss_ev.jsonl"):
        if os.path.exists(f):
            os.remove(f)


clean()
f = Fake(); g = f.globals()
r = g["runner"] = q.start_bot(g, **KW); time.sleep(4)
assert r.errors == 0, r.last_error
assert len(r.eng.sleeves["vol"].book) >= 4
try:
    q.start_bot(g, **KW); raise SystemExit("double start allowed")
except RuntimeError as e:
    print("OK double start blocked")
r.status(); r.stop()
book = {u: b["legs"][0]["sym"] for u, b in r.eng.sleeves["vol"].book.items()}

print("\n== restart, same account"); r2 = q.Runner(q.Engine(q.LiveBroker.from_notebook(g), dict(r.eng.cfg)))
r2.eng.load_state(); m = r2.eng.reconcile(); print(m)
assert {u: b["legs"][0]["sym"] for u, b in r2.eng.sleeves["vol"].book.items()} == book

print("\n== state file lost"); e3 = q.Engine(q.LiveBroker.from_notebook(g), dict(r.eng.cfg)); m = e3.reconcile(); print(m)
assert set(e3.sleeves["vol"].book) == set(book)

print("\n== account reset overnight"); f4 = Fake(cash=1_234_567.0); e4 = q.Engine(q.LiveBroker.from_notebook(f4.globals()), dict(r.eng.cfg))
e4.load_state(); m = e4.reconcile(); print(m)
assert not e4.sleeves["vol"].book and e4.peak == e4.equity0 == 1_234_567.0 and e4.ms.n > 0

print("\n== pricing fixed (x60)"); clean(); g5 = Fake(speed=60).globals(); r5 = q.start_bot(g5, **KW); time.sleep(2); r5.stop()
assert r5.eng.cfg["vol_underlyings"] == [] and not r5.eng.sleeves["vol"].book and r5.errors == 0
for label, mult, want in (("same pricing", 1.0, 5), ("options cost double", 2.0, 0)):
    print("\n== slow server, clock check can't measure:", label); clean(); f6 = Fake(); g6 = f6.globals()
    def jumpy(s, f6=f6, mult=mult):
        for u in UND:
            f6.S[u] *= math.exp(random.gauss(0, 0.002))
        m = f6.px(s) * mult
        return dict(bid=m * .9999, ask=m * 1.0001, mid=m, iv=0.2)
    g6["options_quote"] = jumpy
    r6 = q.start_bot(g6, **KW); r6.stop()
    assert len(r6.eng.cfg["vol_underlyings"]) == want
clean(); print("\nALL START TESTS PASSED")
