"""Snapshot Polymarket + Kalshi Anthropic markets as of a cutoff timestamp.

Only prices at or before the cutoff are recorded. Resolution/outcome fields are
deliberately NOT written out (avoid look-ahead).
"""
import csv, json, sys, time, urllib.request, urllib.parse
from datetime import datetime, timezone

CUTOFF_DATE = sys.argv[2] if len(sys.argv) > 2 else "2026-11-03"
CUTOFF = int(datetime.fromisoformat(CUTOFF_DATE).replace(hour=21, tzinfo=timezone.utc).timestamp())  # ~4pm ET
START = CUTOFF - 3 * 86400
OUT = sys.argv[1]

PM_SLUGS = [
    "anthropic-ipo-by", "anthropic-ipo-date", "in-which-month-will-anthropic-ipo",
    "how-much-will-anthropic-raise-in-its-ipo", "what-will-anthropics-ipo-valuation-be",
    "anthropic-ipo-closing-market-cap", "anthropic-ipo-closing-market-cap-above",
    "anthropic-ipo-closing-market-cap-higher-strikes", "anthropic-ipo-closing-market-cap-979",
    "anthropic-ipo-closing-market-cap-119", "anthropic-ipo-closing-price-above-ipo-price-on-first-day",
    "will-anthropic-or-openai-ipo-first", "will-anthropics-valuation-hit-by-december-31",
    "will-anthropics-valuation-hit-by-november-30-2026", "anthropic-acquired-before-2027",
    "anthropic-vs-openai-higher-valuation-on-december-31",
]
KALSHI_SERIES = "KXIPOANTHROPIC"
KALSHI_EVENT = "KXIPOANTHROPIC-DATE"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def iso_ts(s):
    return int(datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()) if s else None


rows = []
for slug in PM_SLUGS:
    try:
        evs = get("https://gamma-api.polymarket.com/events?slug=" + slug)
    except Exception as e:
        print("ERR event", slug, e); continue
    if not evs:
        print("no event", slug); continue
    ev = evs[0]
    for m in ev.get("markets", []):
        created = iso_ts(m.get("createdAt") or m.get("startDate"))
        if created and created > CUTOFF:
            continue  # market did not exist yet on the cutoff date
        tokens = json.loads(m.get("clobTokenIds") or "[]")
        if not tokens:
            continue
        q = urllib.parse.urlencode({"market": tokens[0], "startTs": START, "endTs": CUTOFF, "fidelity": 60})
        try:
            hist = get("https://clob.polymarket.com/prices-history?" + q).get("history", [])
        except Exception as e:
            print("ERR hist", slug, e); continue
        hist = [h for h in hist if h["t"] <= CUTOFF]
        if not hist:
            continue
        last = hist[-1]
        rows.append({
            "venue": "Polymarket", "event": slug, "market": m.get("question"),
            "yes_price": round(float(last["p"]), 4),
            "price_time_utc": datetime.fromtimestamp(last["t"], timezone.utc).isoformat(),
            "market_created": (m.get("createdAt") or "")[:10],
        })
        time.sleep(0.2)

try:
    ev = get(f"https://api.elections.kalshi.com/trade-api/v2/events/{KALSHI_EVENT}?with_nested_markets=true")
    markets = ev.get("markets") or ev.get("event", {}).get("markets", [])
except Exception as e:
    print("ERR kalshi event", e); markets = []
for m in markets:
    if iso_ts(m.get("open_time")) > CUTOFF:
        continue
    q = urllib.parse.urlencode({"start_ts": START, "end_ts": CUTOFF, "period_interval": 60})
    try:
        c = get(f"https://api.elections.kalshi.com/trade-api/v2/series/{KALSHI_SERIES}/markets/{m['ticker']}/candlesticks?{q}")
    except Exception as e:
        print("ERR kalshi candles", m["ticker"], e); continue
    cs = [x for x in c.get("candlesticks", []) if x["end_period_ts"] <= CUTOFF]
    if not cs:
        continue
    last = cs[-1]
    price = last.get("price", {})
    close = price.get("close_dollars") or price.get("close")
    bid = last.get("yes_bid", {}).get("close_dollars") or last.get("yes_bid", {}).get("close")
    ask = last.get("yes_ask", {}).get("close_dollars") or last.get("yes_ask", {}).get("close")
    def norm(v):
        if v is None: return None
        v = float(v); return round(v / 100, 4) if v > 1 else round(v, 4)
    rows.append({
        "venue": "Kalshi", "event": KALSHI_EVENT,
        "market": f"Anthropic confirms IPO {m.get('no_sub_title') or m.get('yes_sub_title')}",
        "yes_price": norm(close) if close is not None else (round((norm(bid) + norm(ask)) / 2, 4) if bid and ask else None),
        "price_time_utc": datetime.fromtimestamp(last["end_period_ts"], timezone.utc).isoformat(),
        "market_created": (m.get("open_time") or "")[:10],
    })

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["venue", "event", "market", "yes_price", "price_time_utc", "market_created"])
    w.writeheader(); w.writerows(rows)
print(len(rows), "rows ->", OUT)
