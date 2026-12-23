"""A stray option appears in the account (e.g. after a server rollback): the bot must sell it, also right after a
hot-swap, retry a failed sale, leave manual_symbols alone and do nothing while paused. About 10 s."""
import os, sys
import qtc_engine as q
from test_jump import Tape
S = "SPY_2026-12-24_C_600.0"


class T(Tape):
    fail = 0
    def order(self, s, side, n, *a, **k):
        if s == S and self.fail > 0:
            self.fail -= 1; return {"error": "ReadTimeout"}
        return super().order(s, side, n, *a, **k)


def go(name, manual=(), paused=False, fail=0, sold=True):
    b = T("tape_2026-12-17.jsonl", "2026-12-24", delay=1); b.fail = fail
    e = q.Engine(b, dict(q.CONFIG_LIVE, verbose=False, events_file=os.devnull, session_close_et="14:00", manual_symbols=list(manual)))
    gone = None
    for b.i in range(200, 330):
        if b.i == 280: b.pos[S] = 1000; e.trading = not paused
        e.step()
        if b.i >= 280 and gone is None and not b.pos.get(S): gone = b.i - 280
    ok = (gone is not None) == sold and b.pos.get(S, 0) >= 0 and (sold or b.pos[S] == 1000)
    print(f"{'PASS' if ok else 'FAIL'} {name}: sold after {gone} ticks"); return ok


r = [go("stray option"), go("first two sales time out", fail=2), go("manual symbol", manual=[S], sold=False),
     go("manual underlying", manual=["SPY"], sold=False), go("paused", paused=True, sold=False)]
sys.exit(not all(r))
