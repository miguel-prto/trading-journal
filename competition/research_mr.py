"""Vectorised study of the pair residual reversion signal: gross edge per trade vs round-trip cost."""
import numpy as np, pandas as pd, sys
from replay import load, SPREAD_BPS
from qtc_engine import CONFIG

def study(px, y, x, W, entry, exit_, stop=4.5, max_hold=234):
    r = np.log(px[[y, x]]).diff().dropna()
    ry, rx = r[y].to_numpy(), r[x].to_numpy()
    n = len(ry); d = 0; b0 = 0; t0 = 0; trades = []; cur = 0.0
    for t in range(W, n - 1):
        a, b = ry[t - W + 1:t + 1], rx[t - W + 1:t + 1]
        beta = np.cov(a, b, bias=True)[0, 1] / np.var(b)
        sp = np.cumsum(a - beta * b); z = (sp[-1] - sp.mean()) / sp.std()
        if d != 0:
            cur += d * (ry[t] - b0 * rx[t])  # pnl of the bar that just closed at t (entered at t0)
            if abs(z) > stop or t - t0 > max_hold or (d > 0 and z > -exit_) or (d < 0 and z < exit_):
                cost = 2 * 0.5e-4 * (SPREAD_BPS[y] + abs(b0) * SPREAD_BPS[x])
                trades.append((cur, cost, t - t0)); d = 0
        elif entry < abs(z) < stop:
            d, b0, t0, cur = (-1 if z > 0 else 1), beta, t, 0.0
    if not trades: return None
    g = np.array(trades)
    return dict(n=len(g), gross_bp=1e4 * g[:, 0].mean(), cost_bp=1e4 * g[:, 1].mean(),
                net_bp=1e4 * (g[:, 0] - g[:, 1]).mean(), hit=(g[:, 0] > g[:, 1]).mean(), hold=g[:, 2].mean())

px = load("5m")
rows = []
for W in (78, 156):
    for entry, ex in ((2.0, 0.5), (2.5, 0.0), (3.0, 0.5)):
        for y, x in CONFIG["mr_pairs"]:
            s = study(px, y, x, W, entry, ex)
            if s: rows.append(dict(W=W, entry=entry, exit=ex, pair=f"{y}/{x}", **s))
df = pd.DataFrame(rows)
pd.set_option("display.width", 200)
agg = df.groupby(["W", "entry", "exit"]).apply(lambda g: pd.Series({
    "trades": g.n.sum(), "gross_bp": np.average(g.gross_bp, weights=g.n),
    "net_bp": np.average(g.net_bp, weights=g.n)}), include_groups=False)
print(agg.round(2))
best = df[(df.W == 156) & (df.entry == 2.5)].sort_values("net_bp")
print(best.round(2).to_string())
