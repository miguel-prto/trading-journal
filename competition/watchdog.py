#!/usr/bin/env python3
"""Watchdog for the QTC Colab runner: run it on your own always-on server (standard library only).

The Colab Runner POSTs a heartbeat here every few minutes (Runner(..., heartbeat_url=...)).
This process alerts you when:
  * heartbeats stop (Colab disconnected / thread died)      -> repeated every RENOTIFY_MIN
  * drawdown crosses DD_ALERT, or the engine is killed/paused
  * new tick errors appear
  * a stress episode starts or ends
and sends a summary every SUMMARY_MIN. Optionally it also reads the account straight from the
competition backend (BACKEND + API_KEY) as an independent check that doesn't depend on Colab.

Configuration: environment variables (put them in a file and `set -a; . ./qtc.env; set +a`).
  QTC_TOKEN        shared secret; the runner must send the same value  (required)
  QTC_PORT         listen port (default 8787; open it in the OCI security list + host firewall)
  STALE_MIN        minutes without a heartbeat before alerting (default 10)
  RENOTIFY_MIN     repeat interval for an ongoing problem (default 30)
  SUMMARY_MIN      summary interval (default 30; 0 = off)
  DD_ALERT         drawdown alert level, e.g. 0.03 (default 0.03)
  ACTIVE_UTC       only alert on silence inside this UTC window, e.g. 08:30-21:30 (default always)
  Alert channels (any combination; with none configured alerts are just printed):
  NTFY_TOPIC       push to the ntfy app: https://ntfy.sh/<topic>; use a long random topic name
  TELEGRAM_TOKEN + TELEGRAM_CHAT_ID
  SMTP_HOST, SMTP_PORT (587), SMTP_USER, SMTP_PASS, ALERT_TO   (Gmail: use an app password)
  Independent account check (optional):
  BACKEND, API_KEY  same values as in the notebook's Section 1

Run:  nohup python3 watchdog.py >> watchdog.log 2>&1 &     (or as a systemd service)
"""
import json
import os
import smtplib
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

E = os.environ
TOKEN = E.get("QTC_TOKEN", "")
PORT = int(E.get("QTC_PORT", "8787"))
STALE = 60 * float(E.get("STALE_MIN", "10"))
RENOTIFY = 60 * float(E.get("RENOTIFY_MIN", "30"))
SUMMARY = 60 * float(E.get("SUMMARY_MIN", "30"))
DD_ALERT = float(E.get("DD_ALERT", "0.03"))
ACTIVE = E.get("ACTIVE_UTC", "")

state = {"hb": None, "hb_time": None, "errors": 0, "episode": False, "last_alert": {},
         "last_summary": 0.0, "warned": {}}
lock = threading.Lock()


def log(msg):
    print(datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), msg, flush=True)


# --- alert channels ------------------------------------------------------------------------------
def notify(title, body, urgent=False):
    log(f"ALERT {title}: {body}")
    if E.get("NTFY_TOPIC"):
        try:
            req = urllib.request.Request(f"https://ntfy.sh/{E['NTFY_TOPIC']}", data=body.encode(),
                                         headers={"Title": title, "Priority": "high" if urgent else "default"})
            urllib.request.urlopen(req, timeout=10).read()
        except Exception as e:
            log(f"ntfy failed: {e}")
    if E.get("TELEGRAM_TOKEN") and E.get("TELEGRAM_CHAT_ID"):
        try:
            data = urllib.parse.urlencode({"chat_id": E["TELEGRAM_CHAT_ID"], "text": f"{title}\n{body}"}).encode()
            urllib.request.urlopen(f"https://api.telegram.org/bot{E['TELEGRAM_TOKEN']}/sendMessage",
                                   data=data, timeout=10).read()
        except Exception as e:
            log(f"telegram failed: {e}")
    if E.get("SMTP_HOST") and E.get("ALERT_TO"):
        try:
            m = EmailMessage()
            m["Subject"], m["From"], m["To"] = f"[QTC] {title}", E.get("SMTP_USER", "qtc"), E["ALERT_TO"]
            m.set_content(body)
            with smtplib.SMTP(E["SMTP_HOST"], int(E.get("SMTP_PORT", "587")), timeout=20) as s:
                s.starttls()
                if E.get("SMTP_USER"):
                    s.login(E["SMTP_USER"], E.get("SMTP_PASS", ""))
                s.send_message(m)
        except Exception as e:
            log(f"email failed: {e}")


def alert_once(key, title, body, urgent=True):
    """Send an alert for a condition at most once every RENOTIFY seconds."""
    now = time.time()
    if now - state["last_alert"].get(key, 0) >= RENOTIFY:
        state["last_alert"][key] = now
        notify(title, body, urgent)


def clear(key, title=None, body=None):
    if state["last_alert"].pop(key, None) and title:
        notify(title, body or "", urgent=False)


