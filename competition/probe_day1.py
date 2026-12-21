"""First-contact probe for the live server. Run in Colab after Sections 1-4:

    %run -i probe_day1.py        # -i: uses the notebook's BACKEND, HEADERS and helper functions

It answers the questions CONFIG depends on and prints what to change. It trades single units
(1 share, 1000 FX units, 1 option contract) and closes every one of them: cost is a few spreads.
"""
import json
import math
import time

import numpy as np

from qtc_engine import bs_price, implied_T, parse_option

R = {}


def section(t):
    print("\n" + "=" * 8, t, "=" * 8)


def cash():
    return float(get_account()["cash"])  # noqa: F821 (notebook global)


def roundtrip(sym, qty, label):
    """Buy then sell qty; report fill prices, commission and the cash effect."""
    c0 = cash()
    rb = buy(sym, qty)  # noqa: F821
    c1 = cash()
    rs = sell(sym, qty)  # noqa: F821
    c2 = cash()
    print(f"{label}: buy -> {rb}\n{' ' * len(label)}  sell -> {rs}")
    print(f"{' ' * len(label)}  cash after buy {c1 - c0:+.4f}, after round trip {c2 - c0:+.4f}")
    return rb, rs, c1 - c0, c2 - c0


# 1. endpoints ---------------------------------------------------------------------------------
section("API endpoints (look for history / bars / cancel / time endpoints)")
try:
    spec = requests.get(f"{BACKEND}/openapi.json", timeout=10).json()  # noqa: F821
    for path, ops in spec.get("paths", {}).items():
        for m, op in ops.items():
            print(f"{m.upper():6s} {path:40s} {op.get('summary', '')}")
    R["paths"] = list(spec.get("paths", {}))
except Exception as e:
    print("openapi not available:", e)

# 2. tape & spreads ----------------------------------------------------------------------------
section("Tape: spreads (bps)")
tape = get_tape()  # noqa: F821
for s, q in sorted(tape.items()):
    if q.get("bid") and q.get("ask"):
        m = 0.5 * (q["bid"] + q["ask"])
        print(f"{s:10s} mid {m:12.4f}  spread {1e4 * (q['ask'] - q['bid']) / m:7.2f} bps  vol {q.get('volume')}  adv {q.get('adv')}")
R["symbols"] = list(tape)

# 3. replay speed ------------------------------------------------------------------------------
section("Replay speed: SPY mid changes over 120 s (polled every 2 s)")
mids, ts = [], []
for _ in range(60):
    mids.append(get_quote("SPY")["mid"])  # noqa: F821
    ts.append(time.time())
    time.sleep(2)
changes = int(np.sum(np.diff(mids) != 0))
print(f"{changes} changes in {ts[-1] - ts[0]:.0f} s -> about {60 * changes / (ts[-1] - ts[0]):.1f} per minute")
print("If minute data replays in real time expect ~1/min (more if quotes are interpolated).")
R["spy_changes_per_min"] = 60 * changes / (ts[-1] - ts[0])

# 4. order mechanics ---------------------------------------------------------------------------
section("Orders: equity round trip (commission, fill price)")
R["spy_rt"] = roundtrip("SPY", 1, "SPY x1")

section("Short selling: sell 1 IWM from flat, then buy back")
r = sell("IWM", 1)  # noqa: F821
print("sell from flat ->", r)
pos = get_account()["positions"].get("IWM")  # noqa: F821
print("position after:", pos)
if pos and pos.get("qty", 0) < 0:
    print("buy back ->", buy("IWM", 1))  # noqa: F821
    R["short_ok"] = True
else:
    R["short_ok"] = False
    print(">>> Shorting looks blocked: set CONFIG['allow_short'] = False")

section("Fractional shares")
r = buy("SPY", 0.5)  # noqa: F821
print("buy 0.5 SPY ->", r)
if "error" not in r and "detail" not in r:
    print("sell 0.5 ->", sell("SPY", 0.5))  # noqa: F821

