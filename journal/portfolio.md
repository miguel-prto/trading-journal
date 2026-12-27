# Portfolio

This page turns the six weekly scenarios into one book: which strategies I'd run, in which market, with which instruments and how much risk. It is a paper plan. The derivatives listed here were priced or researched, not traded.

- **Prices:** up to the 2026-12-23 close (ANT $152.91, 1.84× its $83 offer).
- **Calculations:** [notebooks/portfolio.ipynb](../notebooks/portfolio.ipynb). **Data:** [data-sources.md](data-sources.md).
- **The live trading competition is separate** and is summarised at the end.

## 1. Four strategies, four market regimes

| Regime | How I'd recognise it | Strategy | What it earns from |
|---|---|---|---|
| **Calm** | QQQ's 20-day volatility below its one-year median, no major scheduled event | **1. Correlated-stock pairs** | Two related stocks drifting apart and coming back |
| **Volatile, no clear direction** | ANT options imply less movement than ANT has been making | **2. Delta-hedged ANT straddle** | The size of the moves, not their direction |
| **Macro or sector shock** | A scenario like weeks 2–6, with a date attached | **3. ANT put spread, with scenario hedges** | A fall, with a loss fixed in advance |
| **Recovery after a shock** | ANT closes below its offer, then absorbs new supply | **3b. ANT call spread** | The rebound, with a loss fixed in advance |

A fourth strategy, **prediction-market pairs**, doesn't depend on the regime. It closed when the IPO happened (week 4).

## 2. The strategies

### Strategy 1: correlated-stock pairs (calm markets)

**Idea.** In week 1 I looked for listed stocks that move with Anthropic and found none I could use. ANT now trades, so I checked again:

| Stock | Link to Anthropic | Daily correlation | Hourly correlation | Beta (daily) |
|---|---|---|---|---|
| SPCX (SpaceX) | Compute supplier, 2026 AI IPO | **0.57** | 0.47 | 1.08 |
| AMD | Chip supplier | **0.57** | 0.48 | 0.58 |
| IGV (software ETF) | Hurt by Claude product launches in week 1 | 0.53 | 0.23 | 1.54 |
| AVGO (Broadcom) | Chip supplier | 0.51 | 0.47 | 0.72 |
| CRWV (CoreWeave) | AI cloud | 0.50 | 0.34 | 0.38 |
| SMH (chip ETF) | Sector | 0.48 | 0.34 | 0.56 |
| QQQ | Market | 0.47 | 0.32 | 1.18 |
| AMZN / GOOGL | Shareholders and suppliers | 0.35 / 0.31 | 0.13 / −0.08 | 1.07 / 0.71 |
| TRI (Thomson Reuters) | Hurt by Claude product launches | −0.26 | −0.31 | −0.69 |

**What I take from it**
- **ANT trades like an AI-hardware and new-IPO stock, not like its shareholders.** Amazon and Google are still poor substitutes, as week 1 found.
- **Two names pass week 1's 0.5 threshold for a usable proxy on daily data, SPCX and AMD, but only just.** IGV and AVGO are close behind. With 23 daily returns the margin of error is about ±0.42, so I don't treat any of them as a hedge yet.

**Trade**
- Pairs with a business link: AMD, AVGO or TSM against SMH, and AMZN or GOOGL against QQQ. ANT itself joins only after about 60 trading days.
- Enter when the gap between the two is 2.5 standard deviations from normal, exit when it closes, stop at 4.5. A lower entry gives more trades, but each one earns less relative to its costs.
- Beta-hedged, so a general market move matters little.
- **Stop trading it in a shock.** Correlations rise together and gaps can keep widening.

### Strategy 2: delta-hedged ANT straddle (volatile markets)

**Idea.** Buy a call and a put at the same strike, and trade ANT shares against them so that direction doesn't matter. It pays if ANT moves more than the options imply.

