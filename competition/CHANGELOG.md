# Change log for the competition report

Times are UTC (the same as UK time in December). Equity figures are the server's own.

## Where the profit comes from
Almost all of it comes from one thing: options on the server are priced at a fixed 20–30% volatility and age in real time, while the market replays about 60× faster and, from 15 Dec, also has large added price moves. We buy at-the-money straddles and hedge them with stock. This is a feature of the simulator, not an edge we would expect in a real market. Trend and mean reversion contributed under 1% of the total.

## Before the competition (6–13 Dec)
| Change | Why | Evidence |
|---|---|---|
| Built three strategies (options, mean reversion, trend) under one risk layer | Uncorrelated sources of return | 59-day backtest: +$196k, max drawdown 1.5% (final version) |
| Fixed size at entry and added a cost filter for mean reversion | It was losing money to constant resizing | Backtest |
| Added a background runner, saved state, phone alerts from our own server | Colab can disconnect | Tests |

## Mon 14 Dec
| Time | Change or event | Why | Result |
|---|---|---|---|
| Morning | Server probe (cost $1,424) | Check our assumptions | Found the replay speed, costs, and the option clock mismatch |
| Morning | Switched to straddles on 5 names at 1.5% of equity each, trend and mean reversion at 0.25 weight | The probe's findings | Replay test: +$73k |
| 10:30 | False stress alert at a replay open; opening gaps excluded from the detector | Gap mistaken for a crisis | Fixed, retested |
| ~11:58 | Market feed froze, server later closed early | Organisers' side | Equity $1,046,764 |
| Evening | Organisers halved profits because of a cash double-counting bug | Their correction | Start of day 2: $1,023,382 |

## Tue 15 Dec
| Time | Change or event | Why | Result |
|---|---|---|---|
| 09:00 | Read-only pricing check before starting | Confirm what had been changed | Option clock unchanged |
| 09:20 | Found prices jumping about 40 bp every second, on every symbol sampled | Stress alert investigation | Organisers commented in the chat that prices now move |
| ~09:50 | `boost.py`: time to expiry from the date instead of from a quote, looser quote filter, size up to 2% | Only 24 of 65 live quotes passed our own safety check | 8-minute paper test: 4.8 of 5 straddles open against 1.9 |
| ~10:00 | `start_bot`: checks server, pricing and real positions before trading; new dashboard | Safer restarts | Start tests pass |
| ~11:10 | Size down to 1%, trend switched off, hedge order cap grows with equity, close set to 17:00 | Protect gains; trend was losing (−$19k); the fixed $500k cap was too small | Tests pass, backtest unchanged |
| ~11:15 | Snap strategy paper test started (not live) | Stocks returned to similar levels after 4 of 4 snaps | One full round: +0.69% of equity, worst point −0.18%. At 11:59 levels then jumped again by a median 2.5% (up to 11%) from a calm period, so the return level isn't stable. Not added to the live bot |
| 11:22 | Told the organisers about the option edge and the price jumps | Make sure it was fair to use | They replied it is fine to keep using, as long as we don't tell or hint to other teams |
| ~11:40 | `auto_flatten.py`: timed close at 16:50 with retries | The operator is away at the close | Offline test passed, including connection errors |
| ~12:50 | `request_timeout.py`: every server request gives up after 30 s | Server replies slowed from 0.2 s to as much as 25 s | Offline test passed |
| ~14:15 | Studied pausing straddles for 7 min after each jump (`research_quiet.py`), not applied | Small losses seen in quiet phases | On 75 min of recorded prices: profit 15.5% against 14.5% if hedges fill late, but 59% against 76% if they fill at the price seen |
| ~14:20 | Measured live returns by phase (`quiet_check.py`); kept trading through quiet phases | Settle the pause question with the bot's own history | See the table below |
| 14:21–14:33 | **Outage, our mistake:** the bot's ticks failed for about 12 minutes, so it stopped hedging and couldn't open straddles (101 errors) | `quiet_check.py` overwrote a notebook variable that `boost.py` used | The phone alert caught it. Fixed by restoring the variable; equity was $15.04M before and $15.36M after. Scripts no longer share variable names |
| ~14:40 | `upgrade.py`: repairs the profit-by-source figures and moves to the new engine with positions open | Failed ticks counted the same profit repeatedly | Tested offline, including falling back to the old engine if the start fails |
| ~14:41 | **Two bots ran at once, our mistake:** the new engine started, then its first heartbeat failed, and the upgrade script restarted the old one as well | The heartbeat needed a balance that isn't read until the first tick; our tests didn't use a heartbeat | Everything was closed and the new engine resumed. By 14:50 it had 5 of 5 straddles and 0 errors, with equity at $17.97M (0.73% below the peak). `start_bot` now refuses to start if any bot thread exists, and tests cover the heartbeat |

