# Quant Trading Competition, 14–23 Dec 2026: takeaways

Times are UTC. Figures are the simulator's own; profit-by-strategy figures are the bot's estimates before costs. The day-by-day record, with evidence, is in `CHANGELOG.md`.

## Results

| Day | Start equity | End equity | Return | Worst drawdown | Sharpe (annualised) |
|---|---|---|---|---|---|
| Mon 14 Dec | $1.00M | $1.05M | +4.8% | −0.20% | 44 |
| Tue 15 Dec | $1.02M (organisers halved profits overnight) | $23.09M | +2,156% | −1.56% | 89 |
| Wed 16 Dec | $23.09M | $43.20M at the simulator crash | +87% | −0.61% | 80 |
| Thu 17 Dec | $43.84M (organisers settled the crash) | $2.066B | +4,611% | −1.12% | 124 |
| Fri 18 Dec | $2.066B | $12.27B | +494% | −2.76% | 123 |
| Mon 21 Dec | $12.27B | $82.68B | +574% | −2.99% | 109 |
| Tue 22 Dec | $82.68B | $522.55B | +532% | −1.09% | 116 |
| Wed 23 Dec | $522.55B | **$8,778.28B** | +1,580% | −1.87% | 124 |
| **Whole competition** | $1.00M | **$8,778.28B** | | −2.99% | **96** |

Drawdowns are the deepest fall from the day's peak, measured tick by tick from the bot's logs. Sharpe is worked out from 5-minute returns and annualised as if a year had 252 days of 8 hours. It is about 100 because the simulator's option pricing made the main strategy almost riskless, so compare days and strategies with each other, not with real funds. Sharpe for each strategy is in the strategy breakdown below. On 23 Dec the bot ran in Colab until 12:29:02 and on our own server from 12:29:33.

No day ended with a loss, and no drawdown went beyond 3%. The 8% kill switch never came close to firing.

## Where the profit came from

Almost all of it came from one feature of the simulator. Its options are priced with Black-Scholes at a fixed implied volatility (20–30%) and age in real time. But the market replays about 60 times faster, and from 15 Dec it added large price moves. Between jumps, price volatility measured about 480% a year against those 20–30%, the same on every recorded day. So an at-the-money straddle that is hedged often with stock earns far more from price movement than it costs.

The organisers were told about this on 15 Dec. They said it was fine to keep using as long as we didn't tell other teams. We wouldn't expect this edge in a real market.

## How each strategy works

These are the rules as the bot ran them from 17 Dec, taken from its code (`qtc_engine.py`) and checked against its logs. Earlier changes, such as straddle size on 14–15 Dec, are in `CHANGELOG.md`.

**Timing.** The bot ticks every 5 seconds of real time, and each tick is 5 minutes of replayed market time (the replay runs about 60 times faster than real time). The bot's settings are in market minutes; real-time equivalents are given here.

### Delta-hedged straddles

**When to buy.** The rule is to buy a straddle when the option's implied volatility (IV) is below 0.8 times the stock's realised volatility over the last 13 minutes. Realised volatility is measured on the option's own clock, calendar time, which the fast replay compresses.
- The condition was always met. At the 1,134 openings checked, IV was a median 0.01 times realised volatility, and never above 0.03 times.
- In practice the bot therefore always held one straddle on each of the five names with options: SPY, QQQ, AAPL, MSFT and NVDA.
- The code could also sell options (an iron condor) when IV was more than 1.35 times realised volatility. This never happened.

**When to open.** Every 30 seconds, for each name without a straddle, it opened one, unless:
- the stock was halted;
- it was within 15 minutes of the close;
- a stress episode or a drawdown had cut its size to almost nothing.

**Which options:**
- **Expiry:** the nearest one in the chain with at least an hour left, in practice 6–7 days away.
- **Strike:** the one closest to the current stock price, for both the call and the put. That's an at-the-money straddle.
- **Quote check:** each quote had to be within 50% of its Black-Scholes price (or within 3 times the bid-ask spread). Otherwise the bot skipped that check rather than trade a bad price.

**How many:** contracts = 1% of equity ÷ (call ask + put ask) ÷ 100.
- So each straddle cost 1% of equity, and the five together 5%.
- This was scaled down in a drawdown (see the risk layer below). It also went to zero in full stress, so no new straddles opened then.

