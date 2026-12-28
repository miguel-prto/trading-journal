# Running the bot in Colab

**One-time setup:** put `qtc_engine.py` in a Google Drive folder called `qtc` (in My Drive). The bot also saves its state and logs there.

**Every session:** run notebook Sections 1–4 (update `BACKEND` if the organisers moved the server, keep the same `API_KEY`), skip the example trade, then run cells 1–3 below.

## Cell 1: connect Drive
```python
from google.colab import drive
drive.mount('/content/drive')
%cd /content/drive/MyDrive/qtc
```

## Cell 2: start the bot
```python
%run qtc_engine.py
runner = start_bot(globals(), token="<TOKEN>", url="http://<server-ip>:8787/hb", state_file="qtc_state_day2.pkl")
```
Replace `<TOKEN>` and `<server-ip>`, including the `< >`. Keep the same `state_file` every day.

Before trading, it:
1. refuses to start if a bot is already running in this notebook;
2. checks the server answers;
3. checks option pricing for 40 seconds, and turns straddles off if the pricing has changed (skipped if options are already open, because they need hedging);
4. compares its saved positions with the account. It keeps the ones that match, drops ones that are gone, and takes over straddles it finds;
5. restarts the profit and drawdown count if the organisers reset the balance.

Optional settings: `premium=0.015` (size per straddle, default 1% of equity) and `close_et="15:00"` (session end in New York time, default 12:00, which is 17:00 in the UK).

## Cell 3: monitor (leave running)
```python
runner.watch()
```
The stop button only stops the monitor. The bot keeps trading.

## Controls (stop cell 3 first)
| Command | What it does |
|---|---|
| `runner.status()` | Full dashboard |
| `runner.plot()` | Equity and price charts |
| `runner.flatten()` | Closes everything and pauses |
| `runner.pause()` / `runner.resume()` | Stops / restarts all orders. Pausing also stops hedging, so keep it short |
| `runner.stop()` | Stops the bot and leaves positions open |
| `runner.eng.cfg["vol_premium_frac"] = 0.015` | Changes the size of new straddles |
| `runner.eng.cfg["manual_symbols"].append("TSLA")` | Run before trading a symbol by hand, or the bot will undo your trade |

## After a disconnect
Reconnect and repeat the "every session" steps. Positions are picked up automatically.

## Updating the bot
`runner.stop()`, upload the new `qtc_engine.py`, then run cells 2 and 3. Hedging stops in between, so have the file uploaded and synced first.

## Jump trade (off unless you turn it on)

Bets that names without options return to their calm level at the next market-wide jump.

```python
runner.jump()        # show it: positions and the result of each jump (on paper while off)
runner.jump(0.25)    # on, 25% of equity in total
runner.jump(0)       # off, closes its trades over the next few ticks
```

It needs a calm spell or a jump before its first trade, and stops itself for the day if a jump goes badly wrong. A restart puts it back to off.