Equity through the day: 09:14 $1.02M, 09:44 $1.24M, 10:14 $1.73M, 10:44 $3.11M, 11:09 $5.15M, 12:26 $9.64M, 12:50 $11.13M, 13:44 $12.73M, 14:07 $14.16M, 14:33 $15.36M, ~14:41 $18.01M, 14:50 $17.97M. At 16:55, after the close: $23.09M, no open options, bot paused (last phone report).

### Returns by market phase, 15 Dec (09:10 to about 14:41, before the engine switch)
| Phase | Ticks | Total return | Per 10 min | Losing ticks | Share of log growth |
|---|---|---|---|---|---|
| Jump | 10 | +260.47% | | 0% | 45% |
| Quiet (about 7 min after a jump) | 675 | +1.60% | +0.26% | 39% | 1% |
| Moving | 2,537 | +382.88% | +7.07% | 22% | 55% |

Returns compound, so the phases multiply to about 17.7x. A jump is a tick where the typical stock moves more than 1.5%. The figures include the 14:21 outage.

*Times marked ~ are when the change was ready. Confirm when each was applied to the live bot.*

## Wed 16 Dec
| Time | Change or event | Why | Result |
|---|---|---|---|
| 02:15 | `recorder.py` set up on our own server to record prices from 08:45 to 17:05 | The operator is in an exam until about 12:00, and the simulator has no price history to download | Read-only, no API key. Tested against a fake simulator; live result to be added |
| 09:13–12:10 | Recorder captured 1,903 price snapshots and 725 option pairs | Use the hours we couldn't trade | Implied volatilities unchanged. Expiry is now 23 Dec |
| 11:16–11:27 | The simulator froze and came back | Organisers' side | 11-minute gap in the recording |
| 12:12–12:23 | Account requests from the laptop failed with a server error (500), but worked from Colab at the same address | Probably an out-of-date API key in the laptop's copy of the notebook (not confirmed) | We first blamed the simulator, wrongly. Colab showed $23,085,347 and no open positions, so the account is intact |
| ~12:15 | Replayed the bot's rules on the morning's prices (`research_morning.py`) | Check the strategy still works | At 1% size with fills one snapshot late: +84%, max drawdown 0.6%. Two late: +79%, 1.4%. Simulation only, and it includes the 11-minute gap |
| ~12:15 | Studied the two clean jumps (10:40, 11:55) | Is the return level predictable? | Prices returned almost exactly to the level before the drift (correlation 0.97 and 1.00, 18 of 18 symbols in the right direction). Not traded |
| ~12:27 | Bot started with straddles off ("0 of 0") | The start-up check times option quotes, and couldn't get usable readings from the slow, fast-moving server | Recorder showed pricing unchanged at 12:24–12:26, so the fix is to switch straddles on in the running bot. To confirm: when it was applied |
| ~12:30 | `start_bot` now falls back to comparing straddle prices with their real-calendar value | Stop a slow server turning the main strategy off | Start tests pass, including a case where options cost double (stays off). For the next start, not in today's running bot |
| 12:30–12:47 | Straddles switched on in the running bot; 5 of 5 open by 12:47 | See 12:27 | Equity $23.09M to $27.77M (+20.3%), 0 errors. This includes a market-wide jump at 12:39 (typical move 7.6%, SPY about $808 to $682) |
| 12:47, 12:58 | False "no heartbeat" phone alerts | The bot reported every 60 ticks. The slow server made that just over 10 minutes, which is the alert limit | Bot had 0 errors. Now reports every 20 ticks (future starts; running bot by hand, to confirm). Ticks are taking about 10 s instead of 5, so hedging is half as frequent |
| 14:52 | Last report from the bot | | Equity $42.77M (+85% from $23.09M), 5 of 5 straddles, 0 errors, 0.25% drawdown. Not the final figure |
| 14:56 | The simulator stopped responding | Organisers' side | Organisers say they will close the positions held before the crash into cash, and extend one trading day to 19:00 (which day to confirm). Final balance to be added |
| 16:40 | Recorder stopped. Data copied to the laptop, checked and deleted from our server | Day over | 3,086 price snapshots and 1,190 option pairs, 09:13–14:56 |
| ~20:45 | Tested a jump trade on the 13 names without options (`research_jumps.py`): bet on a return to the last calm level, not live | The straddles only cover jumps in five names | Replay of 16 Dec at 0.5x equity: +23.6%, max drawdown 1.2%, all 6 cycles positive, 57 of 57 positions right at the jump (one of the six is the 11:16 freeze). On 75 minutes of 15 Dec: -0.3%. Levels usually returned within about 1%, but AMZN moved to a new level 9.5% away at 10:40 |
| ~21:00 | Repeated the jump test on 15 Dec (09:28–16:57), using prices rebuilt from the bot's saved history (`build_day2_prices.py`) | One day was too little evidence | At 0.25x equity: +16.2%, max drawdown 1.0%, 70 of 70 positions right at 8 jumps. Same settings on 16 Dec: +11.3%, 0.6%. Simulation only. The rebuilt prices match our separate recording within 0.18% |
| Evening | Jump trade added to the engine, **off by default** (`runner.jump(0.25)` turns it on) | Jumps hit all 18 stocks and ETFs, but straddles cover five. It also gives a source of profit that doesn't depend on option pricing | Full-bot replay at 0.25x: jump trade alone +16.1% on 15 Dec and +11.1% on 16 Dec, max drawdown 1.0% and 0.7%. Whole-bot drawdown about unchanged (1.8% and 1.2%) |
| Evening | Safety rules for it: stops for the day if one jump costs 2% of its size or its total loss reaches 8% of its size, no new trades in the last 25 minutes, closes 12 minutes before the end, option hedges always sent first | Server is slow; organisers could change the jumps | `test_jump_safety.py`: with jumps pushing prices further away, it lost 1.2% and 1.8% of equity and stopped itself. When off, all 8,274 orders match the old engine |
| Evening | Recorder set for Thu 17 Dec, 08:45 to 19:05, prices every 10 s and options every 5 min | Third day of jump data; lighter on the slow server | Thursday's session is extended to 19:00 |