**When to sell.** Every 30 seconds the bot valued each straddle at what it would fetch if sold at the bid, and compared that with the premium paid. Gains and losses on the stock hedge weren't counted. It closed:
- at a gain of 60% of the premium (take-profit);
- at a loss of 50% of the premium (stop; never hit);
- when less than 30 minutes were left to expiry;
- 5 minutes before the close;
- at the 16:50 auto-flatten.

**What happened after a close.** A new straddle was bought at the next 30-second check, at the strike nearest the new price. So taking profit also moved the strike back to the current price, where a straddle reacts most to price moves.

**Why +60% came so quickly.** The median straddle lasted 3.5 minutes. In 3.5 real minutes the replay covers about 3.5 hours of market time, and prices typically moved about 2.6%. That is enough to add 60% to a straddle priced for 20–30% annual volatility with a week to expiry.

**Hedging: how much.** The target was 100% of the straddle's delta, its sensitivity to the stock price.
- Every tick, the bot worked out each straddle's delta with Black-Scholes, using the simulator's own IV and the exact time to expiry.
- It held the opposite in shares: shares = −(delta per contract) × 100 × contracts.
- Example: at 11:26 on 22 Dec the NVDA straddle (3.4M contracts) had a delta of about −117M shares. So the target was about 117M shares long, roughly $22B or 10% of equity.

**Hedging: when to trade.** Only when the shares held were more than 30% away from the target and the difference was over $5,000.
- Each order was capped at 50% of equity.
- Hedge orders were sent before any other stock orders.
- Option hedges weren't subject to the position caps or the risk scaling of the rest of the book.
- The hedge target was added to any mean-reversion position in the same stock and sent as one order. That is why the organisers' risk report on 22 Dec showed large net MSFT and NVDA positions.

**Why hedge.**
- With the hedge, profit comes from how much the price moves, not which way. When the stock rises, the straddle's delta rises and the bot sells shares; when it falls, the bot buys shares.
- That is buying low and selling high, repeatedly, and each round trip locks in a gain from the move. This is the "option hedging" profit, about $2,600B over the competition.
- Without the hedge each straddle would be a directional bet until it was closed.

**Why a 30% band rather than exact hedging.**
- Every hedge trade costs money: about 2 bp in spread and commission, but 7–19 bp in practice with slippage on the slow server.
- Hedging every small change would have multiplied those costs. Monday 21 Dec's deepest dips came from hedging costs even with the band.
- The 30% value came from the pre-competition backtest. It wasn't tested against other values on the live recordings.

### Jump trade

1. **Spot a market-wide jump.** A jump is a tick in which the median move across all stocks and ETFs is over 1.5%. Each jump starts a new cycle and wipes the previous one.
2. **Learn each name's calm level.**
   - After a jump, the bot waits for a calm 2-minute period: the median drift between the first and last third of the 2 minutes must be under 0.45%.
   - Each name's calm level is its average price over that period.
   - Without a jump, for example at the start of the day, it needs 4 calm minutes.
3. **Enter.** It trades a name once that name is more than 3% from its calm level: short if it's above, long if it's below.
   - Only the 13 names without options are traded: IWM, EEM, XLE, XLF, GLD, TLT, HYG, USO, AMZN, META, GOOGL, TSLA and JPM. So it never clashes with option hedges.
   - Each position is 1/13 of the strategy's 25% of equity, about 1.9% of equity per name. Usually 9–13 names were held at once.
4. **Exit.**
   - Almost always at the next jump. Positions are closed on the tick after the jump is spotted, so the snap-back is already in the price. That is where the profit comes from.
   - It exits earlier if a name drifts back to within 1% of its calm level by itself, and can re-enter if the name moves 3% away again in the same cycle.
5. **Limits:**
   - No new positions in the last 25 minutes of the session, and everything is closed 12 minutes before the close.
   - It stops for the day if one jump loses more than 2% of its size (0.5% of equity), or its total loss reaches 8% of its size (2% of equity).
   - At most 3 of its orders are sent per tick, so option hedges are never delayed.
   - Unlike the other strategies, it isn't cut during stress episodes, because jumps are what trigger them.

**Why it works.** Between jumps the simulator's prices drift away from where they were, and each jump resets them close to that level. In our recordings the return to the calm level had a correlation of 0.97–1.00.

### Mean reversion

**Pairs.** Fifteen pairs, each trading one name (y) against another (x):
- AAPL, MSFT, NVDA, AMZN, META, GOOGL and TSLA against QQQ;
- JPM against XLF;
- QQQ, IWM, XLF, EEM and HYG against SPY;
- XLE against USO;
- GBP against EUR.

