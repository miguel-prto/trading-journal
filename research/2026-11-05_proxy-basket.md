# Proxy basket — what listed stocks move with Anthropic?

**Date:** 2026-11-05 (compiled 2026-11-26; all data truncated at 2026-11-03)
**Related to:** Week 1, track B
**Question:** Before the IPO, can a listed stock express or hedge a view on Anthropic's valuation? Which names, and with what hedge ratio?

## Universe

| Ticker | Link to Anthropic (from the S-1 and press before 3 Nov) |
|---|---|
| AMZN | Investor, stake capped at 12% (non-voting Class N); AWS/Trainium supplier, ≥$110B commitment |
| GOOGL | Investor (notes plus an option to buy $10B at the IPO price); TPU supplier ($114.5B); **competitor** |
| MSFT | $5B investor; Azure supplier (≥$44.9B) |
| NVDA, AMD, AVGO, TSM | Chip and foundry supply chain (AMD >$20B; NVDA via neoclouds) |
| SPCX | Compute supplier at about $3.1B/month |
| CRWV, ORCL | Neocloud and AI-cloud peers |
| CBRS | 2026 AI IPO peer |
| IGV, TRI | Software ETF and Thomson Reuters, as the **disruption** read-through (Claude Cowork legal plugin) |
| SMH, QQQ | Semis factor and market |

**Data:** yfinance, Jun 2025 to 3 Nov 2026. The code is in [notebooks/week-01_ipo.ipynb](../notebooks/week-01_ipo.ipynb), section B, using [src/proxies.py](../src/proxies.py) and [src/prediction_markets.py](../src/prediction_markets.py).

## 1. Event study: Anthropic news days

- **Method:** QQQ market model estimated over 120 trading days, ending 10 days before each event. CAR is the cumulative abnormal return over days [0, +1]. `*` marks |t| > 2 against that stock's own residual volatility.
- **Events, all dated from sources published before 3 Nov:**
  - 3 Feb: the Claude Cowork plugins set off a software sell-off.
  - 12 Feb: Series G at $380B.
  - 27 Feb: Pentagon "supply chain risk" designation.
  - 11 May: secondary transfers declared void.
  - 28 May: Series H at $965B.
  - 26 Oct: public S-1.
  - 2 Nov: S-1/A with Q3 results.

| CAR % | Cowork 02-03 | Ser. G 02-12 | Pentagon 02-27 | Transfers 05-11 | Ser. H 05-28 | S-1 10-26 | S-1/A 11-02 |
|---|---|---|---|---|---|---|---|
| AMZN | +0.2 | −0.2 | +0.7 | −2.1 | −1.7 | +0.7 | +4.8 |
| GOOGL | −0.4 | −0.5 | −0.7 | −3.0 | −3.7 | −1.2 | +0.6 |
| MSFT | +0.2 | +0.6 | −0.2 | −0.9 | +8.6* | 0.0 | −0.2 |
| NVDA | −1.3 | −0.9 | −0.8 | +3.5 | −2.3 | +0.6 | +2.0 |
| AVGO | −0.7 | −1.5 | −0.6 | −1.6 | +3.8 | +3.3 | +3.5 |
| AMD | −12.5* | +0.6 | −2.3 | −0.7 | +0.6 | +0.7 | −2.4 |
| CRWV | +1.1 | +5.9 | −19.8* | −3.8 | +1.7 | +5.3 | +1.3 |
| CBRS | – | – | – | – | – | +4.0 | −7.5 |
| **IGV** | **−2.7\*** | +1.7 | +1.0 | −0.7 | +8.4* | −0.6 | −1.4 |
| **TRI** | **−12.9\*** | −1.5 | +0.9 | −5.0 | +5.4 | −4.5 | −7.5 |

**Reading it honestly**
- **The only clean, Anthropic-attributable effect is negative, and it runs through *disruption*.** On the Cowork launch, TRI fell 12.9% (t > 2) and IGV fell 2.7% (t > 2). Press at the time attributed the move directly to the legal plugin.
- **Holders don't react to Anthropic funding or IPO news.** AMZN and GOOGL stay within ±2% (not significant) on the Series G, the Series H and the S-1. The one larger AMZN move (+4.8% on 2 Nov) has no clear Anthropic link.
- **Several large significant moves are probably confounded by company-specific news** I haven't attributed: AMD on 3 Feb (earnings season), CRWV on 27 Feb, and MSFT/ORCL/IGV around 28 May.
  - Single-day CARs are fragile. Before using any of these, check each against the company's own news calendar.
- **CBRS fell 7.5% on the S-1/A day,** but that coincides with its own soft outlook (2 Nov). It isn't clean evidence of an Anthropic read-through.

## 2. A market-implied "Anthropic price" from prediction markets

