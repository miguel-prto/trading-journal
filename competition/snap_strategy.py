"""Snap strategy (experimental, NOT part of the live bot).

On 15 Dec every stock drifted far from its level during the replay's "night", then jumped back at
the next replay open. This bets on the return, in small size:
  anchor     median price over the first minute after a snap
  position   against the deviation once it exceeds ENTRY, at most POS of equity per name
  stop       all flat until the next snap if the round loses STOP of equity
Run it directly to paper trade the live tape (read-only GET requests, no orders):
  python snap_strategy.py <BACKEND> <minutes> <output.jsonl>
"""
import json, math, statistics as st, sys, time, urllib.request

NAMES = ["SPY", "QQQ", "IWM", "EEM", "XLE", "XLF", "GLD", "TLT", "HYG", "USO", "AAPL", "MSFT",
         "NVDA", "AMZN", "META", "GOOGL", "TSLA", "JPM"]
ENTRY, FULL, POS, STOP, BAND = 0.04, 0.10, 0.03, 0.02, 0.005
SNAP_MOVE = 0.015      # median |move| across names in one tick that counts as a snap
COST = 2e-4            # 1 bp commission + 1 bp half spread per fill


class SnapStrategy:
    def __init__(self, wait=0.0, anchors=None):
        self.wait = wait                      # seconds after a snap before entering
        self.anchor = dict(anchors or {})
        self.t_snap, self.after, self.prev = None, {}, {}
        self.w, self.round, self.total, self.stopped, self.worst = {}, 0.0, 0.0, False, 0.0
        self.rounds = []

    def tick(self, t, px):
        """Returns True on a snap. PnL is in fractions of starting equity."""
        rets = {s: p / self.prev[s] - 1 for s, p in px.items() if s in self.prev}
        pnl = sum(w * rets.get(s, 0.0) for s, w in self.w.items())
        self.round += pnl
        self.worst = min(self.worst, self.round)
        self.prev = dict(px)
        snap = (len(rets) >= 8 and st.median(abs(r) for r in rets.values()) > SNAP_MOVE
                and (self.t_snap is None or t - self.t_snap > 300))
        if snap:
            held = {s: round(w, 4) for s, w in self.w.items() if w}
            self._set({})
            self.rounds.append(dict(t=t, pnl=self.round, worst=self.worst, snap_pnl=pnl, held=held))
            self.total += self.round
            self.round, self.worst, self.stopped = 0.0, 0.0, False
            self.t_snap, self.after = t, {s: [] for s in px}
            return True
        if self.t_snap is not None and t - self.t_snap < 60:
            for s, p in px.items():
                self.after.setdefault(s, []).append(p)
            return False
        if self.after:
            self.anchor, self.after = {s: st.median(v) for s, v in self.after.items() if v}, {}
        if self.round < -STOP:
            self.stopped = True
        if self.stopped or (self.t_snap is not None and t - self.t_snap < self.wait):
            self._set({})
            return False
        tgt = {}
        for s, a in self.anchor.items():
            if s not in px:
                continue
            d, cur = px[s] / a - 1, self.w.get(s, 0.0)
            if abs(d) > ENTRY or (cur and abs(d) > ENTRY / 2 and cur * d < 0):
                x = -math.copysign(POS * min(1.0, abs(d) / FULL), d)
                tgt[s] = x if abs(x - cur) > BAND else cur
        self._set(tgt)
        return False

    def _set(self, tgt):
        for s in set(tgt) | set(self.w):
            self.round -= abs(tgt.get(s, 0.0) - self.w.get(s, 0.0)) * COST
        self.w = {s: w for s, w in tgt.items() if w}


def main(backend, minutes, out, seeds=None):
    # "late" enters only 12 min after a snap: less time for a drift to run against it
    strats = {"always": SnapStrategy(0, seeds), "late": SnapStrategy(720, seeds)}
    t0, last = time.time(), 0
    with open(out, "a") as f:
        while time.time() - t0 < minutes * 60:
            t = time.time()
            try:
                tape = json.load(urllib.request.urlopen(backend + "/tape", timeout=8))
                px = {s: tape[s]["mid"] for s in NAMES if s in tape}
                f.write(json.dumps({"t": round(t, 1), "px": px}) + "\n"); f.flush()
                for k, s in strats.items():
                    if s.tick(t, px):
                        print(time.strftime("%H:%M:%S", time.gmtime(t)), "SNAP", k, json.dumps(s.rounds[-1]), flush=True)
                if t - last > 300:
                    last = t
                    print(time.strftime("%H:%M:%S", time.gmtime(t)),
                          {k: f"open round {s.round:+.3%}, worst {s.worst:+.3%}, total {s.total:+.3%}, names {len(s.w)}"
                           + (" STOPPED" if s.stopped else "") for k, s in strats.items()}, flush=True)
            except Exception as e:
                print("tick failed", repr(e)[:120], flush=True)
            time.sleep(max(0, 5 - (time.time() - t)))
    print("DONE", {k: dict(total=s.total, rounds=len(s.rounds)) for k, s in strats.items()}, flush=True)


if __name__ == "__main__":
    # anchors seen in the calm stretch at 09:21 UTC on 15 Dec, used until the first snap is observed
    main(sys.argv[1].rstrip("/"), float(sys.argv[2]), sys.argv[3],
         {"SPY": 680.0, "QQQ": 629.0, "NVDA": 203.0, "TLT": 90.2, "GLD": 368.0})