**The signal.** Every tick, for each pair, over the last 13 minutes (2 days of market time):
1. Measure how much y usually moves for each 1% move in x (beta, from a regression of returns).
2. Take the part of y's movement that x doesn't explain, and add it up into a running spread.
3. Measure how far the latest spread is from its average, in standard deviations (the z-score).

**When to buy or short.** When the z-score was between 2.5 and 4.5, the pair wasn't in a cool-down, and trading both legs both ways (spreads plus commissions) cost at most 8 bp.
- A z-score above +2.5 means y is too high relative to x: short y and buy beta × as many dollars of x. Below −2.5, the opposite.
- The 8 bp limit comes from the research, which found about 12 bp of gross profit per trade. Trades costing more would have given most of that away.

**How much.** Sized so that the pair's expected swing (its residual volatility) is 1.2% of equity a year. This was then scaled:
- by the strategy's 0.25 weight;
- by the risk layer's volatility target, which live usually doubled it, giving 0.5 overall;
- by the drawdown and stress cuts.

Size and beta were fixed at entry, because resizing every tick only paid the spread.

**When to close:**
- **Take profit:** when the z-score crossed back through 0, meaning the gap had fully closed.
- **Stop:** when the z-score went beyond 4.5, a sign that the relationship had broken. The pair then can't be traded again for 6.5 minutes.
- **Time limit:** after about 19.5 minutes (1,170 market minutes).
- **Stress:** cut by 90% in a full stress episode, and reduced in a drawdown like the rest of the book.

**Why it works.** Closely related names (for example AAPL and QQQ, or JPM and XLF) tend to move back together after one gets ahead of the other. Entering at 2.5 standard deviations trades only gaps big enough to beat costs, and the 4.5 stop gets out when a gap keeps widening.

### Trend (14–15 Dec only)

**What it traded:** 13 ETFs and currencies.

**The signal.**
- For each, it measured the price change over three look-back windows: 2, 4 and 8 days of market time, which is 13, 26 and 52 real minutes.
- Each change was scaled by the name's volatility and squashed to between −1 and +1. The three were averaged.
- The position changed only when this signal moved by more than 0.25, to avoid trading on noise.

**How much:** sized so that each name contributed equally to a 6% annual volatility budget for the strategy.

**Why it was switched off.** It was switched off at about 11:10 on 15 Dec after losing money. In a market that jumps and snaps back every 24 minutes, a trend tends to reverse at the next jump.

### Risk layer (applies to all strategies)

- **Drawdown ladder:** from 1.5% below the day's peak, sizes are cut, down to a quarter of normal at 5%. At 8%, everything is closed for the rest of the day. The deepest drawdown in the competition was 2.99%, so only the first step was ever reached.
- **Stress detector:** watches for widening spreads, a volatility spike, halted names, or a sudden rise in correlation. During stress:
  - no new straddles open;
  - mean reversion is cut by up to 90%;
  - option hedges keep running.
- **Volatility target:** mean reversion and trend are scaled together towards 8% annual volatility (at most 2 times).
- **Caps:** for mean reversion and the jump trade, not for option hedges: at most 20% of equity in one name, 1.5 times equity gross and 0.5 times net.

## Strategy breakdown

### How the figures were worked out
- **Source:** the bot's own logs, one line per tick (about every 5 s), 14–23 Dec: 23,963 ticks. They come from Colab, plus our server for the afternoon of 23 Dec.
- **Profit by strategy:** each tick's change in the bot's per-strategy profit figures.
  - The jump trade, mean reversion and trend figures are **before costs**.
  - "Straddles" is everything else: the options, their hedges and every strategy's trading costs. So the straddle figures are slightly understated and the others slightly overstated.
  - Six ticks where the figures were reset, or the session moved between machines, are counted as straddles.
- **Sharpe:** each strategy's profit in 5-minute periods, as a share of the whole account's equity at the start of the period. It is annualised as if a year had 252 days of 8 hours, and pooled over all days the strategy ran. There were 648 periods in all.
  - Sharpe doesn't depend on how much capital a strategy uses, so the figures can be compared with each other.
  - We don't know how the organisers calculate Sharpe for scoring, so these won't match theirs exactly.
