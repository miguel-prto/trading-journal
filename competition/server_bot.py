# Run the bot on our own server instead of Colab (the organisers allowed it on 23 Dec).
# NEVER run it while the Colab bot is running: two bots trade the same account and double every order.
#
#   botenv/bin/python server_bot.py --state qtc_state_day8.pkl            # live
#   botenv/bin/python server_bot.py --state test.pkl --dry-run --minutes 3 # no orders, no phone alerts
#
# Settings come from bot.env next to this file: BACKEND, API_KEY, QTC_TOKEN (the watchdog token).
# Control while it runs: write one command into the file "cmd" next to this file, e.g.
#   echo status > cmd      also: pause, resume, flatten, reset, stop, jump 0.25, jump 0
# The answer goes to the service log (journalctl -u qtc-bot) and status.txt.
import argparse, contextlib, io, os, signal, sys, threading, time, types

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)

try:  # Python 3.8 has no zoneinfo; the engine only needs ZoneInfo("America/New_York")
    import zoneinfo  # noqa: F401
except ImportError:
    from dateutil import tz as _tz
    sys.modules["zoneinfo"] = types.SimpleNamespace(ZoneInfo=_tz.gettz)

import numpy as _np
if not hasattr(_np, "_core"):  # state files saved by Colab's numpy 2 refer to numpy._core
    import numpy.core.multiarray, numpy.core.numeric  # noqa: E401,F401
    for _m in ("", ".multiarray", ".numeric", "._multiarray_umath"):
        sys.modules["numpy._core" + _m] = sys.modules.get("numpy.core" + _m) or __import__("numpy.core" + _m, fromlist=["_"])

import pandas as pd
import requests

ap = argparse.ArgumentParser()
ap.add_argument("--state", required=True)
ap.add_argument("--dry-run", action="store_true", help="read prices and the account, never send an order")
ap.add_argument("--minutes", type=float, default=None, help="stop after this long (for tests)")
ap.add_argument("--jump", type=float, default=0.25)
ap.add_argument("--flatten-at", default="16:50", help="UTC")
args = ap.parse_args()

E = dict(os.environ)
with open(os.path.join(HERE, "bot.env")) as f:
    for line in f:
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.strip().split("=", 1)
            E.setdefault(k, v)
BACKEND, HEADERS = E["BACKEND"].rstrip("/"), {"x-api-key": E["API_KEY"]}
TOKEN = None if args.dry_run else E.get("QTC_TOKEN")
S = requests.Session()


def say(*a):
    print(time.strftime("%H:%M:%S", time.gmtime()), *a, flush=True)


# The notebook's Sections 1-4, with a 30 s timeout on every request
def get_account():
    r = S.get(f"{BACKEND}/account", headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()


def get_tape():
    r = S.get(f"{BACKEND}/tape", timeout=30)
    r.raise_for_status()
    return r.json()


def list_options(underlying):
    r = S.get(f"{BACKEND}/options/chain/{underlying}", timeout=30)
    r.raise_for_status()
    rows = []
    for sym in r.json()["chain"]:
        und, exp, cp, strike = sym.split("_")
        rows.append({"symbol": sym, "underlying": und, "expiry": exp, "cp": cp, "strike": float(strike)})
    return pd.DataFrame(rows).sort_values(["expiry", "cp", "strike"]).reset_index(drop=True)


def options_quote(symbol):
    r = S.get(f"{BACKEND}/options/quote/{symbol}", timeout=30)
    r.raise_for_status()
    return r.json()


def place_order(symbol, side, qty, order_type="market", limit_price=None):
    if args.dry_run:
        say(f"DRY RUN, not sent: {side} {qty:g} {symbol}")
        return {"error": "dry run: order not sent"}
    body = {"symbol": symbol, "side": side, "qty": float(qty), "order_type": order_type}
    if limit_price is not None:
        body["limit_price"] = float(limit_price)
    r = S.post(f"{BACKEND}/order", headers=HEADERS, json=body, timeout=30)
    try:
        return r.json()
    except Exception:
        return {"error": r.text, "status_code": r.status_code}


G = {"__name__": "qtc_bot", "get_account": get_account, "get_tape": get_tape, "list_options": list_options,
     "options_quote": options_quote, "place_order": place_order, "FLATTEN_AT": args.flatten_at}
exec(compile(open("qtc_engine.py", encoding="utf8").read(), "qtc_engine.py", "exec"), G)

say("server bot starting", "(DRY RUN: no orders, no phone alerts)" if args.dry_run else "(LIVE)")
runner = G["start_bot"](G, token=TOKEN, url="http://127.0.0.1:8787/hb", state_file=args.state)
if args.dry_run:
    say("dry run: auto-flatten not set")
else:
    exec(compile(open("auto_flatten.py", encoding="utf8").read(), "auto_flatten.py", "exec"), G)
runner.jump(args.jump)


def status_text():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        runner.status()
    return buf.getvalue()


def write_status():
    with open("status.txt.tmp", "w") as f:
        f.write(status_text())
    os.replace("status.txt.tmp", "status.txt")


def command(text):
    word, *rest = text.split()
    if word == "status":
        print(status_text(), flush=True)
    elif word == "pause":
        runner.pause()
    elif word == "resume":
        runner.resume()
    elif word == "flatten":
        runner.flatten()
    elif word == "jump":
        runner.jump(float(rest[0]) if rest else args.jump)
    elif word == "reset":  # once, at the start of the day only
        with runner.lock:
            e = runner.eng
            e.equity0 = e.peak = e.equity
            e.sleeve_pnl.clear()
            e.sleeves["vol"].log.clear()
        say(f"figures reset: today starts at ${e.equity:,.0f}")
    elif word == "stop":
        stop.set()
    else:
        say("unknown command:", text)


stop = threading.Event()
for sig in (signal.SIGTERM, signal.SIGINT):
    signal.signal(sig, lambda *_: stop.set())
end = None if args.minutes is None else time.time() + 60 * args.minutes
last_line = 0
while not stop.wait(5):
    if os.path.exists("cmd"):
        text = open("cmd").read().strip()
        os.remove("cmd")
        if text:
            say("command:", text)
            try:
                command(text)
            except Exception as e:
                say("command failed:", repr(e))
    try:
        write_status()
        if time.time() - last_line >= 300:
            last_line = time.time()
            d, p = runner.eng.diag or {}, runner.eng.pnl_breakdown()
            if d:
                say(f"equity ${d['equity']:,.0f}  profit {p['total']:+,.0f}  drawdown {d['dd']:.2%}  "
                    f"straddles {len(runner.eng.sleeves['vol'].book)}  errors {runner.errors}")
    except Exception as e:
        say("status failed:", repr(e))
    if not (runner.thread and runner.thread.is_alive()):
        say("ENGINE THREAD STOPPED")
        runner.warn("Server bot: engine thread stopped. Check the account now.")
        time.sleep(5)
        sys.exit(1)  # systemd restarts it
    if end and time.time() > end:
        break
say("stopping (positions are left as they are)")
runner.stop()
with runner.lock:
    runner.eng.save_state()
say("state saved to", args.state)
