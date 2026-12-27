# Week 1 — Trading the Anthropic IPO

**Dates:** 03-11-2026 → 09-11-2026
**Notebook:** [notebooks/week-01_ipo.ipynb](../notebooks/week-01_ipo.ipynb)

## 1. The task
How would we trade the upcoming Anthropic IPO?

## 2. Daily log
### 2026-11-03
- Gathered the state of play: public S-1 on Oct 26 (Nasdaq: ANT); S-1/A on Nov 2 adds Q3 numbers but **no price range yet**. Q3 revenue about $17B (+47% QoQ, down from +144%), Q3 operating loss of $567M, about $895B of commitments. 10-for-1 split on Sep 17. Staged early lock-ups at days 27/48/62/76. → [research/2026-11-03_ipo-status-and-s1.md](../research/2026-11-03_ipo-status-and-s1.md)
- Prediction markets at the Nov 3 close: listing most likely 19–20 Nov (about 85% in November); raise about $92B; IPO valuation about $1.67T; day-1 close about $1.79T (implied pop about +7%, P(close > offer) = 0.76). Ladders violate monotonicity in places, and there's a Kalshi/Polymarket gap. → [research/2026-11-03_prediction-markets-snapshot.md](../research/2026-11-03_prediction-markets-snapshot.md), data in `data/prediction_markets_2026-11-03.csv`
- SPVs: the company voided unauthorised transfers and banned SPVs on May 11; what's left is mostly forwards and layered SPVs (counterparty risk, stacked fees). Secondary marks about $62–69 split-adjusted vs. the Series H at $58.90. → [research/2026-11-03_spv-secondary-landscape.md](../research/2026-11-03_spv-secondary-landscape.md)
- Next: comparable-IPO base rates (is +7% low for a hyped mega-IPO?), proxy basket, lock-up schedule as tradeable events.

### 2026-11-04
- Track A, comparable-IPO base rates (19 IPOs, 2012 – Jun 2026, including SPCX and CBRS):
  - The day-1 pop goes to allocated investors (median +38%). Buying the open is a coin flip (median +1%).
  - After day 1, the median is −10% at 6 months and −37% vs QQQ at 1 year; 9 of 19 traded below their offer within 6 months.
  - Mega-deals pop about +10%, so the market-implied +7% for Anthropic is **in line, not cheap**.
  - Both 2026 AI mega-IPOs broke their offer within about a month. On Nov 3, CBRS was at 0.53× offer and SPCX at 1.05×. AI-IPO sentiment was weak going into the roadshow.
  - The size of the pop does not predict later returns (ρ ≈ 0.1).
  - → [research/2026-11-04_comparable-ipo-base-rates.md](../research/2026-11-04_comparable-ipo-base-rates.md), notebook section A.
- Emerging view: don't chase day 1. The interesting window is days 20–80, when the comps were weakest **and** Anthropic's staged unlocks (27/48/62/76) add supply. *(Corrected 2026-11-09: comps are actually up over days 18 → 55, median +14%; see the Nov 9 entry.)*
- Next: track B, the proxy basket (who moves with Anthropic, and is it a usable hedge?).

### 2026-11-05
- Track B, proxy basket. Event study on 7 Anthropic news days, a Polymarket implied-valuation index, and holder look-through:
  - The only clean Anthropic effect is **disruption**: on the Cowork launch, TRI fell 12.9% and IGV 2.7% (both t > 2). Holders (AMZN, GOOGL) don't react to funding or IPO news.
  - The implied day-1 market cap peaked at $2.27T on Aug 27 and was $1.81T on Nov 3 (−20%). Its daily changes are uncorrelated with every proxy (|ρ| ≤ 0.15, n = 107).
  - Look-through: Anthropic is about 4–7% of AMZN or GOOGL (stake sizes assumed). A $1 hedge needs about $14–20 of holder stock, so holders are useless as proxies.
  - → [research/2026-11-05_proxy-basket.md](../research/2026-11-05_proxy-basket.md), notebook section B.
- Implication: there's no way to take a pre-IPO long through listed stocks. Pre-IPO exposure options are prediction markets, or short disruption names as a product bet. After the IPO, hedge the factor with QQQ/SMH; only ANT options or prediction-market brackets can hedge the stock-specific risk.
- Next: track D (prediction-market trades: monotonicity arbitrage, Kalshi/Polymarket spread, comps-based day-1 probability), then synthesis (track E).

