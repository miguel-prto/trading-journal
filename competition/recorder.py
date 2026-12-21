#!/usr/bin/env python3
"""Records the simulator's public prices from our own server. Read-only: GET requests, no API key.

Every 5 s: the whole /tape (bid, ask, volume of every symbol).
Every 60 s: one at-the-money call and put on each of the 5 names we trade, to spot pricing changes.
Output: data/tape_<day>.jsonl and data/options_<day>.jsonl, compressed at the end of the day.

If the simulator's address changes, send the new one as a message to the ntfy topic.
Settings (environment): NTFY_TOPIC, REC_URL (first address to try), REC_DATE, REC_START, REC_END (UTC).
"""
import gzip
import json
import math
import os
import re
import shutil
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from statistics import median

E = os.environ
DAY = E.get("REC_DATE") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
NTFY = E.get("NTFY_BASE", "https://ntfy.sh").rstrip("/")
TOPIC = E.get("NTFY_TOPIC", "")
OUT = E.get("REC_DIR", "data")
TAPE_SECS, OPT_SECS = float(E.get("REC_TAPE_SECS", "5")), float(E.get("REC_OPT_SECS", "60"))
NAMES = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]
NORMAL_IV = {"SPY": .20, "QQQ": .22, "AAPL": .28, "MSFT": .24, "NVDA": .30}
ADDRESS = re.compile(E.get("REC_ADDRESS_RE", r"https://[\w-]+\.(?:app\.github\.dev|trycloudflare\.com)"))


def at(hhmm):
    return datetime.strptime(f"{DAY} {hhmm} +0000", "%Y-%m-%d %H:%M %z").timestamp()


START, END = at(E.get("REC_START", "08:45")), at(E.get("REC_END", "17:05"))
OPEN = at("09:00")
url = [E["REC_URL"].rstrip("/")]
tape, stop = {}, threading.Event()


def log(m):
    print(datetime.now(timezone.utc).strftime("%H:%M:%S"), m, flush=True)


def notify(title, body):
    log(f"{title}: {body}")
    if not TOPIC:
        return
    try:
        urllib.request.urlopen(urllib.request.Request(
            f"{NTFY}/{TOPIC}", data=body.encode(), headers={"Title": title}), timeout=10).read()
    except Exception as e:
        log(f"ntfy failed: {e}")


def get(path, timeout=20):
    with urllib.request.urlopen(url[0] + path, timeout=timeout) as r:
        return json.loads(r.read())


def save(kind, row):
    with open(f"{OUT}/{kind}_{DAY}.jsonl", "a") as f:
        f.write(json.dumps(row, separators=(",", ":")) + "\n")


# --- new address from the phone --------------------------------------------------------------------
def listen():
    since = str(int(time.time() - 6 * 3600))  # also catches an address sent before we started
    while not stop.wait(float(E.get("REC_LISTEN_SECS", "30"))):
        try:
            with urllib.request.urlopen(f"{NTFY}/{TOPIC}/json?poll=1&since={since}", timeout=15) as r:
                msgs = [json.loads(x) for x in r.read().splitlines() if x.strip()]
        except Exception as e:
            log(f"ntfy poll failed: {e}")
            continue
        for m in msgs:
            since = m.get("id") or since
            hit = ADDRESS.search(m.get("message") or "")
            if hit and hit.group(0) != url[0]:
                url[0] = hit.group(0)
                notify("Recorder: new address set", "Trying it now.")


# --- option pricing check --------------------------------------------------------------------------
def model_straddle(S, K, T, v):
    n = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
    s = v * math.sqrt(T)
    d1 = math.log(S / K) / s + s / 2
    return S * (2 * n(d1) - 1) - K * (2 * n(d1 - s) - 1)


