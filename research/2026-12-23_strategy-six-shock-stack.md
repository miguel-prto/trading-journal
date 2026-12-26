# Strategy under the six-shock stack

**Date:** 2026-12-23
**Related to:** Week 6
**Question:** Does a BOJ cut to 0%, on top of weeks 2–5, change what I'd trade in ANT?

## 1. Scoring week 5

- ANT went from $110.76 to **$152.91** (+38%), now **1.84× the offer**.
- **The bearish view was wrong.** The 105/85 January put spread cost $9.19 and is worth about **$0.22** (−98%). At 1% of the book, that's a loss of about 1% of the book.
- Week 5 required implied vol ≤ realised vol, which I couldn't check on Dec 1. I score it as if it had been placed.
- **What beat it:**
  - Nasdaq-100 entry (effective Dec 21), the exact risk listed in week 5. JPMorgan's estimate of the forced buying was $12.7B or $18.7B, depending on the report.
  - The Dec 15 unlock (up to 303M shares) was absorbed: ANT rose 4.9% that day.
  - The real Fed hike was the expected +25bp.
- **Lesson:** "1.3× the offer" says the stock is expensive, not that it's about to fall. It needs a dated catalyst and a small size.

## 2. The stack from $152.91

| Leg | ANT |
|---|---|
| Weeks 2–5 (hike −2.5%, tariff −4%, NATO −0.5%, tornado −6.6%) | −13.0% |
| BOJ to 0% (weighted) | −2.3% |
| **Total** | **−15.0%, about $130** (1.57× the offer) |

The real December hike is already in the price. The week 2 leg now stands for the extra 25bp that didn't happen.

## 3. Both parts of the bearish trigger are met

- **Price:** 1.84×, against a threshold of 1.3×.
- **Vol:** implied **77%** (median of 15 option trades from Dec 23), against realised **103%** since listing and 97% over the last 20 days. This is the first week I could check it.

**145/115 put spread, Jan 29 expiry.** It covers the Jan 5 and Jan 19 unlocks (up to 303M and 353M shares), the BOJ on Jan 22 and the Fed on Jan 27. Cost **$9.25** including $0.50 of slippage, maximum gain $20.75, break-even $135.75.

| Scenario | EV per share | EV / cost | P(profit) |
|---|---|---|---|
| No shock | −$0.45 | −5% | 35% |
| BOJ only, orderly | −$1.44 | −16% | 32% |
| BOJ only, snapback | +$4.46 | +48% | 53% |
| **BOJ only, weighted** | **+$0.68** | **+7%** | 39% |
| **Full stack, weighted** | **+$6.92** | **+75%** | 61% |
| No shock, ANT rises 20% | −$6.15 | −66% | 13% |

## 4. Decision

1. **Don't trade the BOJ cut on its own.** A +7% edge is smaller than the error in my probabilities.
2. **Under the full stack, buy the put spread in two halves:** 0.5% of the book now, and 0.5% after the Jan 5 unlock if ANT is still ≥ 1.3× the offer and implied is still ≤ realised. Never more than 1%.
3. **Don't wait for the yen to move first.** The signal has no predictive value.
4. **Exit:** take profit if the spread reaches $20, close before any scheduled tariff negotiation (week 3 rule), and otherwise close by Jan 28. If ANT closes above $175, skip the second half.
5. **Still no naked short, SPV or proxies.** Shorting the yen is the obvious trade on the headline, but it's outside this strategy and has the worst tail.

## What would prove this wrong
- ANT keeps rising through the Jan 5 unlock, as it did on Dec 15.
- The BOJ cut turns into a lasting liquidity rally with no snapback by late January.
- The weeks 2–5 shocks are smaller than assumed. They supply most of the EV.

## Sources
- Unlocks and index buying: [FinanceFeeds](https://financefeeds.com/anthropic-lock-up-expiration-303-million-shares-december-15/), [CNBC, Dec 18](https://www.cnbc.com/2026/12/18/anthropic-is-set-to-join-the-nasdaq-100-the-shares-should-be-in-demand-next-week.html). Fed: [CNBC, Dec 9](https://www.cnbc.com/2026/12/09/fed-rate-decision-december-2026-live-updates.html).
- Calculations: [notebook](../notebooks/week-06_boj-zero.ipynb), sections 1, 5 and 6.

## Confidence / caveats
- Implied vol comes from a few small trades spread through the day, not a full quote sheet. The model uses one vol for both strikes.
- Simulated outcomes assume no jumps, and ANT has only 24 days of history.
