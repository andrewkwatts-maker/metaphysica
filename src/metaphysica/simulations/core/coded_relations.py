"""Ledger rows that the code computes from, or identically to, another row.

`free_set` counts one quantity once. Each entry below was read in the producing
code: the removed row is an alias of the kept row, an exact invertible function
of it, or the same closed form on the same typed anchor. Equal values are never
a reason: a pair enters by being named here. The value check is a veto only, so
that a relation the artifact no longer satisfies returns the row to the free
set.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import math
from typing import Any, Callable, Dict, NamedTuple

__all__ = ["CODED_RELATIONS", "CodedRelation", "verify_coded_relations"]

#: Both sides come from one build of one expression: float noise only.
_REL_TOL = 1e-9


class CodedRelation(NamedTuple):
    removed: str
    kept: str
    #: maps the kept row's value to the removed row's value
    transform: Callable[[float], float]
    #: True for a change of value (a formula), False for the same number
    is_formula: bool
    why: str


def _same(x: float) -> float:
    return x


CODED_RELATIONS = (
    CodedRelation(
        "geometry.alpha_gut", "geometry.alpha_gut_inv",
        lambda x: 1.0 / x, True,
        "GeometricAnchors.alpha_gut returns 1.0 / alpha_gut_inv"),
    CodedRelation(
        "geometry.M_star", "geometry.m_planck_4d",
        lambda x: x / math.sqrt(8.0 * math.pi), True,
        "GeometricAnchors.M_star returns m_planck_4d / sqrt(8 pi)"),
    CodedRelation(
        "constants.demiurgic_coupling", "constants.k_gimel", _same, False,
        "paper/abstract.py sets both from _k_gimel_at_anchor()"),
    CodedRelation(
        "electromagnetic.alpha_inv", "geometry.alpha_inverse", _same, False,
        "alpha_rigor and GeometricAnchors.alpha_inverse code one closed form, "
        "k_gimel^2 - b3/phi + phi/(4 pi), on the typed anchor 24"),
    CodedRelation(
        "geometry.mu_pe", "fermion.mass_ratio_proton_electron", _same, False,
        "GeometricAnchors.mu_pe and particle/mass_ratio.py code one closed "
        "form with one fitted factor 1.5427971665, on the typed anchor 24"),
    CodedRelation(
        "algebra.e8_hidden_condensate", "algebra.gaugino_W_np_1", _same, False,
        "e8x8_splitting reads algebra.gaugino_W_np_1 and returns it"),
    CodedRelation(
        "algebra.gaugino_lambda_eff", "algebra.gaugino_W_np_1", _same, False,
        "gaugino_condensation assigns lambda_eff = W1"),
    CodedRelation(
        "algebra.e8_portal_coupling", "algebra.e7_alpha_leak", _same, False,
        "E8xE8.portal_coupling() returns E7_56.ALPHA_LEAK, the constant "
        "e7_representation registers"),
)


def _value(params: Dict[str, Any], name: str):
    row = params.get(name)
    return row.get("value") if isinstance(row, dict) else None


def verify_coded_relations(params: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Check each relation against `params`. A missing value is not a pass."""
    out: Dict[str, Dict[str, Any]] = {}
    for rel in CODED_RELATIONS:
        actual = _value(params, rel.removed)
        source = _value(params, rel.kept)
        reproduced = False
        if actual is not None and source:
            reproduced = math.isclose(rel.transform(source), actual,
                                      rel_tol=_REL_TOL, abs_tol=0.0)
        out[rel.removed] = {"kept": rel.kept, "is_formula": rel.is_formula,
                            "why": rel.why, "reproduced": reproduced}
    return out