def options():
    chains, chains_at, odd, told, ok_told = {}, 0, 0, False, False
    while not stop.wait(OPT_SECS):
        if not tape or time.time() - tape["t"] > 60:
            continue
        ivs, ratios = {}, []
        try:
            if time.time() - chains_at > 1800:
                chains = {u: get(f"/options/chain/{u}")["chain"] for u in NAMES}
                chains_at = time.time()
            for u in NAMES:
                S = tape["q"][u][0]
                live = [s for s in chains[u] if s.split("_")[1] > DAY]
                exp = min(s.split("_")[1] for s in live)
                c = min((s for s in live if s.split("_")[1] == exp and s.split("_")[2] == "C"),
                        key=lambda s: abs(float(s.split("_")[3]) - S))
                p = c.replace("_C_", "_P_")
                t = time.time()
                qc, qp = get(f"/options/quote/{c}"), get(f"/options/quote/{p}")
                save("options", {"t": round(t, 1), "c": c, "call": qc, "put": qp})
                K = float(c.split("_")[3])
                T = (datetime.strptime(exp + " +0000", "%Y-%m-%d %z").timestamp() - t) / (365 * 86400)
                ivs[u] = qc["iv"]
                ratios.append((qc["mid"] + qp["mid"])
                              / model_straddle(K + qc["mid"] - qp["mid"], K, T, NORMAL_IV[u]))
        except Exception as e:
            log(f"options failed: {e!r}")
            continue
        r = median(ratios)
        odd = odd + 1 if not 0.75 < r < 1.35 else 0
        detail = f"Straddles cost {r:.2f}x yesterday's formula. IVs: {ivs}"
        if odd == 0 and not ok_told:
            ok_told = True
            notify("Option pricing unchanged", detail)
        if odd == 3 and not told:
            told = True
            notify("OPTION PRICING CHANGED", detail + "\nCheck before starting the bot.")


# --- main loop -------------------------------------------------------------------------------------
def main():
    os.makedirs(OUT, exist_ok=True)
    if time.time() > END:
        return log("session already over")
    log(f"waiting for {DAY}; recording {START:.0f}-{END:.0f}")
    while time.time() < START:
        time.sleep(min(30, max(0.1, START - time.time())))
    if TOPIC:
        threading.Thread(target=listen, daemon=True).start()
    threading.Thread(target=options, daemon=True).start()
    last_ok = warned = moved = 0
    prev, n = None, 0
    while time.time() < END:
        t0 = time.time()
        try:
            raw = get("/tape")
            q = {s: [x["bid"], x["ask"], x.get("volume")] for s, x in raw.items()
                 if isinstance(x, dict) and x.get("bid") and x.get("ask")}
            if not q:
                raise ValueError("empty tape")
            t1 = time.time()
            tape.update(t=t1, q=q)
            save("tape", {"t": round(t1, 2), "lag": round(t1 - t0, 2), "q": q})
            n += 1
            if not last_ok or warned:
                notify("Recorder: receiving prices", f"{len(q)} symbols, {n} snapshots so far.")
            last_ok, warned = t1, 0
            if prev and not moved and sum(q[s][:2] != prev[s][:2] for s in q if s in prev) > len(q) / 2:
                moved = 1
                notify("Recorder: market is moving", "Prices are changing.")
            prev = q
        except Exception as e:
            log(f"tape failed: {e!r}")
            now = time.time()
            if now - max(last_ok, OPEN) > 600 and now - warned > 1800:
                warned = now
                notify("Recorder: no prices", "Nothing for 10 min. If the simulator's address changed, "
                       "send the new one as a message in this topic.")
        time.sleep(max(0.2, TAPE_SECS - (time.time() - t0)))
    stop.set()
    time.sleep(2)
    for kind in ("tape", "options"):
        f = f"{OUT}/{kind}_{DAY}.jsonl"
        if os.path.exists(f):
            with open(f, "rb") as a, gzip.open(f + ".gz", "wb") as b:
                shutil.copyfileobj(a, b)
    notify("Recorder: finished", f"{n} snapshots saved for {DAY}.")


if __name__ == "__main__":
    main()
