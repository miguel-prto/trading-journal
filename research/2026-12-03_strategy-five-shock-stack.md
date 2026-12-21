# The strategy under all five stacked shocks, from Dec 1

**Date:** 2026-12-03
**Related to:** Week 5. Builds on [week 4](2026-11-26_strategy-full-stack.md).

## Stacked shock from ANT's Dec 1 close ($110.76, 1.33× offer)

| | Weeks 2–4 stack | Tornado | **Total** | ANT | vs offer |
|---|---|---|---|---|---|
| Mild (c = 15%, 12m) | −6.9% | −1.5% | **−8.3%** | $101.6 | +22% |
| Central (c = 30%, 18m) | −6.9% | −6.6% | **−13.0%** | $96.4 | +16% |
| Severe (c = 45%, 24m) | −6.9% | −15.2% | **−21.0%** | $87.4 | +5% |

The weeks 2–4 stack is hike −2.5%, tariff −4%, NATO −0.5% net.

**The tornado is the first shock in the series that is as large as the other three combined, and it's persistent.** Unlike tariff or NATO headlines, physical damage doesn't reverse on a de-escalation headline; recovery follows the rebuild schedule.

## The bearish trigger is met on price

The week 2 rule: a put spread across the Dec 9 FOMC and the Dec 15 unlock **only if ANT ≥ 1.3× offer and implied vol ≤ realised vol.**
- **Price:** $110.76 = **1.33×**. Met.
- **Vol:** realised vol since listing is about **137%**. No historical option chain is available, so implied vol can't be verified from the data. **This condition is unconfirmed.**

**Put spread 105/85, expiry ~Jan 15 (31 trading days), priced at σ = realised vol (the best case for a buyer): cost $9.19 per share, max gain $10.81.**

| Scenario | Expected payoff | **EV** | P(profit) |
|---|---|---|---|
| No shock (fair) | $9.33 | +$0.14 | 47% |
| Weeks 2–4 stack only | $10.50 | +$1.31 | 53% |
| Full stack, tornado mild | $10.74 | +$1.55 | 55% |
| **Full stack, tornado central** | $11.62 | **+$2.44** | 59% |
| Full stack, tornado severe | $13.15 | +$3.97 | 67% |

## Decision (as of Dec 1)

1. **Buy the 105/85 put spread only if** quoted implied vol is at or below realised vol (about 137%) when the trade is placed. Size it at **≤ 1% of the book at risk** (¼-Kelly on an EV of about +$2.4 per $9.2 risked, after a large haircut for model error).
2. **If implied vol is above realised vol** (likely for a 2-week-old mega-IPO), **don't trade.** The edge comes only from the scenario drift, and richer options eat it.
3. **Exit or cap before tariff negotiation dates** (week 3 rule). The tornado leg is persistent, but the tariff leg can still reverse sharply.
4. **No naked short,** even now. MSCI inclusion just showed that index flows can add 30% in a week. Nasdaq-100 fast entry is still a possibility (not verified).
5. **The Kalshi hike hedge (ask 0.06) isn't needed:** no long ANT position. Note also that a disaster of this size makes a +50bp Fed hike far less plausible. The stacked hike leg is the weakest assumption in this week's stack.
6. **Relative value, outside the mandate:** the Thailand-floods analogue says the **less-damaged capacity owners and the rebuild suppliers** (chips, power, cooling) gain. Not an ANT trade, but it's the natural pair if a book could hold it.

## What the week 4 deferral taught

- The week 4 rule deferred the bullish entry until after Dec 15 to avoid three dated negatives. **ANT then rose 34% in five sessions on index inclusion and an AI rebound.** The cost was the right tail, which is precisely what the base rates said was fat (positive skew).
- **Refinement:** when a trigger fires and the reason to wait is a *known, dated* event, **enter a smaller position now and add after the event**, rather than waiting with nothing. Staging the entry keeps some exposure to the right tail.

## What would prove this wrong

- **Anthropic's compute is mostly outside the damage zone** (c ≈ 0–10%). Then ANT is a relative *winner* (scarcity pricing, rivals hit), and the put spread loses.
- **Implied vol is far above realised vol:** no trade.
- **Index or forced buying continues** (Nasdaq-100 fast entry, other index adds) and overwhelms fundamentals into year-end.
