"""Seven-form flux against G4 flux on a closed oriented 7-manifold Y (S2).

Bases of the free parts of H^3(Y,Z) and H^4(Y,Z) pair by the cup product into a
unimodular integer matrix M (Poincare duality). A harmonic shift c of C3 (real
coefficients; the 4D axions) leaves G4 = dC3 unchanged and shifts the Page flux:

    N_eff(c) = N7 + kappa * c^T M n4,

n4 the periods of the free class of G4. The energy of the seven-form flux is
proportional to N_eff^2 at every size L, so c sits at N_eff = 0 whenever it can.
If n4 != 0 then M n4 != 0 (M invertible) and N_eff = 0 has an exact solution; if
n4 = 0, N_eff = N7 for every c.

Convention: kappa = 1/2, from d*G4 + (1/2) G4^G4 = 0 (CS term -(1/6) C^G^G). The
result uses only kappa != 0: another value rescales c.

Not covered: torsion classes of G4 (no harmonic form, not in n4, so they leave the
seven-form flux unscreened here); axions fixed by other terms (membrane instantons,
flux-induced Casimir energy, M2 charge couplings); warping and backreaction.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from fractions import Fraction
from typing import List, Sequence, Tuple

from sympy import Matrix

__all__ = ["KAPPA", "effective_flux", "relax"]

KAPPA = Fraction(1, 2)


def _coupling(n4: Sequence[int], pairing: Sequence[Sequence[int]]) -> List[int]:
    """M n4, after checking that M is square, integer and unimodular."""
    b = len(n4)
    if len(pairing) != b or any(len(row) != b for row in pairing):
        raise ValueError("pairing must be %d x %d" % (b, b))
    if not all(isinstance(v, int) for v in [*n4, *(v for row in pairing for v in row)]):
        raise TypeError("periods and pairing must be integers")
    if b and abs(Matrix(pairing).det(method="bareiss")) != 1:
        raise ValueError("pairing is not unimodular")
    return [sum(m * p for m, p in zip(row, n4)) for row in pairing]


def effective_flux(n7: Fraction, n4: Sequence[int], pairing: Sequence[Sequence[int]],
                   shift: Sequence[Fraction], kappa: Fraction = KAPPA) -> Fraction:
    """N_eff at axion values *shift*."""
    coupling = _coupling(n4, pairing)
    if len(shift) != len(n4):
        raise ValueError("shift must have length %d" % len(n4))
    if kappa == 0:
        raise ValueError("kappa must be non-zero")
    return Fraction(n7) + Fraction(kappa) * sum(
        (Fraction(c) * v for c, v in zip(shift, coupling)), Fraction(0))


def relax(n7: Fraction, n4: Sequence[int], pairing: Sequence[Sequence[int]],
          kappa: Fraction = KAPPA) -> Tuple[List[Fraction], Fraction]:
    """(shift, N_eff) minimising N_eff^2: N_eff = 0 iff n4 != 0 or n7 = 0."""
    coupling = _coupling(n4, pairing)
    if kappa == 0:
        raise ValueError("kappa must be non-zero")
    shift = [Fraction(0)] * len(n4)
    pivot = next((i for i, v in enumerate(coupling) if v), None)
    if pivot is not None:
        shift[pivot] = -Fraction(n7) / (Fraction(kappa) * coupling[pivot])
    return shift, effective_flux(n7, n4, pairing, shift, kappa)
