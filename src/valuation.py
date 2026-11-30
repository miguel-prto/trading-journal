"""Stylised multi-stage DCF to estimate equity duration of a high-growth company."""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq


def dcf(rev0: float, g0: float, T: int, r: float, m0: float, m_term: float, g_term: float = 0.03, H: int = 40) -> float:
    """PV of free cash flow.

    Revenue growth fades linearly from g0 to g_term over T years, then g_term.
    FCF margin moves linearly from m0 to m_term over T years, then m_term.
    Explicit horizon H years + Gordon terminal value. Constant discount rate r (nominal).
    """
    rev, pv = rev0, 0.0
    for t in range(1, H + 1):
        w = min(t / T, 1.0)
        g = g0 + (g_term - g0) * w
        m = m0 + (m_term - m0) * w
        rev *= 1 + g
        pv += rev * m / (1 + r) ** t
    tv = rev * (1 + g_term) * m_term / (r - g_term)
    return pv + tv / (1 + r) ** H


def implied_g0(target: float, rev0: float, T: int, r: float, m0: float, m_term: float, **kw) -> float:
    """Initial growth rate that makes the DCF equal `target`."""
    return brentq(lambda g: dcf(rev0, g, T, r, m0, m_term, **kw) - target, -0.5, 5.0)


def duration(rev0, g0, T, r, m0, m_term, h=1e-4, **kw) -> float:
    """Effective duration: -dlnV/dr (years)."""
    up, dn = dcf(rev0, g0, T, r + h, m0, m_term, **kw), dcf(rev0, g0, T, r - h, m0, m_term, **kw)
    mid = dcf(rev0, g0, T, r, m0, m_term, **kw)
    return (dn - up) / (2 * h * mid)


def shock(rev0, g0, T, r, m0, m_term, dr, **kw) -> float:
    """Full-revaluation % change for a discount-rate shift dr (decimal)."""
    return dcf(rev0, g0, T, r + dr, m0, m_term, **kw) / dcf(rev0, g0, T, r, m0, m_term, **kw) - 1
