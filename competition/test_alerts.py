"""End to end on this computer: bot warning -> heartbeat -> watchdog -> alert, once only; and auto-flatten giving up.
Sends nothing to the phone (no NTFY_TOPIC). About 20 s."""
import os, subprocess, sys, tempfile, time
import qtc_engine as q
from test_jump import Tape
PORT, TOKEN, S = "18787", "local-test", "SPY_2026-12-24_C_600.0"
env = {k: v for k, v in os.environ.items() if k not in ("NTFY_TOPIC", "TELEGRAM_TOKEN", "SMTP_HOST")}
env.update(QTC_TOKEN=TOKEN, QTC_PORT=PORT, PYTHONUNBUFFERED="1")
wd = subprocess.Popen([sys.executable, "watchdog.py"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
try:
    time.sleep(1.5)
    b = Tape("tape_2026-12-17.jsonl", "2026-12-24", delay=1); b.i = 200
    tape = b.tape
    def step_tape(): b.i += 1; return tape()
    b.tape = step_tape
    cfg = dict(q.CONFIG_LIVE, verbose=False, events_file=os.devnull, log_file=os.devnull, state_file=os.path.join(tempfile.mkdtemp(), "s.pkl"), bar_seconds=.05, session_close_et="14:00")
    r = q.Runner(q.Engine(b, cfg), save_every=10 ** 9, heartbeat_url=f"http://127.0.0.1:{PORT}/hb", heartbeat_token=TOKEN, heartbeat_every=20)
    r.start(); time.sleep(3)
    with r.lock: b.pos[S] = 1000
    time.sleep(5)
    r._stop.set(); r.thread.join(10)
    # auto-flatten that can never close
    b.order = lambda *a, **k: {"error": "ReadTimeout"}; b.pos["SPY"] = 10
    g = dict(runner=r, get_account=b.account, place_order=b.order, _TEST_WAIT=.1, FLATTEN_RETRY=.01, __name__="nb")
    exec(open("auto_flatten.py", encoding="utf8").read(), g); time.sleep(6)
finally:
    wd.terminate(); out = wd.communicate()[0]
stray, gave = out.count("ALERT Bot fixed a position"), out.count("Auto-flatten gave up")
print("\n".join(l for l in out.splitlines() if "ALERT" in l)[:900])
ok = stray == 1 and gave == 1 and b.pos.get(S, 0) == 0
print("PASS" if ok else f"FAIL stray={stray} gave={gave} errors={r.errors} {r.last_error}"); sys.exit(not ok)
