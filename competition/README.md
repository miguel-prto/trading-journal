# Quant Trading Competition (14–23 Dec 2026)

Career26 live simulation: $1M account. Scored on **total PnL, max drawdown and Sharpe**. The market is a replay of real minute data across 23 symbols, with options. The brief warns of disruptions: wider spreads, IV jumps, liquidity gaps and halts.

## What we know about the simulator (from the notebook's saved outputs)

- **Universe:** SPY, QQQ, IWM, EEM, XLE, XLF, GLD, TLT, HYG, USO; AAPL, MSFT, NVDA, AMZN, META, GOOGL, TSLA, JPM; EURUSD=X, GBPUSD=X, JPY=X; VIXX (index), VIXX_F1.
- **API:** `/tape` returns bid/ask/mid/volume/adv for every symbol. There is **no price-history endpoint** among the helpers, so the engine records its own bars.
- **Options:** chains seen on SPY, AAPL, MSFT and NVDA. One expiry, the next day. Strikes sit at about 0.80–1.20× spot. Pricing is Black-Scholes with **one flat IV per underlying** (SPY 0.20, MSFT 0.24, AAPL 0.28, NVDA 0.30), whatever realised vol is doing.
- **Option quotes can be inconsistent within a chain:** some calls are priced above lower-strike calls, which breaks put-call parity. Most likely each quote is priced off a different spot.
- **Spreads** are about 2 bp on ETFs and FX and about 1% on VIXX.

## Strategy: three uncorrelated sleeves under one risk layer

| Sleeve | Idea | When it pays | Default weight |
|---|---|---|---|
| **vol** | Sell defined-risk iron condors when quoted IV is more than 1.35× realised vol. Buy delta-hedged ATM straddles when IV is below 0.8× realised. Runs on SPY, AAPL, MSFT and NVDA. | IV and realised vol diverge, which they do all the time here because IV is fixed | 1.0 |
| **mr** | Beta-hedged residual mean reversion on 15 pairs (stocks vs QQQ or XLF, ETF vs ETF, GBP vs EUR). Enter at \|z\| > 2.5, exit at 0, stop at 4.5. Size and hedge are fixed at entry. Skips entries when the round-trip spread exceeds 8 bp. | Choppy, range-bound tape | 1.0 |
| **trend** | Vol-scaled time-series momentum on ETFs and FX over 2/4/8-day lookbacks, with hysteresis. | Persistent moves and crashes. Mainly a diversifier: it shorts into sustained selloffs | 0.5 |

**Risk layer** ([qtc_engine.py](qtc_engine.py), `Engine`):
- **Book-level vol target:** 8% annualised, from realised covariance.
- **Caps:** 1.5× equity gross, 0.5× net, 20% per name.
- **Drawdown brakes:** de-risking starts at 1.5% drawdown and reaches 0.25× size at 5%. At 8% the engine flattens everything and sits out one day.
- **Stress detector:** fires on median spread versus its baseline, a short-versus-long realised-vol jump in SPY, a VIXX z-score, or the fraction of halted symbols. It cuts mean reversion and short vol hard and trend only lightly. A condor is closed when the vol sleeve's multiplier falls below 0.3.
- **Risk-multiplier hysteresis:** cuts apply at −20%, increases only at +25%. Continuous multipliers were churning the book, and removing them doubled mean reversion's result.
- **Execution guards:**
  - No new risk when a spread is above 12 bp; risk can still be reduced up to 80 bp.
  - A symbol counts as halted if its quote is invalid or missing, or its mid stays frozen while SPY moves.
  - A symbol is blacklisted for a while after an order reject.
  - Large changes are sliced across ticks.
  - Risk-reducing orders go first.
- **Options safety:** every leg is checked against Black-Scholes before trading (`option_quote_tol`). Time to expiry is inferred from the ATM price, because the simulator's clock isn't exposed. Condor wings are bought before the shorts are sold. Everything is closed 30 minutes before expiry.
- **State persistence:** the recorded history and the option book are pickled every 5 ticks, so a Colab disconnect doesn't cost the warm-up.

## Backtest (60 days of real 5-minute bars, 11 Sep – 4 Dec 2026; `python backtest.py`)

The replay broker ([replay.py](replay.py)) serves real prices with per-symbol spreads and $0.005/share commission. It generates option chains the way the simulator appears to: flat IV, a moneyness grid around the day's open, next-day expiry.

| Scenario | PnL | Max DD | Sharpe (daily) |
|---|---|---|---|
| Base (all sleeves) | +$198.5k | −1.5% | 8.0 |
| Trend only | +$0.3k | −2.0% | 0.1 |
| Mean reversion only | +$22.3k | −2.4% | 1.6 |
| Vol only | +$181.7k | −0.5% | 7.1 |
| First half / second half | +$23.8k / +$171.7k | −1.5% / −1.2% | 3.7 / 12.8 |
| Injected stress (6× spreads, halts, IV +15 vol pts, −4% gap, +3% gap) | +$297.3k | −1.4% | 6.0 |
| Spreads ×3 for the whole period | +$145.9k | −1.5% | 5.9 |
| Bootstrapped returns, two seeds (no timing edge) † | +$121.4k / +$243.0k | −1.3% / −1.6% | 5.4 / 4.9 |
| 1-minute bars, live config (7 days) † | +$13.7k | −1.3% | 4.1 |

