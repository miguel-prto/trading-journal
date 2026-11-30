# Anthropic IPO — status and S-1 facts as of 03-11-2026

**Date:** 2026-11-03 (compiled 2026-11-26, using only sources dated on or before 2026-11-03)
**Related to:** Week 1
**Question:** What was publicly known about the Anthropic IPO at the close on 3 Nov 2026?

> **Look-ahead rule:** anything published after 2026-11-03 has been excluded, including later S-1 amendments, the price range, pricing, and trading. Where a source page was updated later, only the parts that were provably public by Nov 3 are used.

## Timeline (to 03-11-2026)

| Date | Event | Source |
|---|---|---|
| Feb 2026 | Series G: $30B at $380B post-money | CNBC (May 28) |
| 11 May 2026 | Anthropic declares unauthorised secondary transfers void and says it does not permit SPVs to hold its stock (see SPV note) | ValueAddVC, citing TechCrunch/Axios |
| 28 May 2026 | Series H: $65B at **$965B post-money**, led by Altimeter, Dragoneer, Greenoaks and Sequoia. Reported price **$589.01/share**, before the split. | CNBC; HustleFund |
| Jun 2026 | Confidential draft S-1 filed with the SEC | CNBC |
| 17 Sep 2026 | **10-for-1 split** of Class A and Class N shares; 1-for-1,000 reverse split of Class T shares | S-1/A (primary) |
| 26 Oct 2026 | **Public S-1.** Nasdaq, ticker **ANT**. Goldman Sachs is lead left, Morgan Stanley is on the right. | CNBC live blog; EDGAR 0001628280-26-067168 |
| 2 Nov 2026 | **S-1/A No. 1** adds Q3 results. **Price range, share count and raise size are still blank.** | EDGAR 0001628280-26-068676 (primary, text checked) |

**Reported but unconfirmed (pre-cutoff):**
- Trading expected to begin the week of **16 Nov**, per the WSJ as cited by CNBC on Oct 26.
- Target valuation of **more than $2T**, per Reuters (Oct).
- MIT's Sinan Aral cited $1.5–2T.
- Damodaran's valuation (Oct 29): base case about **$1.475T**, best case $4.04T, failure case zero (via TorontoStarts).

## Financials (primary: S-1/A of 02-11-2026)

Figures in $M:

| | FY2023 | FY2024 | FY2025 | 9M 2025 | 9M 2026 |
|---|---|---|---|---|---|
| Revenue | 41 | 386 | 4,585 | 2,545 | **33,242** |
| Compute & infrastructure | 433 | 2,522 | 7,326 | 4,381 | 18,808 |
| Total operating expenses | 592 | 3,366 | 12,645 | 7,769 | 34,502 |
| Operating loss | (551) | (2,980) | (8,060) | (5,224) | **(1,260)** |
| Net loss | (1,531) | (8,309) | (41,965) | (25,107) | **(104,039)** |

- **Quarterly revenue:** Q2 about $11.56B; Q3 about **$16.95B** (9M less H1 of $16.29B). Q3 revenue was **+47% QoQ, down from +144% in Q2**. Annualising Q3 gives about **$68B** (Q3 × 4).
- **Q3 operating result:** **−$567M** operating loss, after a +$974M operating profit in Q2. The quarter includes a $2B non-cash charge for an employee donation-matching programme and about $600M of price reductions. Adjusted operating margin was 15%, down from 19% in Q2 (Fortune, Nov 2).
- **Net loss:** dominated by non-cash fair-value charges on convertible notes. H1 net loss was about $80.7B, of which about $72B came from that charge; Q3 net loss was about $23.3B.
- **Liquidity:** $146.6B at 30 Sep, including cash, short-term investments and the credit line (Fortune).
- **Purchase and lease commitments:** about **$895.4B**, versus $417B of compute commitments in the original S-1. This is the key solvency and operating-leverage risk.
- **Gross margin (H1):** about 85%, versus about 12% a year earlier (CNBC, Oct 26).
- **Customers:** more than 11,900 with over $100k of TTM revenue (more than 950 a year earlier); these generate 74% of TTM revenue. More than 1,900 customers pay over $1M.
- **Net revenue retention:** about 900% at 30 Sep, versus a public cloud median of 108% (CNBC).
- **Run-rate revenue (as of 31 Oct):** the definition is in the filing, but **the number is left blank**.

## Structure and governance (primary)

- **Share classes:**
  - **A:** one vote per share; this is the class being sold.
  - **N:** non-voting, held by strategic partners; converts to A.
  - **T:** held by the Long-Term Benefit Trust (LTBT), which elects a **majority of the board**; no economic rights.
  - **F:** a single share held by the co-founders' **Founder LLC**, carrying **50.1% of votes** on general matters; no economic rights.
  - **E:** for employees; limited voting rights.
