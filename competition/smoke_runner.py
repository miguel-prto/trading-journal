"""Smoke test of the background Runner (thread) on the 1m replay via notebook-shaped helpers."""
import os, time
import qtc_engine as q
from smoke_live import get_tape, get_account, place_order, list_options, options_quote, rb  # reuse fakes

cfg = dict(q.CONFIG_LIVE, expiry_clock="implied", bar_seconds=0.01, verbose=False, state_file="sr_state.pkl",
           log_file="sr_log.jsonl", events_file="sr_events.jsonl")
eng = q.Engine(q.LiveBroker.from_notebook(globals()), cfg)
r = q.Runner(eng)
r.start(); time.sleep(4)
r.status()
r.set_weight("trend", 0.0)
r.pause(); n0 = rb.n_orders; time.sleep(1); print("orders while paused:", rb.n_orders - n0)
r.resume(); time.sleep(1)
r.flatten(); print("positions after flatten:", {k: v for k, v in rb.account()["positions"].items()})
r.stop()
for f in ("sr_state.pkl", "sr_log.jsonl", "sr_events.jsonl"):
    if os.path.exists(f): os.remove(f)
