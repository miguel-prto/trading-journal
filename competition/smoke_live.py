"""Smoke test: drive LiveBroker + run_live through notebook-shaped helper functions backed by the replay."""
import os, pandas as pd
import qtc_engine as q
from replay import ReplayBroker, load

px = load("1m").iloc[:400]
rb = ReplayBroker(px)

def get_tape():
    t = rb.tape(); rb.advance(); return t
def get_account(): return rb.account()
def place_order(symbol, side, qty, order_type="market", limit_price=None): return rb.order(symbol, side, qty, order_type, limit_price)
def list_options(u):
    rows = [dict(zip(["underlying", "expiry", "cp", "strike"], q.parse_option(s)), symbol=s) for s in rb.option_chain(u)]
    df = pd.DataFrame(rows)
    return df.sort_values(["expiry", "cp", "strike"]).reset_index(drop=True)
def options_quote(sym): return rb.option_quote(sym)

if __name__ == "__main__":
    for f in ("smoke_state.pkl", "smoke_log.jsonl"):
        if os.path.exists(f): os.remove(f)
    cfg = dict(q.CONFIG_LIVE, expiry_clock="implied", bar_seconds=0, verbose=False, state_file="smoke_state.pkl", log_file="smoke_log.jsonl")
    eng = q.Engine(q.LiveBroker.from_notebook(globals()), cfg)
    q.run_live(eng, max_bars=390)
    print("equity", round(rb.account()["equity"]), "orders", rb.n_orders, "last diag", eng.diag)
    eng2 = q.Engine(q.LiveBroker.from_notebook(globals()), cfg)
    print("reload ok:", eng2.load_state(), eng2.ms.n, "bars")
    os.remove("smoke_state.pkl"); os.remove("smoke_log.jsonl")
