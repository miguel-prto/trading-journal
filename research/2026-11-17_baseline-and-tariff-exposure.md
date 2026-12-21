# Baseline update (Nov 10 → Nov 17) and Anthropic's exposure to an EU tech tariff

**Date:** 2026-11-17
**Related to:** Week 3. The scenario **stacks** the week 2 +50bp Fed hike with an EU 50% tariff on US tech; both are hypothetical.

## 1. What changed between Nov 10 and Nov 17 (before any tariff)

**S-1/A No. 3 (filed Nov 17, primary):**
- The range is **unchanged at $70–78**, with the same 825M shares.
- The listing status changed from "applied" to "**approved** to list" on Nasdaq.
- A new reconciliation of fully diluted shares adds up to **18.08B** (Class A 7.43B + Class N 7.80B + options 1.77B + RSUs 1.07B, counted without treasury-stock netting). That matches the week 2 estimate.

**Markets:**

| | Nov 10 | Nov 17 |
|---|---|---|
| IPO valuation, fully diluted (Polymarket mean) | $1.42T | **$1.52T** |
| Implied IPO price (18.08B shares) | $78.6 | **$84.0** (above the range) |
| P(close > IPO price) | 0.845 | **0.925** |
| P(IPO on Nov 19) | 0.83 | **0.97** |
| P(raise < $65B) | 0.73 | 0.21 |
| Kalshi December FOMC: +25bp / >+25bp / hold | 84% / 10% / 4.5% | **90% / 4.5% / 4.5%** |
| Kalshi January 2027: hike | 48% | **59%** |
| 2y / 10y / 10y real | 4.73 / 4.98 / 2.78% | 4.80 / 5.10 / 2.89% |
| QQQ / SMH / IGV / VGK (change over the week) | – | −2.6% / −4.9% / −4.6% / −3.0% |

- **The book looked strong.** Prediction markets moved to pricing **above the range** and a likely first-day gain, even as tech stocks and Europe weakened and yields rose.
- **Fed:** a +25bp December hike was almost fully priced. A +50bp December hike (week 2 S1) is now a **+25bp surprise.**

## 2. The scenario

- **The EU announces a 50% tariff on US tech** at the start of week 3, before pricing on Nov 18.
- **It stacks on week 2's hike**, in both variants:
  - **S1:** +50bp at the Dec 9 FOMC, after listing.
  - **S2:** an intermeeting +50bp during the roadshow, before pricing.
- An announcement isn't implementation. In 2025, most announced tariffs were delayed, cut or negotiated before full effect:
  - The EU 50% threat (23 May) was delayed two days later and ended as a 15% framework deal (27 Jul).
  - "Liberation Day" was followed by a 90-day pause.
  - US–China rates fell from 145% to 30%.

## 3. Anthropic's direct exposure

- **What the S-1 gives:**
  - International revenue was 27.8% of H1 2026 (CNBC coverage of the S-1).
  - Revenue is mostly in USD, "and, to a lesser extent", euros and pounds.
  - Tariffs appear only as a **supply-chain cost** risk.
  - No EU revenue figure is disclosed.
- **Assumption:** the EU is 30–55% of international revenue, so **8–15% of total** (central 11%).
- **Coverage matters most:**
  - A tariff on **goods** (hardware) barely touches Anthropic, which sells software and services.
  - Only an extension to **digital services** (e.g. via the EU Anti-Coercion Instrument) hits it directly.

**Direct valuation hit if services are covered and the tariff is permanent:**

| EU share \ share of EU value lost | 30% | 50% | 70% |
|---|---|---|---|
| 8% | −2.4% | −4.0% | −5.6% |
| **11%** | −3.3% | **−5.5%** | −7.7% |
| 15% | −4.5% | −7.5% | −10.5% |

- **Probability-weighted:** with P(covers services) = 0.5 and P(implemented and sustained ≥ 1 year) = 0.35 (judgment, from the 2025 pattern), the expected direct hit is about **−1%**.
- **The direct channel is small. The market channel dominates** (see the event-study note).

## Sources

- S-1/A No. 3, 2026-11-17, SEC EDGAR, accession 0001628280-26-074338 (primary; text checked).
- Polymarket and Kalshi snapshots at 2026-11-17 21:00 UTC: `data/prediction_markets_2026-11-17.csv`, `data/kalshi_fed_expectations_2026-11-17.csv`.
- FRED: `data/rates_fx_fred_2026-11-17.csv`.
- [CNBC S-1 live coverage, 26-10-2026](https://www.cnbc.com/2026/10/26/anthropic-ipo-live-updates-ai-s-1-filing.html) (international revenue).
