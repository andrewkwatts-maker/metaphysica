"""The evaluated options for the second time in 26D (24,2) -> 13D (12,1).

One check per option of the `second_time` fork. None derives the reduction: two fail
and Sp(2,R) is an assumption. Design: ACTION_SOLUTION_DESIGN.md, "26D -> 13D".

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Tuple

import sympy as sp

from metaphysica.actions.model import Action

FAILS = "FAILS"
ASSUMPTION = "ASSUMPTION"
SHADOW_SIGNATURE = (12, 1)
SP2R_FIELD = "A_Sp2R"  # the model records no gauge group, so the field is named


def _second_factor(bulk: Action) -> Tuple[int, int]:
    """(space, time) left over once one shadow is taken out of the bulk."""
    space, time = (b - s for b, s in zip(bulk.signature, SHADOW_SIGNATURE))
    if space < 0 or time != 1:
        raise ValueError("second factor (%d,%d) does not carry one time" % (space, time))
    return space, time


def kk_mass_squared(metric_sign: int, modes: int = 3) -> List[sp.Expr]:
    """4D m^2 = g^yy n^2/R^2 of modes n = 1..modes of a massless field on a circle."""
    radius = sp.Symbol("R", positive=True)
    return [metric_sign * sp.Integer(n) ** 2 / radius ** 2 for n in range(1, modes + 1)]


def _compact_time(bulk: Action) -> Dict[str, Any]:
    _second_factor(bulk)  # raises unless there is a second time to compactify
    masses = kk_mass_squared(metric_sign=-1)  # mostly plus: a timelike g^yy is -1
    tachyonic = any(m.is_negative for m in masses)
    return {"verdict": FAILS if tachyonic else "PASS",
            "measured": [str(m) for m in masses],
            "detail": "timelike circle: m^2 = -n^2/R^2, a tachyonic tower"}


def _noncompact_product(bulk: Action) -> Dict[str, Any]:
    dim = sum(_second_factor(bulk))
    length = sp.Symbol("L", positive=True)
    volume = sp.limit(length ** dim, length, sp.oo)  # unwarped flat factor
    return {"verdict": "PASS" if volume.is_finite else FAILS,
            "measured": str(volume),
            "detail": "unwarped noncompact %dD factor: Vol_%d diverges, so M_13^11 = "
                      "M_*^24 Vol_%d is infinite" % (dim, dim, dim)}



def _sp2r_invoked(bulk: Action) -> Dict[str, Any]:
    carriers = [f.name for f in bulk.fields if f.name == SP2R_FIELD]
    if carriers:
        raise NotImplementedError(
            "%s carries Sp(2,R) field(s) %s; no ghost-decoupling check exists to "
            "judge the reduction" % (bulk.id, carriers))
    return {"verdict": ASSUMPTION, "measured": carriers,
            "detail": "%s has no Sp(2,R) gauge field: Sp(2,R) is invoked, not derived"
                      % bulk.id}


_CHECKS: Dict[str, Callable[[Action], Dict[str, Any]]] = {
    "compact_time": _compact_time,
    "noncompact_product": _noncompact_product,
    "sp2r_invoked": _sp2r_invoked,
}


def evaluate(option: str, bulk: Action) -> Dict[str, Any]:
    """Run the check of one `second_time` option against the bulk action."""
    if option not in _CHECKS:
        raise ValueError("unknown second_time option %r" % (option,))
    return {"option": option, **_CHECKS[option](bulk)}
