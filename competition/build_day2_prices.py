"""Rebuild 15 Dec prices from the bot's saved history (no times) and its log (times only)."""
import json, pickle, time
import numpy as np
D = "../data/raw/qtc/"
f = lambda x: time.strftime("%H:%M:%S", time.gmtime(x))
mid = pickle.load(open(D + "qtc_state_day2.pkl", "rb"))["mid"]     # our own file
L = []
for l in open(D + "qtc_log.jsonl"):
    try: L.append(json.loads(l))
    except ValueError: pass
day = [x for x in L if time.strftime("%d", time.gmtime(x["t"])) == "15"]
s = max(i for i, x in enumerate(day) if x["t"] < 1797325800 and x.get("bar") == 1)   # last morning start (before 09:10)
day = day[s:]
new_t0 = next(x["t"] for x in day if x["t"] > 1797345000 and x.get("bar") == 1)
new = [x["t"] for x in day if x["t"] >= new_t0 and x["bar"] < 2000 and x.get("state") != "market_closed"]
old = [x["t"] for x in day if (x["t"] < new_t0) and x.get("state") != "market_closed"]
N = 4000
print("new-engine ticks", len(new), "old-engine ticks", len(old))
tape = [json.loads(x) for x in open(D + "live_tape_2026-12-15.jsonl")]
S = list(tape[0]["px"]); tt = np.array([r["t"] for r in tape]); TP = np.array([[r["px"][s] for s in S] for r in tape])
M = np.array([mid[s] for s in S]).T
best = []
for sh in range(-400, 101):          # the last old save may be a few ticks before the switch
    k = N - len(new) + sh           # index in mid of the first new-engine tick
    o = np.array(old[-k:]); idx = np.arange(k - len(o), k)
    j = np.where((o > tt[0]) & (o < tt[-1]))[0]
    if len(j) < 100: continue
    near = np.abs(tt[None, :] - o[j][:, None]).argmin(1)
    best.append((np.median(np.abs(np.log(M[idx[j]] / TP[near]))), sh))
best.sort(); err, sh = best[0]; print("best alignment shift", sh, "typical difference %.2f%%" % (100 * err), "next best", [(b[1], round(100 * b[0], 2)) for b in best[1:4]])
k = N - len(new) + sh
tnew = new[sh * -1:] if sh < 0 else new
T = np.array(old[-k:] + new)[-N:] if sh >= 0 else np.array((old[-k:] + new))
off = len(T) - N
idx = np.arange(N)
t_all = np.concatenate([np.array(old[-k:]), np.array(new)[: N - k]]); start = k - len(old[-k:])
P = {s: np.array(v)[start:start + len(t_all)] for s, v in mid.items()}
keep = np.concatenate([[True], np.diff(t_all) > 0]); t_all = t_all[keep]; P = {s: v[keep] for s, v in P.items()}
with open(D + "tape_2026-12-15_from_bot.jsonl", "w") as g:
    for i, t in enumerate(t_all): g.write(json.dumps({"t": round(float(t), 2), "px": {s: float(P[s][i]) for s in P}}) + "\n")
print(len(t_all), f(t_all[0]), f(t_all[-1]), "gaps>60s", [(f(a), f(b)) for a, b in zip(t_all, t_all[1:]) if b - a > 60])
