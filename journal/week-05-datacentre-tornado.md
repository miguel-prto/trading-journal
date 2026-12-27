# Week 5 — A tornado hits the US and wipes out 25% of data centres

**Dates:** 01-12-2026 → 07-12-2026
**Notebook:** [notebooks/week-05_datacentre-tornado.ipynb](../notebooks/week-05_datacentre-tornado.ipynb)

## 1. The task
A tornado hits America and 25% of data centres are wiped out. Scenarios stack: this comes **on top of** the Fed +50bp hike (week 2), the EU 50% tech tariff (week 3) and the 10% NATO contribution cut (week 4).

## 2. Daily log

*Information set for week 5: public as of the **2026-12-01 close** (ANT trading data to Dec 1; nothing later loaded). All four shocks are hypothetical, applied from Dec 1 forward.*

### 2026-12-01
- **ANT, Nov 24 → Dec 1:**
  - $81.91 → low **$73.85** (Nov 25) → **$110.76** (1.33× offer); +15.9% on Nov 30.
  - Drivers reported: an AI rebound, **MSCI inclusion** (effective Dec 1) and revenue forecasts.
  - Realised vol about 137%.
- **The week 4 deferral missed the rally** (about +34% between the trigger and Dec 1). The **week 2 bearish trigger (≥ 1.3× offer) is now met on price.**
- **Fed:** December +25bp 93.5%, >+25bp 4.5%; 10y 5.06%.
- **Compute footprint** (pre-cutoff reporting):
  - Project Rainier spans **Indiana, Mississippi and Pennsylvania**.
  - Fluidstack sites are in **Texas and New York**.
  - Google TPUs run in Google's own data centres.
  - Tornado-prone states are well represented, so Anthropic's loss could exceed 25%. Scenarios c = 15/30/45%.
- **Model:**
  - Protect serving, cut training (assumed 45% of compute). **Revenue survives; the roadmap and growth path are delayed** by 2–12 months.
  - Valuation shock **−1.5% to −15%** (central −6.6%), mostly delay cost plus share loss to rivals with intact capacity.
- **Analogues:**
  - Thailand floods: **STX +55%, WDC +15%**. The less-damaged supplier gained from scarcity pricing.
  - Physical shocks reprice winners against losers, and don't reverse on headlines.
- → [research/2026-12-01_datacentre-loss-exposure.md](../research/2026-12-01_datacentre-loss-exposure.md), notebook sections 1–4.

### 2026-12-03
- **Full five-shock stack from $110.76:** −8% / **−13%** / −21% → ANT about $102 / **$96** / $87 (still above the $83 offer).
- **Put spread 105/85 (Jan, priced at σ = 137% realised):** cost $9.19; EV +$0.14 with no shock, **+$2.44 in the central stack**, +$3.97 severe; P(profit) 47–67%.
- **Decision:**
  - Buy, at ≤ 1% of book, **only if** implied vol ≤ realised vol. Otherwise no trade.
  - Close before tariff negotiation dates.
  - Still no naked short (MSCI inclusion added about 30% in a week).
- **Lesson from week 4:** when a trigger fires and the reason to wait is a known, dated event, **stage the entry** (small now, add after) instead of waiting flat.
- → [research/2026-12-03_strategy-five-shock-stack.md](../research/2026-12-03_strategy-five-shock-stack.md), notebook section 5.

### Data used
- **ANT prices:** daily open, high, low, close and volume, Nov 19 to Dec 1. Realised volatility comes from only 7 daily returns.
- **IPO filing:** compute contracts and commitments, plus press reports on where the data centres are.
- **Past supply shocks:** daily prices around events such as the 2011 Thailand floods.
- **Not available:** ANT option prices, so I couldn't check implied volatility.

Full list: [data-sources.md](data-sources.md).

### Independent reading
- Researched Black-Scholes to price a put spread, and how its value changes with volatility.
- Researched the 2011 Thailand floods, where the less-damaged hard-drive makers gained.
- Researched how AI companies split computing power between training and serving customers.

## 3. Thesis & strategy

*Answer to week 5: "A tornado hits America and 25% of data centres are wiped out", on top of the hike, EU tariff and NATO cut. Information set: public as of the 2026-12-01 close.*

### Short answer
**This shock matters, unlike NATO, because it hits the input Anthropic is most constrained by: compute.**
- **Revenue can be protected:** Anthropic serves customers first and halts training.
- **What it loses is time.** The next models and the compute-limited growth path slip by 2–12 months. For a company whose value is mostly in the future, that is a **delay cost** of roughly r × months: **−1.5% to −15%, central −6.6%**.
- **The relative question matters most.** Anthropic's compute leans towards tornado-prone states (Indiana, Mississippi, Texas). If rivals keep their capacity, they take share. If everyone is hit, scarcity pricing cushions the blow; the Thailand floods are the precedent.

Stacked with the hike, tariff and NATO cut: **−8% to −21% (central −13%)** from the Dec 1 price of $110.76. The **tornado leg is persistent** (it follows the rebuild schedule), unlike the reversible headline shocks of weeks 3–4.

### What changes
1. **The bearish trigger is live.** ANT is at 1.33× the offer.
   - A **105/85 January put spread** has positive EV under the stacked scenario (+$2.44 on $9.19 central, if priced at realised vol).
   - Buy at ≤ 1% of book **only if implied vol ≤ realised vol (about 137%)**. Otherwise stand aside.
2. **Persistent vs reversible:** the tornado leg justifies holding through the rebuild news flow. The tariff leg still requires exiting before negotiation dates.
3. **Process fix from week 4:** stage entries around dated events instead of waiting flat. Waiting cost the whole +34% rally.
4. **The stacked Fed hike is now the weakest assumption:** a disaster this size makes a +50bp hike unlikely.

### What doesn't change
- No naked shorts (index flows just added about 30% in a week).
- No SPV, no proxies.
- Defined risk; the 5% book limit.

### What would prove this wrong
- Anthropic's compute is mostly outside the damage zone. Then it's a relative winner and the put spread loses.
- Implied vol is well above realised: no trade.
- Index buying (e.g. a Nasdaq-100 fast entry, not verified) overwhelms fundamentals into year-end.

## 4. Research & links
- [2026-12-01 Data-centre loss: exposure and compute economics](../research/2026-12-01_datacentre-loss-exposure.md)
- [2026-12-03 Strategy under the five-shock stack](../research/2026-12-03_strategy-five-shock-stack.md)

## 5. Retrospective
*Looking back from the 2026-12-23 close.*
- **What held up:** asking who is damaged least, and making the trade depend on option prices.
- **What didn't:** the put spread would have lost about 98% by Dec 23. I had listed index buying as a risk but didn't reduce the trade for it.
- **What I'd change:** size for the listed risk that would hurt most, and check when index funds have to buy.
