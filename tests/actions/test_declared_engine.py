"""Declared matter in the engine: reps, anomaly content, HOLDS_BY_INPUT, field equations."""

from __future__ import annotations

import dataclasses
from fractions import Fraction as Fr

import pytest
import sympy as sp

from metaphysica.actions import established as E
from metaphysica.actions import established_gauge as G
from metaphysica.actions.field_equations import (Factor, field_equations, potential_gradient,
                                                 scalar_potential, vacuum_checks)
from metaphysica.actions.model import (DECLARED_SECTOR, INPUT, Action, Coefficient, Field,
                                       ModelError, Term)

REPS = (("Q", (3, 2, Fr(1, 6))), ("uc", (-3, 1, Fr(-2, 3))), ("dc", (-3, 1, Fr(1, 3))),
        ("L", (1, 2, Fr(-1, 2))), ("ec", (1, 1, 1)))


def _coef(symbol, dim=0):
    return Coefficient(symbol, Fr(dim), INPUT, "p")


def _term(tid, factors, symbol="one", dim=0, **kw):
    kw.setdefault("origin", DECLARED_SECTOR)
    return Term(tid, _coef(symbol, dim), tuple(factors), **kw)


def _fields():
    weyl = [Field(n, "spinor", 2, Fr(3, 2), "weyl", rep=r, copies=3) for n, r in REPS]
    vectors = [Field(n, "vector", 4, Fr(1)) for n in ("Gl", "W", "B")]
    scalars = [Field("H", "scalar", 2, Fr(1), rep=(1, 2, Fr(1, 2))),
               Field("sigma", "scalar", 1, Fr(1)), Field("chi", "scalar", 1, Fr(1))]
    return tuple([Field("G", "metric", 1, Fr(0))] + weyl + vectors + scalars)


def _terms():
    out = [_term("R", ("R",), "M_Pl^2", 2, origin=None)]
    out += [_term("kin_" + n, (n, n, "d")) for n, _ in REPS]
    out += [_term("ym_" + g, (v, "d", v, "d"), sign=-1)
            for g, v in (("su3", "Gl"), ("su2", "W"), ("u1", "B"))]
    out += [_term("higgs_kin", ("H", "H", "d", "d"), sign=-1),
            _term("higgs_mu2", ("H", "H"), "mu2", 2),
            _term("higgs_lam", ("H",) * 4, "lam", sign=-1),
            _term("yuk_u", ("Q", "uc", "H"), "y_u", sign=-1),
            _term("yuk_e", ("L", "ec", "H"), "y_e", sign=-1),
            _term("sigma_kin", ("sigma", "sigma", "d", "d"), sign=-1),
            _term("sigma_mass", ("sigma", "sigma"), "c_sigma", 2, sign=-1),
            _term("chi_kin", ("chi", "chi", "d", "d"), sign=-1),
            _term("chi_V", ("chi",), "V0", 4, sign=-1, function="exp", argument="kappa")]
    return tuple(out)


SM = Action("declared", 4, (3, 1), _fields(), _terms())


def _without(action, field):
    return dataclasses.replace(
        action, fields=tuple(f for f in action.fields if f.name != field),
        terms=tuple(t for t in action.terms if field not in t.factors))


def _with_field(action, name, **changes):
    return dataclasses.replace(action, fields=tuple(
        dataclasses.replace(f, **changes) if f.name == name else f for f in action.fields))


@pytest.mark.parametrize("changes", [
    {"rep": (8, 1, 0)}, {"rep": (3, 3, 0)}, {"rep": (3, 2, 0.5)}, {"rep": (3, 2)},
    {"copies": 0}, {"copies": 1.5}, {"chirality": None}])
def test_bad_field_declarations_raise(changes):
    with pytest.raises(ModelError):
        _with_field(SM, "Q", **changes)


def test_rep_on_a_vector_raises():
    with pytest.raises(ModelError, match="rep"):
        _with_field(SM, "B", rep=(1, 1, 0))


@pytest.mark.parametrize("kw", [
    {"origin": "derived"}, {"function": "log"}, {"argument": "k"},
    {"function": "exp", "derivatives": 2}])
