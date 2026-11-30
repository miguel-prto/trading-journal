# Prediction markets on the Anthropic IPO — snapshot 03-11-2026

**Date:** 2026-11-03 (data pulled 2026-11-26 from the venues' price-history APIs)
**Related to:** Week 1, track D
**Question:** What did prediction markets imply on Nov 3 about IPO timing, raise size and valuation?

## Method

- **Polymarket:** I listed the Anthropic events through `gamma-api.polymarket.com`, then took the last YES price at or before **2026-11-03 21:00 UTC** (16:00 ET) from `clob.polymarket.com/prices-history` (hourly).
- **Kalshi:** the `KXIPOANTHROPIC-DATE` event, using the last hourly candlestick close at or before the same timestamp.
- **Exclusions:**
  - Markets created after the cutoff.
  - Resolution and outcome fields, which I did not record.
  - Volume and liquidity. The API only gives today's cumulative totals, so they are not reproducible as of Nov 3, and this note shows prices only.
- **Raw data:** [data/prediction_markets_2026-11-03.csv](../data/prediction_markets_2026-11-03.csv), 119 rows. The data folder is git-ignored; regenerate it with the script described at the end of this note.
- Prices are the last trade or midpoint, not executable quotes. Spreads and depth are unknown.

## Resolution rules matter

- **Kalshi:** "confirms an IPO" means the S-1 is declared effective, the IPO is priced, **or** an exchange assigns a ticker. It can therefore resolve before trading starts.
- **Polymarket:** the "IPO by" markets resolve on actual listing and trading.
- **Consequence:** for the same date, Kalshi YES should be greater than or equal to Polymarket YES.

## 1. Timing

**Polymarket "IPO by …" ladder** (cumulative):

| By | Nov 15 | Nov 16 | Nov 17 | Nov 18 | Nov 19 | Nov 20 | Nov 23 | Nov 24 | Nov 25 | Nov 30 | Dec 15 | Dec 31 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P | 0.020 | 0.094 | 0.085 | 0.225 | 0.395 | 0.645 | 0.705 | 0.795 | 0.83 | 0.865 | 0.91 | 0.9215 |

**Polymarket "IPO on date" distribution**, normalised by dividing by the 1.0465 sum of prices:

| Date | ≤Nov 13 | 16 | 17 | 18 | 19 | **20** | 23 | 24 | 25 | 27 | 30 | not by Nov 30 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P | 0.025 | 0.057 | 0.044 | 0.110 | 0.177 | **0.215** | 0.093 | 0.088 | 0.021 | 0.017 | 0.005 | 0.148 |

- The **mode is Thu-Fri 19–20 Nov**. About 85% of the probability falls in November.
- The month market agrees: November 0.8685, December 0.0895, 2027 or later about 0.05 in total.

**Kalshi "confirms IPO before …":**

| Before | Nov 16 | Dec 1 | Jan 1 | Feb 1 | Mar 1* | Apr 1* |
|---|---|---|---|---|---|---|
| P | 0.08 | 0.83 | 0.90 | 0.935 | 0.93 | 0.93 |

\*The last candle before the cutoff is stale (Nov 2 or 3, intraday).

**Inconsistencies (possible trades, but check depth and fees first):**
- On Polymarket, *by Nov 16* (0.094) is priced above *by Nov 17* (0.085). The ladder is cumulative, so it cannot decrease.
- Kalshi *before Dec 1* (0.83) is **below** Polymarket *by Nov 30* (0.865), even though Kalshi's event is the easier one to trigger. This is a cross-venue gap of about 3.5 points before fees.
- The Polymarket timing ladder lacked arbitrage-free consistency, which suggests **thin, retail-driven pricing**.

## 2. Raise size

Polymarket, "How much will Anthropic raise in its IPO?" (sum of prices 0.9925):

| <$65B | 65–75 | 75–85 | 85–95 | **95–105** | 105–115 | 115–125 | 125–135 | ≥$135B |
|---|---|---|---|---|---|---|---|---|
| 0.012 | 0.055 | 0.241 | 0.265 | **0.318** | 0.056 | 0.024 | 0.005 | 0.018 |

Implied mean is about **$92B** (using bracket midpoints). Press reports on and before Oct 26 said Anthropic aimed to beat SpaceX's record raise.

## 3. Valuation

**IPO (pricing) valuation**, from Polymarket's "What will Anthropic's IPO valuation be?" (sum of prices 1.0355):

| <$1.25T | 1.25–1.5 | **1.5–1.75** | 1.75–2.0 | 2.0–2.25 | 2.25–2.5 | ≥$2.5T |
|---|---|---|---|---|---|---|
| 0.040 | 0.068 | **0.581** | 0.300 | 0.031 | 0.005 | 0.003 |

Implied mean is about **$1.67T**, roughly 1.7× the $965B Series H mark.

**Day-1 closing market cap**, from Polymarket's "higher strikes" event (sum of prices 1.0375):

| <$1.25T | 1.25–1.5 | 1.5–1.75 | **1.75–2.0** | 2.0–2.25 | 2.25–2.5 | 2.5–2.75 | 2.75–3.0 | ≥$3T |
|---|---|---|---|---|---|---|---|---|
| 0.108 | 0.113 | 0.215 | **0.315** | 0.182 | 0.055 | 0.019 | 0.014 | 0.011 |

- Implied mean is about **$1.79T**, and P(above $1.5T) is about 0.78 after normalising.
- The "closing market cap above …" ladder is cumulative: >1.5T 0.84, >1.75T 0.565, >2T 0.305, >2.25T 0.14, >2.5T 0.105, **>2.75T 0.1535**, >3T 0.079.
  - The >2.75T price is above the >2.5T price, which violates monotonicity again.
- An older bracket set (with brackets up to "1.8T or more") put 0.535 on a close of $1.8T or more.

**Other markets:**
- **Day-1 pop:** "Close above IPO price on first day" was at **0.76**. Together with the means above ($1.67T at pricing and $1.79T at the close), the markets implied a **day-1 pop of about +7%**, with about 24% chance of closing at or below the offer price.
- **Valuation "hit" markets by Dec 31:** $1.5T 0.94, $1.75T 0.83, $2T 0.645, $2.25T 0.39, $2.5T 0.25, $3T 0.175. On the downside, $800B 0.04.
- **Other:**
  - Anthropic IPOs before OpenAI: 0.979.
  - Anthropic valued above OpenAI at year-end: 0.92.
  - Acquired before 2027: 0.018.

> **Correction (2026-11-06):** the IPO-valuation market resolves on **fully diluted** valuation and the closing-market-cap markets on **shares outstanding**, so the "~+7% implied first-day gain" compares different share counts. The like-for-like implied gain is about **+12% to +23%** for a plausible fully-diluted/outstanding ratio of 1.05–1.15. See [2026-11-06_prediction-market-trades.md](2026-11-06_prediction-market-trades.md), section 4.

## Confidence / caveats

- These are single-timestamp prices without bid/ask, and the depth is unknown. A price of 0.005 is effectively "no trade".
- Overrounds (sums of prices) were +3.5% to +4.7% on the multi-outcome events. Normalised probabilities are only rough.
- Bracket midpoints for the means are my assumption. Open-ended tails use ±$0.25T or ±$5B.
- Prices could be pulled from a snapshot only for markets that already existed on Nov 3.

## Impact on strategy

- **Base case priced in on Nov 3:**
  - Listing on 19–20 Nov.
  - Raise of about $90–100B.
  - Pricing at $1.5–1.75T.
  - A modest day-1 pop, to about $1.8T.
  - Track A should test whether +7% is low compared with hyped mega-IPOs.
- **Edges to evaluate:**
  1. **Timing:** whether the 19–20 Nov mode matches the WSJ "week of 16 Nov" report. The market put only about 26% on listing by Nov 18.
  2. **Monotonicity arbitrage** within each ladder.
  3. **Kalshi vs. Polymarket** resolution-rule spread.
  4. **Hedging:** a long proxy-stock position (track B) could be hedged with the "close below $1.5T" brackets.

## Reproducing

Run `python src/pm_snapshot.py data/prediction_markets_2026-11-03.csv`. The cutoff timestamp is set in the script; it skips markets created after it and writes only price and time, never outcomes.