### 2026-11-06
- Track D, prediction-market trades, after spreads and fees (Kalshi bid/ask; Polymarket fee-enabled, priced at mid):
  - Cross-venue Kalshi Dec 1 vs Polymarket Nov 30: the 3.5c "gap" was **spread**. The executable edge was never above +0.6c (−1.1c on Nov 3).
  - Kalshi Jan 1 vs Polymarket Dec 31: an executable edge above 1c on 7–10 of 32 days (+3.6c on Nov 2), but the Polymarket leg is at mid, the hold is about 8 weeks, and there is rule risk. Small.
  - Ladders: the date ladder is clean (one stale print). The market-cap-above ladder breaks monotonicity in the upper tail (2.5T/2.75T/3T) on 19 of 70 days, net above 2c on 9. These are thin long-shots.
  - "Day-1 close above offer": it fell from about 0.87 to **0.76 on Nov 3**. All comps say buy (+8.8c EV); mega-deal comps say rich (−10c). A close exactly at the offer, which underwriter stabilisation makes likely in a weak book, resolves NO. **No trade.**
  - **Correction:** the +7% implied pop mixed fully diluted and outstanding share counts. Like-for-like it is about +12% to +23%. I added correction notes to the Nov 3 and Nov 4 notes.
  - → [research/2026-11-06_prediction-market-trades.md](../research/2026-11-06_prediction-market-trades.md), notebook section D.
- Takeaway: prediction markets are an **information source and a hedge**, not the core bet. The arb edges that survive are a few cents and a few hundred dollars.
- Next: track C cost model (SPV vs IPO) and track E synthesis, which is the week 1 strategy write-up.

### 2026-11-07
- Track C, SPV cost model (Monte Carlo: IPO price from Polymarket valuation brackets and the Series H share count; exit at lock-up end from comps; layered fees; failure risk):
  - Implied IPO price about **$91** (5–95% range $70–$111).
  - At summer secondary marks ($62–69), SPVs look strongly positive in expected value, but those marks were stale by Nov 3.
  - **Break-even entry is $69–78** with realistic friction (stacked fees, 10–25% failure risk, mega-deal pop), i.e. 15–25% below the implied IPO price. Even with a positive EV, P(loss) is 30–50% and the position is locked for 180 days or more.
  - **Decision: no SPV** unless the entry is 20% or more below the implied IPO price in a single-layer, issuer-approved vehicle.
  - → [research/2026-11-07_spv-cost-model.md](../research/2026-11-07_spv-cost-model.md), notebook section C.

### 2026-11-09
- Checked the post-IPO windows directly before writing the strategy (notebook section E). **This corrects my Nov 4 "emerging view".**
  - From the day-1 close, comps are *up* over the unlock span: days 18 → 55 had a median of **+14%**, 58% positive. Only at 6 months is the median negative (−10%), and the mean stays positive (right tail).
  - "Days 20–80 are the weak window" was wrong. That was day 20 only (−4%); by day 55 the median is +10%.
  - "Buy the first close below the offer" (15/19 comps did break it): median +9% at 3 months but **−26% at 6 months**, mean +36% (CRWD/CRWV/ARM). No reliable direction, just positive skew.
- Conclusion: there's **no directional edge after day 1** in the base rates; the payoff is positively skewed. So: no naked shorts, defined-risk options only, and stay small. Strategy written up in section 3.

### Data used
- **IPO filing:** the S-1 (Oct 26) and first amendment (Nov 2): quarterly revenue and losses, $895B of commitments, share classes and lock-up dates.
- **Comparable IPOs:** daily prices for 19 listings, 2012 to Nov 3, 2026.
- **Related stocks:** daily closes, Jun 2025 to Nov 3, 2026.
- **Prediction markets:** hourly Kalshi bid and ask quotes (Oct 1 to Nov 3) and daily Polymarket prices (from Jun 2).

Full list: [data-sources.md](data-sources.md).

### Independent reading
- Researched how IPO allocations, underwriter price support and staged lock-ups work.
- Researched SPV structures: stacked fees, transfer limits and who really holds the shares.
- Researched prediction-market fees and settlement rules, and why a mid price isn't a tradable price.
- Researched Kelly sizing, and why to use only a fraction of it when the edge is uncertain.

## 3. Thesis & strategy
### Thesis
The Anthropic IPO will be the largest ever (market-implied raise about $90B) and is **broadly efficiently priced by the market before it happens**:
- On 3 Nov, prediction markets implied a fully diluted IPO valuation of about **$1.67T** (about $91/share) and a listing on **19–20 Nov**.
- Like-for-like, they implied a first-day gain of about **+12% to +23%**, which is at or above the +10% median for mega-deal comps.

