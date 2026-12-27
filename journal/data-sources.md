# Data sources

What each strategy used, how often it was sampled and over what period. Every weekly entry uses only information that was public at its stated cutoff.

## ANT (Anthropic)

| Data | Type | Frequency | Period | Used for |
|---|---|---|---|---|
| **IPO filing:** S-1 (Oct 26) and amendments (Nov 2, 10 and 17), from SEC EDGAR | Financials, commitments, risk factors, share classes | Per filing, with quarterly financials | FY2023 to Q3 2026 | Valuation, compute exposure, foreign revenue share |
| **Final prospectus:** 424B4 (Nov 18) | Offer price, share count, unlock dates | Once | – | The $83 reference price and the unlock calendar |
| **ANT daily prices** (open, high, low, close, volume) | Quantitative | **Daily** | Nov 19 to Dec 23, 24 days | Weeks 4–6: triggers, realised volatility, scenario prices |
| **ANT and 16 related stocks, closing price of each hour** | Quantitative | **Hourly** | Nov 19 to Dec 23, 162 bars | [Portfolio](portfolio.md): correlations and realised volatility |
| **ANT option trades** | Last price, strike, expiry, time of trade | Single trades, matched to ANT's price in the same minute | Dec 23, 88 contracts, 15 used for implied volatility | Week 6: implied volatility and spread prices |
| **19 comparable IPOs** (Facebook to SpaceX) | Offer price and prices since listing | Daily | 2012 to Nov 3, 2026 | Week 1: base rates for the first day, unlocks and six months |

**Why both hourly and daily prices for ANT.** With 24 trading days there are only 23 daily returns, too few for a reliable correlation. Hourly closes give 161. They are noisier, so the portfolio page shows both.

## Prediction markets

| Data | Frequency | Period | Used for |
|---|---|---|---|
| Kalshi IPO-date contracts: bid, ask, volume, open interest | **Hourly** | Oct 1 to Nov 3 | Week 1: cross-venue pairs |
| Same contracts, longer history | Daily | Apr 2 to Nov 3 | Week 1 |
| Polymarket valuation, date and first-day contracts | Daily, about 4pm New York | Jun 2 to Nov 3 | Week 1: implied valuation |
| Polymarket and Kalshi snapshots | Weekly | Nov 3, 10, 17 and 24 | Weeks 1–4: baseline before each scenario |
| Kalshi Fed and Bank of Japan odds | Snapshots | Nov 10, 17, 24, Dec 1 and 23 | Weeks 2–6: how much of a move was already expected |

## Markets and macro

| Data | Source | Frequency | Period | Used for |
|---|---|---|---|---|
| Related stocks and ETFs | Yahoo Finance | Daily | Jun 2025 to Nov 3, 2026 | Week 1: proxy basket |
| US Treasury yields, real yields, Fed target rate | FRED | Daily | 2014 to Nov 24, 2026 | Weeks 2–4 |
| ETFs on 96 Fed announcement days | Yahoo Finance | Daily | 2015 to Oct 2026 | Week 2 |
| ETFs and EUR/USD on 13 tariff days | Yahoo Finance, FRED | Daily | 2018 to 2025 | Week 3 |
| US tech and European defence on 8 security shocks | Yahoo Finance | Daily | 2018 to 2026 | Week 4 |
| Supply-shock comparisons, such as the 2011 Thailand floods | Yahoo Finance | Daily | From 2011 | Week 5 |
| Japanese yields, USD/JPY, Nikkei, SoftBank, VIX | Japan Ministry of Finance, FRED, Yahoo Finance | Daily | 1998 to Dec 23, 2026 | Week 6 |

## Qualitative

- **Filings:** risk factors, voting control, lock-up terms and compute contracts.
- **News and official statements:** what drove each move, and what was expected beforehand. Links are in each research note.
- **Used for** choosing past events, setting scenario ranges and ruling trades out. Scenario probabilities are my judgment, not measurements.

## Preparing the data

- **Cutoffs:** prices after the entry's cutoff are excluded, to avoid hindsight.
- **Stock splits:** pre-September Anthropic share prices are divided by 10.
- **Share counts:** valuations state whether they use outstanding or fully diluted shares. Mixing the two caused an error in week 1, corrected on Nov 6.
- **Holidays:** Japanese and US series are matched on dates both markets traded.
- **ANT's first hours:** the hourly feed showed the $83 offer price before trading opened on Nov 19. Those bars are removed.
- **Options:** only strikes within 75–135% of ANT's price and January 15–29 expiries are used for implied volatility.

## Known limits

- ANT has 24 days of history, so its volatility, beta and correlations are all rough.
- Option data is from actual trades on one day, not a full list of bid and ask quotes.
- Yahoo Finance data is unofficial and occasionally has gaps.
