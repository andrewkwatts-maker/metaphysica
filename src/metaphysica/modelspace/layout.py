"""Layouts of round 1 (`docs/plan/programme/search/LAYOUT_GATES_1.md`) and gate statuses.

A layout is a bulk signature, a split, an internal space, the bulk field content and
a gauge source. Signatures, Betti numbers and group orders come from the engine or
from a D-028 record. Each layout is judged on its own reduced 4D action
(readings, item 1). No 4D action object is built, so every builder gives
`reduced_action=None`; `actions` holds the higher-dimensional actions above it
(bulk first, then the shadow's), which `reduction` and the gates read.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from math import comb
from typing import Any, Mapping, Optional, Tuple, Union

from metaphysica.actions.controls.g2_zero_modes import SUGRA_11D
from metaphysica.actions.model import Action, Coefficient, Term
from metaphysica.generators.formula_lint import DIMENSION_SIGNATURES
from metaphysica.simulations.core.variants import resolve
from metaphysica.simulations.PM.gauge import master_ladder, second_time
from metaphysica.simulations.PM.geometry.b3_path import seed_values
from metaphysica.simulations.PM.geometry.g2_closure import gamma_elements, phi_for

GATES = ("G1", "G2", "G3", "G4", "G5")
GAUGE_SOURCES = ("none", "singular_loci")
TIME_REMOVAL = "second_time_removal"
#: The Joyce seed named Y_7 (b2, b3) = (12, 43) in the gates file.
Y7_SEED = "seed_43_joyce"
_ID = re.compile(r"(?:L[012]|L[34]:(?P<cls>[^:\s]+))")


class LayoutError(ValueError):
    """A layout or gate result that is not well formed."""


class Status(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    PROVISIONAL = "PROVISIONAL"
    NOT_EVALUABLE = "NOT_EVALUABLE"
    HOLDS_BY_INPUT = "HOLDS_BY_INPUT"
    ERROR = "ERROR"


class Cause(Enum):
    MISSING_CODE = "missing code"
    PHYSICS = "physics"


@dataclass(frozen=True)
class GateResult:
    """One gate's outcome; `cause` is given exactly when it is NOT_EVALUABLE."""

    status: Status
    cause: Optional[Cause] = None
    reason: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.status, Status):
            raise LayoutError("not a status: %r" % (self.status,))
        if (self.status is Status.NOT_EVALUABLE) != isinstance(self.cause, Cause):
            raise LayoutError("a cause goes with NOT_EVALUABLE and nothing else: %s, %r"
                              % (self.status.value, self.cause))


def class_of(layout_id: str) -> Optional[str]:
    """The D-028 class id inside a layout id (None for L0, L1, L2); refuses other ids."""
    match = _ID.fullmatch(layout_id)
    if match is None:
        raise LayoutError("unknown layout id %r" % (layout_id,))
    return match.group("cls")


@dataclass(frozen=True)
class Piece:
    """One factor of the internal space; `betti` holds (degree, number) pairs."""

    name: str
    kind: str
    dim: int
    betti: Optional[Tuple[Tuple[int, int], ...]] = None
    resolved_betti: Optional[Tuple[Tuple[int, int], ...]] = None


@dataclass(frozen=True)
class Layout:
    id: str
    bulk: Tuple[int, int]  # (space, time)
    split: Tuple[Tuple[int, int], ...]  # the shadows; one entry means no split
    internal: Tuple[Piece, ...]
    fields: Tuple[str, ...]
    gauge_source: str
    class_id: Optional[str]
    gamma_order: int
    declared_inputs: Tuple[str, ...]
    reduced_action: Optional[Action] = None
    actions: Tuple[Action, ...] = ()  # bulk action first, then the shadow's

    def __post_init__(self) -> None:
        if class_of(self.id) != self.class_id:
            raise LayoutError("class id %r does not match layout %s" % (self.class_id, self.id))
        self._check_dimensions()
        if self.gauge_source not in GAUGE_SOURCES:
            raise LayoutError("unknown gauge source %r" % (self.gauge_source,))
        if not self.fields:
            raise LayoutError("%s has no bulk fields" % self.id)
        if type(self.gamma_order) is not int or self.gamma_order < 1:
            raise LayoutError("group order %r is not a positive integer" % (self.gamma_order,))
        if len(set(self.declared_inputs)) != len(self.declared_inputs):
            raise LayoutError("a declared input is listed twice: %s" % (self.declared_inputs,))
        self._check_reduced()
        self._check_actions()

    def _check_actions(self) -> None:
        for index, action in enumerate(self.actions):
            allowed = (self.bulk,) if index == 0 else self.split
            if not isinstance(action, Action) or action.signature not in allowed:
                raise LayoutError("action %d of %s has a signature outside %s"
                                  % (index, self.id, allowed))

    def _check_dimensions(self) -> None:
        if not self.split or not self.internal:
            raise LayoutError("%s needs a split and an internal space" % self.id)
        total = tuple(map(sum, zip(*self.split)))
        if total != self.bulk:
            raise LayoutError("shadows sum to %s, not the bulk %s" % (total, self.bulk))
        if any(p.dim < 1 for p in self.internal):
            raise LayoutError("an internal piece has dimension below 1")
        want = 4 + sum(p.dim for p in self.internal)
        for space, time in self.split:
            if time != 1:
                raise LayoutError("shadow (%d,%d) does not have one time" % (space, time))
            if space + time != want:
                raise LayoutError("shadow (%d,%d) is not 4 + internal = %d" % (space, time, want))

    def _check_reduced(self) -> None:
        action = self.reduced_action
        if action is None:
            return
        if not isinstance(action, Action) or (action.dim, action.signature) != (4, (3, 1)):
            raise LayoutError("the reduced action of %s is not a (3,1) action" % self.id)


