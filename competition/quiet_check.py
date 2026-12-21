# Does the bot really lose money in the quiet phase after a jump? %run -i quiet_check.py  (read-only)
import statistics as _st

QUIET_TICKS = 75   # about 7 minutes after a jump
with runner.lock:  # noqa: F821
    _eq = [e for _, e in runner.eng.equity_curve]  # noqa: F821
    _px = {s: list(v) for s, v in runner.eng.ms.mid.items() if s in (  # noqa: F821
        "SPY QQQ IWM EEM XLE XLF GLD TLT HYG USO AAPL MSFT NVDA AMZN META GOOGL TSLA JPM").split()}
_n = min([len(_eq)] + [len(v) for v in _px.values()])
_eq, _px = _eq[-_n:], {s: v[-_n:] for s, v in _px.items()}
_since, _b = None, {"jump": [], "quiet": [], "moving": []}
for _i in range(1, _n):
    _m = _st.median(abs(v[_i] / v[_i - 1] - 1) for v in _px.values())
    if _m > 0.015:
        _since = 0
        _k = "jump"
    else:
        _since = None if _since is None else _since + 1
        _k = "moving" if _since is None or _since > QUIET_TICKS else "quiet"
    _b[_k].append(_eq[_i] / _eq[_i - 1] - 1)
print(f"{'phase':<9}{'ticks':>7}{'total return':>14}{'per 10 min':>12}{'losing ticks':>14}")
for _k, _r in _b.items():
    if _r:
        _qc_total = 1.0
        for _x in _r:
            _qc_total *= 1 + _x
        _p = "" if _k == "jump" else f"{_qc_total ** (110 / len(_r)) - 1:+.2%}"
        print(f"{_k:<9}{len(_r):>7}{_qc_total - 1:>+14.2%}{_p:>12}{sum(x < 0 for x in _r) / len(_r):>14.0%}")
