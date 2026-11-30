# Comparable-IPO base rates — what does a hyped tech IPO usually do?

**Date:** 2026-11-04 (compiled 2026-11-26; all price data truncated at 2026-11-03)
**Related to:** Week 1, track A
**Question:** Using comparable IPOs, what are the base rates for the day-1 pop, buying at the open, the first 6–12 months, and the unlock dates? How does Anthropic's market-implied +7% pop compare?

## Data and method

- **Sample:** 19 high-profile tech/AI IPOs from 2012 to June 2026, listed in [data/ipo_comps.csv](../data/ipo_comps.csv). Direct listings (Spotify, Palantir, Coinbase) are excluded because they have no offer price.
  - **2026 AI mega-IPOs:** SpaceX (SPCX, $135, 12 Jun 2026) and Cerebras (CBRS, $185, 14 May 2026).
- **Prices:** yfinance daily data, split-adjusted, with the offer adjusted by the same split factor. **Data is cut off at the 2026-11-03 close.**
- **Validation:** every computed day-1 close/offer matches the widely reported figure for all 19 names, which confirms the offer prices and dates.
- **Horizons:** returns are measured over trading days after day 1 (d21 ≈ 1 month, d63 ≈ 3 months, d126 ≈ 6 months, d252 ≈ 1 year). Excess returns are relative to QQQ.
- **Uncertainty:** 90% bootstrap confidence intervals on the median (5,000 resamples).
- **Code and charts:** [notebooks/week-01_ipo.ipynb](../notebooks/week-01_ipo.ipynb), section A. Results are in `data/ipo_comps_results_2026-11-03.csv` and `data/ipo_comps_summary_2026-11-03.csv`.

## Results

| Metric | n | Median | 90% CI (median) | % positive | Min / max |
|---|---|---|---|---|---|
| Day-1 close vs **offer** | 19 | **+38%** | +25% / +71% | 89% | −8% / +250% |
| Day-1 open vs offer | 19 | +38% | +21% / +81% | 89% | −7% / +158% |
| Day-1 **open → close** (buy the open) | 19 | **+1%** | −6% / +4% | 53% | −11% / +36% |
| 1 month after day 1 | 19 | −5% | −16% / +7% | 47% | −39% / +146% |
| 3 months after day 1 | 19 | +5% | −8% / +19% | 58% | −56% / +308% |
| 6 months after day 1 | 17 | **−10%** | −19% / +7% | 47% | −78% / +206% |
| 1 year after day 1 | 17 | −1% | −29% / +64% | 47% | −78% / +149% |
| 1 year after day 1, **excess vs QQQ** | 17 | **−37%** | −42% / +36% | 35% | −102% / +138% |

**Key findings**

1. **The pop goes to whoever gets an allocation, not to people buying the open.**
   - Allocated investors made a median +38% on day 1.
   - Buying at the open and selling at the close is a coin flip: a median of +1%, with 10 of 19 positive.
2. **After day 1, the base rate is flat to negative.**
   - The median return from the day-1 close is −5% at one month and −10% at six months.
   - Relative to QQQ, the median one-year excess return is −37%, though the dispersion is huge.
   - This matches the academic long-run IPO underperformance result (Ritter).
3. **About half the comps traded below the offer price within six months** (9 of 19): META, LYFT, UBER, RIVN, ARM, CRWV, FIG, CBRS and SPCX.
   - **Both 2026 AI mega-IPOs fell below their offer within about a month**: SPCX on day 22 and CBRS on day 27.
   - At the 3 Nov close, **SPCX was at 1.05× offer and CBRS at 0.53×**. CBRS fell from $175 on 7 Oct to $98 on 3 Nov. Reported drivers before 3 Nov were insider-sale filings and an unlock around 1 Oct, a report that its anchor customer moved models to Nvidia hardware, and a softer outlook on 2 Nov.
4. **The size of the pop doesn't predict what happens next.**
   - The Spearman correlation between the day-1 pop and later returns is +0.05 to +0.14 (p > 0.5).
   - A big day 1 is not, on its own, a signal to fade or chase the stock.
