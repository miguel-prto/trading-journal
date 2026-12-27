# Week 2 — Fed raises rates by 0.5%

**Dates:** 2026-11-10 → 2026-11-16
**Notebook:** [notebooks/week-02_fed-hike.ipynb](../notebooks/week-02_fed-hike.ipynb)

## 1. The task
Suppose the Fed raised interest rates by 0.5%. How would that affect your strategy from week 1?

## 2. Daily log

*Information set for week 2: public as of the **2026-11-10 close**. The +50bp hike is hypothetical. Method: update the week 1 baseline for the Nov 3 → Nov 10 news first, then apply the hike on top, so the rate effect stays separate from the news.*

### 2026-11-10
- **S-1/A No. 2 (Nov 10):**
  - Range **$70–78**; 825M shares; greenshoe 124M; **$26B private placement** at the IPO price (Google, NVIDIA, AMD, Broadcom, Micron, Microsoft, TSMC).
  - 13.09B shares outstanding → **$0.92–1.02T**; about 18.1B fully diluted → $1.27–1.41T.
  - Run-rate revenue about **$81B** at Oct 31.
  - Unlock sizes: 316M on day 1, then 299M/299M/349M/349M at days 27/48/62/76. The float roughly doubles in 76 days.
- **The range came in about 20% below the Nov 3 market-implied valuation.**
  - Polymarket's fully diluted IPO valuation fell from $1.68T to $1.42T (about $78.5/share, the top of the range).
  - P(close > offer) rose from 0.76 to 0.845; P(IPO on Nov 19) = 0.83.
  - The closing-market-cap markets are ambiguous on share count ($110 vs $80 implied close). Avoid them.
- **AI sell-off on Nov 5 after the midterms:** Nasdaq −5.5%, SMH −11%. By Nov 10, CBRS was at 0.51× its offer.
- **SPV:** with the implied IPO price down about 14%, the break-even entry falls to about $59–67, at or below the Series H and summer marks. "No SPV" gets stronger.
- **Macro on Nov 10:**
  - Fed funds 3.75–4.00% (+25bp in Sep; hold in Oct with two dissents for a hike).
  - 2y 4.73% (+17bp on Nov 10), 10y 4.98%, real 10y 2.78%.
  - Kalshi December FOMC: **+25bp at 84%**, more than +25bp at 10%, hold at 4.5%. Expected move +26bp.
- **Scenarios:**
  - **S1:** a December +50bp hike (a +24bp surprise, hitting the post-IPO phase).
  - **S2:** an intermeeting +50bp during the roadshow (a +50bp surprise plus an alarm signal, hitting pricing and allocation).
- → [research/2026-11-10_baseline-update-and-macro.md](../research/2026-11-10_baseline-update-and-macro.md), notebook sections 1–3.
- Next: equity sensitivity to rate surprises on FOMC days, an Anthropic duration/valuation shock, then each leg of the week 1 strategy under S1 and S2.

### 2026-11-11
- FOMC-day sensitivities, 96 announcement days from 2015 to Oct 2026, using the day's 2y change as the surprise proxy:
  - **Rates:** each +1bp in the 2y moves the 10y real by +0.75bp (t = 13.9). TLT −1.9% per +25bp (t = −5.4).
  - **Equities:** right sign but noisy. QQQ −0.4%, IGV −0.9%, ARKK −1.4%, IPO ETF −0.6% per +25bp; none significant. The end-of-day proxy biases these toward zero, so they are a **lower bound**.
  - Literature, central case: about −1% for broad equities per 25bp of genuine surprise, more for high-growth stocks.
  - Hawkish analogues: Nasdaq −2% to −4% on the day, up to −7% over 5 days (Aug 2022). The leaked +75bp in June 2022 *rallied*. Surprise and signal matter more than size.
- → [research/2026-11-11_rate-surprise-sensitivity.md](../research/2026-11-11_rate-surprise-sensitivity.md), notebook section 4.

### 2026-11-12
- Anthropic valuation shock, three ways:
  - **Stylised DCF** calibrated to $1.42T on $81B run-rate (10.5% discount rate): needs 39–151% initial growth, giving **duration of 16–22 years**.
  - **Rate shocks** (from the 0.75 pass-through): S1 +13 to +18bp real 10y; S2 +26 to +38bp, plus an assumed +25 to +50bp risk-premium shock.
  - **Results:** S1 −0.5% (empirical) to −3.9% (duration). S2 −0.8% to −17.2%.
  - **Working estimates: S1 about −2.5%, S2 about −8%.** S2 is skewed further to the downside.
- → [research/2026-11-12_anthropic-valuation-shock.md](../research/2026-11-12_anthropic-valuation-shock.md), notebook section 5.

### 2026-11-13
- Leg-by-leg stress test (notebook section 6):
  - **Calendar:** with a Nov 19 listing, the Dec 9 FOMC is **day 20, one week before the day-27 unlock** (299M shares, +24% float).
  - **S2 pricing:** the implied IPO price falls from $78.5 to about $72 (central) or $65 (severe, below range).
  - **SPV break-even:** $59–67 in the base case, **$54–62** under S2.
  - **Direct hedge:** Kalshi "upper bound > 4.25% after Dec 9" (ask 0.11) pays in S1 *and* S2 and not in the 84%-priced base case. About $30–96 hedges a $10k allocation. TLT would need 1.6× notional, with basis risk.
