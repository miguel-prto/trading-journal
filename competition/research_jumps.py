"""Can we trade the jumps in names without options? Bet on a return to the last calm level.
No look-ahead: the level is learned from the first minutes after a jump, orders fill one snapshot late."""
import json, time
import numpy as np
D = "../data/raw/qtc/"
OPT = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]
REST = "IWM EEM XLE XLF GLD TLT HYG USO AMZN META GOOGL TSLA JPM".split()
f = lambda x: time.strftime("%H:%M", time.gmtime(x))


def load(p, S):
    R = [json.loads(x) for x in open(D + p)]
    g = lambda r, s: r["px"].get(s, np.nan) if "px" in r else (sum(r["q"][s][:2]) / 2 if s in r["q"] else np.nan)
    P = np.array([[g(r, s) for s in S] for r in R])
    for i in range(1, len(P)):
        P[i] = np.where(np.isnan(P[i]), P[i - 1], P[i])
    return np.array([r["t"] for r in R]), P


def run(t, P, gross=.5, band=.03, learn=120, late=1, cost=2e-4, calm_start=True, jump=.03):
    """Per name: short if > band above the calm level, long if > band below, until the next jump."""
    n, k = P.shape
    L = np.log(P); w = np.zeros(k); eq = [1.]; anchor = None; t_j = t[0]; first = 0 if calm_start else None
    known = calm_start; ev = []; tgt_q = []; pend = [np.zeros(k)] * late; start_eq = 1.
    for i in range(1, n):
        r = P[i] / P[i - 1] - 1
        e = eq[-1] * (1 + w @ r)
        moved = np.median(abs(L[i] - L[i - 1])) > jump or t[i] - t[i - 1] > 300
        if moved:
            if anchor is not None:
                pre = L[i - 1] - anchor; mv = L[i] - L[i - 1]; b = abs(pre) > band
                ev.append((f(t[i]), int(b.sum()), int((np.sign(mv[b]) == -np.sign(pre[b])).sum()),
                           100 * (e / eq[-1] - 1), 100 * (e / start_eq - 1), 100 * np.median(abs(L[i] - anchor))))
            t_j, first, anchor, known, start_eq = t[i], i, None, True, e
        if anchor is None and known and t[i] - t_j >= learn:
            anchor = L[first:i + 1].mean(0)
        if anchor is None: tg = np.zeros(k)
        else:
            dev = L[i] - anchor; held = pend[-1] != 0
            on = (abs(dev) > band) | (held & (abs(dev) > band / 3))
            tg = np.where(on, np.where(held & on, pend[-1], -np.sign(dev) * gross / k), 0.)
        pend.append(tg); new = pend[-1 - late]
        e -= eq[-1] * cost * abs(new - w).sum(); w = new.copy()
        eq.append(e)
    eq = np.array(eq); return eq, (eq / np.maximum.accumulate(eq) - 1).min(), ev


if __name__ == "__main__":
    for day, p, cs in (("16 Dec", "tape_2026-12-16.jsonl", True), ("15 Dec", "live_tape_2026-12-15.jsonl", False)):
        for nm, S in (("13 names without options", REST), ("all 18", OPT + REST)):
            t, P = load(p, S); print(f"\n== {day}, {nm}, gross 0.5x")
            eq, dd, ev = run(t, P, calm_start=cs)
            print(f"total {100*(eq[-1]-1):+.2f}%  max DD {100*dd:.2f}%")
            for x in ev: print("  jump %s: %d positions, %d right way, jump P&L %+.2f%%, whole cycle %+.2f%%, level shift %.2f%%" % x)
    t, P = load("tape_2026-12-16.jsonl", REST); t2, P2 = load("live_tape_2026-12-15.jsonl", REST)
    print("\nsettings (13 names): total / max DD on 16 Dec, then 15 Dec")
    for g in (.25, .5, 1.):
        for b in (.02, .03, .05, .08):
            for la in (1, 3):
                a = run(t, P, g, b, late=la); c = run(t2, P2, g, b, late=la, calm_start=False)
                print(f"gross {g} band {b:.0%} late {la}: {100*(a[0][-1]-1):+6.2f}% / {100*a[1]:6.2f}%   {100*(c[0][-1]-1):+6.2f}% / {100*c[1]:6.2f}%")
    L = np.log(P); m = np.median(abs(np.diff(L, axis=0)), axis=1); J = [0] + list(np.where((m > .03) | (np.diff(t) > 300))[0] + 1) + [len(t)]
    print("\nlevel after each jump vs earlier calm levels (median % apart)")
    C = [L[a:min(a + 20, b)].mean(0) for a, b in zip(J, J[1:])]
    for i, c in enumerate(C): print(f(t[J[i]]), [round(100 * float(np.median(abs(c - d))), 2) for d in C[:i]], "max", [round(100 * float(abs(c - d).max()), 1) for d in C[:i]])