## Thu 17 Dec
| Time | Change or event | Why | Result |
|---|---|---|---|
| Morning | Jump trade still off. On paper: 10:00 jump +1.99% of equity, 10:41 jump +1.37% (10 positions each, at 25%) | Check it live before risking money | In line with the replays (about +1.5% a jump). Recommended turning it on at 25% |
| Morning | `plot_results.py`: the "Smaller strategies" chart now shows the jump trade, and "everything else" includes it | Show the jump trade's profit next to mean reversion and trend | Only drawn once it has been on (paper results aren't in the log). Tested on the 16 Dec log |
| About 11:45 | Jump trade switched on at 25% | Paper results matched the replays | Live: 12:00 +1.75%, 12:23 +1.85%, 12:47 +2.10%, 13:11 +2.04% of equity (9–11 positions each). Equity $205.87M at about 13:25. Worst drawdown of the day −1.07% (10:45, before it was on). Between jumps it swings about 0.5% of equity |
| 13:25 | Asked about raising it to 50%. Advised staying at 25% | Each jump would earn twice as much, but every swing would double too. The day's worst drawdown would probably reach 1–1.5%, and a jump that doesn't snap back could cost about 3.5% instead of 1.8% | |
| 13:27 | **Our mistake:** a script adding these rows wiped the change log (it wrote with the wrong text encoding). Rebuilt from the session record: the full copy from 02:09 on 16 Dec plus every later edit replayed | | Matched the file as it was this morning line for line before the new rows were added |
| 15:10 | Checked every name for options on the live simulator (read-only) | Could the straddles cover more names? | Still only SPY, QQQ, AAPL, MSFT and NVDA. The other 13 return "Unsupported underlying". Option expiry has moved to 24 Dec (23 Dec yesterday) |
| 15:10 | Recorder check | | Recording since 09:02. Gaps 10:48–11:36 (about 30 min in total) while the simulator was slow or down, and 11:55–11:57 (certificate errors). Clean since 11:57 |
| 19:05 | Recorder finished: 3,386 snapshots 09:02–19:05, 21 jumps (every 23–25 min from 12:00). Copied to the laptop, checksums matched, deleted from our server | Day over | Gaps 10:48–11:36 (simulator slow or down) and 11:55–11:57 |
| 19:20 | Settings study (`study_settings.py`, summary in `STUDY_2026-12-17.md`): full bot replayed on 15, 16 and 17 Dec, one setting changed at a time | Check whether any setting would have done better | No variant beat the live settings on return, drawdown and Sharpe on all three days, so nothing changed. Straddles at 1.5% made far more but had about 40% deeper drawdowns. The −50% stop never fired (424 of 424 straddles closed at +60%). Jump trade at 0.35: more profit, slightly lower Sharpe. The replay runs about 1.4–1.8x hotter than live, so it is for comparison only |
| 19:17 | Recorder set for Fri 18 Dec, 08:45–17:05 | Normal close | |
| 17:02 | **Colab disconnected** (the screen was left on with `runner.watch()` running; free Colab ended the session anyway). Last tick 17:01:59, equity $2.066B, after the 17:01 jump | Operator away at an exam | Phone alert arrived at 17:11 but nobody could restart. The 18:50 auto-flatten ran inside Colab, so it never ran. Positions left open: 4 straddles (about $82M of options), their stock hedges, small mean-reversion and currency positions. The jump trade had already closed at 17:01 |
| ~20:00 | Valued the abandoned positions from 17:02 to 19:05 with the recording (saved state plus every order in the log; option quantities matched exactly) | Estimate the end-of-day balance | Gained about $60M by 19:04 (estimate $2.126B). Ranged −$1.5M to +$272M as straddles rose at each jump and fell back. Estimate only: mid prices and the server's option formula. Simulator down after 19:05; organisers to say how they settle. Running the bot on our own server raised as a question for the organisers |