The research found **no large, repeatable edge** in any of the obvious trades:
- buying the open (comps median +1%);
- listed proxies (no detectable link; 4–7% look-through at best);
- pre-IPO SPVs (break-even 15–25% below the IPO price, plus illiquidity and legal risk);
- shorting after the IPO (base rates are flat to positive over the unlock span, with a fat right tail).

So the strategy is mostly about **not paying for the hype**, plus **small, defined-risk positions where structure gives a measurable edge**. The headline risk is that sentiment toward AI IPOs was weakening (the implied valuation was −20% from its August peak, Cerebras was at 0.53× its offer, and Q3 growth had slowed to +47% QoQ). That argues for patience, not shorts.

### Phase plan and decision rules

| Phase | Action | Rule / trigger | Sizing (share of the week 1 risk budget) | Evidence |
|---|---|---|---|---|
| **0. Pre-pricing (now → ~18 Nov)** | **No SPV, no proxy longs.** Optional prediction-market structural trades: (a) Kalshi "before Jan 1" YES + Polymarket "by Dec 31" NO when the executable edge is above 1.5c after fees; (b) market-cap ladder violations above 2c net (buy YES lower strike + NO higher strike). | Enter only at quoted prices (Kalshi ask; Polymarket ask, not mid). Both legs filled the same day. | ≤10% total; each leg a few hundred dollars (depth-limited) | Track D: 0–5c edges, thin |
| **1. Pricing / allocation** | Request an allocation through retail IPO-access brokers. Track signals: final price vs range, upsizing, oversubscription, Polymarket "above offer" price. | If priced **above** range or upsized → hot book. If **below** range or downsized → expect stabilisation at the offer (the CRWV pattern). | Whatever is allocated (likely tiny) | Allocated median +38% (all), +10% (mega) |
| **2. Day 1** | **Don't buy the open.** If allocated, sell **half at the day-1 close**; hold the rest with a mental stop at the offer price. No "above offer" prediction-market bet. | Rules fixed before the open. Don't react intraday. | — | Open → close median +1%, 53% positive; "above offer" at 0.76 is fair vs mega-deal comps; a close exactly at the offer = NO |
| **3. Days 1–80 (staged unlocks at days 27/48/62/76)** | **No naked shorts.** No initial position. Reassess after options list and after the day-27 unlock. A bearish view only through **put spreads** expiring after an unlock date; a bullish view through **call spreads** after a break below the offer. Hedge market/AI factor with QQQ/SMH if holding allocated shares. | Bearish only if: price ≥ 1.3× offer (insiders motivated to sell) **and** 30-day implied vol ≤ realised. Bullish only if: closes below offer **and** the week-1 prediction-market valuation is still at or above the IPO valuation. | ≤20% total premium at risk; ¼-Kelly on any edge estimate | Days 18 → 55 median +14%; break-offer rule median +9% at 3 months, −26% at 6 months; positive skew → defined risk only |
| **4. 180-day lock-up / first earnings** | Reassess. No standing view. | — | — | 180-day window median +1% (no reliable effect) |

### Hedges
- **Factor:** QQQ or SMH against any ANT position (beta to be estimated from the first 20 trading days).
- **Idiosyncratic risk:** ANT put spreads once listed. Before listing, Polymarket "closing market cap below $1.5T" brackets as cheap day-1 tail insurance for an allocation.
- **Listed holders (AMZN, GOOGL) are not a hedge:** $14–20 of holder stock per $1 of Anthropic exposure.

### Scenarios

| Scenario | What changes |
|---|---|
| IPO slips past 30 Nov (Polymarket about 15%) | Phase 0 trades are unaffected: both cross-venue legs are nested and pay ≥1. Everything else waits. |
| Priced above range / upsized | Allocation is worth more. The case for selling half at the close strengthens; don't chase. |
| Priced below range / downsized | Expect underwriter support at the offer: don't bet on "above offer". The break-below-offer call-spread trigger becomes likely. |
| Market or AI-sentiment drawdown into pricing (CBRS pattern) | Lower valuation, smaller gain. No change to the rules; they are conditional. |
| Fast index inclusion (Nasdaq-100) | Forced buying can offset unlock supply, another reason to avoid naked shorts. *To verify: Nasdaq-100 fast-entry rules for mega-IPOs.* |

### What would prove this wrong
- The first-day gain is far outside +12% to +23% **and** follow-through continues: a momentum regime the comps don't capture.
- The unlock dates produce consistent selloffs. That would be supply effects the comps couldn't show, since they had no early unlocks; track the first two unlocks as they happen.
- A tradeable proxy appears: daily ANT returns correlate with a listed name above 0.5 after listing.

