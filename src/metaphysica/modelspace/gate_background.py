"""G1: the background solves the equations (LAYOUT_GATES_1.md; readings 2, 4 and 6).

1. The internal space solves the field equations of each of the layout's actions: a zero
   residual on an explicit flat (or surface) metric, or the checked Joyce theorem.
2. A second time must be removed with the engine's own second-time verdict PASS, and a
   4D action, where one is given, must hold the zero modes of the bulk fields.
A part of the reduction that is not built leaves the 4D field content unknown, so the
gate cannot PASS (reading 1); a FAIL from another part stands.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Any, List, Mapping, Optional, Tuple, Union

import sympy as sp

from metaphysica.actions.field_equations import Factor, vacuum_checks
from metaphysica.actions.model import Action, Check
from metaphysica.modelspace.layout import Cause, GateResult, Layout, LayoutError, Piece, Status
from metaphysica.modelspace.reduction import check_record, reduce_layout
from metaphysica.simulations.core.variants import resolve
from metaphysica.simulations.PM.gauge import second_time
from metaphysica.simulations.PM.gauge.master_ladder_vacuum import _SURFACES
from metaphysica.simulations.PM.geometry.b3_path import seed_values
from metaphysica.simulations.PM.geometry.g2_closure import closure_report

THEOREM = "CLOSED_BY_THEOREM"


class Findings:
    """Collects what a gate found. FAIL beats NOT_EVALUABLE beats HOLDS_BY_INPUT."""

    def __init__(self) -> None:
        self.fails: List[str] = []
        self.blocks: List[Tuple[Cause, str]] = []
        self.inputs: List[str] = []

    def fail(self, sentence: str) -> None:
        self.fails.append(sentence)

    def block(self, cause: Cause, sentence: str) -> None:
        self.blocks.append((cause, sentence))

    def declared(self, sentence: str) -> None:
        self.inputs.append(sentence)

    def result(self, passed: str) -> GateResult:
        if self.fails:
            return GateResult(Status.FAIL, reason=_sentence(self.fails))
        if self.blocks:
            missing = any(c is Cause.MISSING_CODE for c, _ in self.blocks)
            cause = Cause.MISSING_CODE if missing else Cause.PHYSICS
            return GateResult(Status.NOT_EVALUABLE, cause,
                              _sentence([s for _, s in self.blocks]))
        if self.inputs:
            return GateResult(Status.HOLDS_BY_INPUT, reason=_sentence(self.inputs))
        return GateResult(Status.PASS, reason=_sentence([passed]))


def _sentence(parts: List[str]) -> str:
    return "; ".join(dict.fromkeys(parts)) + "."


def second_time_verdict(layout: Layout) -> Optional[str]:
    """The engine's verdict on removing the second time; None without a bulk action."""
    if not layout.actions:
        return None
    return second_time.evaluate(resolve("second_time"), layout.actions[0])["verdict"]


def _joyce_factor(piece: Piece) -> Union[Factor, str]:
    report = closure_report()
    if report["verdict"] != THEOREM:
        return "the Joyce hypotheses are not all checked (%s)" % report["first_failure"]
    b3, b2 = seed_values(report["seed"])
    if dict(piece.betti or ()) != {2: b2, 3: b3}:
        return "the theorem was checked for seed %s, not for %s" % (report["seed"], piece.name)
    check = Check("g2_closure", report["verdict"], True, True, "Joyce 2000; D-023")
    return Factor(piece.name, piece.dim, certificate=check)


def _flat(name: str, dim: int, times: int = 0) -> Factor:
    metric = sp.diag(*([-1] * times + [1] * (dim - times)))
    return Factor(name, dim, metric, sp.symbols("%s_0:%d" % (name, dim)))


def internal_factor(piece: Piece) -> Union[Factor, str]:
    """The vacuum factor of one internal piece, or why there is no evidence for it."""
    if piece.kind in ("flat_torus", "flat_orbifold"):
        return _flat(piece.name, piece.dim)
    if piece.kind == "g2_joyce":
        return _joyce_factor(piece)
    if piece.kind == "surface" and piece.name in _SURFACES:
        metric, coords, _ranges = _SURFACES[piece.name]()
        return Factor(piece.name, piece.dim, metric, tuple(coords))
    return "no metric or theorem for %s of kind %r" % (piece.name, piece.kind)


def _vacuum(action: Action, factors: List[Factor], found: Findings) -> None:
    open_ids = [t.id for t in action.terms if t.open]
    if open_ids:
        found.block(Cause.PHYSICS, "action %s has open terms %s"
                    % (action.id, ", ".join(open_ids)))
    closed = replace(action, terms=tuple(t for t in action.terms if not t.open))
    extra = action.dim - sum(f.dim for f in factors)
    if extra < 0:
        raise LayoutError("action %s has fewer dimensions than the background" % action.id)
    if extra:  # the other shadow: explicit flat, carrying the remaining times
        factors = factors + [_flat("rest", extra, action.signature[1] - 1)]
    bad = [c.id for c in vacuum_checks(closed, factors) if not c.holds]
    if bad:
        found.fail("the background does not solve %s (%s)" % (action.id, ", ".join(bad)))


def _equations(layout: Layout, found: Findings) -> None:
    factors = [internal_factor(p) for p in layout.internal]
    for why in (f for f in factors if isinstance(f, str)):
        found.block(Cause.MISSING_CODE, why)
    if not layout.actions:
        found.block(Cause.MISSING_CODE, "the layout has no action")
    if any(isinstance(f, str) for f in factors):
        return
    spacetime = _flat("R31", 4, 1)
    for action in layout.actions:
        _vacuum(action, [spacetime] + factors, found)


def _steps(layout: Layout, record: Optional[Mapping[str, Any]], found: Findings) -> None:
    if layout.bulk[1] > 1:
        verdict = second_time_verdict(layout)
        if verdict is None:
            found.block(Cause.MISSING_CODE, "no bulk action to judge the second time")
        elif verdict != "PASS":
            found.fail("the second time is not removed by the action (engine verdict %s)"
                       % verdict)
    content = reduce_layout(layout, record)
    for why in content.missing + content.not_built:
        found.block(Cause.MISSING_CODE, why)
    if content.counts is not None and layout.reduced_action is not None:
        _compare(layout.reduced_action, content.counts, found)


def _compare(action: Action, modes: Mapping[str, int], found: Findings) -> None:
    """A given 4D action must hold the zero modes (4D 3-forms carry no modes)."""
    have: dict = {}
    for f in action.fields:
        have[f.kind] = have.get(f.kind, 0) + f.copies
    have.pop("form:3", None)
    if "gravitino" in modes:  # actions have no gravitino field kind
        found.block(Cause.MISSING_CODE, "comparing a 4D action with gravitini not built")
        return
    want = {k: v for k, v in modes.items() if k != "form:3"}
    if have != want:
        found.fail("the 4D field content %s is not the zero-mode content %s" % (have, want))


def G1(layout: Layout, record: Optional[Mapping[str, Any]] = None) -> GateResult:
    check_record(layout, record)
    found = Findings()
    _equations(layout, found)
    _steps(layout, record, found)
    return found.result("the background solves every action of the layout and every step "
                        "down follows from it")