def test_bad_term_declarations_raise(kw):
    with pytest.raises(ModelError):
        Term("t", _coef("c"), ("chi",), **kw)


def test_exp_of_a_spinor_or_of_nothing_raises():
    with pytest.raises(ModelError):
        Term("t", _coef("c"), (), function="exp")
    with pytest.raises(ModelError, match="scalar"):
        dataclasses.replace(SM, terms=SM.terms + (_term("bad", ("Q",), function="exp"),))


def test_exp_factors_add_no_mass_dimension():
    term = next(t for t in SM.terms if t.id == "chi_V")
    assert SM.term_dim(term) == 4
    assert SM.term_dim(dataclasses.replace(term, function=None, argument=None)) == 5
    assert all(SM.term_dim(t) == 4 for t in SM.terms if t.id.startswith(("higgs", "yuk")))


def test_anomaly_reads_the_actions_own_fields():
    measured, holds, detail = G.anomaly_compute(SM)
    assert holds and "uc(-3,1,-2/3)x3" in detail and "'SU3^3': '0'" in measured


def test_content_without_e_c_fails():
    assert not G.anomaly_compute(_without(SM, "ec"))[1]
    assert not G.anomaly_compute(SM, "e^c")[1]


def test_conjugate_rep_drives_the_cubic_su3_index():
    measured, holds, _ = G.anomaly_compute(_with_field(SM, "uc", rep=(3, 1, Fr(-2, 3))))
    assert not holds and "'SU3^3': '6'" in measured


def test_repless_spinor_beside_reps_fails():
    bare = dataclasses.replace(SM, fields=SM.fields + (
        Field("Psi", "spinor", 2, Fr(3, 2), "weyl"),))
    measured, holds, _ = G.anomaly_compute(bare)
    assert not holds and measured == "Weyl fields without a rep: Psi"


def test_reps_on_scalars_only_do_not_pass_vacuously():
    bosons = SM
    for name, _ in REPS:
        bosons = _without(bosons, name)
    assert G.anomaly_compute(bosons)[:2] == ("no Weyl field carries a rep", False)


def test_an_action_without_reps_does_not_borrow_textbook_content():
    bare = dataclasses.replace(SM, fields=tuple(
        dataclasses.replace(f, rep=None) for f in SM.fields))
    assert not G.anomaly_compute(bare)[1]
    none = dataclasses.replace(bare, fields=tuple(f for f in bare.fields if f.kind != "spinor"),
                               terms=tuple(t for t in bare.terms if t.id == "R"))
    assert G.anomaly_compute(none)[:2] == ("no Weyl field carries a rep", False)


def test_control_action_carries_its_own_generation():
    measured, holds, detail = G.anomaly_compute(G.sm_gauge_action())
    assert holds and "Q(3,2,1/6)x1" in detail


def _anomaly(action):
    check = next(c for c in G.checks() if c.id == "gauge_anomaly_cancellation")
    return E.run(action, [check])[0]


def test_declared_role_gives_holds_by_input():
    got = _anomaly(SM)
    assert got.verdict == E.HOLDS_BY_INPUT and "gauge_sm" in got.detail


def _underived(action, *ids):
    return dataclasses.replace(action, terms=tuple(
        dataclasses.replace(t, origin=None) if t.id in ids else t for t in action.terms))


def test_one_underived_term_does_not_hide_the_inputs():
    """The matter is still put in by hand, so the anomaly result still rests on it."""
    assert _anomaly(_underived(SM, "ym_u1")).verdict == E.HOLDS_BY_INPUT


def test_check_that_holds_without_the_declared_terms_is_reproduced():
    kept = ["ym_u1"] + ["kin_" + n for n, _ in REPS]
    action = _underived(SM, *kept)
    assert any(t.origin == DECLARED_SECTOR for t in action.terms)
    assert _anomaly(action).verdict == E.REPRODUCED


def test_declared_failure_stays_a_failure():
    assert _anomaly(_without(SM, "ec")).verdict == E.FAILS


def test_without_declared_drops_orphan_fields_only():
    bare = E.without_declared(_underived(SM, "kin_L"))
    assert [f.name for f in bare.fields] == ["G", "L"]
    assert [t.id for t in bare.terms] == ["R", "kin_L"]