- **Public benefit corporation** whose stated purpose is "responsible development and maintenance of advanced AI for the long-term benefit of humanity."
- **Implication:** public holders get economics but almost no control. Anthropic is unlikely to be taken over (Polymarket put "acquired before 2027" at 1.8%), and there may be a governance discount.

## Supply and lock-up (primary + CNBC)

- **Staggered early releases:** shares unlock on **days 27, 48, 62 and 76** after the IPO, then the standard 180-day lock-up; some holders have an extended **365-day** lock-up. Share counts and percentages are still blank in the Nov 2 filing.
- This is **unusual**: supply arrives within weeks, not 6 months. Each release date is a dated event to trade around (track A/E).
- Employees and early investors may also sell some shares from day 1 (CNBC, Oct 26).
- **Options outstanding:** 1.77B Class A options at a weighted-average strike of $2.91, which is a large potential overhang.

## Strategic holders (read-through for track B)

Figures from CNBC's S-1 coverage on Oct 26. Items marked * came from a summarised part of the page; verify them against the S-1.

| Holder | Investment | Commitments / terms |
|---|---|---|
| **Amazon** | $13B invested since 2023, up to $20B more | $6.2B of notes convertible into up to 1.84B shares; stake **capped at 12%**; non-voting, no board seat; at least $110B of AWS / Trainium commitments through 2036, non-cancellable |
| **Google** | $20B of notes* | Option to buy up to **$10B of Class N stock at the IPO price***; $114.5B of TPU commitments through 2033 |
| **Microsoft** | $5B (Nov 2025)* | At least $44.9B compute deal*, Nov 2026 – May 2033 |

- **Other compute suppliers:** AMD (more than $20B); Nvidia, via SpaceXAI, Nscale and Lambda. SpaceX is paid about $3.1B per month. CNBC says the chip suppliers hold stakes or options to buy them.
- **Largest positions:** Anthropic is the biggest investment by cost for both Bessemer and Menlo*.

## Key risks flagged

- The S-1 has more than 90 pages of risk factors.
- **US government dispute:**
  - The Pentagon labelled Anthropic a "supply chain risk".
  - In Feb 2026 a presidential order told federal agencies to stop using its models.
  - Split court rulings: N.D. Cal. ruled for Anthropic, the D.C. Circuit for the Department of Defense.
  - The US filed a notice of appeal on Oct 26.
- **Compute shortfall** and dependence on Microsoft, Amazon, Google, Broadcom and TSMC (Taiwan risk).
- **Data-centre moratoriums.**
- **Slowing QoQ growth together with fast-growing opex**: this is the Q3 story the market had on Nov 3.

## Confidence / caveats

- Financial tables, the share structure and the lock-up days are **primary**: I read them in the S-1/A text from EDGAR.
- Holder terms and NRR come from CNBC's live coverage. Several holder items are second-hand (marked *).
- The 10-for-1 split means **any pre-September per-share price must be divided by 10** before comparing it with an IPO price.

## Impact on strategy

- No offering terms existed on Nov 3. Any valuation view had to be anchored on the private marks ($965B in May), the press-reported targets ($1.5–2T+), and prediction markets (see the prediction-markets note).
- The **47% QoQ deceleration and Q3 operating loss** were fresh news on Nov 2–3. These are the bear case to weigh against the hype.
- **Early staged lock-ups** are probably the most tradeable structural feature.

## Sources

- SEC EDGAR, Anthropic PBC (CIK 2130357): [S-1, 26-10-2026](https://www.sec.gov/Archives/edgar/data/0002130357/000162828026067168/anthropicpbc-sx1.htm); [S-1/A No. 1, 02-11-2026](https://www.sec.gov/Archives/edgar/data/2130357/000162828026068676/anthropicpbc-sx1ax1.htm) (text checked)
- [CNBC, Anthropic IPO live updates, 26-10-2026](https://www.cnbc.com/2026/10/26/anthropic-ipo-live-updates-ai-s-1-filing.html)
- [CNBC, Series H, 28-05-2026](https://www.cnbc.com/2026/05/28/anthropic-open-ai-startup-value.html)
- [Fortune, Q3 amended filing, 02-11-2026](https://fortune.com/2026/11/02/anthropics-growth-slowed-and-costs-jumped-in-the-third-quarter-updated-ipo-filing-shows/)
- [TorontoStarts, prospectus commitments, 03-11-2026](https://torontostarts.com/2026/11/03/anthropic-ipo-prospectus/)