- **Implied volatility: about 77%.** Realised: 97% over the last 20 days from daily closes, 103% from hourly closes.
- **Price:** a 155 straddle expiring Jan 29 costs about **$30.00**, or 20% of the stock price. Unhedged, it breaks even at expiry below $125 or above $185. If volatility stayed at 97%, the same straddle would be worth about $37.73.
- **Rule:** buy only when implied volatility is below 0.8 times the 20-day realised figure. It's now 0.79, so it **only just qualifies**.
- **Why hedge:** without it, this is a bet on ANT ending far from $155. With it, each large move locks in a little profit: sell shares after a rise, buy after a fall.
- **How often to hedge:** when the position drifts about 30% from its target. More often costs too much in spreads; less often leaves a directional bet.
- **Main risk:** realised volatility falls as the IPO ages. At 60%, the straddle is worth about $23.41, a 22% loss.

### Strategy 3: ANT option spreads around dated events (shock and recovery)

This is the core of the weekly journal.

| Trade | When | Cost and payoff | Status |
|---|---|---|---|
| **Put spread 145/115, Jan 29** | ANT ≥ 1.3× offer, implied ≤ realised volatility, and a dated catalyst | $9.25 with slippage, maximum gain $20.75 | Only if the stacked shocks happen. Without them the expected value is slightly negative (−$0.45) |
| **Call spread 155/185, Jan 29** | ANT closes below its offer and then holds through an unlock | $9.00, maximum gain $21.00 at today's prices | Not triggered. Strikes would be reset to the price at the time |
| **Put spread 105/85, Jan 15** (week 5) | As above, without the catalyst rule | Cost $9.19 | Would have lost 98% |

**How each scenario changed the trade**

| Week | Scenario | Effect on ANT | What it added |
|---|---|---|---|
| 2 | Fed +50bp | −2.5% | A dated catalyst and a precise hedge |
| 3 | EU 50% tech tariff | −4.0% | Exit before negotiation dates, because reversals are sharp |
| 4 | NATO cut | about −0.5% | Nothing directly: a big headline isn't always a big exposure |
| 5 | Data-centre tornado | −6.6% | A lasting shock, so a longer holding period |
| 6 | Bank of Japan to 0% | −2.3% | A small average effect hiding a −10.5% tail |

### Strategy 4: prediction-market pairs (any market, closed)

- Buy "IPO before Jan 1" on Kalshi and "no IPO by Dec 31" on Polymarket when the two together cost less than the $1 they are sure to pay.
- The gap was above 1 cent on 7–10 of 32 days, so the edge is real but small. The pair paid $1 as designed when ANT listed.

## 3. Derivatives considered

| Instrument | Use | Verdict |
|---|---|---|
| ANT put spread | Bearish view with a fixed loss | **Use**, with a catalyst |
| ANT call spread | Rebound with a fixed loss | **Use** after a break below the offer |
| ANT straddle | Volatility | **Use** when options are cheap against realised moves |
| Kalshi "Fed upper bound above 4.25%" | Hedge for a +50bp hike | **Use:** $30 covered the hike loss on a $10,000 position in week 2 |
| Polymarket NO on "close above IPO price" | Hedge for an IPO allocation | Useful only before listing |
| Polymarket valuation markets | Hedge for ANT | **Avoid** after listing: they settle on a private-market price, not ANT's |
| Short TLT | Hedge for higher rates | **Rejected in week 3:** yields fall on tariff news, which cancels the hedge |
| Naked short ANT or naked short calls | Bearish view | **Never:** ANT rose 34% in five sessions |
| Yen options or futures | Bank of Japan scenario | Outside this book, and the snapback risk is the worst of all |
| Pre-IPO SPVs and forwards | Early access to Anthropic | **Rejected in week 1:** fees, lock-up and transfer risk |

## 4. Risk budget

| Position | Maximum loss, share of the book |
|---|---|
| Correlated-stock pairs, all together | 1.0% |
| ANT straddle | 0.5% |
| ANT put spread, in two halves | 1.0% |
| ANT call spread | 1.0% |
| Scenario hedges | 0.25% |
| **Total if everything lost at once** | **3.75%**, inside the 5% limit from week 1 |

