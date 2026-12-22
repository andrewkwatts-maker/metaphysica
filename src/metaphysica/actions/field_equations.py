"""Field equations of a free action, per field as LaTeX, and checks that a vacuum solves them.

Generic and theory-agnostic. Covered terms: the Einstein-Hilbert term c R; one kinetic term
per matter field (two copies of the field plus derivatives); closed scalar potential terms
(constant, polynomial, exp); Yukawa terms (two different spinors and one scalar). Varying
Int sqrt|G| [c R + L_m] gives 2c (R_MN - (1/2) G_MN R) = T_MN; a scalar gives Box phi = 0, a
p-form potential d*F = 0 with F = dA, a spinor Gamma^M D_M Psi = 0 (the hermitian and the
holomorphic kinetic forms give the same equation, C being invertible). Any other term (a
spinor or vector mass, a higher interaction) raises, and so does every open term: these
equations are not derived for it. A Weyl kinetic term that vanishes identically in the
action's signature (`spinor_bilinears`) also raises.

Potential: V = -(sum of the potential terms, with their signs). The coefficient symbol is the
whole multiplier of the monomial (any 1/2 is inside it); an exp term is c exp(-k prod), k the
term's `argument` (default k_<term id>). A scalar with a non-singlet `rep` is complex: its
factors count in pairs as (H^dag H), and it is varied in H^dag. Sources assume canonical
kinetic terms, -(1/2)(d phi)^2 real and -|D H|^2 complex; the kinetic term's sign is used, so
Box phi = dV/dphi for the healthy mostly-plus sign. The Einstein source gains -G_MN V.

Gauge: a vector kinetic term with id ym_su3, ym_su2 or ym_u1 gives D_M F^MN = J^N, naming the
fields whose `rep` is charged under that group; any other vector beside fields with a `rep`
raises. Yukawa sources are schematic: the factor list does not fix index contractions,
conjugations (H or its dual) or phases.

The vacuum Psi = 0 (every matter field zero) has T_MN = 0 from the kinetic terms, so it solves
the equations iff the metric is Ricci-flat and no potential term (scalar factors only, no
derivative) spoils it. A closed potential term spoils it iff it has 0 or 1 scalar factors: a
constant gives T_MN proportional to G_MN, not zero, so the Ricci-flat metric fails the Einstein
equation (phi = 0 still solves Box phi = 0); a linear term gives V'(0) != 0, so phi = 0 fails
the scalar equation; a term with 2 or more factors (m^2 phi^2, phi^4) vanishes at phi = 0 with
its first derivative. An open term (`Term.open`) has no fixed form, whatever factors it lists:
it is reported as not evaluable, apart from the closed terms, and the check does not hold.
`vacuum_checks` checks a product vacuum factor by factor: an explicit metric through
`curvature.ricci_tensor`, otherwise a named certificate (a `Check` computed elsewhere, e.g. G2
holonomy implies Ricci-flat).

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

import sympy as sp

from metaphysica.actions.curvature import ricci_tensor
from metaphysica.actions.model import (CURVATURE, DERIVATIVE, EXP, HERMITIAN, SINGLET, Action,
                                       Check, Field, ModelError, Term)
from metaphysica.actions.spinor_bilinears import NONZERO, weyl_bilinears

REF = "variation of Int sqrt|G| [c R + L_kin]; Wald, General Relativity (1984), App. E"


def _symbol(name: str) -> str:
    return sp.latex(sp.Symbol(name))


def _kinetic_field(term: Term) -> Optional[str]:
    """The field of a kinetic bilinear (two copies of one field, a derivative), else None."""
    fields = [f for f in term.factors if f not in (CURVATURE, DERIVATIVE)]
    deriv = term.derivatives > 0 or DERIVATIVE in term.factors
    if CURVATURE in term.factors or not deriv or len(fields) != 2 or len(set(fields)) != 1:
        return None
    return fields[0]


GAUGE_GROUPS = {"ym_su3": "su3", "ym_su2": "su2", "ym_u1": "u1"}


@dataclass(frozen=True)
class _Terms:
    """The covered terms of an action, sorted by the equation they enter."""

    gravity: List[Term]
    kinetic: Dict[str, Term]
    potential: List[Term]
    yukawa: List[Term]


def _is_potential_term(action: Action, term: Term) -> bool:
    """Scalar factors only (or none), without derivative or curvature."""
    if term.derivatives or {CURVATURE, DERIVATIVE} & set(term.factors):
        return False
    return all(action.field(f).kind == "scalar" for f in term.factors)


def _is_yukawa(action: Action, term: Term) -> bool:
    if term.derivatives or term.function or {CURVATURE, DERIVATIVE} & set(term.factors):
        return False
    kinds = sorted(action.field(f).kind for f in term.factors)
    return kinds == ["scalar", "spinor", "spinor"] and len(set(term.factors)) == 3


def _classify(action: Action) -> _Terms:
    out = _Terms([], {}, [], [])
    for t in action.terms:
        if t.open:
            raise ValueError("field_equations: term %s of %s is open: it has no fixed form"
                             % (t.id, action.id))
        f = _kinetic_field(t)
        if t.factors == (CURVATURE,):
            out.gravity.append(t)
        elif f is not None and f not in out.kinetic:
            out.kinetic[f] = t
        elif _is_potential_term(action, t):
            out.potential.append(t)
        elif _is_yukawa(action, t):
            out.yukawa.append(t)
        else:
            raise ValueError("field_equations: term %s of %s is not a gravity, single kinetic, "
                             "potential or Yukawa term; its equation is not derived here"
                             % (t.id, action.id))
    if len(out.gravity) > 1:
        raise ValueError("field_equations: %s has %d R terms" % (action.id, len(out.gravity)))
    return out


def _is_complex(field: Field) -> bool:
    return field.rep is not None and field.rep != SINGLET


def _variable(field: Field) -> sp.Symbol:
    """What V depends on: phi for a real scalar, H^dag H for a complex one."""
    return sp.Symbol("abs2_%s" % field.name if _is_complex(field) else field.name)


def _symbol_names(action: Action) -> Dict[sp.Symbol, str]:
    return {_variable(f): r"\left(%s^{\dagger}%s\right)" % (_symbol(f.name), _symbol(f.name))
            for f in action.fields if f.kind == "scalar" and _is_complex(f)}


def _monomial(action: Action, term: Term) -> sp.Expr:
    if term.function == EXP:
        if any(_is_complex(action.field(f)) for f in term.factors):
            raise ValueError("term %s: exp of a complex scalar is not covered" % term.id)
        k = sp.Symbol(term.argument or "k_%s" % term.id)
        return sp.exp(-k * sp.Mul(*[sp.Symbol(f) for f in term.factors]))
    out = sp.Integer(1)
    for name in dict.fromkeys(term.factors):
        field, n = action.field(name), term.factors.count(name)
        if _is_complex(field):
            if n % 2:
                raise ValueError("term %s: odd power of the complex scalar %s"
                                 % (term.id, name))
            n //= 2
        out *= _variable(field) ** n
    return out


def scalar_potential(action: Action) -> sp.Expr:
    """V = -(sum of the closed potential terms of the Lagrangian)."""
    return sp.Add(*[-t.sign * sp.Symbol(t.coefficient.symbol) * _monomial(action, t)
                    for t in _classify(action).potential])


def potential_gradient(action: Action, name: str) -> sp.Expr:
    """dV/dphi for a real scalar; dV/dH^dag = V'(H^dag H) H for a complex one."""
    field = action.field(name)
    grad = sp.diff(scalar_potential(action), _variable(field))
    return grad * sp.Symbol(name) if _is_complex(field) else grad


