"""Rate-surprise sensitivities around FOMC announcements."""
from __future__ import annotations

import numpy as np
import pandas as pd

# Scheduled FOMC announcement days (second day of meeting) + intermeeting moves (2020-03-03, 2020-03-16 market day).
# 2015-2025 from the Federal Reserve calendar; 2026 from Kalshi KXFEDDECISION strike dates.
FOMC_DATES = [
    "2015-01-28", "2015-03-18", "2015-04-29", "2015-06-17", "2015-07-29", "2015-09-17", "2015-10-28", "2015-12-16",
    "2016-01-27", "2016-03-16", "2016-04-27", "2016-06-15", "2016-07-27", "2016-09-21", "2016-11-02", "2016-12-14",
    "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14", "2017-07-26", "2017-09-20", "2017-11-01", "2017-12-13",
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13", "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19", "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
    "2020-01-29", "2020-03-03", "2020-03-16", "2020-04-29", "2020-06-10", "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16", "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15", "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14", "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28",
]


def ols(y: pd.Series, x: pd.Series) -> dict:
    """Slope, White (HC0) s.e., R^2, n for y = a + b x."""
    d = pd.concat([y, x], axis=1).dropna()
    if len(d) < 8:
        return dict(beta=np.nan, se=np.nan, t=np.nan, r2=np.nan, n=len(d))
    Y, X = d.iloc[:, 0].values, np.column_stack([np.ones(len(d)), d.iloc[:, 1].values])
    b = np.linalg.lstsq(X, Y, rcond=None)[0]
    e = Y - X @ b
    XtXi = np.linalg.inv(X.T @ X)
    V = XtXi @ (X.T * e**2) @ X @ XtXi
    se = float(np.sqrt(V[1, 1]))
    r2 = 1 - (e**2).sum() / ((Y - Y.mean())**2).sum()
    return dict(beta=float(b[1]), se=se, t=float(b[1] / se), r2=float(r2), n=len(d))


def fomc_betas(rets: pd.DataFrame, dy: pd.Series, dates=FOMC_DATES, per_bp: float = 25.0) -> pd.DataFrame:
    """Return response per `per_bp` bp move in `dy` (in percentage points) on FOMC days vs all days."""
    idx = pd.DatetimeIndex(pd.to_datetime(dates))
    out = {}
    for c in rets.columns:
        f = ols(rets[c].reindex(idx), dy.reindex(idx))
        a = ols(rets[c], dy)
        out[c] = {f"FOMC: resp per +{per_bp:.0f}bp": f["beta"] * per_bp / 100, "FOMC t": f["t"], "FOMC R2": f["r2"], "FOMC n": f["n"],
                  f"all days: resp per +{per_bp:.0f}bp": a["beta"] * per_bp / 100, "all-days t": a["t"]}
    return pd.DataFrame(out).T
