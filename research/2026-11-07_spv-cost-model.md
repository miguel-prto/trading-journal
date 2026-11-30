# SPV / forward vs. waiting for the IPO — cost model

**Date:** 2026-11-07 (compiled 2026-11-30; information as of 2026-11-03)
**Related to:** Week 1, track C (builds on [2026-11-03_spv-secondary-landscape.md](2026-11-03_spv-secondary-landscape.md))
**Question:** On 3 Nov, was buying Anthropic exposure through an SPV or forward better than waiting to buy after listing? At what entry price does it break even?

## Model (Monte Carlo, 20,000 draws)

- **IPO price:**
  - Valuation: fully diluted IPO valuation drawn from Polymarket's IPO-valuation brackets on 3 Nov, uniform within each bracket.
  - Share count: fully diluted shares = 16.38B (implied by the Series H: $965B / $58.90 split-adjusted), × U(1.05, 1.20) for dilution since then (IPO primary shares, convertible notes). **The dilution range is an assumption.**
  - **Result: implied IPO price median about $91, 5–95% range $70–$111.**
- **Exit:** the end of the 180-day lock-up, about trading day 126 after the IPO. Return versus offer is bootstrapped from the 17 comps with that much history.
  - *All comps:* each comp's actual return from offer to day 126, including its pop (median +38%).
  - *Mega-pop:* a +10% pop × each comp's path from day 1 to day 126.
- **SPV fees:**
  - Base: 1 layer, 3% upfront, 2%/yr management, 20% carry.
  - Stacked: 2 layers, each 2% / 2%/yr / 20%.
  - Hold about 1 year, from November to after the lock-up plus distribution.
- **Failure risk q:** after the 11 May notice, unapproved transfers are void and forwards carry counterparty risk. With probability q the position fails and returns 50% of capital.
- **Public alternative:** buy at the day-1 close and sell on the same exit date. Bootstrapped jointly from the same comp draw. **Expected value 1.04×**: the median is −10%, and the mean is pulled up by the right tail.
- Code: [src/spv.py](../src/spv.py), notebook section C.

## Results

| Exit path | Fees, failure risk | E[net] at $65 entry | E[net] at $70 | P(loss) at $70 | **Break-even entry** |
|---|---|---|---|---|---|
| All comps | base, q = 0 | 1.95× | 1.75× | 26% | **$124** |
| All comps | base, q = 10% | 1.81× | 1.63× | 34% | $116 |
| All comps | stacked, q = 10% | 1.60× | 1.45× | 34% | $106 |
| All comps | stacked, q = 25% | 1.41× | 1.29× | 46% | $93 |
| Mega-pop | base, q = 0 | 1.47× | 1.33× | 31% | $91 |
| Mega-pop | base, q = 10% | 1.38× | 1.25× | 38% | $86 |
| Mega-pop | stacked, q = 10% | 1.25× | 1.14× | 40% | **$78** |
| Mega-pop | stacked, q = 25% | 1.12× | 1.03× | 50% | **$69** |

"Break-even" is the entry price at which the SPV's expected net multiple equals buying after listing.

## Interpretation

1. **At the summer secondary marks ($62–69), an SPV looked strongly positive in expected value** in every scenario. This is the gap between secondary pricing (about $1.03–1.12T) and the market-implied IPO valuation (about $1.67T fully diluted).
2. **But nobody could buy at summer marks on 3 Nov.** By then the pre-IPO price had probably moved toward the expected IPO price. There's no reliable 3 Nov quote (trackers blocked or stale), so the useful output is the **break-even:**
   - With realistic friction (stacked fees, 10–25% failure risk, mega-deal pop), the break-even is **$69–78**. That's **15–25% below the implied IPO price of about $91.**
   - **Rule:** only buy pre-IPO exposure at least 20% below the market-implied IPO price, through a single-layer, issuer-approved vehicle. Otherwise wait for listing.
3. **Even when the expected value is positive, the risk is ugly:**
   - 30–50% chance of losing money.
   - Locked up for at least 180 days, with no ability to hedge or exit.
   - Restricted to accredited investors.
   - Exposed to the 11 May voiding.
   - The listed alternative gives the same economic exposure, plus liquidity and the option to wait for better entry points (15 of 19 comps traded below their offer at some point).
4. **Decision for a student or retail book on 3 Nov: no SPV.** Without a verifiable quote below about $75 in an issuer-approved vehicle, the expected edge doesn't justify the illiquidity, fees, legal risk and lock-up.

## Caveats

- The fully diluted share count is the biggest uncertainty. A ±10% error in N moves the implied IPO price, and every break-even, by about ±10%.
- Comps have only 17 observations with 126-day histories, and the "all comps" path includes ZIRP-era pops. The mega-pop scenario is the more conservative reference.
- Failure risk and recovery (q, 50%) are judgment calls; there's no data on Anthropic SPV failures.
- The SPV fee levels are generic private-market terms, not verified Anthropic-specific terms.
