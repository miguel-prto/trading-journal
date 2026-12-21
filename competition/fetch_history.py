"""Download intraday history for the competition universe (yfinance: 5m for 60d, 1m for 7d).

Saved to ../data/raw/qtc/ (git-ignored). The simulator's VIXX is proxied by ^VIX and VIXX_F1 by VIXY.
"""
from pathlib import Path
import pandas as pd
import yfinance as yf

UNIVERSE = ["SPY", "QQQ", "IWM", "EEM", "XLE", "XLF", "GLD", "TLT", "HYG", "USO",
            "AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "TSLA", "JPM",
            "EURUSD=X", "GBPUSD=X", "JPY=X"]
PROXIES = {"VIXX": "^VIX", "VIXX_F1": "VIXY"}
OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "qtc"


def fetch(interval: str, period: str) -> pd.DataFrame:
    tick = UNIVERSE + list(PROXIES.values())
    df = yf.download(tick, period=period, interval=interval, progress=False, auto_adjust=True)
    px = df["Close"].rename(columns={v: k for k, v in PROXIES.items()})
    vol = df["Volume"].rename(columns={v: k for k, v in PROXIES.items()})
    px.index = px.index.tz_convert("America/New_York")
    vol.index = px.index
    # keep US regular trading hours only: that is when the competition trades
    rth = (px.index.time >= pd.Timestamp("09:30").time()) & (px.index.time < pd.Timestamp("16:00").time())
    px, vol = px[rth], vol[rth]
    px = px[px["SPY"].notna()].ffill().bfill()
    vol = vol.reindex(px.index).fillna(0)
    return px, vol


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for interval, period in [("5m", "60d"), ("1m", "7d")]:
        px, vol = fetch(interval, period)
        px.to_csv(OUT / f"px_{interval}.csv")
        vol.to_csv(OUT / f"vol_{interval}.csv")
        print(interval, px.shape, px.index[0], "->", px.index[-1])
        print(px.isna().sum()[px.isna().sum() > 0])
