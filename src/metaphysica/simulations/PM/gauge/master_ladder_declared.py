"""The declared Standard Model and two scalars of the 4D ladder step (D-031 to D-033).

The action CONTAINS these as declared input; it does not derive them. Every term has origin
`declared_sector`. Design: docs/plan/programme/design/MASTER_ACTION_2026-12-23.md s1, s2.
chi is minimally coupled (no coupling to matter): an assumption. The neutrino mass term is
not here; `master_ladder_steps` carries it as OPEN.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from fractions import Fraction as Fr
from typing import Any, Dict, List, Tuple

from metaphysica.actions.model import (
    DECLARED, DECLARED_SECTOR, EXP, INPUT, MOSTLY_PLUS, Coefficient, Field, Term,
)

P_DECLARED = "metaphysica.simulations.PM.gauge.master_ladder_declared"
SM_DECLARED, TWO_SCALAR, CONSTANT_LAMBDA, NONE = (
    "sm_declared", "two_scalar_potential", "constant_lambda", "none")
MATTER_OPTIONS = (SM_DECLARED, NONE)
VACUUM_OPTIONS = (TWO_SCALAR, CONSTANT_LAMBDA, NONE)
COPIES = 3

# (field, (SU(3), SU(2), Y)); -3 is 3bar
WEYL_REPS = (("Q", (3, 2, Fr(1, 6))), ("uc", (-3, 1, Fr(-2, 3))), ("dc", (-3, 1, Fr(1, 3))),
             ("L", (1, 2, Fr(-1, 2))), ("ec", (1, 1, Fr(1))))
# (vector field, group, input coupling, latex of the F^2 summand)
GAUGE = (("Gl", "su3", "g3", r"\tfrac{1}{4}G^{a}_{\mu\nu}G^{a\mu\nu}"),
         ("W", "su2", "g2", r"\tfrac{1}{4}W^{i}_{\mu\nu}W^{i\mu\nu}"),
         ("B", "u1", "g1", r"\tfrac{1}{4}B_{\mu\nu}B^{\mu\nu}"))
# field: (latex, latex of its conjugate); one exponent group, or KaTeX rejects it
WEYL_LATEX = {"Q": ("Q", r"Q^{\dagger}"), "uc": ("u^{c}", r"u^{c\dagger}"),
              "dc": ("d^{c}", r"d^{c\dagger}"), "L": ("L", r"L^{\dagger}"),
              "ec": ("e^{c}", r"e^{c\dagger}")}
# (term id, coupling symbol, doublet, singlet, latex)
YUKAWA = (("yuk_u", "y_u", "Q", "uc", r"\left(y_u\, Q u^{c} H + \mathrm{h.c.}\right)"),
          ("yuk_d", "y_d", "Q", "dc", r"\left(y_d\, Q d^{c} H + \mathrm{h.c.}\right)"),
          ("yuk_e", "y_e", "L", "ec", r"\left(y_e\, L e^{c} H + \mathrm{h.c.}\right)"))

SM_PARAMETERS = (
    "g1", "g2", "g3", "y_u", "y_c", "y_t", "y_d", "y_s", "y_b", "y_e", "y_mu", "y_tau",
    "CKM theta_12", "CKM theta_13", "CKM theta_23", "CKM delta", "mu^2", "lambda_H",
    "theta_QCD (= 0, no term written)")
SCALAR_PARAMETERS = {TWO_SCALAR: ("m_sigma", "V0", "lambda_chi"),
                     CONSTANT_LAMBDA: ("m_sigma", "V0"), NONE: ()}
NOT_COVERED = ("neutrino mass", "dark matter (L_portal and L_DM have no definition)",
               "matter-antimatter asymmetry")


def _term(tid: str, symbol: str, dim: int, factors: Tuple[str, ...], latex: str,
          sign: int = -1, source: str = INPUT, **kw: Any) -> Term:
    coef = Coefficient(symbol, Fr(dim), source, P_DECLARED)
    return Term(tid, coef, factors, sign=sign, latex=latex, origin=DECLARED_SECTOR, **kw)


def _scalar_sign(convention: str) -> int:
    """Healthy scalar kinetic sign; F^2 and potential signs do not follow the convention."""
    return -1 if convention == MOSTLY_PLUS else 1


def _sm_fields() -> Tuple[Field, ...]:
    weyl = tuple(Field(n, "spinor", 2, Fr(3, 2), "weyl", rep=r, copies=COPIES)
                 for n, r in WEYL_REPS)
    vectors = tuple(Field(n, "vector", 4, Fr(1)) for n, *_ in GAUGE)
    return weyl + vectors + (Field("H", "scalar", 2, Fr(1), rep=(1, 2, Fr(1, 2))),)


def _gauge_and_matter_terms() -> List[Term]:
    out = [_term("ym_" + group, "c_ym_" + group, 0, (v, "d", v, "d"), latex)
           for v, group, _g, latex in GAUGE]
    for name, _rep in WEYL_REPS:
        psi, conjugate = WEYL_LATEX[name]
        out.append(_term("kin_" + name, "c_kin_" + name, 0, (name, name, "d"),
                         r"%s\, i\bar\sigma^{\mu} D_{\mu} %s" % (conjugate, psi),
                         sign=1, source=DECLARED))
    return out


def _higgs_terms(convention: str) -> List[Term]:
    out = [_term("higgs_kin", "c_kin_H", 0, ("H", "H", "d", "d"), r"|D H|^{2}",
                 sign=_scalar_sign(convention)),
           _term("higgs_mu2", "mu2", 2, ("H", "H"), r"\mu^{2}|H|^{2}", sign=1),
           _term("higgs_lam", "lambda_H", 0, ("H",) * 4, r"\lambda |H|^{4}")]
    return out + [_term(tid, sym, 0, (a, b, "H"), latex) for tid, sym, a, b, latex in YUKAWA]


def _sigma_terms(convention: str) -> List[Term]:
    """sigma: canonical fluctuation of log(Vol_7 Vol_2); c_sigma = m_sigma^2 / 2."""
    return [_term("sigma_kin", "c_kin_sigma", 0, ("sigma", "sigma", "d", "d"),
                  r"\tfrac{1}{2}(\partial\sigma)^{2}", sign=_scalar_sign(convention)),
            _term("sigma_mass", "c_sigma", 2, ("sigma", "sigma"),
                  r"\tfrac{1}{2}m_{\sigma}^{2}\sigma^{2}")]


def _chi_terms(convention: str) -> List[Term]:
    return [_term("chi_kin", "c_kin_chi", 0, ("chi", "chi", "d", "d"),
                  r"\tfrac{1}{2}(\partial\chi)^{2}", sign=_scalar_sign(convention)),
            _term("chi_V", "V_0", 4, ("chi",),
                  r"V_0\, e^{-\lambda_{\chi}\chi/M_{\mathrm{Pl}}}",
                  function=EXP, argument="lambda_chi")]


def _check(option: str, allowed: Tuple[str, ...], fork: str) -> None:
    if option not in allowed:
        raise ValueError("%s: unknown option %r; use one of %s" % (fork, option, allowed))


def matter(option: str, convention: str) -> Tuple[Tuple[Field, ...], Tuple[Term, ...]]:
    """Declared (fields, terms) of the matter sector; empty for `none`."""
    _check(option, MATTER_OPTIONS, "action_matter_sector")
    if option == NONE:
        return (), ()
    return _sm_fields(), tuple(_gauge_and_matter_terms() + _higgs_terms(convention))


def vacuum(option: str, convention: str) -> Tuple[Tuple[Field, ...], Tuple[Term, ...]]:
    """Declared (fields, terms) of the vacuum sector; empty for `none`."""
    _check(option, VACUUM_OPTIONS, "action_vacuum_sector")
    if option == NONE:
        return (), ()
    sigma = Field("sigma", "scalar", 1, Fr(1))
    if option == CONSTANT_LAMBDA:
        constant = _term("lambda_const", "V_0", 4, (), r"V_0")
        return (sigma,), tuple(_sigma_terms(convention) + [constant])
    return ((sigma, Field("chi", "scalar", 1, Fr(1))),
            tuple(_sigma_terms(convention) + _chi_terms(convention)))


def summary(matter_option: str, vacuum_option: str) -> Dict[str, Any]:
    """What the report states about the declared input; None-free and JSON-ready."""
    sm = matter_option == SM_DECLARED
    out: Dict[str, Any] = {
        "status": "declared input, not derived",
        "forks": {"action_matter_sector": matter_option,
                  "action_vacuum_sector": vacuum_option},
        "parameters": list(SM_PARAMETERS if sm else ()) + list(
            SCALAR_PARAMETERS[vacuum_option]),
        "assumptions": [],
    }
    if vacuum_option == TWO_SCALAR:
        out["assumptions"].append("chi couples to no matter (assumed)")
    if sm:
        out["not_covered"] = list(NOT_COVERED)
    return out
