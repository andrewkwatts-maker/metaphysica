"""Frozen data model of an action: fields, coefficients, terms, action.

Theory-agnostic: nothing here imports `metaphysica.simulations`,
`metaphysica.generators` or `metaphysica.website`.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Optional, Tuple

# DECLARED: symbol and mass dimension are stated by the provider; no value is derived.
INPUT, DERIVED, CALIBRATED, OPEN = "INPUT", "DERIVED", "CALIBRATED", "OPEN"
DECLARED = "DECLARED"
SOURCES = (INPUT, DERIVED, CALIBRATED, OPEN, DECLARED)
MOSTLY_PLUS, MOSTLY_MINUS = "mostly_plus", "mostly_minus"
CONVENTIONS = (MOSTLY_PLUS, MOSTLY_MINUS)
KINDS = ("scalar", "vector", "spinor", "metric")
CURVATURE, DERIVATIVE = "R", "d"
HERMITIAN, HOLOMORPHIC = "hermitian", "holomorphic"
BILINEARS = (None, HERMITIAN, HOLOMORPHIC)  # None: the hermitian Psi-bar form
REDUCTION, DECLARED_SECTOR = "reduction", "declared_sector"
ORIGINS = (None, REDUCTION, DECLARED_SECTOR)
EXP = "exp"
FUNCTIONS = (None, EXP)
SU3_DIMS = (1, 3, -3)  # -3 is the conjugate representation 3bar
SU2_DIMS = (1, 2)
SINGLET = (1, 1, Fraction(0))


class ModelError(ValueError):
    """Raised when an action description is inconsistent."""


def _is_form(kind: str) -> bool:
    return kind.startswith("form:") and kind[5:].isdigit()


def _checked_rep(name: str, rep) -> Tuple[int, int, Fraction]:
    """(SU(3) dim, SU(2) dim, hypercharge); only the dimensions whose indices are computed."""
    if not isinstance(rep, tuple) or len(rep) != 3:
        raise ModelError("field %s: rep must be (su3, su2, Y), got %r" % (name, rep))
    su3, su2, y = rep
    if su3 not in SU3_DIMS or su2 not in SU2_DIMS:
        raise ModelError("field %s: rep %r needs su3 in %s and su2 in %s"
                         % (name, rep, SU3_DIMS, SU2_DIMS))
    if not isinstance(y, (int, Fraction)):
        raise ModelError("field %s: hypercharge must be an int or Fraction, got %r" % (name, y))
    return su3, su2, Fraction(y)


@dataclass(frozen=True)
class Field:
    name: str
    kind: str
    components: int
    mass_dim: Fraction
    chirality: Optional[str] = None  # "weyl" for a chiral spinor; None otherwise
    rep: Optional[Tuple[int, int, Fraction]] = None  # (su3, su2, Y); -3 is 3bar
    copies: int = 1  # identical copies (generations)

    def __post_init__(self):
        if self.chirality not in (None, "weyl"):
            raise ModelError("field %s: unknown chirality %r" % (self.name, self.chirality))
        if self.kind not in KINDS and not _is_form(self.kind):
            raise ModelError("field %s: unknown kind %r" % (self.name, self.kind))
        if self.name in (CURVATURE, DERIVATIVE):
            raise ModelError("field name %r is reserved" % self.name)
        if not isinstance(self.copies, int) or self.copies < 1:
            raise ModelError("field %s: copies must be a positive int" % self.name)
        if self.rep is None:
            return
        if self.kind not in ("spinor", "scalar"):
            raise ModelError("field %s: only a spinor or scalar takes a rep" % self.name)
        if self.kind == "spinor" and self.chirality != "weyl":
            raise ModelError("field %s: a spinor with a rep must be a Weyl spinor" % self.name)
        object.__setattr__(self, "rep", _checked_rep(self.name, self.rep))


@dataclass(frozen=True)
class Check:
    """One validation outcome, the shape used by `g2_closure`."""

    id: str
    measured: object
    holds: bool
    can_fail: bool
    source: str
    detail: str = ""

    def as_dict(self) -> dict:
        return {"id": self.id, "measured": str(self.measured), "holds": self.holds,
                "can_fail": self.can_fail, "source": self.source, "detail": self.detail}


@dataclass(frozen=True)
class Coefficient:
    symbol: str
    mass_dim: Fraction
    source: str
    provider: Optional[str] = None

    def __post_init__(self):
        if self.source not in SOURCES:
            raise ModelError("coefficient %s: unknown source %r" % (self.symbol, self.source))
        if self.source != OPEN and not self.provider:
            raise ModelError("coefficient %s: a provider is required unless OPEN" % self.symbol)


@dataclass(frozen=True)
class Term:
    id: str
    coefficient: Coefficient
    factors: Tuple[str, ...]
    derivatives: int = 0
    sign: int = 1
    open: bool = False
    latex: Optional[str] = None  # display form of the summand, without its sign
    bilinear: Optional[str] = None  # spinor bilinear form: "hermitian" or "holomorphic"
    origin: Optional[str] = None  # "reduction" or "declared_sector" (put in by hand)
    function: Optional[str] = None  # "exp": coefficient * exp(-argument * product of factors)
    argument: Optional[str] = None  # symbol of the constant in the exponent; needs function

    def __post_init__(self):
        if self.bilinear not in BILINEARS:
            raise ModelError("term %s: unknown bilinear %r" % (self.id, self.bilinear))
        if self.origin not in ORIGINS:
            raise ModelError("term %s: unknown origin %r" % (self.id, self.origin))
        if self.function not in FUNCTIONS:
            raise ModelError("term %s: unknown function %r" % (self.id, self.function))
        if self.argument is not None and self.function is None:
            raise ModelError("term %s: an argument needs a function" % self.id)
        plain = not self.derivatives and not {CURVATURE, DERIVATIVE} & set(self.factors)
        if self.function == EXP and not (self.factors and plain):
            raise ModelError("term %s: exp takes field factors only, without derivatives"
                             % self.id)


@dataclass(frozen=True)
class Action:
    id: str
    dim: int
    signature: Tuple[int, int]
    fields: Tuple[Field, ...]
    terms: Tuple[Term, ...]
    convention: str = MOSTLY_PLUS

    def __post_init__(self):
        if sum(self.signature) != self.dim:
            raise ModelError("action %s: signature %s does not sum to %d"
                             % (self.id, self.signature, self.dim))
        if self.convention not in CONVENTIONS:
            raise ModelError("action %s: unknown convention %r" % (self.id, self.convention))
        names = [f.name for f in self.fields]
        if len(set(names)) != len(names):
            raise ModelError("action %s: duplicate field names" % self.id)
        ids = [t.id for t in self.terms]
        if len(set(ids)) != len(ids):
            raise ModelError("action %s: duplicate term ids" % self.id)
        for t in self.terms:
            for f in t.factors:
                if f not in names and f not in (CURVATURE, DERIVATIVE):
                    raise ModelError("term %s: unknown field %r" % (t.id, f))
            if t.function == EXP and any(self.field(f).kind != "scalar" for f in t.factors):
                raise ModelError("term %s: exp takes scalar factors only" % t.id)

    def field(self, name: str) -> Field:
        return next(f for f in self.fields if f.name == name)

    def term_dim(self, term: Term) -> Fraction:
        """Mass dimension of a term: coefficient + fields + derivatives (R is 2)."""
        total = Fraction(term.coefficient.mass_dim) + term.derivatives
        if term.function == EXP:  # the factors form a dimensionless argument
            return total
        for f in term.factors:
            if f == CURVATURE:
                total += 2
            elif f == DERIVATIVE:
                total += 1
            else:
                total += Fraction(self.field(f).mass_dim)
        return total
