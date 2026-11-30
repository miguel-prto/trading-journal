# The week 1 strategy under a +50bp hike, leg by leg

**Date:** 2026-11-13 (compiled 2026-11-30; information to the 2026-11-10 close; the hike is hypothetical)
**Related to:** Week 2
**Inputs:** [baseline update](2026-11-10_baseline-update-and-macro.md), [rate sensitivity](2026-11-11_rate-surprise-sensitivity.md), [valuation shock](2026-11-12_anthropic-valuation-shock.md). Notebook section 6.

**Working shocks:**
- **S1 (December +50bp):** a +24bp surprise; ANT about **−2.5%** (range −1% to −4%).
- **S2 (intermeeting +50bp during the roadshow):** a +50bp surprise plus an alarm signal; valuation about **−8%** (range −3% to −17%).

## Event calendar (if ANT lists on Nov 19)

| Day after IPO | Date | Event |
|---|---|---|
| 0 | Nov 19 | IPO; 949M IPO shares (incl. greenshoe) + 316M employee shares tradeable |
| **20** | **Dec 9** | **FOMC (S1 hike)** |
| **27** | **Dec 16** | **Unlock: 299M shares (+24% of float)** |
| 48 | Jan 6 | Unlock: 299M shares |
| 62 | Jan 20 | Unlock: 349M shares |
| 69 | Jan 27 | FOMC (Kalshi: hold 51% / +25bp 48%) |
| 76 | Feb 3 | Unlock: 349M shares |

**In S1 the hike lands one week before the first unlock.** The rate shock and the supply event stack inside the same two weeks.

## Leg by leg

| Week 1 leg | S1: December +50bp | S2: intermeeting +50bp in the roadshow |
|---|---|---|
| **Prediction-market structural trades** (cross-venue Jan 1 / Dec 31 pair; ladder violations) | No change. Both trades pay ≥ $1 in every state. The opportunity cost of locked capital rises by 50bp × 8/52 ≈ **0.08c per $1**, which is negligible. | Same. The pairs are nested, so a **delay** doesn't hurt them. The date-ladder contracts reprice (delay risk rises), but the arbitrage pays either way. |
| **No SPV** | No change. | **Stronger.** The break-even entry falls from $59–67 to **$54–62**, at or below the Series H ($58.90). |
| **No proxy longs** | No change. The proxies are themselves rate-sensitive, and the link to Anthropic is still undetectable. | No change. |
| **Request an allocation** | Pricing happens before the hike, so pricing is barely affected (>25bp in December was priced at 10%). | **Main impact.** The implied IPO price falls from $78.5 to about **$72** (central, in range) or **$65** (severe, below range). Downsizing and delay risk rise (Polymarket "no IPO by Nov 30" was 3% before the shock). **Still request an allocation:** a lower price means less valuation risk, and underwriter support at the offer gives a short-term floor. |
| **Day 1: don't buy the open; sell half an allocation at the close** | No change. | No change to the rules, but the expected first-day gain is smaller and stabilisation *at* the offer is more likely. **Buy NO on "close above IPO price"** (about 0.155 on Nov 10) as a cheap hedge for an allocation: if S2 pushes P(above) towards the mega-deal base rate (about 0.67), NO is worth about 0.33. |
| **Days 1–80: no naked shorts; put/call spreads only on triggers** | **New dated catalyst.** A put spread **bought before Dec 9 and expiring after Dec 16** covers both the hike and the first unlock. The trigger stays the same (price ≥ 1.3× offer **and** implied vol ≤ realised). Event vol before the FOMC makes the "implied ≤ realised" condition harder to meet, so use spreads, not outright puts. | Starts from a lower level against the offer. The "close below offer → call spread" trigger becomes **more likely**. Higher implied vol after the shock → spreads only. Base-rate positive skew still argues against naked shorts. |
| **Hedges** | **Add a direct scenario hedge:** Kalshi `KXFED-26DEC-T4.25` ("upper bound > 4.25% after the Dec 9 meeting"), ask 0.11. It pays $1 in S1 **and** S2, and $0 in the 84%-priced base case (+25bp → exactly 4.25%). For a $10k allocation, about **$30** covers the S1 loss and **$96** the S2 central loss (0.3–1% of the position). `KXFEDDECISION` "Hike >25bps" covers S1 only. Short TLT would need about 1.6× notional and carries basis risk. | Same contract. An intermeeting +50bp leaves the upper bound at 4.50% through December. |
| **Risk limits** (5% max loss; defined risk) | No change. Hedge budget ≤ 1% of any allocated position. | No change. |

## What changes and what doesn't

**Changes**
1. **Allocation and pricing (S2):** expect pricing around the bottom of the range ($65–72) and a smaller first-day gain. Add NO on "close above offer" as an allocation hedge.
2. **A dated catalyst (S1):** Dec 9 + Dec 16 is a natural window for a defined-risk bearish spread, *if* the stock trades rich against the offer.
3. **Hedging becomes scenario-specific:** the Kalshi fed-funds contract is a precise, cheap hedge for the hike itself. It's better than TLT (basis risk) or extra QQQ (it hedges the whole market, not the rate surprise).
4. **The SPV case gets weaker still.**

**Doesn't change**
- Don't buy the open.
- No naked shorts (base rates are positively skewed).
- No proxy longs.
- The structural prediction-market trades.
- The 5% risk budget.

The week 1 strategy was built from defined-risk, low-exposure positions, so it is **mostly robust to the hike**. The hike moves *when* and *at what price* things happen more than *what* to do.

## What would change this conclusion

- **A hike with "good-news" content** (strong data, AI demand) could lift growth stocks despite higher rates, as in June 2022 when a leaked +75bp rallied. Then S1's −2.5% is too pessimistic.
- **Withdrawal or postponement of the IPO in S2** would turn every leg except the prediction-market pairs into "wait".
- **A large post-IPO gain followed by a hike** (price ≥ 1.3× offer on Dec 9) is the setup where the bearish spread has the best odds. Watch for it.

## Caveats

- The valuation shocks combine noisy empirical betas, a literature figure (to be checked against the paper) and a stylised DCF. The ranges are wide on purpose.
- The Kalshi hedge sizing uses an illustrative $10k position and central loss estimates. The hedge pays a fixed $1, so it doesn't scale with a larger-than-expected ANT drop.
- The calendar assumes a Nov 19 listing (83% on Polymarket, Nov 10). Unlock days count from the prospectus date.
