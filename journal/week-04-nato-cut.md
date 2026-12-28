# Week 4 — US cuts its NATO contribution by a further 10%

**Dates:** 24-11-2026 → 30-11-2026
**Notebook:** [notebooks/week-04_nato-cut.ipynb](../notebooks/week-04_nato-cut.ipynb)

## 1. The task
The Trump administration has further cut the US NATO contribution by 10%. Scenarios stack: this comes **on top of** the week 2 Fed +50bp hike and the week 3 EU 50% tech tariff.

## 2. Daily log

*Information set for week 4: public as of the **2026-11-24 close**. ANT priced on Nov 18 and has traded since Nov 19, so its real first four days are in the data; nothing after Nov 24 was loaded. The three hypotheticals (Dec +50bp hike, EU tariff, NATO cut) are applied from Nov 24 forward. The "before pricing" variants from weeks 2–3 no longer apply.*

### 2026-11-24
- **The IPO happened** (424B4, prospectus dated Nov 18):
  - **$83.00**, above the $70–78 range; upsized to 980M shares; greenshoe 147M; $81.3B gross plus the $26B placement.
  - Fully diluted value at the offer about **$1.51T**. Polymarket's Nov 17 mean was $1.52T, so the market was right.
- **First four days:** open **$111.50** → day-1 close **$97.17 (+17.1%)** → Nov 24 **$81.91 (−1.3%, below the offer)**.
  - ANT tracks the weakest comps (0.99× vs the comps median of 1.57× on day 4), as the mega-deal base rate suggested.
- **Week 1 rules vs reality:**
  - **"Don't buy the open" saved 26.5%** (open → Nov 24).
  - Sell half at the close + stop at the offer = **about +7.9%** blended, vs −1.3% holding everything (if allocated).
  - The cross-venue prediction-market pair paid $1 as designed.
- **Calendar:** Dec 9 FOMC; **Dec 15 unlock (+21% float)**; then Jan 5, Jan 19 and Feb 2.
- **Fed:** December >+25bp 3.5% priced (a +50bp hike = a +25bp surprise). The Kalshi hedge is down to 0.04.
- **NATO baseline** (secondary sources): US common-budget share cut from about 15.9% to 14.9% in 2026; Force Model cuts in June; dues tied to allies' spending. A further 10% is **tens of millions of dollars**. It's a signal, not money.
- Polymarket's post-IPO "valuation hit" markets resolve on the **Nasdaq Private Market price**, not ANT. Unusable.
- → [research/2026-11-24_ipo-outcome-and-baseline.md](../research/2026-11-24_ipo-outcome-and-baseline.md), notebook sections 1–2.

### 2026-11-25
- **Event study, 8 US–Europe security shocks (2018–2026):**
  - **US tech and IPOs: about zero** (QQQ +0.4%, IGV −0.3%, IPO ETF +0.5%; mixed signs, confounded).
  - Winners: **European defence** (Rheinmetall +3.8%, Europe A&D ETF +2.7%) and PLTR (+1.2%).
  - US 10y +1.8bp; EUR +0.2% (+2.2% when Germany responded fiscally).
- **For ANT:**
  - Direct effect ≈ 0.
  - The real channel is the **interaction with the EU tariff**: a rift makes it stickier, an extra −0.7%.
  - European digital sovereignty is a slow, unquantified drag.
  - US defence AI money won't flow to a Pentagon-designated supply-chain risk.
- → [research/2026-11-25_nato-shock-event-study.md](../research/2026-11-25_nato-shock-event-study.md), notebook section 3.

### 2026-11-26
- **Full stack from $81.91:** hike −2.5%, tariff −4.0%, NATO ≈ 0 direct and −0.7% via the tariff → **−6.9%, about $76.3 (−8% vs offer).**
- **Decisions:**
  - Flat (allocation stop hit).
  - The bearish trigger is not met.
  - **The bullish "below offer" trigger fired but is deferred** until after Dec 9 + Dec 15 (three dated negatives ahead).
  - Re-entry rule written down: a call spread after the unlock if supply is absorbed.