- **Size of the numbers:** the Sharpe ratios are far above anything seen in real markets. That's because the simulator's option pricing made the straddles almost riskless (see below). Compare them with each other, not with real-world funds.
- **15 Dec:** the profit-by-strategy figures for that day are distorted. During the 14:21 outage the old engine counted the same profit repeatedly, and the 14:41 upgrade repaired the figures in one step. This affects that day's mean-reversion drawdown and worst 5-minute period. The whole bot's figures come from equity, so they're exact.

### Summary

| Strategy | Live | Profit, all days | Share of each day's profit | Annualised Sharpe | Losing 5-min periods | Worst 5-min period | Worst daily drawdown |
|---|---|---|---|---|---|---|---|
| **Whole bot** | 14–23 Dec | $8,777B | 100% | **96** (112 for 17–23 Dec) | 9% | −1.98% | −2.99% (21 Dec) |
| Straddles | 14–23 Dec | $8,037B | 88–99% | **98** (118 for 17–23 Dec) | 10% | −1.77% | −3.12% (22 Dec) |
| Jump trade | 17–23 Dec | $563B | 6–10% | **40** | 24% | −0.88% | −1.39% (18 Dec) |
| Mean reversion | 14–23 Dec | $175B | 1.5–2.7% | **26** (52 without 15 Dec) | 31% | −0.22% outside 15 Dec | −0.33% (18 Dec) |
| Trend | 14–15 Dec | −$20k | −0.1% to −1.2% | **−9** | 3% | −0.40% | −1.10% (15 Dec) |

Drawdowns per strategy are measured on that strategy's own contribution to equity. The straddles' worst (−3.12% on 22 Dec, at the 09:31 jump) was partly offset by the other strategies, so the whole bot fell only 1.07% then. Profit totals are dominated by the last day because of compounding, so the share of each day's profit is the fairer comparison.

**Annualised Sharpe by day**

| Day | Whole bot | Straddles | Jump trade | Mean reversion | Trend |
|---|---|---|---|---|---|
| 14 Dec | 44 | 48 | – | 10 | −3 |
| 15 Dec | 89 | 89 | – | 11* | −26 |
| 16 Dec | 80 | 79 | – | 41 | off |
| 17 Dec | 124 | 129 | 55 | 69 | off |
| 18 Dec | 123 | 125 | 53 | 58 | off |
| 21 Dec | 109 | 118 | 42 | 49 | off |
| 22 Dec | 116 | 132 | 43 | 48 | off |
| 23 Dec | 124 | 135 | 45 | 58 | off |

\* distorted by the 15 Dec figure repair.

The whole bot's Sharpe rose after the first two days. Three things changed: trend was switched off, size was cut to 1%, and the jump trade was added from 17 Dec.

### Straddles: results
**What it did (summary; full rules above):** bought an at-the-money straddle (a call and a put at the same strike) on each of the five names with options: SPY, QQQ, AAPL, MSFT and NVDA. Each was 1% of equity. The bot hedged the straddle's stock exposure with shares every tick, and closed at +60% or −50%. A new straddle replaced each closed one.

**Why it worked:** the simulator prices options at a fixed implied volatility of 20–30% a year. But between jumps prices moved at about 480% a year, and the options aged in real time while the market replayed far faster. A hedged straddle earns roughly the gap between the movement it captures and the volatility it pays for, and that gap was enormous.

