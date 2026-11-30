# Trading Journal — career26 Quant Academy

Start date: 2026-11-03. Weekly tasks from the academy, plus my own research.

## Index

| Week | Task | Journal | Notebook |
|------|------|---------|----------|
| 1 | How would I trade the upcoming Anthropic IPO? | [journal/week-01-anthropic-ipo.md](journal/week-01-anthropic-ipo.md) | [notebooks/week-01_ipo.ipynb](notebooks/week-01_ipo.ipynb) |
| 2 | Fed raises rates by 0.5%. How does that change the week 1 strategy? | [journal/week-02-fed-hike.md](journal/week-02-fed-hike.md) | [notebooks/week-02_fed-hike.ipynb](notebooks/week-02_fed-hike.ipynb) |

## Self-directed research

See [research/](research/). Name notes `YYYY-MM-DD_topic.md` and link them from the weekly entry they influenced.

Week 1 (information set: public as of 2026-11-03 close):
- [2026-11-03 IPO status and S-1 facts](research/2026-11-03_ipo-status-and-s1.md)
- [2026-11-03 Prediction-markets snapshot](research/2026-11-03_prediction-markets-snapshot.md)
- [2026-11-03 SPV and secondary landscape](research/2026-11-03_spv-secondary-landscape.md)
- [2026-11-04 Comparable-IPO base rates](research/2026-11-04_comparable-ipo-base-rates.md)
- [2026-11-05 Proxy basket](research/2026-11-05_proxy-basket.md)
- [2026-11-06 Prediction-market trades](research/2026-11-06_prediction-market-trades.md)
- [2026-11-07 SPV cost model](research/2026-11-07_spv-cost-model.md)

Week 2 (information set: public as of 2026-11-10 close; the +50bp hike is hypothetical):
- [2026-11-10 Baseline update and macro starting point](research/2026-11-10_baseline-update-and-macro.md)
- [2026-11-11 Rate-surprise sensitivity](research/2026-11-11_rate-surprise-sensitivity.md)
- [2026-11-12 Anthropic valuation shock](research/2026-11-12_anthropic-valuation-shock.md)
- [2026-11-13 The week 1 strategy under a +50bp hike](research/2026-11-13_strategy-under-hike.md)

## Setup

`pip install -r requirements.txt`, then run notebooks from `notebooks/` (they import from `src/`). Cached data in `data/` is frozen at the 2026-11-03 cutoff; `src/pm_snapshot.py` and `src/prediction_markets.py` regenerate it.

## Conventions

- Dated entries. If written later than the date it covers, mark it `(reconstructed on YYYY-MM-DD)`.
- Every claim with a number gets a source or a notebook cell that produces it.
- Reusable code goes in `src/`, notebooks import from it.
- Processed, cutoff-frozen data goes in `data/` (tracked); raw downloads in `data/raw/` (git-ignored).
- Templates: [journal/_template-week.md](journal/_template-week.md), [research/_template-note.md](research/_template-note.md).
