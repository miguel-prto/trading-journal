# How do equities react to Fed rate surprises?

**Date:** 2026-11-11 (compiled 2026-11-30; data to the 2026-11-10 close)
**Related to:** Week 2
**Question:** How much do the market, AI/semis, software, long-duration growth and recent IPOs move on a hawkish rate surprise? How much of a front-end move reaches long real yields?

## Method

- **Sample:** 96 FOMC announcement days, Jan 2015 – Oct 2026, including the two intermeeting cuts in March 2020. The 2015–2025 dates come from the Fed calendar; the 2026 dates are from Kalshi `KXFEDDECISION` strike dates.
- **Surprise proxy:** the change in the 2-year Treasury yield on the announcement day (FRED DGS2, end of day).
- **Regression:** OLS of each ETF's daily return on Δ2y, with White standard errors. Responses are scaled to a +25bp move in the 2y. All-days betas are shown for contrast.
- **Code:** [src/rates.py](../src/rates.py), [notebook](../notebooks/week-02_fed-hike.ipynb) section 4.

## Results

| ETF | FOMC days: return per +25bp in the 2y | t | All days: return per +25bp | t |
|---|---|---|---|---|
| SPY | −0.3% | −0.4 | +0.6% | +3.6 |
| QQQ | −0.4% | −0.4 | +0.6% | +3.0 |
| SMH | +0.1% | +0.1 | +0.9% | +3.4 |
| IGV | −0.9% | −0.9 | +0.5% | +2.2 |
| ARKK (long-duration growth) | **−1.4%** | −0.9 | +0.1% | +0.4 |
| IPO (Renaissance IPO ETF) | −0.6% | −0.5 | +0.3% | +1.0 |
| TLT (sanity check) | **−1.9%** | **−5.4** | −2.5% | −19.3 |

**Pass-through on FOMC days:** each +1bp in the 2y moves the **10y nominal by +0.63bp** (t = 13.6, R² 0.65) and the **10y real by +0.75bp** (t = 13.9, R² 0.77).

**Hawkish analogues** (S&P 500 / Nasdaq Composite):

| Date | Event | Day 0 | 5 days |
|---|---|---|---|
| 1994-02-04 | First hike of the 1994 cycle (surprise) | −2.3% / −2.6% | −2.5% / −1.8% |
| 1994-04-18 | Intermeeting +25bp | −0.8% / −1.0% | +0.3% / −0.7% |
| 1994-11-15 | +75bp | −0.2% / +0.1% | −1.7% / −1.4% |
| 2018-12-19 | Hike + hawkish guidance | −1.5% / −2.2% | −3.1% / −3.4% |
| 2022-06-15 | +75bp (leaked the day before, so priced) | +1.5% / +2.5% | +0.7% / +2.1% |
| 2022-08-26 | Jackson Hole "pain" speech | −3.4% / −3.9% | −5.5% / −6.8% |

## Interpretation

1. **The rate side is clean.** Front-end surprises pass strongly into long real yields (0.75×), and long bonds react significantly. That's the channel that hits long-duration equity.
2. **The equity side is noisy with this proxy.** Signs are negative for growth, software and IPOs, larger for longer-duration assets (ARKK > IGV > IPO > QQQ > SPY), but none is significant.
   - **Why:** the end-of-day 2y change mixes the policy surprise with the Fed's "information effect" (a hike that signals a strong economy) and with other news. That biases equity betas toward zero.
   - On all days the sign flips (rates up with good growth news), so the FOMC-day estimate is already the better one.
3. **Range to use:**
   - **Lower bound:** these FOMC-day betas.
   - **Central:** the intraday-surprise literature. Bernanke & Kuttner (2005) find about −1% for broad equities per 25bp of unexpected tightening, with high-growth sectors more sensitive.
   - **Upper bound / tails:** genuine hawkish shocks (1994-02, 2018-12, 2022-08) cost the Nasdaq 2–4% on the day and up to 7% over a week.
4. **What matters is surprise and signal, not size.** The +75bp in June 2022 rallied because it leaked and was priced. The 25bp intermeeting hike in 1994 was mild. The Jackson Hole speech moved no rate at all, yet produced the worst outcome.

## Impact on strategy

- In S1 (December +50bp, a +24bp surprise): long real yields up about 13–18bp. For an ANT-like long-duration asset, about −0.5% (empirical) to −2.5% (literature, ×2 for high growth) on the day, with tail analogues up to −7% over a week.
- In S2 (intermeeting +50bp, a +50bp surprise plus an alarm signal): roughly double the rate move, plus a risk-premium shock. The 2022-08 analogue (−6.8% over 5 days) is the reference tail.
- Long Treasuries (TLT) react reliably, but a TLT hedge for an equity position carries basis risk: long yields can fall on a growth scare while equities fall too. See the strategy note for a cleaner hedge.

## Caveats

- End-of-day surprise proxy (no intraday futures data). 96 events. Results are pooled across regimes (ZIRP, 2022 hikes, 2026 hikes).
- The ETFs are proxies. ANT has no trading history, and the IPO ETF holds recent listings, not mega-IPOs.
- Bernanke & Kuttner (2005), "What Explains the Stock Market's Reaction to Federal Reserve Policy?", *Journal of Finance*. The figure is quoted from memory of the paper's headline result and needs checking against the paper.