def _yukawa_sources(action: Action, name: str, terms: _Terms) -> List[Tuple[int, str]]:
    """(Lagrangian sign, "c (partners)^dag") for each Yukawa term containing the field."""
    out = []
    for t in terms.yukawa:
        if name in t.factors:
            rest = r"\, ".join(_symbol(f) for f in t.factors if f != name)
            coef = sp.latex(sp.Symbol(t.coefficient.symbol))
            out.append((t.sign, r"%s\left(%s\right)^{\dagger}" % (coef, rest)))
    return out


def _joined(head: str, sources: Sequence[Tuple[int, str]], flip: int) -> str:
    """`head` plus each source with sign flip * its own; "0" when there is nothing."""
    out = "" if head == "0" else head
    for sign, text in sources:
        minus = sign * flip < 0
        if out:
            out += (" - " if minus else " + ") + text
        else:
            out = ("-" if minus else "") + text
    return out or "0"


def _spinor_equation(action: Action, name: str, term: Term, terms: _Terms) -> str:
    if action.field(name).chirality == "weyl":
        s, t = action.signature
        form = term.bilinear or HERMITIAN
        part = weyl_bilinears(s, t)[form]["kinetic"]
        if part != NONZERO:
            raise ValueError("term %s: the %s Weyl kinetic term is %s in signature (%d, %d); "
                             "it gives no field equation" % (term.id, form, part, s, t))
    rhs = _joined("0", _yukawa_sources(action, name, terms), -1)
    return r"\Gamma^{M} D_{M} %s = %s" % (_symbol(name), rhs)


