# Week 6 — The Bank of Japan cuts interest rates to 0%

**Dates:** 23-12-2026
**Notebook:** [notebooks/week-06_boj-zero.ipynb](../notebooks/week-06_boj-zero.ipynb)

## 1. The task
The Bank of Japan puts interest rates to 0. Scenarios stack: this comes **on top of** the Fed +50bp hike (week 2), the EU 50% tech tariff (week 3), the 10% NATO contribution cut (week 4) and the data-centre tornado (week 5).

## 2. Daily log

*Information set for week 6: public as of the **2026-12-23 close**. The five shocks are hypothetical, applied from Dec 23 forward.*

### 2026-12-23
- **ANT, Dec 1 → Dec 23:** $110.76 → **$152.91** (+38%, 1.84× the offer). It joined the Nasdaq-100 on Dec 21 and absorbed the Dec 15 unlock.
- **Week 5 was wrong:** the 105/85 put spread is worth about $0.22 against a cost of $9.19 (−98%).
- **Japan's starting point:**
  - The BOJ *raised* rates to about **1.5%** on Dec 18 and signalled more hikes. USD/JPY is 161.6.
  - Kalshi prices any January cut at 1–2% at most, so 0% is a surprise of about **150bp**.
- **Event study (8 BOJ easing days):** yen −1.3%, QQQ +1.4% (+0.8% without one outlier), US 10y about zero.
- **Carry trade:** no link between the yen and QQQ in normal weeks. In three past unwinds outside 2008, QQQ fell **8.9%** on average.
- **Effect on ANT:** +2.5% orderly, −2.7% credibility loss, −10.5% snapback. **Weighted: −2.3%.**
- **Options:** implied vol about 77%, realised 97–103%. The vol condition can be checked for the first time, and it's met.
- → [BOJ transmission](../research/2026-12-23_boj-zero-transmission.md), [strategy](../research/2026-12-23_strategy-six-shock-stack.md), notebook sections 1–6.

### Data used
- **ANT prices:** daily open, high, low, close and volume, Nov 19 to Dec 23.
- **ANT options:** trades from Dec 23, matched to ANT's price in the same minute. 15 were used for implied volatility.
- **Japan and US:** daily yields, USD/JPY, Nikkei, SoftBank and QQQ, 1998 to Dec 23, 2026.
- **Expectations:** Kalshi Bank of Japan and Fed contracts at the Dec 23 close.

Full list: [data-sources.md](data-sources.md).

### Independent reading
- Researched the yen carry trade and its 2007, 2008 and 2024 unwinds.
- Researched how to work back from an option's price to its implied volatility with Black-Scholes.
- Researched why a currency move that happens at the same time as a stock fall doesn't work as a warning.

## 3. Thesis & strategy

*Answer to week 6: "The Bank of Japan puts interest rates to 0", on top of weeks 2–5. Information set: public as of the 2026-12-23 close.*

### Short answer
**A BOJ cut to 0% probably helps ANT for a few days, then adds a crash risk.**
- **First, relief.** The yen weakens (to roughly 167–175 per dollar) and borrowing in yen to buy US assets becomes almost free. US tech has tended to rise on BOJ easing days.
- **Then, fragility.** Free funding makes the carry trade bigger. If the yen then jumps, through intervention or a BOJ reversal, those positions are sold together. In July–August 2024 that took QQQ down 13%.
- **The cut would also look strange.** Five days earlier the BOJ was hiking, with underlying inflation near 3%. Investors would ask what broke, and long-term yields could rise instead of fall.

On its own the cut is worth about **−2.3%** for ANT, mostly from the tail. Stacked with weeks 2–5 the total is about **−15%, or $130**.

### What changes
1. **No trade on the BOJ alone.** The edge is about 7% of the premium, smaller than the error in my probabilities.
2. **Under the full stack, a 145/115 put spread expiring Jan 29** (cost about $9.25, maximum gain $20.75). It covers two unlocks, the BOJ and the Fed.
3. **Half the size, in two steps:** 0.5% of the book now, and 0.5% after the Jan 5 unlock if the trigger still holds. Last week's version lost almost everything.
4. **Hedge before the yen moves, not after.** A sharp yen rise didn't predict further falls in QQQ; the losses came at the same time.

### What doesn't change
- No naked shorts, SPV or proxies, and no yen trade: it's outside this strategy.
- Defined risk; the 5% book limit.
- Close before tariff negotiation dates.

### What would prove this wrong
- ANT keeps climbing through the Jan 5 unlock, as it did on Dec 15.
- Cheap yen funding feeds a lasting rally with no snapback by late January.
- The weeks 2–5 shocks are smaller than assumed. Most of the trade's expected value comes from them, not from the BOJ.

## 4. Research & links
- [2026-12-23 BOJ to 0%: transmission to ANT](../research/2026-12-23_boj-zero-transmission.md)
- [2026-12-23 Strategy under the six-shock stack](../research/2026-12-23_strategy-six-shock-stack.md)

## 5. Retrospective
- **What I'd change:** the bearish trigger measures how expensive ANT is, not when it will fall. It cost about 1% of the book in week 5 (if placed), so it now needs a dated catalyst and a staged entry.
- **Open questions:** how much revenue Anthropic earns in Japan, and how large the yen carry trade is today. I found no reliable figure for either.
