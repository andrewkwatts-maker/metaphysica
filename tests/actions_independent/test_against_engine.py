"""The engine's master-action claims against `derive` (rules S4); each check has a control.

The engine prints its field equations as LaTeX, so check 1 matches the printed equation
against the same form rebuilt from `derive`, whose tensors are compared with its variation.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction as Fr

import pytest
import sympy as sp

from metaphysica.actions import spinor_bilinears as sb
from metaphysica.actions.controls import volume_modulus as vm
from metaphysica.actions.established_gauge import anomaly_compute, anomaly_sums
from metaphysica.actions.field_equations import field_equations, scalar_potential
from metaphysica.actions.model import INPUT, Action, Coefficient, Field, Term
from metaphysica.actions.spinors import majorana_allowed, majorana_weyl_allowed
from metaphysica.simulations.PM.gauge import master_ladder_consistency as C
from metaphysica.simulations.PM.gauge import master_ladder_steps as S

from . import derive as d

M2, LAM4, CONST, COUP = sp.symbols("msq lam4 K c")
A4 = S.action_4("mostly_plus", "sm_declared", "two_scalar_potential")


def _potential(phi):
    return CONST + M2 * phi ** 2 / 2 + LAM4 * phi ** 4


def _term(tid, symbol, factors, sign):
    return Term(tid, Coefficient(symbol, Fr(0), INPUT, "test"), factors, sign=sign)


def _toy(dim):
    fields = (Field("G", "metric", 1, Fr(0)), Field("phi", "scalar", 1, Fr(1)))
    terms = (_term("R", "c", ("R",), 1), _term("kin", "k", ("phi", "phi", "d", "d"), -1),
             _term("v0", "K", (), -1), _term("v2", "half_msq", ("phi", "phi"), -1),
             _term("v4", "lam4", ("phi",) * 4, -1))
    return Action("toy", dim, (dim - 1, 1), fields, terms)


# --- 1: Einstein and scalar equations -------------------------------------------------------

@pytest.mark.parametrize("dim", [4, 6])
def test_variation_gives_the_tensor_equations(dim):
    out = d.scalar_gravity(dim, _potential, COUP)
    assert sp.simplify(out["E00"] - out["tensor00"]) == 0
    assert sp.simplify(out["Eii"] - out["tensorii"]) == 0
    assert sp.simplify(out["scalar"] - out["box_minus_dV"]) == 0


@pytest.mark.parametrize("dim", [4, 6])
def test_engine_prints_those_equations(dim):
    action = _toy(dim)
    v = scalar_potential(action).subs(sp.Symbol("half_msq"), M2 / 2)
    phi = sp.Symbol("phi")
    assert sp.simplify(v - _potential(phi)) == 0
    eqs = field_equations(action)
    printed = scalar_potential(action)
    assert eqs["G"] == (r"2\,\mathrm{c}\left(R_{MN} - \tfrac{1}{2} G_{MN} R\right) = "
                        r"T_{MN}[\phi] - G_{MN} V,\quad V = %s" % sp.latex(printed))
    assert eqs["phi"] == r"\Box \phi = %s" % sp.latex(sp.expand(sp.diff(printed, phi)))


def test_control_wrong_kinetic_sign_breaks_the_equations():
    out = d.scalar_gravity(4, _potential, COUP, kinetic_sign=1)
    assert sp.simplify(out["E00"] - out["tensor00"]) != 0
    assert sp.simplify(out["scalar"] - out["box_minus_dV"]) != 0


# --- 2: volume modulus ----------------------------------------------------------------------

@pytest.mark.parametrize("n", range(1, 23))
def test_modulus_kinetic_term_and_gamma(n):
    K = d.einstein_frame_kinetic(n)
    assert K == sp.Rational(n * (n + 2), 2) and K > 0
    # engine: Brans-Dicke omega with ln(phi) = n psi gives K = (omega + 3/2) n^2
    assert (vm.omega(n) + sp.Rational(3, 2)) * n ** 2 == K
    assert d.gamma_linearised(n) == vm.gamma_ppn(n) == sp.Rational(1, n + 1)


@pytest.mark.parametrize("n", [1, 9, 22])
def test_control_gr_gamma_and_ghost_sign_are_rejected(n):
    assert d.gamma_linearised(n) != 1
    assert (vm.omega(n) + sp.Rational(3, 2)) * n ** 2 != -d.einstein_frame_kinetic(n)


def test_ladder_gamma_massless_matches_the_linearised_result():
    massless = replace(A4, terms=tuple(t for t in A4.terms if t.id != "sigma_mass"))
    measured = C._ppn(massless)["measured"]
    n = S.action_13(A4.convention).dim - A4.dim
    assert n == 9
    assert measured["gamma"] == pytest.approx(float(d.gamma_linearised(n)), rel=1e-12)
    a = d.scalar_coupling_strength(n)
    assert a == sp.Rational(n, n + 2)
    assert (1 - a) / (1 + a) == d.gamma_linearised(n)
    assert not C._ppn(massless)["holds"] and C._ppn(A4)["holds"]


# --- 3: anomalies ---------------------------------------------------------------------------

def _engine_content(action):
    return [(f.name,) + f.rep for f in action.fields
            if f.kind == "spinor" and f.rep is not None for _ in range(f.copies)]


def test_anomalies_vanish_and_match_the_engine():
    mine = d.anomalies(d.GENERATION)
    assert all(v == 0 for v in mine.values())
    assert anomaly_sums(_engine_content(A4)) == {k: 3 * v for k, v in mine.items()}
    assert {f.name: f.rep for f in A4.fields if f.kind == "spinor" and f.rep} == d.GENERATION
    assert anomaly_compute(A4)[1]


def test_control_one_changed_hypercharge_is_anomalous_in_both():
    bad = dict(d.GENERATION, ec=(1, 1, Fr(2)))
    mine = d.anomalies(bad)
    assert (mine["U1^3"], mine["grav^2 U1"]) == (7, 1)
    fields = tuple(replace(f, rep=bad["ec"]) if f.name == "ec" else f for f in A4.fields)
    broken = replace(A4, fields=fields)
    assert not anomaly_compute(broken)[1]
    assert anomaly_sums(_engine_content(broken)) == {k: 3 * v for k, v in mine.items()}


# --- 4: scalar potential --------------------------------------------------------------------

MU2, LAM, MS2, V0, LC = sp.symbols("mu2 lambda_H m2_sigma V_0 lambda_chi", positive=True)


def _engine_v():
    closed = replace(A4, terms=tuple(t for t in A4.terms if not t.open))
    names = {"mu2": MU2, "lambda_H": LAM, "c_sigma": MS2 / 2, "V_0": V0, "lambda_chi": LC}
    v = scalar_potential(closed)
    return v.xreplace({s: names[s.name] for s in v.free_symbols if s.name in names})


def test_potential_and_minimum_match():
    mine = d.vacuum_of(MU2, LAM, MS2, V0, LC)
    chi = sp.Symbol("chi", real=True)
    assert mine["v2"] == MU2 / LAM
    assert sorted(mine["mass"].eigenvals(multiple=True), key=str) == sorted(
        [0, 0, 0, 2 * MU2, MS2, LC ** 2 * V0 * sp.exp(-LC * chi)], key=str)
    assert mine["chi_slope"] != 0  # chi has no stationary point
    engine = _engine_v()
    at_min = engine.xreplace({sp.Symbol("abs2_H"): mine["v2"] / 2, sp.Symbol("sigma"): 0,
                              sp.Symbol("chi"): chi})
    assert sp.simplify(at_min - mine["value"]) == 0
    result = C._stable_minimum(A4)
    assert result["holds"] and sp.sympify(result["measured"]["v^2"]).free_symbols
    assert result["measured"]["d2V/dx2"] == "2*lambda_H"


def test_control_tachyonic_and_unbounded_potentials_are_rejected():
    assert -MS2 in d.vacuum_of(MU2, LAM, -MS2, V0, LC)["mass"].eigenvals()
    with pytest.raises(ArithmeticError):
        d.vacuum_of(MU2, -LAM, MS2, V0, LC)
    flipped = replace(A4, terms=tuple(replace(t, sign=1) if t.id == "higgs_lam" else t
                                      for t in A4.terms))
    assert not C._stable_minimum(flipped)["holds"]


def _vacuum_energy_offset(mu2, lam):
    """V at the declared minimum minus the chi term, the only energy the expansion history uses."""
    value = d.vacuum_of(mu2, lam, MS2, V0, LC)["value"]
    return sp.simplify(value - V0 * sp.exp(-LC * sp.Symbol("chi", real=True)))


def test_higgs_offset_is_exactly_minus_mu4_over_4_lambda():
    assert sp.simplify(_vacuum_energy_offset(MU2, LAM) + MU2 ** 2 / (4 * LAM)) == 0


@pytest.mark.xfail(strict=True, reason=(
    "DISAGREEMENT: V at the declared Higgs and sigma minimum is V_0 e^(-lambda_chi chi) - "
    "mu^4/(4 lambda_H); the engine's expansion history (scalar_background, fed by "
    "master_ladder_consistency.background) uses only the chi term. No constant cancelling "
    "-mu^4/(4 lambda_H) is declared."))
def test_history_vacuum_energy_is_the_declared_potential_at_its_minimum():
    assert _vacuum_energy_offset(MU2, LAM) == 0


def test_control_offset_comparison_can_pass():
    """With no Higgs breaking (mu^2 -> 0) the same comparison gives zero."""
    assert sp.limit(_vacuum_energy_offset(MU2, LAM), MU2, 0) == 0


# --- 5: Weyl bilinears ----------------------------------------------------------------------

# (24,2): s - t = 22 = 6 mod 8, lowest (0,2); (12,1): s - t = 11 = 3 mod 8, lowest (4,1)
CLASS_A = [(0, 2), (8, 2), (16, 2), (24, 2)]
CLASS_B = [(4, 1), (12, 1)]


@pytest.mark.parametrize("sig", CLASS_A + CLASS_B)
def test_gamma_strings_satisfy_clifford(sig):
    assert d.clifford_holds(*sig)


@pytest.mark.parametrize("sig", CLASS_A)
def test_weyl_kinetic_terms_even_dimension(sig):
    assert d.hermitian_kinetic(*sig) == {"zero"}
    assert d.holomorphic_kinetic(*sig) == {"nonzero"}
    engine = sb.weyl_bilinears(*sig)
    assert engine[sb.HERMITIAN]["kinetic"] == sb.ZERO
    assert engine[sb.HOLOMORPHIC]["kinetic"] == sb.NONZERO
    assert d.reality(*sig) == (majorana_allowed(*sig), majorana_weyl_allowed(*sig))
    assert d.reality(*sig) == (True, False)


@pytest.mark.parametrize("sig", CLASS_B)
def test_odd_dimension_has_no_weyl_or_majorana(sig):
    assert d.hermitian_kinetic(*sig) == {"nonzero"}  # the Dirac term the 13D action uses
    assert d.holomorphic_kinetic(*sig) == {"total_derivative"}
    assert d.reality(*sig) == (False, False) == (majorana_allowed(*sig),
                                                 majorana_weyl_allowed(*sig))
    with pytest.raises(ValueError, match="odd dimension"):
        sb.weyl_bilinears(*sig)


def test_control_other_signatures_give_other_verdicts():
    assert d.hermitian_kinetic(3, 1) == {"nonzero"}  # not zero for odd t
    assert d.holomorphic_kinetic(3, 1) == {"zero"}
    assert d.holomorphic_kinetic(2, 2) == {"zero"}
    assert d.holomorphic_kinetic(4, 2) == {"total_derivative"}  # D = 6 mod 8 differs
    assert d.holomorphic_kinetic(4, 2) == {sb.weyl_bilinears(4, 2)[sb.HOLOMORPHIC]["kinetic"]}
    assert d.reality(9, 1) == (True, True)