# ------------------------------------------------------------------ pieces

def _pairs(betti) -> Tuple[Tuple[int, int], ...]:
    return tuple((degree, int(number)) for degree, number in enumerate(betti))


def _y7() -> Piece:
    b3, b2 = seed_values(Y7_SEED)
    return Piece("Y_7", "g2_joyce", master_ladder.INTERNAL_FACTORS[0], ((2, b2), (3, b3)))


def _t2() -> Piece:
    dim = master_ladder.INTERNAL_FACTORS[1]
    return Piece("T^2", "flat_torus", dim, _pairs(comb(dim, k) for k in range(dim + 1)))


def _y7_order() -> int:
    """Order of the group whose quotient is resolved to give Y_7 (readings, item 8)."""
    return len(gamma_elements(phi_for()))


def _orbifold(record: Mapping[str, Any]) -> Piece:
    """T^7/Gamma from its D-028 record; a record with an error has no Betti numbers."""
    flat, resolved = record.get("flat_betti"), record.get("betti")
    if flat is None and not record.get("error"):
        raise LayoutError("record of class %r has neither flat_betti nor an error"
                          % (record.get("class"),))
    return Piece("T^7/Gamma", "flat_orbifold", master_ladder.INTERNAL_FACTORS[0],
                 None if flat is None else _pairs(flat),
                 None if resolved is None else _pairs(resolved))


def _checked_record(class_id: Union[int, str], record: Mapping[str, Any]) -> str:
    missing = [k for k in ("class", "order") if k not in record]
    if missing:
        raise LayoutError("D-028 record lacks %s" % ", ".join(missing))
    if str(record["class"]) != str(class_id):
        raise LayoutError("record is of class %s, not %s" % (record["class"], class_id))
    return str(class_id)


# ------------------------------------------------------------------ actions

def _ladder_actions() -> Tuple[Action, Action]:
    """The engine's bulk (24,2) and shadow (12,1) actions."""
    ladder = master_ladder.build_ladder(master_ladder.resolve_options())
    return ladder.steps[0].action, ladder.steps[1].action


def sugra_action() -> Action:
    """The bosonic terms and gravitino kinetic term of 11D supergravity (Cremmer, Julia
    and Scherk, Phys. Lett. B76 (1978) 409); declared, mostly plus."""
    def term(tid, factors, sign=1):
        coefficient = Coefficient("k_" + tid, 9 if tid == "R" else 0, "DECLARED",
                                  "Cremmer-Julia-Scherk 1978")
        return Term(tid, coefficient, factors, sign=sign)

    terms = (term("R", ("R",)), term("C_kin", ("C", "C", "d", "d"), -1),
             term("psi_kin", ("psi", "psi", "d")),
             term("CS", ("C", "d", "C", "d", "C")))
    return Action("SUGRA11", 11, DIMENSION_SIGNATURES[11], SUGRA_11D, terms)


# ------------------------------------------------------------------ builders

def _second_time_inputs() -> Tuple[str, ...]:
    """The declared input, unless the option in force derives the removal."""
    ladder = master_ladder.build_ladder(master_ladder.resolve_options())
    verdict = second_time.evaluate(resolve("second_time"), ladder.steps[0].action)["verdict"]
    return () if verdict == "PASS" else (TIME_REMOVAL,)


def _two_shadows(layout_id: str, internal: Tuple[Piece, ...], gauge: str,
                 class_id: Optional[str], order: int) -> Layout:
    shadow = second_time.SHADOW_SIGNATURE
    return Layout(layout_id, DIMENSION_SIGNATURES[26], (shadow, shadow), internal,
                  ("metric", "weyl_spinor"), gauge, class_id, order, _second_time_inputs(),
                  actions=_ladder_actions())


def _m_theory(layout_id: str, internal: Piece, gauge: str,
              class_id: Optional[str], order: int) -> Layout:
    bulk = DIMENSION_SIGNATURES[11]
    return Layout(layout_id, bulk, (bulk,), (internal,),
                  tuple(f.kind for f in SUGRA_11D), gauge, class_id, order, (),
                  actions=(sugra_action(),))


def build_l0() -> Layout:
    return _two_shadows("L0", (_y7(), _t2()), "none", None, _y7_order())


def build_l1() -> Layout:
    bulk = second_time.SHADOW_SIGNATURE
    return Layout("L1", bulk, (bulk,), (_y7(), _t2()), ("metric", "dirac_spinor"),
                  "none", None, _y7_order(), (), actions=_ladder_actions()[1:])


def build_l2() -> Layout:
    return _m_theory("L2", _y7(), "none", None, _y7_order())


def build_l3(class_id: Union[int, str], record: Mapping[str, Any]) -> Layout:
    cls = _checked_record(class_id, record)
    return _two_shadows("L3:" + cls, (_orbifold(record), _t2()), "singular_loci",
                        cls, record["order"])


def build_l4(class_id: Union[int, str], record: Mapping[str, Any]) -> Layout:
    cls = _checked_record(class_id, record)
    return _m_theory("L4:" + cls, _orbifold(record), "singular_loci", cls, record["order"])
