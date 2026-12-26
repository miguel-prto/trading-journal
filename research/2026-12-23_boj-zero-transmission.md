# The Bank of Japan cuts to 0%: how does it reach a US AI stock?

**Date:** 2026-12-23
**Related to:** Week 6. The cut is hypothetical and stacks on the hike, EU tariff, NATO cut and tornado.
**Question:** What would a 150bp BOJ cut do to the yen, US yields and US tech, and through them to ANT?

## 1. Starting point (real data, Dec 23 close)

| | Dec 1 | Dec 17 | Dec 18 (BOJ hike) | **Dec 23** |
|---|---|---|---|---|
| USD/JPY | 159.6 | 162.1 | 161.5 | **161.6** |
| JGB 2y / 10y | 1.81% / 2.72% | 1.86% / 2.70% | 1.87% / 2.73% | **1.88% / 2.77%** |
| US 10y / real 10y | 5.06% / 2.88% | 4.99% / 2.86% | 4.98% / 2.84% | 5.02% / 2.86% (Dec 22) |

- **The BOJ is hiking, not cutting.** On Dec 18 it went from about 1.25% to **about 1.5%**, on a 7–2 vote, and said it will keep raising rates. The next meeting ends on Jan 22.
- **Underlying inflation is above target:** the BOJ's trimmed-mean measure was 2.88% in November.
- **Nobody is pricing this.** Kalshi for January: hold 95–98%, any cut at most 1–2%. A cut to 0% is a surprise of about **150bp**, far larger than any past BOJ move in the sample.
- Japan holds about **$1.09T** of US Treasuries (October).

## 2. Event study: 8 easing days, 11 tightening days (2001–2026)

| Mean on the day | JGB 10y | US 10y | USD/JPY | Nikkei | SoftBank | QQQ | QQQ, 5 days |
|---|---|---|---|---|---|---|---|
| **Easing** | −4bp | +1bp | **+1.3%** | +0.8% | +3.5% | **+1.4%** | +0.9% |
| **Tightening** | +4bp | 0bp | −0.4% | +0.1% | +0.5% | +0.7% | −0.3% |

- **The yen weakens on easing** (t = 2.4), most in the big surprises: +3.4% in April 2013, +2.9% in October 2014.
- **US yields don't follow.** The US 10y moved +1bp on average, so "Japan cuts, so US yields fall" isn't in the data.
- **The QQQ gain is weak evidence.** It includes +5.0% on 2001-03-19, the day before a Fed cut. Without it the mean is +0.8%. QQQ also rose on *tightening* days.

## 3. How far does the yen fall?

| Model (150bp fall in the Japanese 2y) | USD/JPY | Level |
|---|---|---|
| Japanese 2y only, 2024–2026 | +3.4% | 167 |
| US–Japan 2y gap, 2024–2026 | +8.2% | 175 |

The gap model is mostly driven by US yields, so 175 is the upper end. Neither model has seen a 150bp surprise.

## 4. The carry trade: quiet in normal weeks, violent in the tail

- **Normal weeks:** the correlation between QQQ and USD/JPY is about zero (−0.05 to +0.13).
- **When the yen jumps:**

| Unwind | Yen move (USD/JPY) | QQQ | Nikkei |
|---|---|---|---|
| Feb–Mar 2007 | −3.9% | −6.4% | −8.6% |
| Aug 2007 | −4.8% | −6.9% | −5.2% |
| Oct 2008 (also a banking crisis) | −12.0% | −26.3% | −36.4% |
| Jul–Aug 2024 | −11.0% | −13.4% | −24.8% |

- **Free yen funding makes the position bigger, so the later unwind is worse.** A yen near 170 also raises the odds of intervention or a forced BOJ reversal, which are the usual triggers.
- **A yen jump isn't a usable early warning.** After 52 signals (USD/JPY down 3% or more in 5 days), QQQ returned +0.2% over the next 10 days, against +0.5% normally. The damage happens at the same time as the yen move, so a hedge has to be in place beforehand.

## 5. Effect on ANT

ANT's beta to QQQ is **1.18** (23 days, correlation 0.47, so noisy). Discount-rate effects use the week 2 DCF.

| Outcome over about 6 weeks | Probability (judgment) | ANT |
|---|---|---|
| **A. Orderly:** weak yen, relief rally | 45% | **+2.5%** |
| **B. Credibility loss:** a cut with inflation near 3% pushes long yields up (US real 10y +15bp assumed) | 30% | **−2.7%** |
| **C. Carry snapback:** the yen falls, then jumps | 25% | **−10.5%** |
| **Weighted** | | **−2.3%** |

**Other channels, not quantified**
- **Revenue:** international was 27.8% of H1 2026 revenue, and Japan isn't disclosed. A weaker yen makes dollar-priced AI dearer there, but the effect should be small.
- **Competition:** SoftBank, a major OpenAI backer, gets cheaper yen funding. It rose 3.5% on average on easing days.

## Sources
- Yields: [Japan Ministry of Finance](https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/index.htm), FRED (DGS2, DGS10, DFII10, DEXJPUS). Prices: yfinance. Odds: Kalshi, last quotes up to Dec 23, 21:00 UTC.
- BOJ decision: [BOJ 2026 releases](https://www.boj.or.jp/en/mopo/mpmdeci/mpr_2026/index.htm) (dates only), [SmartScope](https://smartscope.blog/en/blog/bank-japan-raises-policy-rate-around-1-5-2026/) and [FXNX](https://fxnx.com/en/blog/boj-december-decision-recap-what-announced-how-yen-moved) (vote, guidance).
- Treasury holdings: [Finimize on TIC data](https://finimize.com/content/foreign-demand-for-us-treasuries-picked-up-in-october).
- Calculations: [notebook](../notebooks/week-06_boj-zero.ipynb), sections 1–5.

## Confidence / caveats
- Small samples: 8 easing days and 4 unwinds, all confounded by other news.
- The scenario probabilities and the +15bp in B are judgment, not data.
- The vote, guidance and inflation figure come from secondary sources; I couldn't read the BOJ statement itself.
