"""Full-engine replay of the two recorded days, jump trade off and on. Orders fill at the NEXT snapshot."""
import json, os, sys, time
import numpy as np
import qtc_engine as q
D = "../data/raw/qtc/"
IV = dict(SPY=.20, QQQ=.22, AAPL=.28, MSFT=.24, NVDA=.30)


class Tape:
    def __init__(self, path, exp, cash=40e6, names=None, warp=None, delay=1):
        self.exp, self.cash, self.pos, self.i, self.delay, self.log = exp, cash, {}, 0, delay, []
        self.R = []
        for l in open(D + path):
            r = json.loads(l)
            self.R.append((r["t"], r["px"] if "px" in r else {s: (v[0] + v[1]) / 2 for s, v in r["q"].items()}))
        if warp: self.R = warp(self.R)
        import datetime as dt
        self.end = dt.datetime.fromisoformat(exp + "T00:00:00+00:00").timestamp()

    def row(self, fill=False): return self.R[min(len(self.R) - 1, self.i + (self.delay if fill else 0))]
    def now(self): return self.row()[0]

    def px(self, s, fill=False):
        t, p = self.row(fill)
        if not q.is_option(s): return p[s]
        u, _, cp, k = q.parse_option(s)
        return q.bs_price(p[u], k, (self.end - t) / 31536000, IV[u], cp)

    def tape(self): return {s: dict(bid=v * .9999, ask=v * 1.0001, mid=v) for s, v in self.row()[1].items()}
    def equity(self): return self.cash + sum(n * self.px(s) * (100 if q.is_option(s) else 1) for s, n in self.pos.items())
    def account(self): return dict(cash=self.cash, equity=self.equity(), positions={s: dict(qty=n, avg_cost=0) for s, n in self.pos.items() if n})

    def order(self, s, side, n, *a, **k):
        n, m = (n if side == "buy" else -n), (100 if q.is_option(s) else 1)
        p = self.px(s, True); half = .01 if m == 100 else p * 1e-4
        self.cash -= n * m * p + abs(n) * m * (half + p * 1e-4)
        self.pos[s] = self.pos.get(s, 0) + n
        self.log.append((self.i, s, n)); return dict(status="filled")

    def option_chain(self, u):
        S = self.row()[1][u]
        return [f"{u}_{self.exp}_{c}_{round(S * m, 2)}" for c in "CP" for m in (.8, .85, .9, .95, .98, .99, 1, 1.01, 1.02, 1.05, 1.1, 1.15, 1.2)]

    def option_quote(self, s):
        p = self.px(s); return dict(bid=max(p - .01, .001), ask=p + .01, mid=p, iv=IV[q.parse_option(s)[0]])


def run(path, exp, jump, vol=True, **kw):
    b = Tape(path, exp, **kw)
    cfg = dict(q.CONFIG_LIVE, verbose=False, events_file=os.devnull,
               sleeve_weights={"trend": 0.0, "mr": .25 if vol else 0., "vol": 1.0 if vol else 0., "jump": jump})
    if not vol: cfg["vol_underlyings"] = []
    e = q.Engine(b, cfg); eq = []
    for b.i in range(len(b.R) - 3):
        e.step(); eq.append(e.equity)
    eq = np.array(eq); return e, b, eq, eq[-1] / eq[0] - 1, (eq / np.maximum.accumulate(eq) - 1).min()


DAYS = (("15 Dec", "tape_2026-12-15_from_bot.jsonl", "2026-12-22"), ("16 Dec", "tape_2026-12-16.jsonl", "2026-12-23"))
if __name__ == "__main__":
    for day, p, x in DAYS:
        print("\n==", day)
        for vol in (False, True):
            for w in ((.25,) if not vol else (0., .25, .5)):
                for delay in (1, 3) if not vol else (1,):
                    e, b, eq, r, dd = run(p, x, w, vol, delay=delay)
                    print(f"{'whole bot' if vol else 'jump trade only'}, jump {w:.2f}, fills {delay} late: {r:+.2%}  max DD {dd:.2%}  orders {len(b.log)}  by source",
                          {k: f"{v / 1e6:+.2f}M" for k, v in e.pnl_breakdown().items()}, "stopped:", e.sleeves["jump"].stopped)
                    if not vol and delay == 1:
                        for t, j, c, n in e.sleeves["jump"].jumps: print("   ", time.strftime("%H:%M:%S", time.gmtime(t)), f"jump {j * w:+.2%} cycle {c * w:+.2%} of equity, {n} positions")
