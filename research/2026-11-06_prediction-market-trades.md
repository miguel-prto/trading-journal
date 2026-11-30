# Prediction-market trades — are the mispricings real?

**Date:** 2026-11-06 (compiled 2026-11-26; all data truncated at 2026-11-03 16:00 ET)
**Related to:** Week 1, track D
**Question:** The 3 Nov snapshot showed ladders that contradicted themselves and a gap between Kalshi and Polymarket. Were these executable after spreads and fees? And is "day-1 close above IPO price" at 0.76 mispriced?

## Data, fees and rules

- **Polymarket:**
  - Daily prices (about 4pm ET) for the "IPO by …" ladder (2 Jun – 3 Nov), the "closing market cap above $X" ladder (26 Aug – 3 Nov) and the "day-1 close above IPO price" market (27 Oct – 3 Nov).
  - These are **last-trade or midpoint prices, without bid/ask.** Historical trades are no longer available (the data-api trades endpoint returns 410).
- **Kalshi:** hourly candles with **bid, ask, volume and open interest** (1 Oct – 3 Nov) for "confirms IPO before Nov 16 / Dec 1 / Jan 1".
- **Fees:**
  - Kalshi taker fee is ceil(0.07·p(1−p)) per contract.
  - Polymarket's Anthropic markets are **fee-enabled** (taker-only, rate 0.05). I modelled the fee as 0.05·p(1−p) per share, which is an assumption; the exact formula isn't verified.
- **Resolution rules that matter:**
  - **Polymarket "IPO by date":** shares listed **and open for trading** by 11:59 PM ET on that date.
  - **Kalshi "confirms IPO":** S-1 declared effective, **or** IPO priced, **or** ticker assigned. This happens earlier than listing, so Kalshi YES should be greater than or equal to Polymarket YES for the same date.
  - **Polymarket "IPO valuation":** the **fully diluted** valuation at the IPO price, including all classes, options, RSUs and convertibles.
  - **Polymarket "closing market cap":** **shares outstanding** × first-day close.
  - **"Day-1 close above IPO price":** strictly above. **A close exactly at the offer resolves NO.**
- Data and code: `data/pm_*_history_2026-11-03.csv`, `data/kalshi_*_2026-11-03.csv`, notebook section D, [src/prediction_markets.py](../src/prediction_markets.py).

## 1. Cross-venue: Kalshi vs Polymarket

**Trade:** buy Kalshi YES at the ask and Polymarket NO at 1 − mid. This pays at least $1 in every outcome:
- Listed by the date: Kalshi pays 1, Polymarket pays 0.
- Confirmed but not listed: both pay, for 2.
- Neither happens: Polymarket pays 1.

| Pair (1 Oct – 3 Nov, 32 days) | Headline gap > 0 (last prices) | **Executable edge > 1c** | Max executable | Kalshi median spread |
|---|---|---|---|---|
| Kalshi before Dec 1 / Polymarket by Nov 30 | 31% of days (mean −4.0c) | **0 days** (best +0.6c, 26 Oct) | +0.6c | 2.5c |
| Kalshi before Jan 1 / Polymarket by Dec 31 | 69% of days (mean +1.4c) | **7–10 days**\* | +5.3c (3 Oct) | 1.0c |

\*It's 7 days if hours without a Kalshi candle are dropped, 10 if the last quote is carried forward.

- **The 3.5c gap seen on 3 Nov for Dec 1 / Nov 30 wasn't real.** Kalshi's ask was 0.86, so the edge after fees was **−1.1c**.
- **The Jan 1 / Dec 31 pair showed a real-looking edge:** +3.6c on 2 Nov and +0.8c on 3 Nov. Caveats:
  - The Polymarket leg is priced at mid, which is optimistic. With a 1c Polymarket spread, 3 Nov goes to about zero.
  - Capital is locked until about 31 Dec, roughly 8 weeks. 2–3c on 97c is about 15–20% annualised, *if* it fills.
  - **Rule risk:** each venue decides its own resolution (Kalshi's "confirmation" definition, Polymarket's "consensus of credible reporting"). Assuming the two contracts are perfectly nested is a judgment call.
- **Liquidity:** open interest on Kalshi Dec 1 was about 129k contracts, but the median volume in the 4pm hour was only 28–72 contracts. This is good for a few hundred dollars per trade, not thousands.

## 2. Contradictory prices within each Polymarket ladder

Daily best violation per ladder, net of fees on both legs, priced at mid:

| Ladder | Days | Net > 0 | Net > 1c | Net > 2c | Max |
|---|---|---|---|---|---|
| IPO by date (18 contracts) | 155 | 1 | 1 | 1 | 14.6c |
| Closing market cap above $X (7 strikes) | 70 | **19** | **14** | **9** | 8.0c |

