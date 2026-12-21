"""Plot a day's recorded prices. Usage: python plot_recording.py [YYYY-MM-DD]"""
import json, sys, time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as md

D = Path(__file__).resolve().parent.parent / "data" / "raw" / "qtc"
DAY = sys.argv[1] if len(sys.argv) > 1 else time.strftime("%Y-%m-%d", time.gmtime())
SYMS = "SPY QQQ IWM EEM XLE XLF GLD TLT HYG USO AAPL MSFT NVDA AMZN META GOOGL TSLA JPM".split()
BLUE, INK, MUTED, GRID = "#2a78d6", "#0b0b0b", "#52514e", "#e1e0d9"

R = [json.loads(x) for x in open(D / f"tape_{DAY}.jsonl")]
t = np.array([r["t"] for r in R])
P = np.array([[sum(r["q"][s][:2]) / 2 if s in r["q"] else np.nan for s in SYMS] for r in R])
pct = 100 * (P / np.nanmean(P[:5], axis=0) - 1)
dt = np.diff(t)
jumps = t[1:][(np.nanmedian(np.abs(np.diff(np.log(P), axis=0)), axis=1) > .03) & (dt < 60)]
gaps = [(t[i], t[i + 1]) for i in np.where(dt > 60)[0]]
for i in np.where(dt > 60)[0][::-1]:          # break the line where nothing was recorded
    t = np.insert(t, i + 1, t[i] + 1); pct = np.insert(pct, i + 1, np.nan, axis=0)
d = lambda x: md.epoch2num(x) if hasattr(md, "epoch2num") else np.asarray(x) / 86400

plt.rcParams.update({"font.family": "sans-serif", "font.size": 9, "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
fig, axes = plt.subplots(6, 3, figsize=(13, 14), sharex=True, sharey=True, facecolor="#fcfcfb")
for k, (ax, s) in enumerate(zip(axes.flat, SYMS)):
    ax.set_facecolor("#fcfcfb")
    for a, b in gaps:
        ax.axvspan(d(a), d(b), color=GRID, lw=0)
    for j in jumps:
        ax.axvline(d(j), color=MUTED, lw=.8, ls=(0, (3, 3)))
    ax.axhline(0, color="#c3c2b7", lw=.8)
    ax.plot(d(t), pct[:, k], color=BLUE, lw=1.1)
    ax.set_title(s, loc="left", fontsize=10.5, fontweight="bold")
    ax.set_title(f"last ${P[-1, k]:,.2f}  ({pct[-1, k]:+.1f}%)", loc="right", fontsize=9, color=MUTED)
    ax.grid(axis="y", color=GRID, lw=.6)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f}%" if v else "0%")
    ax.xaxis.set_major_locator(md.MinuteLocator(byminute=(0, 30)))
    ax.xaxis.set_major_formatter(md.DateFormatter("%H:%M"))
f = lambda x: time.strftime("%H:%M", time.gmtime(x))
fig.suptitle(f"Recorded simulator prices, {DAY}, {f(R[0]['t'])} to {f(R[-1]['t'])} UK time", x=.045, ha="left",
             fontsize=15, fontweight="bold", y=.988)
fig.text(.045, .960, "Change since the recording started. Dashed lines: market-wide jumps. Grey band: no prices "
         "(simulator not responding).", color=MUTED, fontsize=10.5)
fig.tight_layout(rect=(.03, 0, 1, .955))
out = D / f"prices_{DAY}.png"
fig.savefig(out, dpi=130)
print(out, len(R), "snapshots; jumps", [f(j) for j in jumps], "; gaps", [(f(a), f(b)) for a, b in gaps])