- → [research/2026-11-13_strategy-under-hike.md](../research/2026-11-13_strategy-under-hike.md). The week 2 answer is in section 3.

### Data used
- **IPO filing:** the second S-1 amendment (Nov 10): price range, share count and unlock sizes.
- **Rates:** daily US Treasury and real yields from FRED, 2014 to Nov 10, 2026.
- **Fed days:** daily ETF returns on 96 announcement days, 2015 to Oct 2026.
- **Expectations:** Kalshi Fed contracts at the Nov 10 close.

Full list: [data-sources.md](data-sources.md).

### Independent reading
- Researched why markets react to the surprise in a rate decision, not its size (Bernanke and Kuttner, 2005).
- Researched equity duration: why a company valued on distant profits is more sensitive to rates.
- Researched using a prediction-market contract as a hedge, compared with shorting long-dated bonds.

## 3. Thesis & strategy

*Answer to the week 2 task: "Suppose the Fed raised interest rates by 0.5%. How would that affect your strategy from week 1?" Information set: public as of the 2026-11-10 close.*

### Short answer
**The strategy mostly holds.** It was built from defined-risk, low-exposure positions (no SPV, no proxy longs, no naked shorts, no buying the open), so a +50bp hike changes **timing, pricing and hedging** more than direction. How much depends on **when** the hike happens and **how much of it was priced**:
- On Nov 10, Kalshi priced a **+25bp December hike at 84%**. A +50bp December hike (**S1**) is a moderate **+24bp surprise**: ANT about −2.5%.
- An **intermeeting** +50bp during the roadshow (**S2**) is a **+50bp surprise plus an alarm signal**: valuation about −8% (up to −17%). It hits pricing and allocation.

### Starting point (Nov 10, before any hike)
- The range ($70–78) came in about 20% below what the market expected on Nov 3.
- The Nov 5 AI sell-off (Nasdaq −5.5%) had already hit the AI complex.
- The Fed was mid-cycle (3.75–4.00%, two dissents for a hike).

So the hike lands on a market already marking AI valuations down.

### What changes

| | Week 1 rule | Change under the hike |
|---|---|---|
| 1 | Request an allocation; read price vs range as the signal | **S2:** expect pricing at about $72 (central) or $65 (below range) and a smaller first-day gain. **Still request an allocation** (lower price, underwriter support at the offer). Hedge an allocation with **NO on "close above IPO price"** (0.155 on Nov 10). |
| 2 | No SPV | **Stronger:** break-even entry falls to $54–62, below the Series H. |
| 3 | Days 1–80: defined-risk spreads only, on triggers | **S1 adds a dated catalyst:** Dec 9 FOMC (day 20) + Dec 16 unlock (day 27). If ANT trades ≥ 1.3× offer before Dec 9, a **put spread bought before Dec 9 and expiring after Dec 16** is the preferred bearish expression. **S2** makes the "close below offer → call spread" trigger more likely. |
| 4 | Hedge factor risk with QQQ/SMH | **Add a scenario hedge:** Kalshi `KXFED-26DEC-T4.25` at 0.11 pays $1 in both S1 and S2 and $0 in the base case. Cost 0.3–1% of the position, versus 1.6× notional in TLT with basis risk. |

### What doesn't change
- Don't buy the open.
- No naked shorts: base rates are positively skewed, and a hike doesn't change that.
- No proxy longs.
- The prediction-market structural pairs: they pay ≥ $1 in every state, and the extra cost of locked capital is about 0.08c per $1.
- The 5% risk budget.

### What would prove this wrong
- **The hike carries good news** (strong growth or AI demand) and growth stocks rally. June 2022 (leaked +75bp → Nasdaq +2.5%) shows it can happen, and then S1's −2.5% is too pessimistic.
- **S2 causes the IPO to be withdrawn or postponed.** Everything except the prediction-market pairs becomes "wait".
- **The rate sensitivity is much larger than estimated:** ANT falls far more than −4% on a December surprise. That would mean the duration model, not the empirical betas, is the right guide.

## 4. Research & links
- [2026-11-10 Baseline update and macro starting point](../research/2026-11-10_baseline-update-and-macro.md)
- [2026-11-11 Rate-surprise sensitivity](../research/2026-11-11_rate-surprise-sensitivity.md)
- [2026-11-12 Anthropic valuation shock](../research/2026-11-12_anthropic-valuation-shock.md)
- [2026-11-13 The week 1 strategy under a +50bp hike](../research/2026-11-13_strategy-under-hike.md)

## 5. Retrospective
*Looking back from the 2026-12-23 close.*
- **What held up:** separating the expected part of a hike from the surprise. The Fed delivered the +25bp the market expected on Dec 9, so the hedge against a larger hike would have expired worthless, as a hedge should when the risk doesn't happen.
- **What didn't:** the bearish trigger (1.3× the offer). It fired on Dec 1 and ANT kept rising.
- **What I'd change:** require a reason for the fall and a date, not only a high price.
