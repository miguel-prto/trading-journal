# Trading Journal — career26 Quant Academy

Start date: 2026-11-03. Weekly tasks from the academy, plus my own research.

## Start here

- **[Portfolio](journal/portfolio.md):** the strategies, the market regimes they suit, the derivatives considered and the risk budget ([notebook](notebooks/portfolio.ipynb)).
- **[Data sources](journal/data-sources.md):** what was used, how often it was sampled and over what period.
- **Weekly entries:** one market scenario a week, below.

## Index

| Week | Task | Journal | Notebook |
|------|------|---------|----------|
| 1 | How would I trade the upcoming Anthropic IPO? | [journal/week-01-anthropic-ipo.md](journal/week-01-anthropic-ipo.md) | [notebooks/week-01_ipo.ipynb](notebooks/week-01_ipo.ipynb) |
| 2 | Fed raises rates by 0.5%. How does that change the week 1 strategy? | [journal/week-02-fed-hike.md](journal/week-02-fed-hike.md) | [notebooks/week-02_fed-hike.ipynb](notebooks/week-02_fed-hike.ipynb) |
| 3 | EU announces a 50% tariff on US tech (on top of week 2) | [journal/week-03-eu-tech-tariff.md](journal/week-03-eu-tech-tariff.md) | [notebooks/week-03_eu-tech-tariff.ipynb](notebooks/week-03_eu-tech-tariff.ipynb) |
| 4 | US cuts its NATO contribution by a further 10% (on top of weeks 2–3) | [journal/week-04-nato-cut.md](journal/week-04-nato-cut.md) | [notebooks/week-04_nato-cut.ipynb](notebooks/week-04_nato-cut.ipynb) |
| 5 | A tornado wipes out 25% of US data centres (on top of weeks 2–4) | [journal/week-05-datacentre-tornado.md](journal/week-05-datacentre-tornado.md) | [notebooks/week-05_datacentre-tornado.ipynb](notebooks/week-05_datacentre-tornado.ipynb) |
| 6 | The Bank of Japan cuts interest rates to 0% (on top of weeks 2–5) | [journal/week-06-boj-zero.md](journal/week-06-boj-zero.md) | [notebooks/week-06_boj-zero.ipynb](notebooks/week-06_boj-zero.ipynb) |

## Quant Trading Competition (14–23 Dec 2026)

Live Colab simulation. Strategy engine, backtests and day-one probe: [competition/README.md](competition/README.md).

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

Week 3 (information set: public as of 2026-11-17 close; hike + EU tariff hypothetical, stacked):
- [2026-11-17 Baseline update and tariff exposure](research/2026-11-17_baseline-and-tariff-exposure.md)
- [2026-11-18 Tariff-shock event study](research/2026-11-18_tariff-shock-event-study.md)
- [2026-11-19 Strategy under hike + tariff](research/2026-11-19_strategy-hike-plus-tariff.md)

Week 4 (information set: public as of 2026-11-24 close, ANT trading; hike + tariff + NATO cut hypothetical, stacked):
- [2026-11-24 IPO outcome and baseline](research/2026-11-24_ipo-outcome-and-baseline.md)
- [2026-11-25 NATO shock event study](research/2026-11-25_nato-shock-event-study.md)
- [2026-11-26 Strategy under the full stack](research/2026-11-26_strategy-full-stack.md)

Week 5 (information set: public as of 2026-12-01 close; hike + tariff + NATO + data-centre tornado hypothetical, stacked):
- [2026-12-01 Data-centre loss: exposure and compute economics](research/2026-12-01_datacentre-loss-exposure.md)
- [2026-12-03 Strategy under the five-shock stack](research/2026-12-03_strategy-five-shock-stack.md)

Week 6 (information set: public as of 2026-12-23 close; hike + tariff + NATO + tornado + BOJ cut to 0% hypothetical, stacked):
- [2026-12-23 BOJ to 0%: transmission to ANT](research/2026-12-23_boj-zero-transmission.md)
- [2026-12-23 Strategy under the six-shock stack](research/2026-12-23_strategy-six-shock-stack.md)

## Setup

`pip install -r requirements.txt`, then run notebooks from `notebooks/` (they import from `src/`). Cached data in `data/` is frozen at the 2026-11-03 cutoff; `src/pm_snapshot.py` and `src/prediction_markets.py` regenerate it.

## Conventions

- Every claim with a number gets a source or a notebook cell that produces it.
- Reusable code goes in `src/`, notebooks import from it.
- Processed, cutoff-frozen data goes in `data/` (tracked); raw downloads in `data/raw/` (git-ignored).
- Templates: [journal/_template-week.md](journal/_template-week.md), [research/_template-note.md](research/_template-note.md).
