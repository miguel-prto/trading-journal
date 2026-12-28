# A tornado destroys 25% of US data centres: what does it cost Anthropic?

**Date:** 2026-12-01
**Related to:** Week 5. The scenario stacks on the hike, EU tariff and NATO cut; all four are hypothetical.

## 1. Baseline, Nov 24 → Dec 1 (real data)

| | Nov 24 | Nov 25 | Nov 27 | Nov 30 | **Dec 1** |
|---|---|---|---|---|---|
| ANT close | $81.91 | $82.79 (low **$73.85**) | $91.88 | $106.45 (+15.9%) | **$110.76** |
| vs $83 offer | −1.3% | −0.3% | +10.7% | +28.3% | **+33.4%** |
| Market cap (outstanding) | $1.08T | $1.09T | $1.21T | $1.41T | $1.46T |

- **Drivers reported for the rally:**
  - a broad AI/tech rebound;
  - **MSCI inclusion** (confirmed for the Nov 30 close, effective Dec 1), i.e. forced index buying;
  - revenue forecasts.
- **Realised vol since listing: about 137% annualised** (7 daily returns).
- **Fed (Kalshi, Dec 1):** December +25bp 93.5%, >+25bp 4.5%. The 10y jumped to 5.06% on Dec 1.

**What this did to the week 4 plan**
- The "wait until after the Dec 15 unlock" rule **missed the rally**. Deferring the call spread cost about +35% of upside, which was exactly the risk listed under "what would prove this wrong".
- ANT is now at **1.33× the offer**, so the week 2 **bearish trigger** (≥ 1.3× offer) is met on price.

## 2. Exposure: where Anthropic's compute sits

From pre-cutoff reporting:
- **AWS Project Rainier**, Anthropic's main Trainium cluster (about 500k Trainium2 chips, scaling to 1M), spans **Indiana (New Carlisle, an $11B campus), Mississippi and Pennsylvania**.
- **Anthropic + Fluidstack ($50B):** sites in **Texas and New York**, coming online through 2026.
- **Google Cloud:** up to 1M TPUs by 2026, in Google's own data centres. Sites not verified.
- Plus Microsoft/Azure, SpaceX's AI compute and neoclouds (Nscale, Lambda) for Nvidia capacity.

Indiana, Mississippi and Texas are tornado-prone. Northern Virginia, the largest US hub, is not. **Anthropic's share of lost compute (c) could be above the 25% industry average.** Scenarios: c = 15%, 30%, 45%.

## 3. Compute-economics model

| Assumption | Value |
|---|---|
| Training/R&D share of Anthropic's compute | 45% (assumption) |
| Response | **Protect serving (revenue), cut training** |
| Rebuild time (buildings, power, chips) | 12–24 months, linear |
| Industry compute price increase | +10% to +15% (Thailand-floods-style supply shock) |
| Valuation channel | **Delay cost** = 1 − (1 + r)^(−months/12), r = 10.5%, plus permanent market-share loss to rivals with intact capacity |

| Scenario | Training lost | Roadmap/growth delay | Delay cost | Share loss | Net revenue effect | **Valuation shock** |
|---|---|---|---|---|---|---|
| c = 15%, 12m | 33% | 2 months | −1.7% | 0% | +$4.1B | **−1.5%** |
| c = 15%, 18m | 33% | 3 | −2.5% | 1% | +$6.1B | −3.3% |
| c = 30%, 12m | 67% | 4 | −3.3% | 1% | +$6.1B | −4.1% |
| **c = 30%, 18m** | 67% | 6 | −4.9% | 2% | +$9.1B | **−6.6%** |
| c = 30%, 24m | 67% | 8 | −6.4% | 3% | +$8.1B | −9.2% |
| c = 45%, 18m | 100% | 9 | −7.2% | 4% | +$9.1B | −10.9% |
| c = 45%, 24m | 100% | 12 | −9.5% | 6% | +$8.1B | **−15.2%** |