- **The index:** Polymarket's day-1 closing market cap brackets, from the higher-strikes event (9 brackets from $1.25T to $3T or more), sampled daily at about 4pm ET. I normalised the bracket prices and took the bracket-midpoint mean. Data: `data/pm_mcap_brackets_history_2026-11-03.csv`.
- **Path:** $2.04T on 2 Jun, a **peak of $2.27T on 27 Aug**, then **$1.81T on 3 Nov (−20% from the peak)**. Most of the decline came after the public S-1 and the Q3 amendment.
- **Correlation of daily log changes with each stock's residual return** (60-day market model, n = 107 trading days, 2 standard errors ≈ ±0.19):
  - Same day: **every name falls between −0.08 and +0.15.** None is significant. The highest is AVGO at +0.15, then GOOGL at +0.13.
  - Stock moves one day before the index: SPCX +0.29, but n is only 39 (2 SE ≈ 0.32), so it isn't significant either.
- **Conclusion:** no listed proxy tracks the market's view of Anthropic's valuation day to day. The prediction-market index is noisy and thin, but the lack of correlation is consistent with the event study.

## 3. Look-through: how much Anthropic is inside each holder?

These are value-of-stake / holder market-cap figures at the market-implied IPO valuation of about $1.67T. **Stake sizes are assumptions.** The S-1/A ownership table covers voting stock only, and strategic holders own non-voting Class N; the only disclosed bound is Amazon's 12% cap.

| | Market cap 3 Nov | Assumed stake | Anthropic as % of holder |
|---|---|---|---|
| AMZN | $2.71T | 8–12% | **4.9–7.4%** |
| GOOGL | $3.44T | 8–14% | **3.9–6.8%** |
| MSFT | $3.86T | 0.3–1% | 0.1–0.4% |
| NVDA | $4.99T | 0.5–1.5% | 0.2–0.5% |

- A 10% move in Anthropic's valuation moves AMZN or GOOGL by about 0.4–0.7% through the stake. That is well inside their normal daily volatility (about 1.5–2%).
- **To hedge $1 of Anthropic with AMZN, you would need about $14–20 of AMZN.** That position would be dominated by Amazon's own risk. Holders are **not usable** as Anthropic proxies or hedges.

## Conclusions

1. **There's no good listed long proxy for Anthropic before the IPO.** Holders carry too little look-through, and suppliers react to AI capex in general, not to Anthropic.
2. **The best listed exposure to "Anthropic product strength" is short disruption** (TRI and info-services, IGV). That bets on what Anthropic ships, not on its valuation.
3. **For hedging a post-IPO ANT position:**
   - The market and AI-factor component can be hedged with QQQ or SMH (beta to be estimated once ANT trades).
   - The idiosyncratic part can only be hedged with **ANT options** (once listed) or **prediction-market brackets** (first-day market cap, and the "valuation hit" markets).
4. **Sentiment signal:** the market-implied valuation fell 20% from its August peak to 3 Nov, while CBRS fell to about half its offer price. Going into the roadshow, the market was marking Anthropic **down**, not up.

## Caveats

- Seven events and single-day CARs. Most significant results probably reflect confounding news. **To do:** check each starred cell against company news.
- The prediction-market index depends on bracket-midpoint assumptions and on thin markets, so it is a sentiment gauge, not a price.
- The look-through stake ranges are assumptions to replace if a source before 3 Nov gives actual holdings.
- yfinance downloads fail intermittently. `load_prices` now retries missing tickers.

## Sources

- Event dates:
  - [deeplearning.ai, *The Batch*: Cowork plugins and the SaaS sell-off](https://www.deeplearning.ai/the-batch/claude-cowork-plugins-trigger-a-saas-stock-selloff-but-partnerships-lead-to-slight-rebound)
  - [Bloomberg Opinion, 04-02-2026](https://www.bloomberg.com/opinion/articles/2026-02-04/wall-street-s-doom-mongering-on-software-is-bizarre)
  - [Anthropic: Series G](https://www.anthropic.com/news/anthropic-raises-30-billion-series-g-funding-380-billion-post-money-valuation); [Crunchbase News](https://news.crunchbase.com/ai/anthropic-raises-30b-second-largest-deal-all-time/)
  - [Axios, 27-02-2026: Pentagon designation](https://axios.com/2026/02/27/ai-trump-supply-chain-anthropic-pentagon-blacklist); [NPR, 06-03-2026](https://www.npr.org/2026/03/06/g-s1-112713/pentagon-labels-ai-company-anthropic-a-supply-chain-risk)
  - The Series H, S-1 and S-1/A dates are in the [IPO status note](2026-11-03_ipo-status-and-s1.md)
- Holder terms: the [CNBC S-1 live blog, 26-10-2026](https://www.cnbc.com/2026/10/26/anthropic-ipo-live-updates-ai-s-1-filing.html), and the S-1/A ownership table on EDGAR (accession 0001628280-26-068676).