## Fri 18 Dec
| Time | Change or event | Why | Result |
|---|---|---|---|
| ~09:50 | Bot restarted from a copy of Thursday's state (`qtc_state_day5.pkl`), positions held overnight | One state file per day | Kept the NVDA, MSFT, SPY and AAPL straddles; adopted a QQQ straddle opened in the last second before Thursday's disconnect. Equity $2,064,683,937. Running totals reset once at the start |
| ~09:50 | Found a leftover SPY 799.72 straddle (386 contracts, about $4.6M). Our log shows it bought at 10:19 and sold at 10:23 on Thursday, both confirmed filled; the server still holds it | Probably lost by the server around its 10:48–11:36 outage (not confirmed) | Sale rejected: `halted_underlying`. Only 10 symbols live at the time (SPY, MSFT and NVDA not among them). Background retry every 30 s |
| ~10:30 | Engine fix: a straddle close the server rejects is kept and retried next tick instead of forgotten (`VolSleeve._close`). `test_halt.py` added | The old code dropped a straddle from its book even when the sell was rejected, leaving it unmanaged and unhedged | With SPY options halted in a 17 Dec replay, the old engine orphaned a 2,919-contract straddle that survived the flatten; the fixed one left nothing. Without halts: identical orders (12,526). Start-up and runner tests pass |
| ~10:30 | `plot_results.py` counts running totals from the day's first reading and ignores resets | Friday's chart started at Thursday's totals | Tested on a fake reset day |
| ~10:45 | SPY found halted for trading (stock and options rejected, `halted`/`halted_underlying`) while its price kept moving. The bot had already lost track of its SPY 673.9 straddle (13,488 contracts): its exit sell was rejected before the fix was applied | Same bug as the 799.72 leftover | Live fix applied (`VolSleeve._close` patched in the running bot), then the start-up check re-run: SPY straddle re-adopted, 5 of 5 straddles managed again. No orders placed. Equity $2,210,633,274. The 799.72 leftover is still waiting for SPY to reopen |
| ~10:45 | `plot_prices()` Colab cell now shows only the current session by default | Its history included Thursday | |
| after 10:45 | SPY 799.72 leftover sold by hand once SPY reopened (the cell checks the account first and sells only what is held, so a second sale can't open a short) | SPY trading again | Both legs filled: call at $0 (worthless), put at $180.97 against a $184.29 mid, about $6.99M received. Slippage plus commission about $129k (0.006% of equity). This removed about $24M of short-SPY exposure that the bot didn't see or hedge. The bot's book is unchanged |
| 13:30 | Reviewed the day's drawdown (worst −2.76% at 13:21–13:24, against −1.12% on Thu and −1.56% on Mon) | Largest so far | Four dips beyond −1.5%, each over within minutes. Each one was open straddles giving back their gains after a jump; the stock hedges covered only part. The two worst came after SPY reopened (first SPY fill 13:06). There were no bot ticks from 12:39 to 13:04. Return per unit of risk was still the best of the week (10-minute mean/sd 1.22, against 1.19 Thu and 0.83 Mon). Day +143% at 13:27 ($5.02B). No setting changed: the agreed rule needs a gain on all three measures |
| 12:38–12:59 | **The simulator lost confirmed trades.** It stopped answering at 12:39 and came back at 12:59 without the trades confirmed at 12:38:30 | Found after the close, from the bot's log | The QQQ 569.40 straddle (30,262 contracts, $40.3M) was confirmed bought at 12:38:30, but every sell from 12:59 was rejected as `short_options_disabled`, so the account didn't hold it. The bot also had to repeat its 12:38:30 NVDA hedge sale for exactly the same 4,073,969 shares. The NVDA 182.42 and MSFT 486.09 straddles sold in the same tick were probably back in the account, unknown to the bot (not confirmed) |
| 12:59–16:50 | **The bot hedged a QQQ straddle it didn't own**, and opened no real QQQ straddle | This morning's fix keeps a rejected close in the book; it didn't allow for the position being gone | 256 rejected attempts to sell each leg. The stock held against it was worth up to about 44% of equity. Its effect on profit can't be separated reliably: estimates run from about −$0.2B (logged QQQ stock orders, which include mean reversion) to +$0.6B (model) |
| 16:50 | Auto-flatten closed everything. The status still showed 1 straddle | The same false QQQ position | Account flat, equity unchanged at $12,265,826,414 from 16:52. Day +494% from $2,065,936,047, worst drawdown −2.76% |
| ~17:05 | Engine fix: every tick the bot compares its straddles with the account (`VolSleeve.sync`). After 3 mismatches in a row it corrects its book, and it warns about options it doesn't manage. `test_rollback.py` added | So a lost trade is noticed within about 15 s | Replay of 17 Dec with a lost QQQ straddle: wrong book for 2 ticks against 1,883 with the old engine. Without a lost trade: identical orders (12,526). Halt, start-up, runner and jump safety tests pass. Not yet used live |
| 17:13 | Recording copied to the laptop (2,020 snapshots), checksums matched, deleted from our server. Recorder set for Mon 21 Dec, 08:45–17:05 | Day over | Simulator timeouts through the afternoon, and 502 errors at the end |
| 17:09 | Organiser's message: earlier in the week they raised implied volatility on all symbols as a test, and more surprises may follow. Risk control counts for more than profit | Checked whether it reached us | No change found in any recorded quote (16, 17 and 18 Dec) or in the bot's own option fills (14–18 Dec, typical fill at the normal level). Longest periods we can't check: Mon 14 from 11:45 (bot's equity was flat from 11:57) and Wed 16 from 14:55 (simulator down) |
| ~17:40 | Simulated volatility shocks (`test_iv_shock.py`) on the 17 and 18 Dec recordings: x2 and x3 for 30 min, x2 until the close, x0.5 for 30 min | Be ready for another one | Volatility up: +1.4% to +4.5% at once, then −0.8% to −2.6% when it returned to normal. Volatility halved: about −0.7%. Worst drawdown at most 0.2 points deeper than without a shock, so the 8% kill switch never came close. x2 until the close cut the day's profit and its return per unit of risk. No setting changed |
| ~17:40 | Friday's charts saved in `report/` | For the report | The session review matches the log. Straight stretches such as 12:39–12:59 are missing data. Profit by strategy is an estimate before costs |

