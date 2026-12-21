# How do markets react to tariff shocks?

**Date:** 2026-11-18
**Related to:** Week 3
**Question:** What happens to US tech, recent IPOs, Europe and yields on tariff escalation days, especially when a **foreign** government retaliates against the US? And what happens when tensions ease?

## Method

- 13 event days, 2018–2025, in four groups. Closing returns on the event day, or the next trading day for after-hours or weekend announcements. Also a 2-day QQQ return, the 10y yield change (FRED) and EUR/USD.
- **Event dates are from memory of widely reported episodes.** The price data acts as a check: every event shows a clear move except the two "US–EU" days, which is itself the finding.
- Notebook: [week-03_eu-tech-tariff.ipynb](../notebooks/week-03_eu-tech-tariff.ipynb), section 2.

## Results (average event-day return)

| Type (n) | SPY | QQQ | SMH | IGV | IPO ETF | AAPL | NVDA | VGK | 10y |
|---|---|---|---|---|---|---|---|---|---|
| **Foreign retaliation against the US** (3) | −3.7% | **−4.3%** | −5.4% | −3.8% | **−4.8%** | −5.9% | −6.3% | −3.4% | **−7bp** |
| US-initiated (4) | −1.9% | −2.0% | −3.5% | −1.6% | −2.3% | −3.7% | −4.0% | −1.0% | −9bp |
| US–EU threats (2) | −0.3% | −0.3% | −1.1% | +0.4% | +0.1% | −2.1% | −0.8% | −0.1% | −1.5bp |
| **De-escalation** (4) | +4.0% | **+4.7%** | +7.0% | +4.2% | +4.8% | +6.1% | +7.3% | +1.8% | +2.5bp |

- **Foreign retaliation events:**
  - China, 13 May 2019: QQQ −3.5%.
  - China, 23 Aug 2019: −3.2%.
  - China 34% on all US goods, 4 Apr 2025: −6.2%. This one is contaminated by the follow-through from "Liberation Day".
- **De-escalation events:**
  - 90-day pause, 9 Apr 2025: QQQ **+12.0%**.
  - Geneva truce, 12 May 2025: +4.1%.
  - EU threat delayed, 27 May 2025: +2.4%.
  - US–EU deal, 28 Jul 2025: +0.3%, already priced.

## Takeaways

1. **Retaliation against the US is the expensive kind of shock.** High-growth tech and recent IPOs fall 4–5% on the day, more than when the US itself escalates. It reads as the start of a spiral.
2. **US–EU threats in 2025 were largely ignored** (−0.3%). Markets had learned that announcements were often negotiating positions. An EU-initiated 50% tariff on US tech would be unprecedented, so I put its reaction **between the two: −2% to −6% for high-growth tech, central −4%.**
3. **Yields fall on escalation days** (−7 to −9bp on the 10y). Trade shocks are growth-negative for the US, so they **partly offset** the week 2 hike: with a 16–22-year duration, −7bp is worth about +1.1% to +1.5% of Anthropic's valuation. That offset is already inside the event-day returns.
4. **De-escalation rallies are large and fast** (+4.7% average, +12% at the extreme). Being short into a tariff headline risks being caught by the reversal.
5. **Europe falls too** (VGK −3.4% on retaliation days). A long-Europe/short-US hedge doesn't work; both legs go down.

## Additional evidence: IPO windows close

After "Liberation Day", **Klarna and StubHub paused their IPOs** (reported 4 Apr 2025), having been due to start roadshows the following week. Both cited market turmoil, and both listed later. The tariff shock hit the *window*, not their fundamentals.

## Caveats

- 13 events, mostly US–China. There's no precedent for an EU tariff aimed at US tech.
- The 2025 episodes overlap (Liberation Day → retaliation → pause within a week).
- Event dates were set from memory and checked only by the size of the price moves.

## Sources

- Prices: yfinance. Rates and FX: FRED (DGS10, DEXUSEU).
- IPO pauses: [Bloomberg, 04-04-2025](https://www.bloomberg.com/news/articles/2025-04-04/klarna-stubhub-pause-ipo-plans-after-trump-tariffs-roil-markets); [Fortune, 05-04-2025](https://fortune.com/2025/04/05/klarna-stubhub-initial-public-offering-new-york-stock-exchange-ipo-liberation-day-tariffs-doordash/); [Bloomberg, 08-04-2025](https://www.bloomberg.com/news/articles/2025-04-08/covid-level-fear-grips-silicon-valley-after-tariff-turmoil-delays-ipos).
