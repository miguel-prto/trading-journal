# Week 3 — EU announces a 50% tariff on US tech

**Dates:** 17-11-2026 → 23-11-2026
**Notebook:** [notebooks/week-03_eu-tech-tariff.ipynb](../notebooks/week-03_eu-tech-tariff.ipynb)

## 1. The task
The EU announces a 50% tech tariff on the US. Scenarios stack: this comes **on top of** the week 2 Fed +50bp hike.

## 2. Daily log

*Information set for week 3: public as of the **2026-11-17 close**. The hike (week 2) and the tariff are hypothetical and stacked. Final pricing (Nov 18–19) and later are excluded.*

### 2026-11-17
- **S-1/A No. 3:** range unchanged at $70–78; "approved" to list. The fully diluted share reconciliation adds up to 18.08B, confirming week 2's 18.1B.
- **The book looked strong.**
  - Polymarket's fully diluted valuation rose from $1.42T to **$1.52T** (about $84/share, above the range).
  - P(close > offer) **0.925**; P(IPO on Nov 19) **0.97**.
  - Meanwhile QQQ −2.6%, SMH −4.9% and VGK −3.0% over the week.
- **Fed:** December +25bp 90% priced; >+25bp 4.5%. A +50bp December hike is now a +25bp surprise. January hike odds 59%.
- **Exposure:**
  - The S-1 gives no EU revenue figure: international revenue was 27.8% (H1), mostly in USD. Tariffs appear only as a component-cost risk.
  - Assumed EU share is 8–15% of revenue.
  - Coverage is the key unknown: goods (hardware) barely touch Anthropic; only digital services hit it directly.
  - Direct hit if services are covered and the tariff is permanent: −2.4% to −10.5%. Probability-weighted: about −1%.
- → [research/2026-11-17_baseline-and-tariff-exposure.md](../research/2026-11-17_baseline-and-tariff-exposure.md), notebook sections 1 and 3.

### 2026-11-18
- **Event study, 13 tariff days (2018–2025):**
  - **Foreign retaliation against the US:** QQQ −4.3%, IPO ETF −4.8%, SMH −5.4%, VGK −3.4%, 10y −7bp.
  - US-initiated: QQQ −2.0%.
  - **US–EU threats in 2025: −0.3%** (markets had learned to discount them).
  - De-escalation: **+4.7%** (up to +12%).
- **Estimate for an EU 50% tech tariff:** −2% to −6% for high-growth tech, central −4%. Yields fall, partly offsetting the hike.
- **IPO window evidence:** Klarna and StubHub paused their IPOs two days after "Liberation Day" (Apr 2025).
- → [research/2026-11-18_tariff-shock-event-study.md](../research/2026-11-18_tariff-shock-event-study.md), notebook section 2.

### 2026-11-19
- **Stacked shocks:**
  - **S1 + tariff:** −4% to −8% (implied IPO price $79–82, still above the range).
  - **S2 + tariff:** −10% to −14% ($73–76, in the range), plus a real chance of a short delay.
- **Hedge check in S1 + tariff** ($10k position loses about $640): the Kalshi fed-funds hedge pays **+$220**; short TLT only **+$58**, because yields fall on the tariff. TLT is ruled out.
- → [research/2026-11-19_strategy-hike-plus-tariff.md](../research/2026-11-19_strategy-hike-plus-tariff.md), notebook sections 4–5. The week 3 answer is in section 3.

### Data used
- **IPO filing:** the third S-1 amendment (Nov 17): foreign revenue share and tariff risk factors. It gives no EU revenue figure.
- **Tariff days:** daily returns for US tech, IPO, chip and European ETFs on 13 event days, 2018 to 2025.
- **Rates and FX:** daily yields and EUR/USD from FRED.
- **Expectations:** Polymarket and Kalshi snapshots at the Nov 17 close.

Full list: [data-sources.md](data-sources.md).

### Independent reading
- Researched how tariffs treat goods and digital services differently.
- Researched how the April 2025 tariffs affected the IPO market, including the Klarna and StubHub delays.
- Researched why bond yields can fall on tariff news, and what that does to a rate hedge.

## 3. Thesis & strategy

*Answer to week 3: "The EU announces a 50% tariff on US tech", on top of the week 2 +50bp hike. Information set: public as of the 2026-11-17 close.*

### Short answer
**The strategy holds again. What changes is timing risk and the hedges.**
- **The tariff hurts Anthropic mainly through market sentiment, not revenue.**
  - Foreign retaliation days cost high-growth tech about 4–5%.
  - The direct revenue hit is about −1% probability-weighted, because Anthropic sells services and an EU tariff on "tech" would mostly cover hardware. It reaches up to −10% only if digital services are covered and the tariff sticks.
- **Stacked with the hike:**
  - **S1 + tariff:** −4% to −8%. Pricing stays around the top of the range.
  - **S2 + tariff:** −10% to −14%. Pricing mid-range, with a real chance of a short delay.

### What changes on top of week 2
1. **Delay risk:** after "Liberation Day", Klarna and StubHub paused within two days. In **S2 + tariff** (both shocks before pricing), allow a 30–50% chance of a short postponement (judgment). The prediction-market pairs are nested and unaffected; everything else waits.
2. **Two-sided headline risk:** de-escalation rallies are as large as the sell-offs (+4.7% average, +12% on the 2025 pause). Bearish spreads must be **closed or capped before expected EU decision or negotiation dates**. After an escalation-driven break below the offer, the **call-spread trigger** becomes more attractive.
3. **Hedges, settled:**
   - **Keep** the Kalshi fed-funds contract for the hike (+$220 on a $10k position in S1 + tariff).
   - **Use QQQ/SMH** for the factor: tariff days are high-correlation, tech-wide moves.
   - **Drop short TLT:** yields fall on escalation, so it nets only +$58.
   - **Don't hedge with Europe:** VGK falls too.
4. **The allocation hedge gets cheaper:** NO on "close above IPO price" was 0.075 on Nov 17. It pays if a tariff headline lands around the first day.

### What doesn't change
- Request an allocation (a lower price for the same business is better value).
- Don't buy the open.
- No naked shorts (more important now, given reversal risk).
- No SPV; no proxy longs.
- The 5% risk budget.

### What would prove this wrong
- **The tariff explicitly covers digital services and is implemented quickly.** EU revenue becomes central, and it isn't disclosed.
- **US counter-retaliation reaches Anthropic's compute supply chain** (chip equipment, components; the S-1 flags tariff pass-through).
- **Markets shrug** as at the 2025 US–EU threats (−0.3%). Then week 2's analysis stands unchanged.

## 4. Research & links
- [2026-11-17 Baseline update and tariff exposure](../research/2026-11-17_baseline-and-tariff-exposure.md)
- [2026-11-18 Tariff-shock event study](../research/2026-11-18_tariff-shock-event-study.md)
- [2026-11-19 Strategy under hike + tariff](../research/2026-11-19_strategy-hike-plus-tariff.md)

## 5. Retrospective
*Looking back from the 2026-12-23 close.*
- **What held up:** testing the hedge under both shocks together. Shorting bonds looked fine for the hike alone and failed once the tariff was added.
- **What I'd change:** the −4% estimate rests on a few retaliation days that were part of wider sell-offs. I'd show the range before the average.
- **Open question:** Anthropic's EU revenue. My 8–15% is an assumption.
