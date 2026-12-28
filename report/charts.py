"""Charts for the PDF journal. Run from the repo root: python report/charts.py"""
import json, os
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BLUE, ORANGE, INK, INK2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 8.5, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2,
    "ytick.color": INK2, "axes.edgecolor": "#bbbbbb", "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "path"})
OUT = "report/"

# 1. ANT and the journal's decisions
a = pd.read_csv("data/ant_prices_2026-12-23.csv", index_col=0, parse_dates=True).Close
x = np.arange(len(a)); at = {d.strftime("%m-%d"): i for i, d in enumerate(a.index)}
fig, ax = plt.subplots(figsize=(7.2, 2.05))
ax.plot(x, a, color=BLUE, lw=2)
for y, t in ((83, "offer $83"), (107.9, "1.3× offer")):
    ax.axhline(y, color=INK2, lw=.8, ls="--"); ax.text(23.4, y + 3, t, ha="right", color=INK2, fontsize=8)
for d, t, dx, dy in (("11-24", "24 Nov: closes below offer.\nCall-spread trigger; I wait", 1.0, -16), ("12-01", "1 Dec: 1.33× offer.\nPut-spread trigger", -4.9, 23),
                     ("12-09", "9 Dec: Fed\n+25bp, as priced", -1.6, 25), ("12-15", "15 Dec: unlock\nabsorbed, +4.9%", -.6, -34), ("12-18", "18 Dec: ahead of\nNasdaq-100 entry", -5.4, 2)):
    i = at[d]; ax.plot(i, a.iloc[i], "o", color=ORANGE, ms=7, mec="white", mew=1.4, zorder=3)
    ax.annotate(t, (i, a.iloc[i]), (i + dx, a.iloc[i] + dy), fontsize=8, va="center", arrowprops=dict(arrowstyle="-", color="#999999", lw=.7, shrinkB=5))
ax.text(23.25, a.iloc[-1], "$152.91", va="center", fontsize=8.5)
ax.set_xticks(x[::4]); ax.set_xticklabels([f"{d.day} {d:%b}" for d in a.index[::4]]); ax.set_xlim(-.5, 25); ax.set_ylim(55, 168)
ax.set_ylabel("ANT close, $"); ax.grid(axis="y", color=GRID, lw=.6); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(OUT + "ant.svg"); plt.close(fig)

# 2. Backtest by regime
b = pd.read_csv("competition/backtest_daily_returns.csv", index_col=0); v = b.pop("spy_intraday_vol")
m = b.groupby(np.where(v <= v.median(), "Calm", "Volatile")).mean() * 100
fig, ax = plt.subplots(figsize=(3.45, 2.35)); w = .34
for k, (r, c) in enumerate((("Calm", BLUE), ("Volatile", ORANGE))):
    y = m.loc[r, ["mean_reversion", "straddles", "trend"]].values; p = np.arange(3) + (k - .5) * (w + .04)
    ax.bar(p, y, w, color=c, label=f"{r} (30 days)")
    for q, h in zip(p, y): ax.text(q, h + (.012 if h >= 0 else -.012), f"{h:+.2f}".replace("-", "−"), ha="center", va="bottom" if h >= 0 else "top", fontsize=8)
ax.axhline(0, color="#999999", lw=.8); ax.set_xticks(range(3)); ax.set_xticklabels(["Pairs", "Straddles", "Trend"], color=INK); ax.tick_params(axis="x", length=0)
ax.set_ylim(-.1, .6); ax.set_yticks([0, .2, .4]); ax.set_ylabel("Return per day, %"); ax.grid(axis="y", color=GRID, lw=.6); ax.set_axisbelow(True)
ax.spines["bottom"].set_visible(False); ax.legend(frameon=False, fontsize=8, loc="upper left", handlelength=1)
fig.tight_layout(); fig.savefig(OUT + "regime.svg"); plt.close(fig)

# 3. Competition equity (bot logs are git-ignored; the SVG is kept)
log = "data/raw/qtc/qtc_log.jsonl"
if os.path.exists(log):
    r = []
    for f in (log, "data/raw/qtc/server_2026-12-23/qtc_log.jsonl"):
        for l in open(f, encoding="utf8"):
            try: j = json.loads(l)
            except json.JSONDecodeError: print("skipped a broken log line in", f); continue
            if j.get("equity"): r.append((j["t"], j["equity"]))
    e = pd.DataFrame(r, columns=["t", "eq"]).sort_values("t"); e["d"] = pd.to_datetime(e.t, unit="s").dt.date
    fig, ax = plt.subplots(figsize=(3.45, 2.35)); ticks = []
    for i, (d, g) in enumerate(e.groupby("d")):
        h = (g.t % 86400) / 3600; ax.plot(i + ((h - 9) / 8.2).clip(0, 1) * .94, g["eq"], color=BLUE, lw=1.6)
        ticks.append(f"{d.day}"); print(d, f"{g["eq"].iloc[0]:.4g} -> {g["eq"].iloc[-1]:.6g}")
    ax.set_yscale("log"); ax.set_yticks([1e6, 1e8, 1e10, 1e12]); ax.set_yticklabels(["$1M", "$100M", "$10B", "$1T"]); ax.minorticks_off(); ax.set_ylim(5e5, 4e13)
    ax.set_xticks(np.arange(len(ticks)) + .47); ax.set_xticklabels(ticks); ax.set_xlabel("December 2026 (trading days)"); ax.tick_params(axis="x", length=0)
    ax.text(7.8, 1.3e13, "$8.78T", ha="right", fontsize=8.5); ax.grid(axis="y", color=GRID, lw=.6); ax.set_ylabel("Simulated equity, log scale")
    fig.tight_layout(); fig.savefig(OUT + "equity.svg"); plt.close(fig)
