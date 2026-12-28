# Repair the profit-by-source figures after the 15 Dec outage and switch to the new engine.
# %run -i upgrade.py   (needs the new qtc_engine.py in this folder; positions stay open)
def _upgrade(g):
    import json, pickle, time
    old = g["runner"]
    eng, cfg = old.eng, old.eng.cfg
    src = open("qtc_engine.py", encoding="utf8").read()
    if "def start_bot" not in src or "max_order_frac" not in src:
        raise RuntimeError("qtc_engine.py here is still the old one: upload it and wait for Drive to sync. Nothing changed.")
    code = compile(src, "qtc_engine.py", "exec")

    # Failed ticks still counted the profit of the same old positions, again and again. They advance
    # "bar" without writing a log line, so the bogus amount is the change across each jump in "bar".
    bogus, prev = {}, None
    with open(cfg["log_file"]) as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if "pnl_fix" in r:
                bogus, prev = {}, None
                continue
            if "bar" not in r or not r.get("pnl"):
                continue
            if prev and r["bar"] - prev["bar"] > 5:
                for k in ("vol_hedge", "mr", "trend"):
                    bogus[k] = bogus.get(k, 0.0) + r["pnl"].get(k, 0.0) - prev["pnl"].get(k, 0.0)
            prev = r
    print("stopping the old engine (positions stay open) ...")
    old.stop()
    if old.thread and old.thread.is_alive():
        raise RuntimeError("the old engine didn't stop. Wait 30 s and run this again.")
    try:
        before = {k: float(v) for k, v in eng.pnl_breakdown().items()}
        for k, v in bogus.items():
            eng.sleeve_pnl[k] -= v
        after = {k: float(v) for k, v in eng.pnl_breakdown().items()}
        eng.save_state()
        with open(cfg["state_file"], "rb") as f:
            st = pickle.load(f)
        st["vol_log"], st["equity"] = list(eng.sleeves["vol"].log), eng.equity
        with open(cfg["state_file"], "wb") as f:
            pickle.dump(st, f)
        if bogus:
            with open(cfg["log_file"], "a") as f:
                f.write(json.dumps({"t": time.time(), "pnl_fix": bogus}) + "\n")
        print(f"{'':<20}{'before':>14}{'repaired':>14}")
        for k in after:
            print(f"{k:<20}{before[k]:>14,.0f}{after[k]:>14,.0f}")
        exec(code, g)
        g["runner"] = g["start_bot"](g, token=old.hb_token, url=old.hb_url, state_file=cfg["state_file"],
                                     log_file=cfg["log_file"], events_file=cfg["events_file"])
        g["eng"] = g["runner"].eng
    except Exception as e:
        new = g.get("runner")
        if new is old or not (new.thread and new.thread.is_alive()):
            g["runner"] = old
            old.start()
            print("UPGRADE FAILED, the old engine is running again:", repr(e))
        else:
            raise


_upgrade(globals())
