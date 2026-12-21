# Results over time from the bot's log: %run -i plot_results.py      (read-only, safe while trading)
# Options: DAY = "2026-12-14" for an earlier day, LOG = another log file.
import datetime as _dt, json as _json
import matplotlib.dates as _md, matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter as _FF

_day = globals().get("DAY") or _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
_log = globals().get("LOG", "qtc_log.jsonl")
INK, MUTED, GRID, C1, C2, C3, NEG = "#191919", "#666666", "#e7e7e7", "#257de0", "#f47230", "#00b894", "#d03b3b"
SMALL = (("mr", "Mean reversion", C1), ("trend", "Trend", C2), ("jump", "Jump trade", C3))

rows, _off, _prev = [], {}, None
with open(_log) as f:
    for line in f:
        try:
            r = _json.loads(line)
            t = _dt.datetime.fromtimestamp(r["t"], _dt.timezone.utc)
            if "pnl_fix" in r:  # upgrade.py repaired the running figures here
                _off = {}
                continue
            _p = r.get("pnl") or {}
            if _prev and _p and r.get("bar", 0) - _prev[0] > 5:  # failed ticks: drop the bogus change
                for _k in ("vol_hedge", "mr", "trend", "jump"):
                    _off[_k] = _off.get(_k, 0.0) + _p.get(_k, 0.0) - _prev[1].get(_k, 0.0)
            if _p and "bar" in r:
                _prev = (r["bar"], _p)
            if r.get("equity") and t.strftime("%Y-%m-%d") == _day:
                rows.append((t, float(r["equity"]), {k: v - _off.get(k, 0.0) for k, v in _p.items()}))
        except (ValueError, KeyError, TypeError):
            continue  # half-written last line


def _usd(v, _=None):
    s, a = "-" if v < 0 else "", abs(v)
    return f"{s}${a / 1e6:,.2f}M" if a >= 1e6 else f"{s}${a / 1e3:,.0f}k"


def _style(ax, title):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK, pad=10)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0)
    ax.xaxis.set_major_formatter(_md.DateFormatter("%H:%M"))


# Count every running total from the day's first reading, adding up the change from one reading to the
# next. Totals carried over from an earlier day (copied state file) don't count as today's profit, and a
# reset of the totals (all of them dropping to about zero at once) is not counted as a loss.
_cum, _prev, _rows = {}, None, []
for t, e, p in rows:
    if _prev is not None:
        _keys = [k for k in p if k not in ("total", "other")]
        _was = sum(abs(_prev.get(k, 0.0)) for k in _keys)
        _now = sum(abs(p.get(k, 0.0)) for k in _keys)
        _reset = _was > 1e4 and _now < 0.1 * _was
        for k, v in p.items():
            _cum[k] = _cum.get(k, 0.0) + (v if _reset else v - _prev.get(k, 0.0))
    _prev = p
    _rows.append((t, e, dict(_cum) if _cum else {k: 0.0 for k in p}))
rows = _rows

if len(rows) < 2:
    print(f"No results for {_day} in {_log}. Run this from the Drive qtc folder, or set DAY.")
else:
    T, E = [r[0] for r in rows], [r[1] for r in rows]
    peak, dd = E[0], []
    for e in E:
        peak = max(peak, e)
        dd.append(100 * (e / peak - 1))
    # last equity in each 10-minute block, and the return over the previous block
    blocks = {}
    for t, e in zip(T, E):
        blocks[t.replace(minute=t.minute // 10 * 10, second=0, microsecond=0)] = e
    bt, be = list(blocks), list(blocks.values())
    br = [100 * (b / a - 1) for a, b in zip([E[0]] + be, be)]

    fig, axs = plt.subplots(2, 2, figsize=(15, 9), facecolor="white")
    a, b, c, d = axs.ravel()
    a.plot(T, E, color=C1, lw=2)
    a.annotate(_usd(E[-1]), (T[-1], E[-1]), xytext=(-6, 8), textcoords="offset points", ha="right",
               color=INK, fontweight="bold")
    a.yaxis.set_major_formatter(_FF(_usd))
    _style(a, "Equity")
    b.bar(bt, br, width=_dt.timedelta(minutes=8.5), align="edge", color=[C1 if x >= 0 else NEG for x in br])
    b.axhline(0, color=MUTED, lw=0.8)
    b.yaxis.set_major_formatter(_FF(lambda v, _: f"{v:g}%"))
    _style(b, "Return in each 10 minutes")
    c.fill_between(T, dd, 0, color=NEG, alpha=0.15, lw=0)
    c.plot(T, dd, color=NEG, lw=1.5)
    c.yaxis.set_major_formatter(_FF(lambda v, _: f"{v:g}%"))
    _style(c, f"Drawdown from the day's peak (worst {min(dd):.2f}%)")
    for k, name, col in SMALL:
        if k == "jump" and not any("jump" in r[2] for r in rows):
            continue  # jump trade never on today (paper results are not in the log)
        y = [r[2].get(k, 0.0) for r in rows]
        d.plot(T, y, color=col, lw=2, label=f"{name} ({_usd(y[-1])})")
    d.axhline(0, color=MUTED, lw=0.8)
    d.yaxis.set_major_formatter(_FF(_usd))
    d.legend(frameon=False, labelcolor=INK, loc="best")
    _style(d, "Smaller strategies (estimates, separate scale)")
    fig.suptitle(f"QTC bot, {_day} (UTC)", x=0.01, ha="left", fontsize=15, fontweight="bold", color=INK)
    fig.tight_layout()
    fig.savefig(f"results_{_day}.png", dpi=150)
    plt.show()

    p = rows[-1][2]
    small = sum(p.get(k, 0) for k, _, _ in SMALL)
    print(f"{'UTC':<7}{'equity':>14}{'return':>9}")
    for t, e, r in list(zip(bt, be, br))[-12:]:
        print(f"{t:%H:%M}  {e:>14,.0f}{r:>+8.1f}%")
    print(f"\nDay: {_usd(E[0])} -> {_usd(E[-1])} ({E[-1] / E[0] - 1:+.0%})")
    print(f"Options after hedging and costs: {_usd(E[-1] - E[0] - small)}   everything else: {_usd(small)}")
    print(f"Saved results_{_day}.png")
