# Live patch, no restart needed: %run -i boost.py  (after cell C; run again after any restart)
# Prices jump between the tape read and the option quotes, so time to expiry implied from a quote
# is unreliable and good straddles get rejected. Use the known expiry (00:00 UTC on the date) instead.
import datetime as _boost_dt, time as _boost_time


def _exact_T(exp):
    return (_boost_dt.datetime.fromisoformat(exp + "T00:00:00+00:00").timestamp() - _boost_time.time()) / 31536000


def apply_boost(eng, premium=0.02):
    v = eng.sleeves["vol"]
    if not getattr(v, "_boosted", False):
        pick0 = v._pick

        def pick(chain, und, S):
            r = pick0(chain, und, S)
            if r:
                v._exp = r[0]
            return r

        def T(q, S, K, cp, iv):
            x = _exact_T(v._exp)
            return x if x > 0 else None
        v._pick, v._T, v._boosted = pick, T, True
    for st in list(v.book.values()):  # correct the hedging clock of straddles already open
        x = _exact_T(st["legs"][0]["sym"].split("_")[1])
        if x > 0:
            st["T"], st["T0"], st["bar0"] = x, x, eng.bar
    eng.cfg["option_quote_tol"] = 0.5
    eng.cfg["vol_premium_frac"] = premium
    eng.cfg["max_order_usd"] = 500_000  # larger straddles need larger hedge orders
    print(f"boost on: {premium:.1%} per straddle, open now: {list(v.book)}")


if "runner" in globals():
    if runner.eng.cfg.get("expiry_clock") == "exact":  # noqa: F821
        print("already built into this engine: nothing to do")
    else:
        with runner.lock:  # noqa: F821
            apply_boost(runner.eng, globals().get("PREMIUM", 0.02))  # noqa: F821
