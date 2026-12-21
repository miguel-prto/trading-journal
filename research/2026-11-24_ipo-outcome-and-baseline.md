# The IPO happened: outcome vs the week 1 rules, and the week 4 baseline

**Date:** 2026-11-24
**Related to:** Week 4

## 1. Pricing (primary: final prospectus, 424B4, dated 2026-11-18)

| | |
|---|---|
| IPO price | **$83.00**, above the $70–78 range |
| Shares | **980M** (956.4M primary + 23.6M secondary), upsized from 825M (S-1MEF filed Nov 18); greenshoe **147M** |
| Gross proceeds | $81.34B, plus greenshoe, plus the $26B private placement |
| Underwriting discount | $0.56/share (0.68%), $550M total |
| Shares outstanding / fully diluted (estimated, at $83) | about 13.20B / about 18.20B |
| Valuation at the offer | about $1.10T outstanding; **about $1.51T fully diluted** |

**Prediction markets were accurate.** On Nov 17, Polymarket's fully diluted IPO-valuation mean was **$1.52T**, against an actual $1.51T. P(close > offer) was 0.925, and the stock did close above the offer.

## 2. First four trading days

| Day | Open | High | Low | Close | vs offer | Market cap, outstanding |
|---|---|---|---|---|---|---|
| Nov 19 | **$111.50** | 115.10 | 92.72 | **$97.17** | **+17.1%** | $1.28T |
| Nov 20 | 89.86 | 92.56 | 83.05 | 88.91 | +7.1% | $1.17T |
| Nov 23 | 93.65 | 94.24 | 84.61 | 87.64 | +5.6% | $1.16T |
| Nov 24 | 83.40 | 83.49 | 75.61 | **81.91** | **−1.3%** | $1.08T |

- Day-1 volume was 857M shares, close to the whole base deal.
- Realised volatility over three daily moves (−8.9%, −1.4%, −6.8%) is about 61% annualised.
- **ANT tracks the weakest comps.** Day 4 at 0.99× offer, against a comps median of 1.57×. It sits with the mega-deals (Facebook, Uber, CoreWeave), as the week 1 mega-deal base rate (+10% pop) suggested.

## 3. Week 1 rules vs what happened

| Week 1 rule / input | Outcome |
|---|---|
| Use prediction markets as information | FD valuation $1.52T vs $1.51T actual; P(close > offer) 0.925 → YES. **Accurate.** |
| **Don't buy the open** | Open $111.50 → Nov 24 $81.91: **−26.5%**. Day-1 open → close: −12.9%. **This rule did the most work.** |
| If allocated, sell half at the day-1 close | +17.1% on that half |
| Stop at the offer on the rest | Triggered on the Nov 24 close (−1.3%). **Blended about +7.9%**, versus −1.3% for holding everything. |
| No SPV | The offer ($83) was above the summer secondary marks ($62–69, split-adjusted). Anyone who bought then at modest fees would have made money. Bought at the Nov 3 break-even or above, it would have lost. |
| Prediction-market structural pairs | Both legs resolved. The cross-venue pair paid $1 as designed, locking in the entry edge. |

Retail allocation at size was never likely. The allocation rows are a check that the rules were right, not a claim of P&L.

## 4. Calendar and supply from here (prospectus dated Nov 18)

| Date | Event | Float after |
|---|---|---|
| **Dec 9** | FOMC: the stacked S1 +50bp hike | 1.44B |
| **Dec 15** | Unlock day 27: 299M | 1.74B (**+21%**) |
| Jan 5 | Unlock day 48: 299M | 2.04B (+17%) |
| Jan 19 | Unlock day 62: 349M | 2.39B (+17%) |
| Jan 27 | FOMC | – |
| Feb 2 | Unlock day 76: 349M | 2.74B (+15%) |

The float at IPO is 1.44B (980M + 147M greenshoe + 316M employee shares).

## 5. Macro and the NATO baseline (Nov 24)

- **Fed (Kalshi):**
  - December +25bp 92.5%, >+25bp 3.5%. A +50bp December hike is now a **+25bp surprise.**
  - January hike about 53%.
  - "Upper bound > 4.25% after Dec 9" ask **0.04** (the week 2 hedge, now cheaper).
- **Rates:** 2y 4.63%, 10y 4.91% (both lower than Nov 17).
- **NATO before the scenario** (secondary sources; no official NATO cost-share table checked):
  - The US share of NATO's common budget fell from about **15.9% to 14.9%** in 2026 (about $750–770M a year).
  - On Jun 3, 2026, the US told allies it would cut its Force Model contributions.
  - On Jun 18, Hegseth tied US dues to allies meeting spending targets.
  - **A further 10% cut is financially tiny** (tens of millions of dollars). What matters is the **signal**: US disengagement from European security.
- **Polymarket's post-IPO "valuation hit" markets resolve on the Nasdaq Private Market price, not ANT's listed price.** They are no longer a usable read on ANT; resolution ambiguity.

## Sources

- SEC EDGAR, CIK 2130357: 424B4 (0001628280-26-074944, prospectus dated 2026-11-18); S-1MEF (0001628280-26-074904, 2026-11-18); 8-A12B (2026-11-17).
- ANT prices: yfinance, Nov 19–24 only.
- Kalshi snapshot: `data/kalshi_fed_expectations_2026-11-24.csv`. FRED: `data/rates_fx_fred_2026-11-24.csv`. Polymarket: `data/prediction_markets_2026-11-24.csv`.
- NATO: [Gabelli, NATO spending overview](https://gabelli.com/research/nato-spending-overview-a-structural-change-to-the-defense-industry/); [Epoch Times, US cuts force contribution](https://www.theepochtimes.com/world/us-tells-nato-it-will-cut-force-contribution-citing-potential-reality-of-multiple-conflicts-6042600); [Air & Space Forces, Hegseth review](https://www.airandspaceforces.com/hegseth-review-military-presence-europe-nato/).
