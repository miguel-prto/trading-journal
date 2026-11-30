"""SPV / forward economics vs buying in the public market (Monte Carlo)."""
from __future__ import annotations

import numpy as np


def layered_net_multiple(gross: np.ndarray, layers: list[dict], years: float) -> np.ndarray:
    """Net multiple on $1 invested through stacked vehicles.

    Each layer: upfront (fraction of commitment), mgmt (per year, on commitment), carry (on gains).
    Layers apply outside-in: the outer vehicle's fees come off what the inner one returns.
    """
    deployed = 1.0
    for L in layers:
        deployed *= (1 - L.get("upfront", 0.0))
    value = gross * deployed
    for L in reversed(layers):          # inner layer pays out first
        value = value - L.get("mgmt", 0.0) * years
        value = value - L.get("carry", 0.0) * np.maximum(value - 1.0, 0.0)
    return np.maximum(value, 0.0)


def sample_brackets(probs: np.ndarray, edges: list[tuple[float, float]], n: int, rng) -> np.ndarray:
    """Draw values from a bracket distribution, uniform inside each bracket."""
    p = np.asarray(probs, float); p = p / p.sum()
    k = rng.choice(len(p), size=n, p=p)
    lo = np.array([e[0] for e in edges])[k]; hi = np.array([e[1] for e in edges])[k]
    return rng.uniform(lo, hi)


def spv_vs_public(entry_prices, val_probs, val_edges, comp_exit_vs_offer, comp_exit_vs_day1, fd_shares_base,
                  fd_mult=(1.05, 1.20), layers=None, years=1.0, q_fail=0.0, recovery=0.5, n=20000, seed=0):
    """Monte Carlo of net multiples.

    IPO price P0 = V_fd / N_fd, V_fd ~ prediction-market IPO-valuation brackets, N_fd = base * U(fd_mult).
    Exit (end of lock-up ~ trading day 126) = P0 * (1 + R), R bootstrapped from comps (exit vs offer).
    SPV: gross = exit / entry, minus layered fees; with prob q_fail the vehicle fails (transfer void /
    counterparty default) and returns `recovery` of capital.
    Public: buy at day-1 close, exit same date: 1 + R_day1, bootstrapped jointly with R (same comp draw).
    """
    rng = np.random.default_rng(seed)
    layers = layers or []
    V = sample_brackets(val_probs, val_edges, n, rng) * 1e12
    N = fd_shares_base * rng.uniform(*fd_mult, size=n)
    P0 = V / N
    j = rng.integers(0, len(comp_exit_vs_offer), size=n)
    exit_px = P0 * (1 + np.asarray(comp_exit_vs_offer)[j])
    public = 1 + np.asarray(comp_exit_vs_day1)[j]
    fail = rng.random(n) < q_fail
    out = {}
    for X in entry_prices:
        net = layered_net_multiple(exit_px / X, layers, years)
        net = np.where(fail, recovery, net)
        out[X] = net
    return P0, out, public