These figures come from a rerun with the final code. Rows marked † are from the earlier version and were not rerun.

**How to read this:**
- **Vol is the engine.** Its edge exists because the simulator holds IV fixed whatever realised vol does. That makes the edge structural to this simulator, not something fitted to the data, which is why it survives bootstrapping.
- **The size is model-dependent.** The second half's +$172k comes mostly from NVDA straddles across a large overnight gap. My replay prices options in trading time, as if no variance happens overnight, while the underlying still gaps. If the live simulator does it differently, returns will be much smaller.
- **Expect the first-half numbers, not the totals:** about 1.7% a month with drawdown under 2%.
- **Mean reversion** has a small real edge: about +9 bp per trade after spreads, measured in [research_mr.py](research_mr.py).
- **Trend** has no edge in this sample. It was kept at half weight as crash insurance, then switched off on the live server.

**By market regime.** Average return per day, one sleeve at a time, with days split at the median SPY intraday volatility ([backtest_daily_returns.csv](backtest_daily_returns.csv), [notebook](../notebooks/portfolio.ipynb)):

| Sleeve | Calm (30 days) | Volatile (30 days) |
|---|---|---|
| Mean reversion | +0.09% | −0.01% |
| Vol | +0.06% | +0.50% |
| Trend | −0.03% | +0.03% |

The split uses the same day's volatility, so it describes the past and is not a trading signal.

## Running it

Follow [COLAB_CELLS.md](COLAB_CELLS.md): connect Drive, `start_bot(...)`, `runner.watch()`. Every start checks the server, the option pricing and the account's real positions before trading.

### Live settings and what the server does (measured 14–15 Dec)

| Finding | Setting (`CONFIG_LIVE`) |
|---|---|
| The replay runs at about 60×, while options age in real time, so straddles are very cheap | `option_time_basis="calendar"`, straddles on SPY, QQQ, AAPL, MSFT, NVDA |
| From 15 Dec, prices also jump about 40 bp every second, so a quote and the spot price rarely match | `expiry_clock="exact"` (time to expiry from the date, not from a quote), `option_quote_tol=0.5` |
| Larger straddles need larger hedges | `max_order_frac=0.5` (single-order cap grows with equity) |
| The simulation closes at 17:00 UK time | `session_close_et="12:00"`; options are closed 5 minutes earlier |
| Trend loses: drifts snap back at each replay open | Trend weight 0 |
| Gains are large, so protect them | `vol_premium_frac=0.01` (about 5% of equity across five names) |
| Shorting works, multiplier is 100, commission is 1 bp per fill, limit orders don't rest | Defaults |

In an 8-minute paper test on the live feed, the exact clock and looser tolerance kept 4.8 of 5 straddles open on average, against 1.9 before.

## Daily routine during the competition

The engine runs by itself, but it still needs a person watching it. Colab drops idle runtimes, and the organisers will inject shocks on purpose.

- **About every 30–60 minutes:** run `runner.status()`. If it says `NOT RUNNING`, or the last tick is more than a few minutes old, run `runner.start()`. After a full disconnect, repeat the start steps in [COLAB_CELLS.md](COLAB_CELLS.md).
- **After each shock:** stress episodes are logged to `qtc_events.jsonl`. Each record holds the trigger (spreads, vol, VIX, halts), the equity change and the PnL by sleeve during the episode. That's the record to learn from.
- **End of day:** check the bot closed its options, and keep a copy of the log and state files from Drive. Re-weight a sleeve only if it lost money across several episodes, not after one.

### Event playbook

| Injected event | What the engine does automatically | Manual action to consider |
|---|---|---|
| Spreads widen | Stress score rises. Mean reversion and short vol cut. No new risk above 12 bp. Pairs gated at 8 bp round trip. | None. Don't fight it. |
| Vol spike or gap | A fast-vol spike blocks new condor sales. Open condors close on stress or stop. Trend cuts only slightly. | If IV is unchanged while prices whip around, `set_weight("vol", 1.5)`: realised above fixed IV favours long straddles. |
| IV jump (options richer) | Higher IV/RV leads to more condor selling, but only once the stress score has eased. | None. |
| Halt or suspension | A symbol frozen or missing counts as halted: no orders. The halted fraction feeds the stress score. | Check `status()` for stuck positions in it. |
| Drawdown | De-risking starts at −1.5%. At −8% the engine flattens and sits out a day. | Leave it. Sharpe and drawdown are scored, so this is the point. |

### The opening rush (and whether other teams move prices)

`probe_day1.py` ends with a price-impact test: a ~$200k SPY buy and a sell, timed against the price noise beforehand. If our own order moves the mid, other teams' orders do too. If `volume` jumps by our size, it is a live gauge of competitor flow.