5. **Mega-deals pop less.** The largest IPOs by raise (META +1%, BABA +38%, UBER −8%, SPCX +19%) have a median of about **+10%**, against +38% for the full set.
   - Anthropic's market-implied **+7%** (Polymarket, 3 Nov) is in line with the mega-deal subset, not low. With a raise of about $90B, the largest in history, supply limits the pop.
6. **Unlock windows** are returns from 5 trading days before to 5 after calendar day 27, 48, 62, 76 and 180.
   - The comps had **no unlocks at days 27–76**. Those windows are a **no-event baseline** (median +3% to +7%, −0.5% at day 76) to compare Anthropic's actual unlock-day returns against later.
   - Around the standard 180-day expiry, the median was +1% (range −23% to +22%). There is no reliable lock-up drop in this small sample.

> **Correction (2026-11-06):** the IPO-valuation market resolves on **fully diluted** valuation and the closing-market-cap markets on **shares outstanding**, so the "~+7% implied first-day gain" compares different share counts. The like-for-like implied gain is about **+12% to +23%** for a plausible fully-diluted/outstanding ratio of 1.05–1.15. See [2026-11-06_prediction-market-trades.md](2026-11-06_prediction-market-trades.md), section 4.

## Caveats

- **Selection bias:** the comps are famous, hand-picked names that are still listed. That probably biases day-1 pops upward, and the long-run figures can go either way.
- **Small n:** 17–19 observations with fat tails. The confidence intervals are wide, and medians matter more than means here.
- **Regime:** the comps span ZIRP (2020–21) and rate-hike periods. Market conditions are a confounder not controlled for here; this links to the week 2 task.
- **Calendar vs. trading days:** Anthropic's S-1 counts unlock days from the prospectus date, so the calendar-day windows match its staged releases.

## Impact on strategy

- **Don't buy the open on day 1.** Expected value is about zero, with high variance.
- **Allocation is where the edge is,** but retail rarely gets meaningful size.
- **Phase after the IPO:**
  - The base rate favours patience, or a hedged or short-biased stance over 1–6 months.
  - Two concrete precedents from 2026 (SPCX, CBRS) broke the offer price within a month.
  - Anthropic has **early unlocks at days 27, 48, 62 and 76**, which add supply exactly when the comps were weakest.
- **Prediction-market angle:**
  - "Close above IPO price on day 1" was trading at 0.76. The comps give 17 of 19 (89%), and 3 of 4 for the mega-deal subset.
  - That's a small edge at best, given the sample size.
- **Sentiment risk:** CBRS falling to 0.53× its offer in the weeks before the roadshow is a warning on AI-IPO sentiment. Check whether the proxy basket in track B shows the same thing.

## Sources

- Offer prices and dates come from widely reported IPO terms, cross-checked against computed day-1 returns.
- SpaceX: [NPR, 12-06-2026](https://www.npr.org/2026/06/12/nx-s1-5855004/stock-ai-spacex-ipo-elon-musk); [Fortune live, 12-06-2026](https://fortune.com/2026/06/12/spacex-ipo-trading-first-day-live-updates-elon-musk/)
- Cerebras:
  - [Pricing press release](https://cerebras.ai/press-release/cerebras-systems-announces-pricing-of-initial-public-offering); [SiliconANGLE, 13-05-2026](https://siliconangle.com/2026/05/13/cerebras-prices-shares-185-ahead-biggest-tech-ipo-years/)
  - [24/7 Wall St, 01-10-2026 (below IPO price, insider filings)](https://247wallst.com/investing/2026/10/01/cerebras-slipped-below-its-ipo-price-just-as-insiders-filed-to-sell/)
  - [Motley Fool, 30-10-2026](https://www.fool.com/investing/2026/10/30/why-cerebras-stock-dropped-today/); [Motley Fool, 02-11-2026](https://fool.com/investing/2026/11/02/why-cerebras-systems-stock-is-plummeting-today)
- Background: Ritter, IPO data and long-run performance (University of Florida).