- **The rest stays in cash.** The option trades can lose everything paid for them, so they are sized by premium.
- **The pairs figure is a target, not a guarantee.** A stop can be missed in an overnight gap.
- **How they combine:** in a sharp fall the put spread and straddle both gain. In a sharp rise the straddle gains while the put spread loses. The worst case for both is a quiet market, which is when the pairs should do best.
- **The common weakness** is AI sentiment: ANT, AMD, SPCX and SMH can all fall on the same day.

## 5. How I would backtest each one

| Strategy | Method | Period and frequency | Why this way |
|---|---|---|---|
| **1. Pairs** | Estimate the hedge ratio on past data only, trade the next month, then roll forward. Include spreads and commission. | 5 years of hourly closes, including 2022 and April 2025 | Rolling forward avoids choosing settings with hindsight. A calm-only sample would hide the losses in shocks. |
| **2. Straddle** | Buy at the quoted ask, hedge at each close, compare hedging bands of 10%, 30% and 50% | Hourly prices and daily option chains, for ANT and other recent IPOs (CRWV, ARM, RDDT) | Results depend on hedging cost and on implied against realised volatility. Theoretical prices would flatter it. |
| **3. Event spreads** | Event study first: the average move and its spread on similar past days. Then simulate the option payoff. | Daily closes, 8 to 96 past events per scenario | ANT has 24 days of history, so it can't be backtested directly. Similar events are the best evidence available. |
| **4. Prediction markets** | Replay hourly bid and ask quotes, with fees, requiring both sides to fill | Hourly, one month before the event | Using mid prices creates profits that can't be traded. Week 1's 3.5-cent "gap" was just the spread. |

**For all of them** I'd compare against holding cash and holding QQQ, report results separately for calm and volatile periods, and look at worst drawdown as well as return.

## 6. The trading competition (separate)

From 14 to 23 December I ran an automated book in the academy's simulator. It is documented on its own: [strategy and backtest](../competition/README.md), [results and lessons](../competition/TAKEAWAYS.md), [change log](../competition/CHANGELOG.md).

- **Result:** $1M became $8,778.28B in simulated money, with a worst drawdown of −2.99%.
- **Not a realistic return.** Nearly all of it came from the simulator pricing options at a fixed volatility while prices moved far more. I wouldn't expect that in a real market.
- **Pre-competition test by regime**, 60 days of real 5-minute prices split into calmer and more volatile halves:

| Average return per day | Calm (30 days) | Volatile (30 days) |
|---|---|---|
| Mean-reversion pairs | **+0.09%** | −0.01% |
| Delta-hedged straddles | +0.06% | **+0.50%** |
| Trend following | −0.03% | +0.03% |

This supports using pairs in calm markets and straddles in volatile ones. It's a small sample, a few days make up much of the straddle return, and the test used the simulator's fixed option volatility.

**What carried over to this book:** hedge straddles within a band rather than constantly, stop mean reversion in a shock, and drop an idea when the evidence is missing, as I did with trend following.

## 7. Independent reading for this page

- Researched hedging for straddles: why it removes direction, and how often to rebalance once trading costs are included.
- Researched Black-Scholes for option pricing, and compared it with the simulator's option prices. That showed the simulator used one fixed volatility per stock.
- Researched mean reversion in pairs: hedge ratios, entry thresholds and why it fails in a shock.
- Researched the gap between implied and realised volatility, and when buying options is worth the cost.

Reading for each scenario is in the weekly entries.

## 8. What I'd do differently

- **Test triggers for timing as well as price.** "1.3× the offer" said ANT was expensive. It then rose another 38%.
- **Give winners more room.** The week 1 rules sold half at $97 and the rest near the offer, for +7.9%. Holding to Dec 23 would have made 84%.
- **Collect option prices from the first day they trade.** Without them I couldn't check implied volatility until week 6.
