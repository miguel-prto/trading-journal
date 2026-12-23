# Close everything at a set UK/UTC time, with retries: %run -i auto_flatten.py  (after the bot has started)
import datetime as _af_dt, threading as _af_th, time as _af_time

FLATTEN_AT = globals().get("FLATTEN_AT", "16:50")  # UTC, same as UK time in December


def _open_positions():
    return {s: p["qty"] for s, p in get_account()["positions"].items() if abs(p["qty"]) > 1e-9}  # noqa: F821


def _flatten_job(wait, stop):
    if stop.wait(wait):
        return
    for i in range(20):
        try:
            runner.flatten()  # noqa: F821  (pauses the bot, then closes options and stock)
            for s, q in _open_positions().items():
                if s.count("_") == 3:  # an option the bot lost track of
                    place_order(s, "sell" if q > 0 else "buy", abs(q))  # noqa: F821
            left = _open_positions()
            print(_af_time.strftime("%H:%M:%S"), "AUTO-FLATTEN:", "everything closed" if not left else f"still open {left}")
            if not left:
                return
        except Exception as e:
            print(_af_time.strftime("%H:%M:%S"), "AUTO-FLATTEN retrying:", repr(e)[:150])
        _af_time.sleep(globals().get("FLATTEN_RETRY", 15))
    text = "Auto-flatten gave up with positions still open. Check the account now."
    getattr(runner, "warn", print)(text)  # noqa: F821  (also goes to the phone)


if globals().get("_flatten_stop"):
    _flatten_stop.set()  # noqa: F821  (replace an earlier timer)
_now = _af_dt.datetime.now(_af_dt.timezone.utc)
_h, _m = map(int, FLATTEN_AT.split(":"))
_wait = (_now.replace(hour=_h, minute=_m, second=0, microsecond=0) - _now).total_seconds()
if globals().get("_TEST_WAIT") is not None:
    _wait = _TEST_WAIT  # noqa: F821
if _wait <= 0:
    print(f"{FLATTEN_AT} UTC has already passed today: timer NOT set")
else:
    _flatten_stop = _af_th.Event()
    _af_th.Thread(target=_flatten_job, args=(_wait, _flatten_stop), daemon=True).start()
    print(f"Auto-flatten set for {FLATTEN_AT} UTC, {_wait / 60:.0f} min from now")