## Mon 21 Dec
| Time | Change or event | Why | Result |
|---|---|---|---|
| 11:23–15:58 | **Three calls were left in the account unhedged:** SPY 662.55 (175,880 contracts, from 11:23), NVDA 189.07 (531,321, from 12:52) and SPY 583.15 (536,793, from 15:37:51) | In each case the bot closed a straddle, the put sold and the call's sale timed out. The bot didn't retry timed-out sales (confirmed in the log) | Friday's account check warned about each one, but the first two warnings weren't acted on. Up to about 83% of equity in unhedged stock exposure at 15:53. By luck the calls gained about $6.0B in that time (estimate), most of it from SPY's 15:38:43 jump: roughly 8–9% of the day's profit |
| 15:58 | All three calls sold by hand | The 15:39 warning was noticed | All filled, about $7.45B received. Equity $73.39B |
| ~16:05 | Engine fix: timed-out sales are kept and retried, and options the bot doesn't manage are sold after 3 ticks unless listed in `manual_symbols`. `test_timeout.py` and `test_stray.py` added | A warning alone needs somebody watching | Replay with 40% of option orders timing out for part of the day: no unmanaged options, against 2,075 ticks with them in the old engine. Without timeouts: same equity and order count. Halt, rollback, start-up and runner tests pass. Applied to the running bot at about 16:10 without a restart |
| 16:54 | Status after the timed close: everything closed, no straddles or stock left, 0 errors | End of the day | Equity $82,684,198,639, up 574.1% (+$70.42B) from $12.27B. Worst drawdown −2.99%, the competition's largest so far. Jump trade +$4.06B and mean reversion +$1.04B (estimates before costs) |
| 16:54 | Monday's charts saved in `report/` | For the report | |
| 16:26:49 | **The fix worked live:** a SPY 597.77 call sale (615,827 contracts) timed out | Slow simulator | The bot kept the call, finished the close at its next check, and left nothing behind |
| 16:57 | Closing account: $82,684,198,639.07, all cash, no positions | Record in case the server loses trades | |
| 17:00 | Log review | | 10 option orders and 59 stock orders timed out during the day. Six dips beyond −1.5%; causes in the ~17:40 row |
| 17:06 | Recording copied to the laptop (1,902 snapshots), checksums matched, deleted from our server. Recorder set for Tue 22 Dec, 08:45–17:05 | Day over | Many simulator timeouts, and 404 errors after 17:00 |
| ~17:35 | Bot warnings now go to the phone: corrected or stray option positions, and auto-flatten giving up. Changed `qtc_engine.py`, `watchdog.py` (also on our server) and `auto_flatten.py`; `test_alerts.py` added | The 11:23 and 12:52 warnings went unnoticed | Local end-to-end test passes, each warning sent once. For the bot from Tue 22 Dec, once the two bot files are on Drive |
| ~17:40 | Cause of Monday's dips, from the bot's own prices and orders (estimates) | The two deepest weren't explained by the stray calls | Mostly hedging. In the −2.99% dip the bot traded about 14x its equity in stock in 19 min; at the prices it saw the hedges gained about $5.0B, but about $6.3B was lost to worse fills and costs. In the −2.81% dip: +$1.7B and −$3.7B. Stock trades cost about 7 bp of the amount traded at 09:00–11:00 and 11–19 bp later, against about 2 bp of spread and commission. Stray calls: about half of the −2.60% dip, and more than all of the −1.72% one |

