# How much would a +50bp hike move Anthropic's valuation?

**Date:** 2026-11-12 (compiled 2026-11-30; information to the 2026-11-10 close)
**Related to:** Week 2
**Question:** Translate scenarios S1 (December +50bp) and S2 (intermeeting +50bp) into a percentage change in Anthropic's valuation, using three methods.

## Step 1: rate shocks

Using the FOMC-day pass-through (10y real ≈ 0.75 × Δ2y) and a 2y response of 0.7–1.0× the policy surprise:

| | Policy surprise | Δ2y | Δ10y real | Risk-premium shock |
|---|---|---|---|---|
| **S1** December +50bp | +24bp | +17 to +24bp | **+13 to +18bp** | none assumed |
| **S2** intermeeting +50bp | +50bp | +35 to +50bp | **+26 to +38bp** | **+25 to +50bp** (alarm signal; assumption) |

## Step 2: equity duration of Anthropic (stylised DCF)

- **Starting point:**
  - Run-rate revenue of $81B (S-1/A No. 2).
  - Target valuation $1.42T (Polymarket mean fully diluted IPO valuation on Nov 10, about the top of the range).
  - Discount rate 10.5% = 10y nominal 4.98% + 5.5% equity risk premium (assumption).
  - Current FCF margin −20% (assumption: heavy compute spending).
- **Model:** revenue growth fades linearly from g₀ to 3% over T years, while the FCF margin moves to its terminal level. 40-year explicit horizon plus a Gordon terminal value.
- **Calibration:** solve for the g₀ that matches $1.42T, then reprice after shifting the discount rate. Code: [src/valuation.py](../src/valuation.py), notebook section 5.

| High-growth years | Terminal FCF margin | Implied initial growth | **Duration (yrs)** | S1 | S2 |
|---|---|---|---|---|---|
| 5 | 20% / 30% / 40% | 151% / 114% / 89% | 16.6 / 16.2 / 16.0 | −2.0% to −2.9% | −7.6% to −13.0% |
| 8 | 20% / 30% / 40% | 85% / 67% / 54% | 19.0 / 18.4 / 18.0 | −2.3% to −3.3% | −8.6% to −14.8% |
| 12 | 20% / 30% / 40% | 57% / 46% / 39% | 22.2 / 21.2 / 20.7 | −2.6% to −3.9% | −9.8% to −17.2% |

- **Duration is 16–22 years whatever the growth/margin mix.** The valuation needs years of very high growth. Run-rate revenue rose +$10B in October alone, so 40–150% initial growth isn't absurd, but the value sits far in the future.
- The duration model treats the hike as a pure discount-rate shock. It ignores any good news about growth that a hike might signal, so it's an **upper bound** for S1.

## Step 3: three methods side by side

| Method | **S1** December +50bp | **S2** intermeeting +50bp |
|---|---|---|
| Empirical FOMC-day betas (IPO ETF to ARKK), lower bound | −0.5% to −1.3% | −0.8% to −2.8% |
| Literature (about −1% per 25bp surprise for broad equities, ×1.5–2.5 for high-growth) | −1.4% to −2.4% | −3.0% to −5.0% |
| Duration model (rates, plus risk premium in S2), upper bound | −2.0% to −3.9% | −7.6% to −17.2% |
| Hawkish analogues (Nasdaq, 5 days) | −1.4% to −3.4% (1994-11, 2018-12) | up to −6.8% (2022-08) |

**Working estimates for the strategy:**
- **S1: about −2.5% on ANT** (range −1% to −4%). The impact is modest because a +25bp hike was 84% priced.
- **S2: about −8% on the IPO valuation** (range −3% to −17%). It's skewed to the downside, because the risk-premium and "window closing" effects come on top of the rate effect.

## Caveats

- The DCF is stylised. The assumed discount rate (equity risk premium 5.5%) and the −20% starting margin are choices, not data; a lower discount rate would give a longer duration and bigger hits.
- The risk-premium shock in S2 is a judgment (+25 to +50bp). There's no direct measure for an intermeeting hike, which hasn't happened since 1994.
- None of these methods captures IPO-specific effects: book quality, allocation and price-range revisions. Those are handled in the strategy note.