**Key insights**
1. **Revenue survives; the roadmap doesn't.** Up to a 45% loss, Anthropic can keep serving customers by halting training. The cost is a **delay** to the next models and to the compute-limited growth path. Run-rate revenue rose +$10B in October alone as capacity came online.
2. **For a long-duration company, a disaster is mostly a delay cost:** roughly r × the months of delay. An 18-month rebuild at 30% loss is about −5% from the delay alone.
3. **The biggest uncertainty is relative, not absolute.** If rivals' fleets survive (e.g. Google's own data centres outside tornado country), they take customers and the share-loss term dominates. If everyone is hit, higher prices offset volume, and the net revenue effect above (+$4–9B) is optimistic in that sense.
4. **The asset losses fall on others:** AWS, Microsoft, Google, the neoclouds, data-centre REITs and insurers. Anthropic's own PP&E was $1.19B at Jun 30. Take-or-pay commitments for capacity that no longer exists likely fall under force majeure, which may *reduce* near-term cash outflows (not modelled).

## 4. Analogues

| Event | Window | Finding |
|---|---|---|
| Thailand floods (2011, HDD supply) | Oct 7 – Dec 30 | **STX +55%, WDC +15%**: the less-damaged supplier gained most from scarcity pricing |
| Tohoku earthquake (2011) | 1 week | QQQ −2.9%, AAPL −4.6%: supply-chain fear, recovered within months |
| Texas Winter Storm Uri (2021) | 1 week | QQQ −1.6%, NXPI −1.4% (Austin fabs offline) |
| Taiwan earthquake (2024) | 3 days | TSM +0.8%, NVDA −1.6%: capacity restored fast |
| CrowdStrike outage (2024) | 1 day | **CRWD −11%** (the party at fault), MSFT −0.7% |
| AWS us-east-1 outage (2025) | 1 day | AMZN +1.6%: outages without damage are ignored |

**Lesson:** markets reprice physical supply shocks as **winners vs losers within an industry** (whoever keeps capacity gains pricing power), not as a uniform sell-off. Unlike tariff headlines, **physical damage doesn't reverse on a headline.** Recovery runs on the rebuild schedule.

## Caveats

- The compute footprint comes from public reporting. Shares by site are unknown, and Google's TPU sites weren't verified.
- The training share, price response and share-loss values are assumptions; the table shows sensitivity, not a forecast.
- The analogues are much smaller than losing a quarter of US compute.

## Sources

- ANT prices: yfinance (`data/ant_prices_2026-12-01.csv`). Fed: `data/kalshi_fed_expectations_2026-12-01.csv`.
- Rally: [Motley Fool, 30-11-2026](https://fool.com/investing/2026/11/30/why-anthropic-stock-is-up-today); [InsiderFinance](https://www.insiderfinance.io/news/anthropic-shares-close-up-15-9-at-106-45); [Bloomberg Gov](https://news.bgov.com/capital-markets/anthropic-shares-jump-after-volatile-first-week-since-ipo-1).
- Compute footprint:
  - [Amazon, Project Rainier](https://www.aboutamazon.com/news/aws/aws-project-rainier-ai-trainium-chips-compute-cluster); [SiliconANGLE, 29-10-2025](https://siliconangle.com/2025/10/29/aws-opens-11b-project-rainier-data-center-campus-built-anthropic/); [Semafor](https://www.semafor.com/article/10/29/2025/aws-massive-multi-state-ai-data-center-is-powering-anthropics-claude); [Epoch AI](https://epoch.ai/data/ai-data-centers/directory/anthropic-amazon-new-carlisle)
  - [Anthropic, $50B US infrastructure](https://www.anthropic.com/news/anthropic-invests-50-billion-in-american-ai-infrastructure); [TechRepublic](https://www.techrepublic.com/article/news-anthropic-50b-ai-data-centers-texas-new-york/)