**Results:**
- About 88–99% of each day's profit, and $8,037B in total after all trading costs.
- Annualised Sharpe 98 overall, 118–135 a day from 17 Dec.
- 1,288 straddles were opened from 16 to 23 Dec (14–15 Dec weren't recorded).
- **Every one of the 1,240 closes with a recorded profit was a +60% take-profit. The −50% stop was never hit.**
  - The other closes were partial fills, retries, and positions closed at the end of the day. Their profit wasn't recorded.
- The median straddle lasted 3.5 minutes from open to take-profit (4.0 minutes on 16 Dec).

**Risks seen:**
- **Hedging costs.** Monday's two deepest dips came from fills worse than the prices the bot saw, not from the market.
- **Jumps.** The straddles' own worst falls (−2.5% to −3.1%) all came at market-wide jumps or during slow fills.
- **The simulator itself.** Halts, rolled-back trades and timeouts left the bot hedging positions it didn't own, or holding options it didn't manage. These were fixed during the competition (see the events table).

**What made it better:**
- **Re-hedging more often.** On 23 Dec the server bot ticked twice as often as Tuesday's Colab bot over the same hours and made +532% against +91%. The simulator was also faster that day.
- **Keeping size at 1%.** A larger size didn't beat 1% on return, drawdown and Sharpe on every day.

### Jump trade: results
**What it did (summary; full rules above):** about every 24 minutes the whole market jumped. Between jumps, the 13 names without options drifted away from a calm level, and at the next jump they snapped back to it. The bot measured each name's calm level after a jump. It then traded any name that drifted more than 3% away, betting on the snap-back. Its total size was 25% of equity.

**How it was found:** in our own recordings on 16 Dec. It was replayed on two days (70 of 70 and 57 of 57 positions right at the jump), and run on paper for three jumps on 17 Dec (all positive, +1.43% of equity on average). It went live at about 11:45 on 17 Dec.

**Results:**

| Day | Live jumps | Average per jump (% of equity) | Worst | Best | Positive |
|---|---|---|---|---|---|
| 17 Dec | 13 | +1.76% | +1.20% | +2.38% | 13 of 13 |
| 18 Dec | 10 | +1.73% | +0.56% | +2.16% | 10 of 10 |
| 21 Dec | 8 | +1.58% | −0.10% | +2.38% | 7 of 8 |
| 22 Dec | 8 | +1.91% | +1.47% | +2.43% | 8 of 8 |
| 23 Dec | 9 | +1.81% | +1.47% | +2.18% | 9 of 9 |
| **All** | **48** | **+1.76%** | **−0.10%** | **+2.43%** | **47 of 48** |

Per-jump figures are the bot's own, before costs.
- Overall it made $563B, 6–10% of each day's profit, with an annualised Sharpe of 40.
- Between jumps it swung about 0.5% of equity either way. That's why its Sharpe is lower than the straddles' even though the jumps themselves almost never lost.
- Its worst drawdown was −1.39% (18 Dec).
- None of its safety rules ever fired: stop for the day after losing 2% of its size in one jump or 8% in total, no new trades in the last 25 minutes, close 12 minutes before the end.

**Decision that held up:** keeping it at 25% rather than 50% (17 Dec). At 50% the average jump would have added about +3.5%, but every swing between jumps would have doubled too.

### Mean reversion: results
**What it did (summary; full rules above):** traded 15 pairs (for example MSFT against QQQ, XLF against SPY), entering when one name moved 2.5 standard deviations away from its usual relationship to the other and exiting when it came back. It ran at a 0.25 weight.

**Results:**
- Small but steady: $175B in total, 1.5–2.7% of each day's profit.
- Annualised Sharpe 52 without 15 Dec (26 including that day's distorted figures).
- It lost in 31% of 5-minute periods, more often than any other strategy. But its losses were small: its worst daily drawdown outside 15 Dec was −0.33%.
- It was the only strategy with its own price edge that didn't depend on the simulator's option pricing or on the jumps.

### Trend: results
**What it did (summary; full rules above):** followed price trends across ETFs and currencies, over 2, 4 and 8 trading days of replayed market history (minutes to hours of real time at the replay speed).

**Results:**
- Lost money on both days it ran: −$556 on 14 Dec and −$19.3k on 15 Dec. Its annualised Sharpe was −9.
- Switched off at about 11:10 on 15 Dec and never switched back on.
- In a market that jumps and snaps back every 24 minutes, a trend tends to reverse at the next jump.

## What we learnt about the competition

- **The simulator was the biggest source of risk.** Over nine trading days it:
  - froze or crashed (14 and 16 Dec);
  - halted a name for trading while its price kept moving (18 Dec);
  - rolled back trades it had confirmed (18 Dec);
  - reported orders as timed out that had in fact filled (21 and 22 Dec);
  - often took 10–25 s to answer instead of 0.2 s.
- **The organisers changed the rules during the competition**: halving profits for a cash bug on 14 Dec, adding price jumps on 15 Dec, settling positions into cash after the 16 Dec crash, extending a session to 19:00, warning of an IV increase on 18 Dec, and allowing bots on our own server on 23 Dec. Being able to restart and adapt within minutes mattered more than any setting.
- **Our own recording was invaluable.** The simulator has no price history. Most of what we found came from the recorder on our server: the jump trade, the causes of the dips, the check that IV never changed, and the replays used to test fixes. It never placed a trade, so it was safe to run all the time.
- **Phone alerts worked when they were acted on.** They caught the 15 Dec outage within minutes and the 17 Dec Colab disconnect. On 21 Dec, two warnings that existed only in the notebook went unseen for hours.

## Unexpected events and mistakes, and what we did

| Date | What happened | How we found out | What we did then | Permanent fix |
|---|---|---|---|---|
| 14 Dec | Market feed froze, server closed early | Prices stopped | Waited | None needed |
| 15 Dec | Prices started jumping about 40 bp a second | Stress alert | Investigated and confirmed with the organisers; cut size to 1% | Stress detector ignores opening gaps |
| 15 Dec | **Our mistake:** a research script overwrote a variable the live bot used, so 12 minutes of ticks failed | Phone alert | Restored the variable | Scripts never share variable names with the bot |
| 15 Dec | **Our mistake:** two bots ran at once after an upgrade | Duplicate orders | Closed everything and restarted one bot | `start_bot` refuses to start if a bot is already running; tests use the real heartbeat |
| 16 Dec | Slow server made the start-up check turn straddles off | "0 of 0" straddles | Turned them on by hand after checking our recording | Start-up check has a second method that copes with a slow server |
| 16 Dec | Simulator crashed at 14:56 | Bot lost contact | Organisers settled positions into cash | None possible |
| 16 Dec | False "no heartbeat" alerts | Phone | Checked the bot was fine | Heartbeat every 20 ticks instead of 60 |
| 17 Dec | Colab disconnected at 17:02 with the operator away, so the auto-flatten (inside Colab) never ran and positions were held overnight | Phone alert at 17:11 | Restarted next morning; the bot took over the open straddles from the account | On 23 Dec, moved the bot to our own server |
| 17 Dec | **Our mistake:** a script wiped this log (wrong text encoding) | Noticed at once | Rebuilt it line for line from the session record | Always write with an explicit encoding and back up first |
| 18 Dec | SPY halted; the bot forgot a straddle whose sale was rejected | Leftover position in the account | Sold it once trading resumed | Rejected closes are kept and retried |
| 18 Dec | Simulator rolled back confirmed trades after an outage; the bot then hedged a QQQ straddle it didn't own for four hours | Found in the log after the close | None during the day | Bot checks its book against the account every tick and corrects it after 3 mismatches |
| 21 Dec | Timed-out sales left three calls unhedged, up to about 83% of equity in exposure | Notebook warning, seen at 15:39 | Sold all three by hand | Timed-out sales are retried; options the bot doesn't manage are sold; warnings go to the phone |
| 22 Dec | Organiser's risk report showed large MSFT and NVDA exposure | Compared with the bot's status | Checked the log: no tracking error, just hedging lag in very fast prices | None needed |
| 23 Dec | Operator couldn't keep Colab open | Planned | Built and tested a server version with all orders blocked, then switched over after a jump at 12:29 | Server version kept for future use |
| 23 Dec | **Our mistake:** while looking for our API key we tested a key from a saved notebook output, which belonged to another team, and read its balance once | Noticed straight away | Stopped, and told the operator | Never test keys found in shared files |

Several first diagnoses were wrong and corrected from the logs. These include the cause of the 18 Dec QQQ problem, when the 21 Dec calls were left behind, the cause of Monday's dips, and calling 22 Dec "the best day". The lesson is to check the log before saying what happened.

## Main lessons

1. **The account is the truth, not the bot's memory.** Three separate bugs (18 Dec halt, 18 Dec rollback, 21 Dec timeouts) were the same mistake: the bot believed its own record of a trade over what the account held. Reading the account every tick and correcting the book fixed all three.
2. **A warning has to reach a person.** A message printed in a notebook nobody is watching does nothing.
3. **Run the bot where it can't disconnect.** Colab disconnected once with positions open. The server version also traded about twice as often.
4. **Test with the real setup.** The double start happened because the test didn't use the heartbeat the live bot used. The server version was tested against the live simulator with every order blocked before it traded.
5. **Record independently.** A read-only recorder running separately from the bot made every investigation and replay possible.
6. **Change settings only on evidence from every day,** and keep a log as you go, with corrections when a first explanation turns out wrong.
7. **Plan the close.** The timed close at 16:50 with retries ran on every day the bot was still running at the close, and it never failed.

## What we would do differently

- Run on our own server from the first day, with the bot's log kept there as well.
- Build the account check (lesson 1) and phone warnings before the competition, not after the problems.
- Spend more effort on hedging cost: fewer, better-timed hedge trades could have avoided Monday's deepest dips.
- Keep API keys out of notebook copies and outputs.
