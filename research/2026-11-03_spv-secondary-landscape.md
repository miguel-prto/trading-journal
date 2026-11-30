# Pre-IPO access: SPVs, forwards and secondary prices — as of 03-11-2026

**Date:** 2026-11-03 (compiled 2026-11-26, sources dated on or before the cutoff)
**Related to:** Week 1, track C
**Question:** Could you get Anthropic exposure before the IPO, at what price, and with what risks?

## Company policy

- **11 May 2026:** Anthropic declared unauthorised secondary transfers of its shares **void** under its transfer restrictions, and said it **does not permit SPVs to acquire its stock**.
- **Platforms named in the warning:** Open Door Partners, Unicorns Exchange, Pachamama, Lionheart Ventures, Hiive, Forge Global, Sydecar and Upmarket.
- **Reactions:**
  - Forge reportedly asked to be removed from the list.
  - Hiive says its transfers are approved by the issuer.
  - Both platforms still had Anthropic pages but **no real inventory** (status as of Aug 2026).
- **Market reaction:** a tokenised Anthropic product (PreStocks, on Solana) fell from about $1,400 to $900 within a day of the warning. That is a token price, not a share price.

## How exposure was being sold anyway

- **Forward contracts:**
  - A forward is a promise to deliver shares, or their cash value, later.
  - The buyer is an **unsecured creditor of the seller**, not a shareholder.
  - If the company blocks the transfer, or the seller defaults, you are left with a claim against the seller.
- **Multi-layer SPVs:**
  - Structures run SPV → SPV → forward, with management fees and carry at **each layer**.
  - I found no reliable fee figures in pre-cutoff sources. Typical retail SPV terms in private markets are about 0–5% upfront, 0–2%/yr management and 10–20% carry, but those are generic, **not Anthropic-specific**, and need verifying.
- **Eligibility:** generally limited to accredited investors (US).

## Price signals

| Reference | Per share (before split) | Split-adjusted (÷10) | Implied valuation | Date | Quality |
|---|---|---|---|---|---|
| Series H | $589.01 | **$58.90** | $965B post-money | May 2026 | Primary round, reported price |
| Notice secondary estimate | $625.26 | **$62.53** | about $1.03T | early Jun 2026 | Algorithmic estimate, not a trade; about 2.9 buyers per seller |
| Secondary trackers (CoinCentral, others) | up to about $686 | about $68.6 | about $1.1–1.2T | Aug 2026 | Single aggregators, thin, unverified |

- The 10-for-1 split was effective 17 Sep 2026 (S-1/A). **Compare IPO prices with the split-adjusted column only.**
- On Nov 3, prediction markets priced the IPO valuation at about $1.67T. That is about **1.7× the Series H mark** and about 1.4–1.6× the summer secondary marks.

## Red flags checklist (for any pre-IPO vehicle offered)

- [ ] Does the vehicle hold **shares** or only a **forward**? Ask who the counterparty is and how creditworthy they are.
- [ ] Is the transfer approved by the issuer? After 11 May, any unapproved transfer may be void.
- [ ] How many layers are there, and what are the fees at each layer?
- [ ] What lock-up applies to the vehicle after the IPO? It may be longer than for direct holders (see the S-1's 27/48/62/76/180/365-day schedule).
- [ ] How is it valued, and at what entry price relative to the latest primary round?
- [ ] Is the platform on the company's 11 May list?

## Cost comparison (feed into notebook, track C)

- **SPV buyer:**
  - Entry price assumption: about $62–69 split-adjusted.
  - Layered fees, illiquidity until the vehicle distributes, and counterparty risk.
- **Waiting for the IPO:**
  - Day-1 public buyer pays the offer price plus the day-1 pop (markets implied about +7% on Nov 3).
  - Fully liquid and no structural risk.
- **Break-even question:** what IPO-day price makes SPV entry at about $65 plus fees better than buying the open? Use `spv_net_multiple` in `src/market.py`.

## Listed proxies (overlap with track B)

Strategic holders offer only a small look-through:
- **Amazon:** stake capped at 12%.
- **Google:** an option to buy up to $10B of stock at the IPO price.
- **Microsoft:** a $5B investment.

These are diluted positions inside multi-trillion-dollar companies, so quantify the look-through as a percentage of each holder's market cap before treating it as exposure.

## Confidence / caveats

- The policy details come from a single secondary blog (ValueAddVC, citing TechCrunch, Axios and CoinDesk). The original articles haven't been checked yet.
- I couldn't reach two price trackers (SecondaryFlow returned 509, PremierAlts 403), so the secondary prices have no cross-check.
- Pages listing implausible valuations (for example $14T) were disregarded.

## Sources

- [ValueAddVC, "Anthropic Stock: Can You Buy It?"](https://valueaddvc.com/blog/anthropic-stock-can-you-buy-it-the-965b-company-blocked-secondary-sales) (originally Aug 2026, later updated; only pre-cutoff content used)
- [HustleFund, Anthropic pre-IPO shares](https://www.hustlefund.vc/post/angel-squad-anthropic-pre-ipo-shares-what-accredited-investors-should-know-in-2026) (content from about June 2026)
- [CoinCentral, secondary valuation reaches $1.2T](https://coincentral.com/anthropic-secondary-market-valuation-reaches-1-2-trillion-overtaking-openai/)
- S-1/A, 02-11-2026 (for the stock split): see the [IPO status note](2026-11-03_ipo-status-and-s1.md)