def forward_warnings(hb):
    """Bot warnings (options it doesn't manage, positions left at the close). Each is sent once."""
    seen, now = state["warned"], time.time()
    for w in hb.get("warnings") or []:
        try:
            t, text = float(w[0]), str(w[1])[:500]
        except (TypeError, ValueError, IndexError, KeyError):
            continue
        if (t, text) in seen or now - t > 3600:
            continue
        seen[(t, text)] = now
        solved = "Sold it" in text or "Book corrected" in text
        notify("Bot fixed a position" if solved else "BOT WARNING: check positions",
               datetime.fromtimestamp(t, timezone.utc).strftime("%H:%M:%S UTC ") + text, urgent=not solved)
    for k in [k for k, at in seen.items() if now - at > 7200]:
        del seen[k]


def in_active_window():
    if not ACTIVE:
        return True
    a, b = ACTIVE.split("-")
    now = datetime.now(timezone.utc).strftime("%H:%M")
    return a <= now <= b


# --- independent check against the competition backend --------------------------------------------
def backend_account():
    if not (E.get("BACKEND") and E.get("API_KEY")):
        return None
    try:
        req = urllib.request.Request(E["BACKEND"].rstrip("/") + "/account", headers={"x-api-key": E["API_KEY"]})
        return json.loads(urllib.request.urlopen(req, timeout=15).read())
    except Exception as e:
        return {"error": str(e)}


# --- heartbeat receiver ---------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    def _reply(self, code, obj):
        body = json.dumps(obj, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/hb" or self.headers.get("X-Token") != TOKEN:
            return self._reply(403, {"ok": False})
        try:
            hb = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except Exception:
            return self._reply(400, {"ok": False})
        with lock:
            on_heartbeat(hb)
        self._reply(200, {"ok": True})

    def do_GET(self):  # curl "http://host:port/status?token=..."
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if q.get("token", [""])[0] != TOKEN:
            return self._reply(403, {"ok": False})
        with lock:
            self._reply(200, {"last_heartbeat_age_s": None if not state["hb_time"] else round(time.time() - state["hb_time"]),
                              "heartbeat": state["hb"]})

    def log_message(self, *a):
        pass


def fmt(hb):
    pnl = hb.get("pnl") or {}
    return (f"equity {hb.get('equity')}  dd {100 * (hb.get('dd') or 0):.2f}%  stress {hb.get('stress')}  "
            f"state {hb.get('state')}  trading {hb.get('trading')}\n"
            f"pnl by sleeve: {json.dumps(pnl)}\noption book: {hb.get('option_book')}  "
            f"ticks {hb.get('ticks')}  errors {hb.get('errors')}")


def on_heartbeat(hb):
    was_silent = "silent" in state["last_alert"]
    state["hb"], state["hb_time"] = hb, time.time()
    forward_warnings(hb)
    if was_silent:
        clear("silent", "Runner back", "Heartbeats resumed.\n" + fmt(hb))
    elif state["last_summary"] == 0:
        notify("Watchdog: first heartbeat received", fmt(hb), urgent=False)
        state["last_summary"] = time.time()
    if (hb.get("errors") or 0) > state["errors"]:
        alert_once("errors", "Tick errors", f"{hb['errors']} errors so far. Last:\n{hb.get('last_error')}")
    state["errors"] = hb.get("errors") or 0
    dd = hb.get("dd") or 0
    if dd >= DD_ALERT:
        alert_once("dd", f"Drawdown {100 * dd:.2f}%", fmt(hb))
    elif dd < 0.5 * DD_ALERT:
        clear("dd")
    if hb.get("state") == "killed":
        alert_once("killed", "Engine hit the kill switch (flat, sitting out)", fmt(hb))
    if hb.get("trading") is False:
        alert_once("paused", "Engine is paused (no orders)", fmt(hb), urgent=False)
    else:
        clear("paused")
    if hb.get("episode") and not state["episode"]:
        notify("Stress episode started", fmt(hb), urgent=False)
    if not hb.get("episode") and state["episode"]:
        notify("Stress episode ended", fmt(hb), urgent=False)
    state["episode"] = bool(hb.get("episode"))


# --- checker loop ---------------------------------------------------------------------------------
def checker():
    while True:
        time.sleep(30)
        with lock:
            now = time.time()
            age = None if state["hb_time"] is None else now - state["hb_time"]
            if age is not None and age > STALE and in_active_window():
                acct = backend_account()
                extra = "" if acct is None else f"\nBackend account: {json.dumps(acct, default=str)[:600]}"
                alert_once("silent", "RUNNER SILENT",
                           f"No heartbeat for {age / 60:.0f} min: Colab probably disconnected or the thread "
                           f"died. Reopen the notebook, rerun Sections 1-4 and start the runner.{extra}")
            fresh = age is not None and age <= STALE
            if SUMMARY and fresh and now - state["last_summary"] >= SUMMARY:
                state["last_summary"] = now
                acct = backend_account()
                extra = ""
                if acct and "error" not in acct:
                    extra = (f"\nBackend: equity {acct.get('equity')}  cash {acct.get('cash')}  "
                             f"positions {len(acct.get('positions', {}))}")
                notify("Summary", f"last heartbeat {0 if age is None else age / 60:.0f} min ago\n"
                       + fmt(state["hb"]) + extra, urgent=False)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Set QTC_TOKEN (any long random string, same as heartbeat_token in Colab).")
    threading.Thread(target=checker, daemon=True).start()
    log(f"watchdog listening on :{PORT}  stale>{STALE / 60:.0f}min  summary every {SUMMARY / 60:.0f}min")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