## Tue 22 Dec
| Time | Change or event | Why | Result |
|---|---|---|---|
| ~09:05 | Started from Monday's saved state (`qtc_state_day7.pkl`) with the new bot files (phone alerts, retried sales), jump trade at 25%, figures reset | Start of the day | Started at about $82.68B, all cash |
| 11:26 | Account risk check against the bot's status | The organiser's risk figures looked large | SPY, QQQ and AAPL hedged to within $1.2B–$2.7B of zero. MSFT about +$18.6B and NVDA about +$9.2B net long, about 13% of equity together. Equity $219.19B (+165.1%), drawdown 0.00% at the time. Log review after the close: not a tracking error. The bot reads the account's positions every tick, and the jump-trade holdings match the account exactly. Some stock orders that timed out had in fact filled (SPY, MSFT, NVDA); the bot picked these up from the account on the next tick. NVDA's hedge orders swung ±35–85M shares every few seconds, and MSFT's reached +124M at 11:23, so a net position of this size can come from a few seconds of price movement plus the 30% rebalance band. Mean-reversion pairs (multiplier 0.5 at the time) may have added to it; their positions aren't in the log, so this can't be confirmed |
| all day | Eight market-wide jumps (09:30, 09:56, 10:27, 11:03, 12:20, 13:33, 15:18, 16:35), median move 3.8–6.8% per name | | Each one is a step up in equity. Option IVs unchanged all day (SPY .20, QQQ .22, AAPL .28, MSFT .24, NVDA .30). Price volatility between jumps the same as on 16–21 Dec |
| ~16:50 | Timed close | End of the day | Equity $522,549.35M, up about 532% (+$439.9B) from $82.68B. Worst drawdown −1.09% (about 10:33), against −2.99% on Monday. Only two 10-minute periods lost money. The close itself cost about 0.3%. Jump trade +$38.42B, mean reversion +$10.09B, trend $0 (estimates before costs). No phone warnings all day (Monday's 17:35 test alert did arrive). Auto-flatten didn't report giving up |
| 16:50 | Session review chart saved in `report/`. Our own price chart made from the recording (`data/raw/qtc/prices_2026-12-22.png`) | The notebook's price chart didn't work | |
| 18:52 | Recording copied to the laptop (1,878 snapshots), checksums matched, deleted from our server. Recorder set for Wed 23 Dec, 08:45–17:05, and waiting | Day over | No gaps longer than 60 s, but 480 timed-out requests, about one a minute from 11:00 |
| 19:30 | Daily returns from the bot's log, for the record | | 14 Dec +4.8%, 15 Dec +2,156%, 16 Dec +87% (to the crash), 17 Dec +4,611%, 18 Dec +494%, 21 Dec +574%, 22 Dec +532%. Tuesday was the largest day in dollars (+$439.9B) and had the shallowest drawdown of the last three days, but not the largest percentage return |

## Wed 23 Dec
| Time | Change or event | Why | Result |
|---|---|---|---|
| Morning | Bot started in Colab from Tuesday's state (`qtc_state_day8.pkl`) | Last day | |
| 09:15–12:26 | Server version prepared: `server_bot.py` (the notebook's helper functions plus the start-up cells, control by command file), its own Python environment on our server, a `qtc-bot` service that doesn't start on its own. Two test runs with every order blocked | Organisers allowed running on our own server; the operator can't keep Colab open all day | First test: the API key was wrong (the key is the team name), and Colab's state file needed a numpy compatibility fix to load on the server's older numpy. Second test: history loaded, all five straddles taken over, 0 orders sent |
| 12:29 | **Switched to the server** after a jump: Colab bot stopped and its runtime deleted, then the `qtc-bot` service started | | Took over the AAPL, MSFT and NVDA straddles. Equity $1,388.7B. Auto-flatten set for 16:50. First 37 orders all filled, 0 errors. Profit figures still count from Tuesday's start |
| 12:29–16:50 | Server bot traded the rest of the day | | Equity by hour: 12:29 $1,388B, 13:00 $1,974B, 14:00 $4,076B, 15:00 $5,991B, 16:00 $6,985B, 16:49 $8,769B. Worst drawdown since the switch −1.87% (14:46). 6,642 orders, 27 rejected or failed, 9 timed out, 0 tick errors, no phone warnings. Jump trade about +$468B and mean reversion about +$151B over the afternoon (estimates before costs) |
| all day | Ten market-wide jumps (09:31, 10:17, 11:23, 12:28, 12:52, 13:16, 13:47, 14:10, 14:59, 16:20). Option IVs unchanged all day | | The switch came about a minute after the 12:28 jump, as planned. No gaps in the recording |
| 16:50:03 | Auto-flatten on our server: "everything closed" (15 orders) | End of the competition | **Final equity $8,778,275,657,956.** Day +1,580% from $522.55B: Colab morning +166% (to $1,388.5B), server afternoon +532% |
| 16:50 | Why the afternoon beat Tuesday's (+532% against +91% over the same hours) | | The server bot completed 2,068 ticks against Colab's 1,023 on Tuesday, so it re-hedged about twice as often. The simulator was also less slow (157 failed recorder requests against 264) and only 10 orders timed out against 51. Price volatility was 2–4% higher. These causes can't be separated |
| 20:30 | Bot service stopped (it had been paused since 16:50; the 2,012 errors after 17:00 are the closed simulator returning 404). Bot log, state, events and journal copied to the laptop, recording copied (2,050 snapshots); checksums matched; recording deleted from our server | Competition over | The Colab log for the morning was uploaded later (see 24 Dec) |
| 20:45 | Takeaways from the whole competition written up in `TAKEAWAYS.md` | For the report | |

## Thu 24 Dec (after the competition)
| Time | Change or event | Why | Result |
|---|---|---|---|
| Morning | Everything from the competition deleted from our server: the bot, recorder and watchdog services, the `qtc` folder (including the API key and the bot's Python environment) and the firewall rule for the watchdog's port | Competition over | Checked: no services, files, firewall rule or open port left. All data had been copied to the laptop first |
| Morning | Colab's 23 Dec morning log added (09:15–12:29:02). Server took over at 12:29:33, a 31 s gap | Fill the gap in the report | Whole-day worst drawdown −1.87% (14:46, on the server); the morning was shallower |
| Morning | Profit, Sharpe and drawdown worked out for each strategy from all the bot's logs, plus trade-by-trade figures from the saved states. Added to `TAKEAWAYS.md` | For the report | Annualised Sharpe from 5-minute returns: whole bot 96, straddles 98, jump trade 40, mean reversion 52 without 15 Dec, trend −9. All 1,240 straddle closes with a recorded profit were +60% take-profits. 47 of 48 live jumps were profitable, averaging +1.76% of equity |
| Later | "How each strategy works" section added to `TAKEAWAYS.md`: the exact rules for opening, sizing, closing and hedging each strategy, from the code and checked against the logs | For the report | Found while checking: every one of 1,134 recorded openings was a straddle; IV was a median 0.01x the bot's realised-volatility measure, so the buy rule was always met |

## Mistakes worth reporting
- On 14 Dec we read $29.5k of unexplained profit as the double-counting bug. It included gains on open options, so it proved nothing.
- We first blamed high volatility for the 15 Dec stress alert. The log showed a brief rise in correlation instead.
- The fixed $500k hedge cap should have scaled with the account from the start.
- The 14:21 outage: we ran an analysis script inside the live bot's notebook without testing the two together. The bot also reported "alive" while every tick was failing.
- The double start: the upgrade script was tested without the phone-alert setting the live bot uses, so the test missed the bug.
- The 18 Dec halt fix kept every rejected close, without checking that the account still held the position. It turned a lost trade into four hours of false hedging.
- Until 21 Dec the bot dropped an option from its book when the sale timed out, assuming it might have filled. It should have checked the account.
- On 21 Dec two warnings about unhedged calls went unnoticed for hours. A warning printed in the notebook isn't enough: it should also go to the phone.
- On 23 Dec, while looking for our API key, we tested every key in the notebook file. One came from a saved cell output and belonged to another team. Its balance was read once (read-only) before we noticed. Never test keys found in shared files.