- **If there is impact:** opening-rush buying will push the popular names (SPY, NVDA, TSLA, AAPL) away from what nobody trades (FX, TLT, HYG, the other sector ETFs). Those relative dislocations are what the pairs sleeve fades. It needs a day of history first, because early z-scores tested worse. So on day one the realistic plays are:
  1. Let the options sleeve work. Fixed IV plus extra chaos favours it.
  2. If a single name visibly overshoots on flow, a small, hand-placed fade of that name against its index, flagged in `manual_symbols`.
- **If there is no impact:** the price is pure replay, the "rush" is noise, and there is nothing to front-run.
- **Either way, don't chase the open.** Real markets are also most volatile in the first minutes, and that volatility fades. Testing showed buying straddles on opening-minute vol loses (that's why `vol_fast_mode` = "block", not "max").
- Start the engine a few minutes before the open, so it has warmed up its history when trading begins.

## Files

- [qtc_engine.py](qtc_engine.py): engine, sleeves, risk layer and live loop. This is what runs in Colab.
- [CHANGELOG.md](CHANGELOG.md): dated log of every change, for the report.
- [snap_strategy.py](snap_strategy.py): experimental snap-back strategy, paper trading only.
- [COLAB_CELLS.md](COLAB_CELLS.md): start procedure and controls.
- [check_pricing.py](check_pricing.py): standalone, read-only option pricing check (`start_bot` runs its own).
- [boost.py](boost.py): live patch for engines started before 15 Dec's update. Not needed with the current engine.
- [smoke_start.py](smoke_start.py): tests of `start_bot` (stale positions, account reset, pricing change, double start).
- [upgrade.py](upgrade.py): one-off switch from the old engine on 15 Dec, with repaired profit figures.
- [auto_flatten.py](auto_flatten.py): closes everything at a set time. [request_timeout.py](request_timeout.py): stops a stalled server freezing the bot.
- [plot_results.py](plot_results.py), [quiet_check.py](quiet_check.py): results over time, and returns by market phase.
- [probe_day1.py](probe_day1.py): first-contact server checks. Places real trades (cost about $1,400).
- [replay.py](replay.py): historical replay broker with option chains and stress injection.
- [backtest.py](backtest.py): scenario table, written to `backtest_results.csv`.
- [research_mr.py](research_mr.py): pair-reversion edge versus cost study.
- [smoke_live.py](smoke_live.py), [smoke_runner.py](smoke_runner.py): drive the Colab path (LiveBroker, run_live, the background Runner) against the replay.
- [test_jump.py](test_jump.py), [test_jump_safety.py](test_jump_safety.py): replay the recorded days through the full bot with the jump trade, and its safety tests.
- [study_settings.py](study_settings.py): replays the full bot on the recorded days with one setting changed at a time; results in [STUDY_2026-12-17.md](STUDY_2026-12-17.md).
- [recorder.py](recorder.py), [plot_recording.py](plot_recording.py): record the simulator's prices from your own server, and plot a day.
- [watchdog.py](watchdog.py): heartbeat receiver and alerting, for your own server.
- [fetch_history.py](fetch_history.py): downloads intraday data to `data/raw/qtc/` (git-ignored).

## Watchdog on your own server (alerts when the runner stops)

The engine thread runs in the Colab runtime on Google's machine, not on the laptop. The browser tab only keeps that runtime alive. [watchdog.py](watchdog.py) runs on an always-on server, receives a heartbeat from the runner every 5 ticks, and alerts you by ntfy push, Telegram or email when:
- heartbeats stop for 10 minutes (repeated every 30 minutes until they resume)
- drawdown passes 3%, or the kill switch fires
- the engine is paused
- new errors appear
- a stress episode starts or ends

It also sends a summary every 30 minutes. If `BACKEND` and `API_KEY` are set, each summary and silence alert includes the account as read directly from the competition server.

**On the server** (Oracle Cloud), with standard-library Python 3 only:
```bash
scp competition/watchdog.py <user>@<server>:~/
# on the server:
cat > qtc.env <<'X'
QTC_TOKEN=<long random string>
QTC_PORT=8787
NTFY_TOPIC=<long random topic>          # install the ntfy app and subscribe to this topic
# SMTP_HOST=smtp.gmail.com SMTP_PORT=587 SMTP_USER=... SMTP_PASS=<app password> ALERT_TO=...
# BACKEND=<notebook BACKEND url>  API_KEY=<team name>
X
set -a; . ./qtc.env; set +a
nohup python3 watchdog.py >> watchdog.log 2>&1 &
```
Open TCP 8787 in two places:
- the VCN security list: an ingress rule for 0.0.0.0/0 on TCP 8787
- the host firewall: `sudo firewall-cmd --add-port=8787/tcp --permanent && sudo firewall-cmd --reload` on Oracle Linux, or an iptables rule on Ubuntu

Check it from anywhere with `curl "http://<server-ip>:8787/status?token=<token>"`.

**In Colab**, start the runner with the heartbeat:
```python
runner = Runner(eng, heartbeat_url="http://<server-ip>:8787/hb", heartbeat_token="<same token>")
runner.start()
```
Heartbeats go over plain HTTP: the token and the status figures are not encrypted. That's fine for a competition account, but don't reuse the token anywhere else.
