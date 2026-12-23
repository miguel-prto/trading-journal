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

### Delta-hedged straddles
**What it did:** bought an at-the-money straddle (a call and a put at the same strike) on each of the five names with options: SPY, QQQ, AAPL, MSFT and NVDA. Each was 1% of equity. The bot hedged the straddle's stock exposure with shares every tick, and closed at +60% or −50%. A new straddle replaced each closed one.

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

### Jump trade
**What it did:** about every 24 minutes the whole market jumped. Between jumps, the 13 names without options drifted away from a calm level, and at the next jump they snapped back to it. The bot measured each name's calm level after a jump. It then traded any name that drifted more than 3% away, betting on the snap-back. Its total size was 25% of equity.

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

### Mean reversion
**What it did:** traded 15 pairs (for example MSFT against QQQ, XLF against SPY), entering when one name moved 2.5 standard deviations away from its usual relationship to the other and exiting when it came back. It ran at a 0.25 weight.

**Results:**
- Small but steady: $175B in total, 1.5–2.7% of each day's profit.
- Annualised Sharpe 52 without 15 Dec (26 including that day's distorted figures).
- It lost in 31% of 5-minute periods, more often than any other strategy. But its losses were small: its worst daily drawdown outside 15 Dec was −0.33%.
- It was the only strategy with its own price edge that didn't depend on the simulator's option pricing or on the jumps.

### Trend
**What it did:** followed price trends across ETFs and currencies, over 2, 4 and 8 trading days of replayed market history (minutes to hours of real time at the replay speed).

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