def _scalar_equation(action: Action, name: str, term: Term, terms: _Terms) -> str:
    """D^2 phi = -s_k (dV/dphi - sum of Yukawa sources), s_k the kinetic term's sign."""
    field, sym = action.field(name), _symbol(name)
    charged = _is_complex(field) and any(t.id in GAUGE_GROUPS for t in terms.kinetic.values())
    op = r"D_{M} D^{M} %s" % sym if charged else r"\Box %s" % sym
    grad = sp.expand(-term.sign * potential_gradient(action, name))
    head = "0" if grad == 0 else sp.latex(grad, symbol_names=_symbol_names(action))
    return "%s = %s" % (op, _joined(head, _yukawa_sources(action, name, terms), term.sign))


def _charged(action: Action, group: str) -> List[str]:
    test = {"su3": lambda r: abs(r[0]) != 1, "su2": lambda r: r[1] != 1,
            "u1": lambda r: r[2] != 0}[group]
    return [f.name for f in action.fields if f.rep is not None and test(f.rep)]


def _vector_equation(action: Action, name: str, term: Term) -> str:
    group = GAUGE_GROUPS.get(term.id)
    if group is None:
        if any(f.rep is not None for f in action.fields):
            raise ValueError("term %s: no gauge group named (ym_su3, ym_su2, ym_u1), so the "
                             "current of the fields with a rep is not derived" % term.id)
        return ""
    charged = _charged(action, group)
    current = (r"J^{N}_{(\mathrm{%s})}[%s]" % (group, ", ".join(map(_symbol, charged)))
               if charged else "0")
    field = r"F = d%s" % _symbol(name) if group == "u1" else r"F = F[%s]" % _symbol(name)
    return r"D_{M} F^{MN} = %s,\quad %s" % (current, field)


def _matter_equation(action: Action, name: str, terms: _Terms) -> str:
    f, term = action.field(name), terms.kinetic[name]
    sym = _symbol(name)
    if f.kind == "spinor":
        return _spinor_equation(action, name, term, terms)
    if f.kind == "scalar":
        return _scalar_equation(action, name, term, terms)
    if f.kind == "vector" or f.kind.startswith("form:"):
        covariant = _vector_equation(action, name, term)
        if covariant:
            return covariant
        if f.kind == "vector":
            return r"\nabla_{M} F^{MN} = 0,\quad F = d%s" % sym
        return r"d{\star}F_{(%d)} = 0,\quad F = d%s" % (int(f.kind[5:]) + 1, sym)
    raise ValueError("field %s of kind %s has a kinetic term but no rule" % (name, f.kind))


def _einstein_equation(action: Action, terms: _Terms) -> str:
    g = terms.gravity[0]
    names = ", ".join(_symbol(n) for n in terms.kinetic)
    src = r"T_{MN}[%s]" % names if names else "0"
    potential = scalar_potential(action)
    if potential != 0:
        tail = r"G_{MN} V,\quad V = %s" % sp.latex(potential, symbol_names=_symbol_names(action))
        src = "%s - %s" % (src, tail) if names else "-" + tail
    sign = "-" if g.sign < 0 else ""
    return (r"%s2\,\mathrm{%s}\left(R_{MN} - \tfrac{1}{2} G_{MN} R\right) = %s"
            % (sign, g.coefficient.symbol.replace("_", r"\_"), src))


def field_equations(action: Action) -> Dict[str, str]:
    """{field name: LaTeX equation}; raises for a term or field it does not cover."""
    terms = _classify(action)
    out: Dict[str, str] = {}
    for f in action.fields:
        if f.kind == "metric":
            if not terms.gravity:
                raise ValueError("metric %s of %s has no R term" % (f.name, action.id))
            out[f.name] = _einstein_equation(action, terms)
        elif f.name in terms.kinetic:
            out[f.name] = _matter_equation(action, f.name, terms)
        else:
            raise ValueError("field %s of %s has no kinetic term" % (f.name, action.id))
    return out


