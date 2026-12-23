"""Scaling screen for the volume modulus of a Ricci-flat Y_7: a no-go check.

Derived in docs/plan/programme/PREPRINT_REVIEW_2026-12.md, section "Our own
result from the comparison". It registers no parameter and claims no
stabilisation; it only says when the leading terms cannot give a minimum.

In the 4D Einstein frame a source with energy density L^-p gives
V ~ L^(-7-p), and Vol ~ lambda^(7/3). With x = 1/lambda the three leading
terms (G4 flux, Casimir, seven-form flux) read V = x^5 (A - B x + C x^2).

The leading Casimir term B needs a second spin structure, on which fermions
can be antiperiodic. Spin structures are counted by |Hom(H_1(Y), Z_2)|.

The window of `minimum_window` is algebra for free A, B, C. Y_7 cannot reach its
de Sitter part: when the free class of G4 is not zero (A > 0) the C3 axions cancel
the seven-form flux, so C = 0; when it is zero, A = 0. See
`metaphysica.modelspace.flux_relaxation`.
"""
from __future__ import annotations

import math
from fractions import Fraction
from typing import Any, Dict, Optional, Tuple, Union

from metaphysica.simulations.PM.geometry.fundamental_group import h1_of_resolution

__all__ = ["einstein_frame_power", "minimum_window", "classify",
           "spin_structure_count", "screen_report"]

Real = Union[int, float, Fraction]

SCOPE = (
    "11D counting used as an analogy for a 26D bulk; fixed shape; leading "
    "order; flux-induced Casimir energy and membrane instantons not covered."
)


def einstein_frame_power(p: int) -> Tuple[int, Fraction]:
    """(exponent of L in V, exponent of lambda in V) for energy density L^-p."""
    l_power = -7 - p
    return l_power, Fraction(l_power, 3)


def minimum_window(n: int) -> Tuple[Fraction, Fraction]:
    """Ends of the AC/B^2 window for a de Sitter minimum of x^n (A - Bx + Cx^2).

    Below the first end the minimum is negative; at the second and above there
    is no minimum.
    """
    if not isinstance(n, int) or n < 1:
        raise ValueError("n must be a positive integer, got %r" % (n,))
    return Fraction(1, 4), Fraction((n + 1) ** 2, 4 * n * (n + 2))


def classify(A: Real, B: Real, C: Real, n: int) -> str:
    """Kind of local minimum of V = x^n (A - Bx + Cx^2) on x > 0.

    Returns 'de_sitter_minimum', 'minkowski_minimum', 'ads_minimum' or
    'no_minimum'. Coefficients are compared exactly; a negative or non-finite
    one raises.
    """
    if not all(math.isfinite(v) and v >= 0 for v in (A, B, C)):
        raise ValueError("A, B, C must be finite and non-negative, got %r" % ((A, B, C),))
    low, high = minimum_window(n)
    if B == 0:
        # V = x^n (A + C x^2): rising, or identically zero. No strict minimum.
        return "no_minimum"
    if C == 0:
        # V = x^n (A - B x): at most a maximum, then a fall without bound.
        return "no_minimum"
    ratio = Fraction(A) * Fraction(C) / Fraction(B) ** 2
    if ratio >= high:
        return "no_minimum"
    if ratio > low:
        return "de_sitter_minimum"
    return "minkowski_minimum" if ratio == low else "ads_minimum"


def spin_structure_count(point: Optional[Dict[str, Any]] = None) -> int:
    """|Hom(H_1(Y), Z_2)|: the number of spin structures on the resolved quotient.

    Each free generator and each even invariant factor of H_1 doubles it.
    """
    h1 = h1_of_resolution(point)
    even = sum(1 for d in h1["invariant_factors"] if d % 2 == 0)
    return 2 ** (h1["free_rank"] + even)


def screen_report(point: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """The screen at *point* (default: the adopted, canonical point).

    With one spin structure the leading Casimir term is absent (B = 0) and
    there is no minimum. With more, B is not excluded and not computed. A or C
    then vanishes (module docstring), which leaves at most a minimum with
    negative energy: the verdict is 'no_de_sitter_minimum'.
    """
    count = spin_structure_count(point)
    casimir_allowed = count > 1
    return {
        "spin_structure_count": count,
        "leading_casimir_allowed": casimir_allowed,
        "verdict": "no_de_sitter_minimum" if casimir_allowed else "no_minimum",
        "scope": SCOPE,
    }