- → [research/2026-11-26_strategy-full-stack.md](../research/2026-11-26_strategy-full-stack.md), notebook section 4.

### Data used
- **Final prospectus:** the 424B4 (Nov 18): $83 offer price, share count and unlock calendar.
- **ANT prices:** daily open, high, low, close and volume for its first four days, Nov 19 to 24.
- **Security shocks:** daily returns for US tech and European defence on 8 event days, 2018 to 2026.
- **Expectations:** Kalshi Fed contracts at the Nov 24 close.

Full list: [data-sources.md](data-sources.md).

### Independent reading
- Researched how NATO is funded, and how small the common budget is next to national defence spending.
- Researched how new shares reaching the market after an unlock can affect the price.
- Researched call spreads as a way to buy a rebound with a fixed loss.

## 3. Thesis & strategy

*Answer to week 4: "The Trump administration further cuts the US NATO contribution by 10%", on top of the +50bp hike and the EU 50% tech tariff. Information set: public as of the 2026-11-24 close, with ANT trading.*

### Short answer
**A 10% NATO cut barely touches Anthropic.**
- Financially it's tens of millions of dollars.
- On 8 past US–Europe security shocks, US tech and IPO stocks moved about zero; European defence stocks did all the moving.
- The only channel that reaches ANT is **indirect**: a transatlantic rift makes the EU tech tariff more likely to stick (about **−0.7%**).

The full stack (hike + tariff + NATO) is worth about **−7%** from Nov 24 (ANT about $76, 8% below the offer). Almost all of it comes from the tariff and the hike, not NATO.

### Where the strategy stands on Nov 24 (ANT $81.91, day 4)
- **Executed so far** (if allocated): sold half at the +17% close, stopped out the rest at the offer → about **+7.9%**. "Don't buy the open" avoided a −26.5% drawdown.
- **Now: flat, with a written re-entry rule.**
  - The bullish "below offer" trigger fired on Nov 24, but three dated negatives come within three weeks: the **Dec 9 FOMC** (hike), the **Dec 15 unlock** (+21% float), and the tariff/NATO headlines. So: **wait until after Dec 15.**
  - Then buy a small **call spread** (Feb–Mar, ≤ 1% of book, ¼-Kelly) if ANT is at or below the offer and holds above its pre-unlock close on unlock day.
  - Use the Kalshi hike hedge (0.04) if a position is open into Dec 9.
- **Unchanged:** no naked shorts (and no shorting into possible tariff de-escalation); no SPV; no proxies; the 5% risk budget.
- **Not our trade:** European defence and Palantir react to NATO news, but that's outside this strategy's mandate.

### What would prove this wrong
- ANT collapses well below the offer before Dec 15, so waiting misses the cheapest entry.
- The NATO rift escalates into EU retaliation against US cloud/AI **services**. Then the interaction channel is much bigger, and EU revenue (undisclosed) becomes central.
- The tariff de-escalates before Dec 15. A relief rally lifts ANT before the re-entry window.

## 4. Research & links
- [2026-11-24 IPO outcome and baseline](../research/2026-11-24_ipo-outcome-and-baseline.md)
- [2026-11-25 NATO shock event study](../research/2026-11-25_nato-shock-event-study.md)
- [2026-11-26 Strategy under the full stack](../research/2026-11-26_strategy-full-stack.md)

## 5. Retrospective
*Looking back from the 2026-12-23 close.*
- **What held up:** separating the headline from the exposure. NATO news barely moved US tech in past events.
- **What didn't:** waiting until after Dec 15 to buy. ANT rose about 35% by Dec 1 while I had no position.
- **What I'd change:** open a small position when the trigger fires and add after the event. Later weeks use this rule.