@dataclass(frozen=True)
class Factor:
    """One factor of a product vacuum: an explicit metric, or a named Ricci-flat certificate."""

    name: str
    dim: int
    metric: Optional[sp.Matrix] = None
    coords: Tuple = ()
    certificate: Optional[Check] = None

    def __post_init__(self):
        if (self.metric is None) == (self.certificate is None):
            raise ModelError("factor %s: give exactly one of metric and certificate" % self.name)
        if self.metric is not None and (self.metric.shape != (self.dim, self.dim)
                                        or len(self.coords) != self.dim):
            raise ModelError("factor %s: metric or coordinates do not match dim %d"
                             % (self.name, self.dim))


def _ricci_flat(action: Action, fac: Factor) -> Check:
    cid = "vacuum_ricci_flat:%s:%s" % (action.id, fac.name)
    if fac.certificate is not None:
        c = fac.certificate
        return Check(cid, c.measured, c.holds, True, c.source, "certificate %s" % c.id)
    ric = ricci_tensor(fac.metric, list(fac.coords), simp=sp.simplify)
    inv = fac.metric.inv()
    scalar = sp.simplify(sum(inv[a, b] * ric[a, b] for a in range(fac.dim)
                             for b in range(fac.dim)))
    flat = all(sp.simplify(e) == 0 for e in ric)
    return Check(cid, str(scalar), flat, True, REF, "R_MN of the explicit metric; R = %s" % scalar)


POTENTIAL_RULES = (
    ("constant", "T_MN proportional to G_MN, not zero: the Ricci-flat metric fails the Einstein "
                 "equation"),
    ("linear", "V'(0) != 0: phi = 0 fails the scalar equation"),
    ("open", "no fixed form: not evaluable"),
)
EXP_RULE = ("exp", "V(0) and V'(0) != 0: the Einstein and scalar equations both fail")


def _spoils_vacuum(term: Term, action: Action) -> bool:
    """A closed potential term with 0 or 1 scalar factors (constant or linear), or any exp.

    An open term is never read as a potential: its listed factors are not its form.
    """
    if term.open or CURVATURE in term.factors or DERIVATIVE in term.factors or term.derivatives:
        return False
    scalar_only = all(action.field(f).kind == "scalar" for f in term.factors)
    return scalar_only and (term.function == EXP or len(term.factors) <= 1)


def _potential_check(action: Action) -> Check:
    """Holds iff no closed constant or linear potential term and no open term is present.

    `measured` names the closed terms, then the open ones under "not evaluable (open)".
    """
    spoil = [t for t in action.terms if _spoils_vacuum(t, action)]
    found = {"constant": [t.id for t in spoil if not t.factors],
             "linear": [t.id for t in spoil if t.factors and t.function is None],
             "open": [t.id for t in action.terms if t.open],
             "exp": [t.id for t in spoil if t.function == EXP]}
    rules = POTENTIAL_RULES + ((EXP_RULE,) if found["exp"] else ())
    parts = [",".join(t.id for t in spoil)] if spoil else []
    if found["open"]:
        parts.append("not evaluable (open): " + ",".join(found["open"]))
    detail = "; ".join("%s term (%s): %s" % (kind, why, ",".join(found[kind]) or "none")
                       for kind, why in rules)
    return Check("vacuum_potential:%s" % action.id, "; ".join(parts) or "none", not parts, True,
                 REF, detail + "; none may be present")


def vacuum_checks(action: Action, factors: Sequence[Factor],
                  background: Optional[Mapping[str, object]] = None) -> List[Check]:
    """Every factor Ricci-flat, every matter field zero, no constant, linear or open term.

    Each check can fail. A closed potential term of degree 2 or more (m^2 phi^2) passes: it
    vanishes with its first derivative at phi = 0. An open term never passes: it is not
    evaluable.
    """
    if sum(f.dim for f in factors) != action.dim:
        raise ModelError("vacuum of %s: factor dimensions sum to %d, not %d"
                         % (action.id, sum(f.dim for f in factors), action.dim))
    bg = dict(background or {})
    unknown = set(bg) - {f.name for f in action.fields}
    if unknown:
        raise ModelError("vacuum of %s: background for unknown fields %s" % (action.id, unknown))
    out = [_ricci_flat(action, fac) for fac in factors]
    for f in action.fields:
        if f.kind == "metric":
            continue
        v = bg.get(f.name, 0)
        out.append(Check("vacuum_matter:%s:%s" % (action.id, f.name), str(v), v == 0, True, REF,
                         "T_MN = 0 needs %s = 0 on this vacuum" % f.name))
    out.append(_potential_check(action))
    return out