section("Limit order behaviour: buy 1 SPY limit 5% below mid (does it rest? is there a cancel?)")
m = get_quote("SPY")["mid"]  # noqa: F821
r = buy("SPY", 1, order_type="limit", limit_price=round(0.95 * m, 2))  # noqa: F821
print("->", r)
print("positions SPY:", get_account()["positions"].get("SPY"))  # noqa: F821

section("FX units: buy/sell 1000 EURUSD=X and 1000 JPY=X (is cash change price*qty in USD?)")
R["eur_rt"] = roundtrip("EURUSD=X", 1000, "EURUSD x1000")
R["jpy_rt"] = roundtrip("JPY=X", 1000, "JPY=X x1000")
print("JPY=X: if cash moved by ~1000*price (~150k) the sim treats it as USD notional (no conversion).")

section("VIXX / VIXX_F1 tradeability")
for s in ("VIXX", "VIXX_F1"):
    r = buy(s, 1)  # noqa: F821
    print(s, "buy 1 ->", r)
    if "error" not in r and "detail" not in r:
        print(s, "sell 1 ->", sell(s, 1))  # noqa: F821

# 5. options -----------------------------------------------------------------------------------
section("Options: which underlyings have chains, expiries, IV, implied time to expiry")
R["chains"] = {}
for u in ["SPY", "QQQ", "IWM", "AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "TSLA", "JPM"]:
    try:
        ch = list_options(u)  # noqa: F821
    except Exception as e:
        print(f"{u:6s} no chain ({type(e).__name__})")
        continue
    if not len(ch):
        print(f"{u:6s} empty chain")
        continue
    S = get_quote(u)["mid"]  # noqa: F821
    exps = sorted(ch["expiry"].unique())
    near = ch[(ch.expiry == exps[0]) & (ch.cp == "C")]
    k = near.iloc[(near.strike - S).abs().argsort().iloc[0]]
    q = options_quote(k["symbol"])  # noqa: F821
    T = implied_T(q["mid"], S, k["strike"], q["iv"], "C")
    print(f"{u:6s} spot {S:9.2f} expiries {exps} n={len(ch)} iv={q['iv']} "
          f"ATM {k['symbol']} bid/ask {q['bid']:.3f}/{q['ask']:.3f}  implied T = "
          f"{'n/a' if T is None else f'{T * 252 * 390:.0f} trading-min ({T * 365 * 24 * 60:.0f} calendar-min)'}")
    R["chains"][u] = {"expiries": exps, "iv": q["iv"], "T_trading_min": None if T is None else T * 252 * 390}

section("Option quote consistency: same ATM SPY call quoted 5x alongside spot")
ch = list_options("SPY")  # noqa: F821
S = get_quote("SPY")["mid"]  # noqa: F821
near = ch[(ch.expiry == sorted(ch.expiry.unique())[0]) & (ch.cp == "C")]
sym = near.iloc[(near.strike - S).abs().argsort().iloc[0]]["symbol"]
T0 = None
for i in range(5):
    S = get_quote("SPY")["mid"]  # noqa: F821
    q = options_quote(sym)  # noqa: F821
    K = parse_option(sym)[3]
    T = implied_T(q["mid"], S, K, q["iv"], "C")
    T0 = T0 or T
    fair = bs_price(S, K, T0, q["iv"], "C") if T0 else float("nan")
    print(f"S {S:.2f}  quote mid {q['mid']:.3f}  BS(T0) {fair:.3f}  implied T {T}")
    time.sleep(1)
print("Large mismatches => the server prices options off a different spot than the tape: rely on the sanity filter.")

section("Option multiplier & commission: buy then sell 1 ATM SPY call")
q = options_quote(sym)  # noqa: F821
c0 = cash()
rb = buy_option_symbol(sym, 1)  # noqa: F821
c1 = cash()
rs = sell_option_symbol(sym, 1)  # noqa: F821
c2 = cash()
print("buy ->", rb, "\nsell ->", rs)
mult = abs(c1 - c0) / q["ask"] if q["ask"] else float("nan")
print(f"cash after buy {c1 - c0:+.2f} vs ask {q['ask']:.3f} -> implied multiplier ~{mult:.1f}; round trip {c2 - c0:+.2f}")
R["option_multiplier_est"] = mult

section("Greeks endpoint")
try:
    print(json.dumps(get_greeks(), default=str)[:800])  # noqa: F821
except Exception as e:
    print("greeks failed:", e)

section("Price impact: does a ~$200k SPY order move the price / the volume field?")
# If OUR order moves the mid, other teams' orders do too: the crowd is part of the price process,
# and opening-rush flow will create temporary dislocations (faded by the mr sleeve).
# If the tape's 'volume' jumps by our size, volume is a live gauge of competitor flow.
IMPACT_SHARES = globals().get("IMPACT_SHARES", 300)


def sample(sym, secs, every=0.5):
    out = []
    t_end = time.time() + secs
    while time.time() < t_end:
        q = get_quote(sym)  # noqa: F821
        out.append((q["mid"], q["bid"], q["ask"], q.get("volume", 0)))
        time.sleep(every)
    return np.array(out)


R["impact"] = []
for side, undo in (("buy", "sell"), ("sell", "buy")):
    pre = sample("SPY", 10)
    resp = place_order("SPY", side, IMPACT_SHARES)  # noqa: F821
    post = sample("SPY", 15)
    place_order("SPY", undo, IMPACT_SHARES)  # noqa: F821
    sgn = 1 if side == "buy" else -1
    noise = np.std(np.diff(pre[:, 0])) * math.sqrt(len(post)) / pre[-1, 0] * 1e4 if len(pre) > 2 else float("nan")
    move = sgn * (post[:, 0].mean() - pre[-1, 0]) / pre[-1, 0] * 1e4
    fill = resp.get("price") or resp.get("fill_price") or resp.get("avg_price")
    slip = sgn * (fill - (pre[-1, 2] if sgn > 0 else pre[-1, 1])) / pre[-1, 0] * 1e4 if fill else float("nan")
    dvol = post[0, 3] - pre[-1, 3]
    print(f"{side} {IMPACT_SHARES}: mid move in our direction {move:+.2f} bps (noise ~{noise:.2f}), "
          f"fill vs touch {slip:+.2f} bps, volume field change right after {dvol:+.0f}")
    R["impact"].append({"side": side, "move_bps": move, "noise_bps": noise, "slip_bps": slip, "dvol": dvol})
print("Read: move >> noise in both directions => prices react to participants' flow.\n"
      "      slip > 0 => size walks the book: lower max_order_usd.\n"
      "      dvol ~ our size => 'volume' counts participants' trades: watch it at the open.")

section("Final state (should be flat)")
show_account()  # noqa: F821
show_positions()  # noqa: F821

section("SUMMARY -> CONFIG changes")
print(json.dumps({k: v for k, v in R.items() if k not in ("spy_rt", "eur_rt", "jpy_rt")}, default=str, indent=1))
print(f"""
* allow_short          = {R.get('short_ok')}
* option_multiplier    = {round(R.get('option_multiplier_est', 100))}   (CONFIG default 100)
* vol_underlyings      = {[u for u in R['chains'] if u in ('SPY', 'AAPL', 'MSFT', 'NVDA', 'QQQ')]}
* minutes_per_bar      = 1.0 if ~1 SPY change/min with bar_seconds=60; otherwise
                         market minutes per tick = changes/min x bar_seconds/60 (if each change is a minute bar)
* If JPY=X cash moved by ~1000*price, drop JPY=X from trend_universe or size it in USD consistently.
""")