### Risk limits
- Week 1 risk budget: max loss **5% of the paper book** across all positions.
- Every position has defined risk (spreads, arbitrage pairs). No naked shorts. No undiversified illiquid positions (SPVs).

## 4. Research tracks (the plan)

Each track = one research note in `research/` + one section in the notebook.

### A. Comparable IPOs (base rates)
Question: what does a hyped, large-cap tech IPO typically do?
- Candidates: Facebook 2012, Alibaba 2014, Uber 2019, Airbnb 2020, Snowflake 2020, Rivian 2021, Arm 2023, Reddit 2024, CoreWeave 2025, plus any AI-era IPOs since (verify list; check what has listed in 2026).
- Metrics: offer → day-1 open → day-1 close; 5/30/90-day returns vs. Nasdaq/sector; first-earnings reaction; return around lock-up expiry (typically ~180 days; check S-1 for staged releases); volume and volatility profile.
- Split by "priced above range / in range", "size of float", and "market regime at pricing".
- Output: distribution of returns by horizon, not one average. Note survivorship and small-sample caveats.

### B. Correlated / read-through stocks
Question: what already trades that moves with Anthropic's perceived value, and can it be used to express or hedge a view?
- Strategic holders / partners: Amazon, Alphabet (both reported investors), Microsoft/Nvidia (reported partners; verify current stakes).
- Compute and infrastructure: Nvidia, AMD, Broadcom, TSMC, cloud/neocloud names, power/datacenter names.
- Rival read-through: other AI-lab-linked public names; software names exposed to AI disruption (potentially *negative* correlation).
- Method: rolling correlation and beta of each to a "AI sentiment" factor (e.g., an AI basket vs. QQQ), event-study around past AI funding rounds and rival IPO news, then check whether the relationship is stable or just market beta.
- Output: ranked basket, with hedge ratios and a stated basis risk. Position in a holder like Amazon gives only a small look-through, so quantify the % of value attributable.

### C. SPVs and secondary markets
Question: can retail/small investors get exposure pre-IPO, and what does it cost?
- How SPVs work (feeder vehicle holding shares of the company); layers of fees and carry (often stacked); transfer restrictions and company ROFR; who can legally invest (accredited-investor rules); risk that the underlying shares are not actually held or the SPV is chained through multiple vehicles.
- Secondary/tender pricing as a signal: last round valuation vs. secondary implied valuation vs. IPO range.
- Listed proxies: closed-end/interval funds and public vehicles holding private AI stakes (check premium/discount to NAV, which itself is a tradable signal).
- Output: cost-adjusted expected return of SPV entry vs. waiting for the IPO. Include the red flags checklist.

### D. Prediction markets
Question: what do market-implied probabilities say about timing and valuation, and can they be used as signals or hedges?
- Venues: Polymarket, Kalshi (verify what's listed for Anthropic IPO date, market cap on day 1, etc.).
- Use: implied probability of IPO by date X; implied day-1 market cap; compare with equity-market behaviour in the proxies from track B.
- Caveats: thin liquidity, resolution wording, fees/spread, favourite-longshot bias, regulatory status by jurisdiction.
- Output: a calibrated view. For example, if the market says 60% IPO before year-end, what is the expected value of a position that only pays if it happens?

### E. Strategy construction (synthesis)
- Phase-by-phase plan: what to hold *before* pricing (proxies, prediction-market positions), whether/how to seek allocation, **day-1 behaviour** (retail allocation is rare; buying the open on hype has a poor base rate, to be checked in track A), post-IPO drift, lock-up expiry short/hedge.
- Risk: position sizing (Kelly fraction of an uncertain edge), max loss per phase, liquidity, borrow availability for shorting a new listing, option availability (options typically list a few days after IPO).
- Scenarios: IPO delayed, IPO downsized, IPO prices above range, market drawdown at pricing.
- Decision rules written down *before* looking at day-1 prices.

## 5. Retrospective
*Looking back from the 2026-12-23 close.*
- **What held up:** not buying the open. ANT fell 26.5% from its open in four days.
- **What didn't:** the exit. Selling half at the first close and the rest at the offer made about +7.9% on an allocation. Holding to Dec 23 would have made 84%, and even a buyer at the open would be up 37%.
- **What I'd change:** keep a small part of a winning position with a wider stop. The base rates showed a few very large winners, and my rules gave that up.
- **Open question:** which stock is a good proxy for ANT? See the [portfolio page](portfolio.md).
