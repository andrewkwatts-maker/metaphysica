"""G2: 4D gravity is right (LAYOUT_GATES_1.md; readings 3, 4 and 5).

The 4D Einstein term is the bulk one times the positive internal volume, so its sign is
that of each action. Bosonic kinetic terms of the wrong sign are ghosts; spinor kinetic
terms are not sign-checked. The volume modulus of n internal dimensions is a Brans-Dicke
scalar with gamma = 1/(n+1) (`actions.controls.volume_modulus`), massless unless a mass
is declared: no code computes a mass from an action.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from typing import Any, Mapping, Optional

from metaphysica.actions.controls.volume_modulus import gamma_ppn
from metaphysica.actions.established_gravity import eh_sign
from metaphysica.actions.model import (CURVATURE, DERIVATIVE, EXP, MOSTLY_PLUS, Action, Term)
from metaphysica.modelspace.gate_background import Findings, second_time_verdict
from metaphysica.modelspace.layout import Cause, GateResult, Layout
from metaphysica.modelspace.reduction import check_record, reduce_layout

#: Cassini: gamma - 1 = (2.1 +/- 2.3)e-5.
CASSINI_CENTRE, CASSINI_SIGMA = 2.1e-5, 2.3e-5
CASSINI_REF = "Bertotti, Iess and Tortora, Nature 425 (2003) 374"
#: The declared input that gives the massless scalars a mass.
MASS_INPUT = "scalar_masses"


def cassini_excluded(gamma_minus_one: float) -> bool:
    """More than two standard deviations from the Cassini central value (reading 5)."""
    return abs(gamma_minus_one - CASSINI_CENTRE) > 2 * CASSINI_SIGMA


def _einstein(action: Action, found: Findings) -> None:
    if not any(t.factors == (CURVATURE,) and not t.open for t in action.terms):
        found.fail("action %s has no Einstein term" % action.id)
    elif eh_sign(action) != 1:
        found.fail("the Einstein term of %s has the wrong sign" % action.id)


def _form_rank(kind: str) -> Optional[int]:
    if kind.startswith("form:"):
        return int(kind[5:])
    return {"scalar": 0, "vector": 1}.get(kind)


def is_ghost(action: Action, term: Term) -> bool:
    """A closed bosonic kinetic term of the wrong sign (mostly plus: healthy is -1)."""
    fields = [f for f in term.factors if f != DERIVATIVE]
    derivatives = term.derivatives + term.factors.count(DERIVATIVE)
    if term.open or CURVATURE in fields or derivatives != 2:
        return False
    if len(fields) != 2 or fields[0] != fields[1]:
        return False
    rank = _form_rank(action.field(fields[0]).kind)
    if rank is None:
        return False
    healthy = -1 if action.convention == MOSTLY_PLUS else (-1) ** rank
    return term.sign != healthy


def _terms(action: Action, found: Findings) -> None:
    ghosts = [t.id for t in action.terms if is_ghost(action, t)]
    if ghosts:
        found.fail("action %s has ghost kinetic terms %s" % (action.id, ", ".join(ghosts)))
    open_ids = [t.id for t in action.terms if t.open]
    if open_ids:
        found.block(Cause.PHYSICS, "action %s has open terms %s"
                    % (action.id, ", ".join(open_ids)))
    potential = [t.id for t in action.terms if not t.open and _runs_the_modulus(t)]
    if potential:
        found.block(Cause.MISSING_CODE, "the modulus potential from %s of %s is not computed"
                    % (", ".join(potential), action.id))


def _runs_the_modulus(term: Term) -> bool:
    """A constant or exponential potential term would give the volume a potential."""
    return term.function == EXP or not term.factors


def _modulus(layout: Layout, dim: int, found: Findings) -> None:
    gamma = gamma_ppn(dim)
    if not cassini_excluded(float(gamma) - 1):
        return
    if MASS_INPUT in layout.declared_inputs:
        found.declared("the volume modulus of %d internal dimensions has a declared mass" % dim)
        return
    found.fail("the massless volume modulus of %d internal dimensions gives gamma = %s, "
               "excluded by Cassini (%s)" % (dim, gamma, CASSINI_REF))


def G2(layout: Layout, record: Optional[Mapping[str, Any]] = None) -> GateResult:
    check_record(layout, record)
    found = Findings()
    if not layout.actions:
        found.block(Cause.MISSING_CODE, "the layout has no action, so no Einstein term")
    for action in layout.actions:
        _einstein(action, found)
        _terms(action, found)
    if layout.bulk[1] > 1 and second_time_verdict(layout) != "PASS":
        found.block(Cause.PHYSICS, "ghosts from the second time are not ruled out, because "
                    "its removal is not derived")
    content = reduce_layout(layout, record)
    for why in content.missing + content.not_built:
        found.block(Cause.MISSING_CODE, why)
    _modulus(layout, content.internal_dim, found)
    return found.result("the Einstein term has the right sign, with no ghost and no "
                        "massless scalar that Cassini excludes")