- **Date ladder:** clean, apart from one outlier on 29 Oct. "By Nov 24" printed 0.465, below "by Nov 20" (0.555) and "by Nov 23" (0.635), then went back to 0.745 the next day. This was a contract three days old, so it was **a stale or thin print, not a tradeable price.**
- **Market-cap-above ladder:** violations recurred in the **upper tail** ($2.5T, $2.75T and $3T strikes). On 3 Nov, above $2.75T was at 0.1535 while above $2.5T was at 0.105, a +3.7c net edge.
  - **Trade:** buy NO on $2.75T and YES on $2.5T. This pays at least 1 in every outcome, including "no IPO" (both resolve NO, and the NO leg pays 1).
  - These are thin long-shot strikes, the classic place for retail mispricing. Size is likely small, and the mid-price assumption is doing a lot of the work.

## 3. "Day-1 close above IPO price" at 0.76

- **The market moved:** it traded at 0.86–0.885 from 27 Oct to 2 Nov, then **fell to 0.76 on 3 Nov.** That was the day after the S-1/A showed Q3 slowing, and Cerebras was below its offer.
- **Comps-based estimate** (Beta posterior, uniform prior):

| Evidence | Mean p | 90% interval | P(true p > 0.76) | EV per contract | ¼-Kelly |
|---|---|---|---|---|---|
| All 19 comps (17 closed above offer) | 0.86 | 0.72–0.96 | 0.89 | **+8.8c** | 9% of bankroll |
| Mega-deals only (3 of 4) | 0.67 | 0.34–0.92 | 0.35 | −10.2c | 0 |
| Illustrative: mega plus 2026 AI weakness (6 of 9) | 0.64 | 0.39–0.85 | 0.20 | −13.3c | 0 |

- **The answer depends on which reference class you believe.** The full set says buy; the mega-deal set says the price is fair-to-rich.
- **Structural point:** underwriters usually **stabilise at the offer price** (greenshoe). In a weak book that puts probability on closing *exactly* at the offer, as CoreWeave did in 2025 ($40.00), and **a close exactly at the offer resolves NO.**
- **Verdict:** no trade, or at most a token position. The edge is within model uncertainty.

## 4. Correction: the market-implied first-day gain

- On 3–4 Nov I estimated the implied first-day gain at about **+7%**, from the IPO-valuation market ($1.67T) and the closing-market-cap markets ($1.79T).
- **Those use different share counts:** fully diluted versus outstanding. Since fully diluted counts are larger, the like-for-like gain is **higher**.

| k = fully diluted / outstanding shares | 1.00 | 1.05 | 1.10 | 1.15 | 1.20 |
|---|---|---|---|---|---|
| Implied first-day gain | +7% | +12% | +18% | +23% | +28% |

- k wasn't knowable on 3 Nov, because share counts were blank in the S-1/A. The S-1/A does show 1.77B options and convertible notes outstanding, so k is plausibly 1.05–1.15. That gives an **implied gain of about +12% to +23%**, against a +10% median for mega-deal comps. **The market was pricing a normal-to-generous first-day gain, not a weak one.**
- **The "above IPO price" contract is the cleaner gauge,** since it has no share-count ambiguity. At 0.76 it said roughly a 1-in-4 chance of no gain.

## Conclusions

1. **The headline cross-venue gap was an illusion on spread.** After Kalshi's ask and fees, the Dec 1 / Nov 30 pair never offered more than 0.6c.
2. **Two candidate trades survive, both small:**
   - the Jan 1 / Dec 31 cross-venue pair (0–4c, ~8-week hold, rule risk);
   - upper-tail market-cap ladder violations (2–8c on 9 of 70 days, thin).
   Both are worth a few hundred dollars at most. They are **not a core strategy.**
3. **The day-1 "above offer" market isn't clearly mispriced** once the comparable set is limited to mega-deals and the underwriter-stabilisation / exact-offer rule is considered.
4. **Use prediction markets as information and hedges, not as the main bet:**
   - market-implied timing (mode 19–20 Nov);
   - valuation (about $1.67T fully diluted);
   - sentiment (falling into the roadshow);
   - a direct hedge for a post-IPO long, for example buying "close below $1.5T" brackets.

## Caveats

- Polymarket prices are not executable quotes, the fee formula is assumed, and depth is unknown. Every Polymarket-leg edge is an **upper bound.**
- Daily sampling at 4pm ET misses intraday opportunities. It also counts stale prints in thin markets as real prices.
- The Beta estimates use very small samples. The "6 of 9" row is an illustrative prior, not data.

## Sources

- Polymarket market rules and fee flags come from `gamma-api.polymarket.com` (event descriptions; `feesEnabled`, `feeSchedule`). Price history is from `clob.polymarket.com/prices-history`.
- Kalshi rules, quotes, volume and open interest come from `api.elections.kalshi.com/trade-api/v2` (event `KXIPOANTHROPIC-DATE`).
- The comps are in the [comparable-IPO base-rates note](2026-11-04_comparable-ipo-base-rates.md).
