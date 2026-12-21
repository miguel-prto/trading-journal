# Read-only pricing check: places no orders. Run after notebook Sections 1-4 with: %run -i check_pricing.py
import math, time

CHECK_SECS = globals().get("CHECK_SECS", 180)
_N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _straddle(S, K, T, v):
    s = v * math.sqrt(T)
    d1 = math.log(S / K) / s + s / 2
    return S * (2 * _N(d1) - 1) - K * (2 * _N(d1 - s) - 1)


def _snap(c, p, K):
    """(time, spot, years to expiry, iv) implied by a call/put pair; None if it moved mid-read."""
    c1, p1, c2 = options_quote(c), options_quote(p), options_quote(c)  # noqa: F821
    if abs(c1["mid"] - c2["mid"]) > 1e-4 * c1["mid"]:
        return None
    S, px, lo, hi = K + c1["mid"] - p1["mid"], c1["mid"] + p1["mid"], 1e-7, 20.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if _straddle(S, K, m, c1["iv"]) < px else (lo, m)
    return time.time(), S, lo, c1["iv"]


a = get_account()  # noqa: F821
print(f"cash {a['cash']:,.0f}  equity {a['equity']:,.0f}  positions {a['positions'] or 'none'}")
legs, hist = {}, {}
for u in ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]:
    try:
        df, S = list_options(u), get_quote(u)["mid"]  # noqa: F821
        df = df[df.expiry == df.expiry.min()]
        K = min(df.strike, key=lambda k: abs(k - S))
        r = df[df.strike == K].set_index("cp").symbol
        legs[u], hist[u] = (r["C"], r["P"], K), []
    except Exception as e:
        print(u, "no usable chain:", repr(e))
print(f"sampling for {CHECK_SECS} s ...")
t0 = time.time()
while time.time() - t0 < CHECK_SECS:
    for u, l in legs.items():
        try:
            x = _snap(*l)
            if x:
                hist[u].append(x)
        except Exception:
            pass
    time.sleep(1)
for u, h in hist.items():
    if len(h) < 5:
        print(u, "too few clean samples:", len(h))
        continue
    wall = (h[-1][0] - h[0][0]) / 31536000
    speed = (h[0][2] - h[-1][2]) / wall
    rv = math.sqrt(sum(math.log(y[1] / x[1]) ** 2 for x, y in zip(h, h[1:])) / (wall * max(speed, 1)))
    ratio = f"{h[-1][3] / rv:.2f}" if rv > 1e-6 else "n/a (price not moving)"
    print(f"{u:5s} IV {h[-1][3]:.2f}  days to expiry {h[-1][2] * 365:.2f}  option clock x{speed:.1f}  "
          f"realised vol {rv:.2f}  IV/RV {ratio}")
