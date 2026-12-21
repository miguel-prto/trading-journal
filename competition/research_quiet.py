"""Is it worth pausing the straddles in the quiet phase after a jump? Replays the recorded live tape
(5 s ticks, 15 Dec 11:15-12:30 UTC) with the bot's straddle rules. Compares PnL and drawdown."""
import json, math, statistics as st, time
from qtc_engine import bs_price, bs_delta

NAMES = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]
IV = dict(SPY=.20, QQQ=.22, AAPL=.28, MSFT=.24, NVDA=.30)
L = [json.loads(x) for x in open("../data/raw/qtc/live_tape_2026-12-15.jsonl")]
L = [r for r in L if all(s in r["px"] for s in NAMES)]
EXP = 1797897600.0   # 2026-12-22 00:00 UTC
yr = lambda t: (EXP - t) / 31536000
P = {s: [r["px"][s] for r in L] for s in NAMES}
jump = [i for i in range(1, len(L)) if st.median(abs(L[i]["px"][s] / L[i-1]["px"][s] - 1) for s in L[i]["px"]) > .012]


def smooth(x, i, j=3):
    """Price without the second-by-second jitter: what an order sent a moment later gets on average.
    Never averages across a jump."""
    lo, hi = max(0, i - j), min(len(x), i + j + 1)
    for k in jump:
        if k <= i: lo = max(lo, k)
        else: hi = min(hi, k)
    return st.mean(x[lo:hi])


def run(mode, late, frac=.01, opt_cost=2e-4 , stk_cost=2e-4):
    cash, book, pos, eq, peak, dd, quiet = 1.0, {}, {s: 0. for s in NAMES}, [], 1.0, 0., []
    n = 0
    for i, r in enumerate(L):
        t = r["t"]; last = max([0] + [k for k in jump if k <= i]); since = t - L[last]["t"]
        if mode == "time": on = since > 420                       # sit out 7 min after a jump
        elif mode == "vol":                                       # trade only once range over 2 min is > 2.5%
            rg = []
            for s in NAMES:
                w = P[s][max(last, i - 24):i + 1]; rg.append(max(w) / min(w) - 1)
            on = st.mean(rg) > .025
        else: on = True
        for s in NAMES:
            S = P[s][i]; X = smooth(P[s], i) if late else S; T = yr(t); b = book.get(s)
            val = lambda K, Z: bs_price(Z, K, T, IV[s], "C") + bs_price(Z, K, T, IV[s], "P")
            if b and (i % 6 == 0 or (not on and mode != "always")):
                g = val(b[0], S) / b[2] - 1
                if g > .6 or g < -.5 or (not on and mode in ("time", "vol")):
                    cash += b[1] * val(b[0], X) * (1 - opt_cost); book.pop(s); n += 1; b = None
            if b is None and on and i % 6 == 0:
                e = eq[-1] if eq else 1.0; c = val(S, X); q = frac * e / c
                cash -= q * c * (1 + opt_cost); book[s] = b = (S, q, c)
            tgt = -b[1] * sum(bs_delta(S, b[0], T, IV[s], x) for x in "CP") if b else 0.0
            if mode == "band" and since <= 420 and b and abs(tgt - pos[s]) * S < .5 * b[1] * S * .5: tgt = pos[s]
            cash -= (tgt - pos[s]) * X + abs(tgt - pos[s]) * X * stk_cost; pos[s] = tgt
        e = cash + sum(pos[s] * P[s][i] for s in NAMES) + sum(
            b[1] * (bs_price(P[s][i], b[0], yr(t), IV[s], "C") + bs_price(P[s][i], b[0], yr(t), IV[s], "P")) for s, b in book.items())
        if eq and since <= 420 and i not in jump: quiet.append(e / eq[-1] - 1)
        eq.append(e); peak = max(peak, e); dd = min(dd, e / peak - 1)
    j = sum(eq[k] / eq[k-1] - 1 for k in jump)
    return eq[-1] - 1, dd, sum(quiet), j, n


if __name__ == "__main__":
    print("jumps at", [time.strftime("%H:%M:%S", time.gmtime(L[k]["t"])) for k in jump], "ticks", len(L))
    for late in (False, True):
        print("\nhedges fill at", "the price a moment later (realistic)" if late else "the price the bot saw (optimistic)")
        print(f"{'rule':<8}{'PnL':>9}{'max DD':>9}{'quiet PnL':>11}{'jump PnL':>10}{'closes':>8}")
        for m in ("always", "time", "vol", "band"):
            p, d, q, j, n = run(m, late)
            print(f"{m:<8}{p:>+9.2%}{d:>9.2%}{q:>+11.2%}{j:>+10.2%}{n:>8}")