def test_exp_term_supplies_the_potential_role():
    only = dataclasses.replace(SM, terms=tuple(
        t for t in SM.terms if t.id not in ("higgs_mu2", "higgs_lam", "sigma_mass")))
    check = E.EstablishedCheck("c", "a", "r", ("scalar_potential",), lambda a: (1, True, ""))
    assert E.run(only, [check])[0].verdict == E.HOLDS_BY_INPUT


def test_potential_variation_matches_an_independent_derivative():
    mu2, lam, c, V0, k, s, sig, chi, h = sp.symbols(
        "mu2 lam c_sigma V0 kappa abs2_H sigma chi H")
    want = -mu2 * s + lam * s ** 2 + c * sig ** 2 + V0 * sp.exp(-k * chi)
    assert sp.simplify(scalar_potential(SM) - want) == 0
    for name, var, factor in (("sigma", sig, 1), ("chi", chi, 1), ("H", s, h)):
        assert sp.simplify(potential_gradient(SM, name) - sp.diff(want, var) * factor) == 0


def test_declared_equations():
    eq = field_equations(SM)
    assert "- G_{MN} V" in eq["G"] and "T_{MN}[" in eq["G"]
    assert eq["sigma"] == r"\Box \sigma = 2 c_{\sigma} \sigma"
    assert eq["chi"].startswith(r"\Box \chi = - V_{0} \kappa e^{")
    assert eq["H"].startswith(r"D_{M} D^{M} H = ")
    assert r"y_{u}\left(Q\, uc\right)^{\dagger}" in eq["H"]
    assert eq["Q"] == r"\Gamma^{M} D_{M} Q = y_{u}\left(uc\, H\right)^{\dagger}"
    assert eq["dc"] == r"\Gamma^{M} D_{M} dc = 0"
    assert r"J^{N}_{(\mathrm{su3})}[Q, uc, dc]" in eq["Gl"]
    assert r"J^{N}_{(\mathrm{su2})}[Q, L, H]" in eq["W"]
    assert r"J^{N}_{(\mathrm{u1})}[Q, uc, dc, L, ec, H]" in eq["B"]


def test_ghost_sign_of_a_kinetic_term_flips_the_source():
    ghost = dataclasses.replace(SM, terms=tuple(
        dataclasses.replace(t, sign=1) if t.id == "sigma_kin" else t for t in SM.terms))
    assert field_equations(ghost)["sigma"] == r"\Box \sigma = - 2 c_{\sigma} \sigma"


@pytest.mark.parametrize("bad", [
    _term("mass", ("Q", "Q"), "m", 1),
    _term("four", ("Q", "uc", "H", "H"), "y", -1),
    _term("odd", ("H",), "t", 3),
    dataclasses.replace(_term("open", ("sigma", "sigma"), "x", 2), open=True),
])
def test_uncovered_or_open_term_raises(bad):
    with pytest.raises(ValueError, match=bad.id):
        field_equations(dataclasses.replace(SM, terms=SM.terms + (bad,)))


def test_open_kinetic_term_raises():
    opened = dataclasses.replace(SM, terms=tuple(
        dataclasses.replace(t, open=True) if t.id == "sigma_kin" else t for t in SM.terms))
    with pytest.raises(ValueError, match="open"):
        field_equations(opened)


def test_unnamed_gauge_group_beside_reps_raises():
    renamed = dataclasses.replace(SM, terms=tuple(
        dataclasses.replace(t, id="ym_x") if t.id == "ym_u1" else t for t in SM.terms))
    with pytest.raises(ValueError, match="ym_x"):
        field_equations(renamed)


def test_exp_term_spoils_the_vacuum():
    coords = sp.symbols("x0:4")
    flat = Factor("R4", 4, sp.diag(-1, 1, 1, 1), coords)
    got = vacuum_checks(SM, [flat])[-1]
    assert not got.holds and got.measured == "chi_V" and "exp term" in got.detail
    clean = dataclasses.replace(SM, terms=tuple(t for t in SM.terms if t.id != "chi_V"))
    got = vacuum_checks(clean, [flat])[-1]
    assert got.holds and "exp term" not in got.detail
