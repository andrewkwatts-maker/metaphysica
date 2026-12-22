"""The declared Standard Model and scalars of the 4D step: contained, never derived."""

from __future__ import annotations

import itertools

import pytest

from metaphysica.actions import field_equations as FE
from metaphysica.actions.dimensions import check_action
from metaphysica.actions.model import DECLARED_SECTOR, MOSTLY_PLUS
from metaphysica.simulations.core import variants
from metaphysica.simulations.PM.gauge import master_ladder as ML
from metaphysica.simulations.PM.gauge import master_ladder_declared as D
from metaphysica.simulations.PM.gauge import master_ladder_steps as S
from metaphysica.simulations.PM.gauge import master_ladder_zero as Z
from metaphysica.theories import pm

OFF = {"action_matter_sector": "none", "action_vacuum_sector": "none"}
GAUGE_CHECKS = 4


def _a4(matter, vacuum):
    return S.action_4(MOSTLY_PLUS, matter, vacuum)


@pytest.fixture(scope="module")
def on():
    return ML.report()


@pytest.fixture(scope="module")
def off():
    with variants.forced(OFF):
        return ML.report()


def test_none_is_the_action_before_the_ruling(off):
    a4 = _a4(D.NONE, D.NONE)
    assert [t.id for t in a4.terms if t.open] == ["L_SM", "L_portal", "L_DM"]
    assert not [t for t in a4.terms if t.origin == DECLARED_SECTOR]
    assert off["counts"]["open_terms"] == 8 and "declared_sector" not in off
    assert off["established_counts"] == {"REPRODUCED": 21, "FAILS": 0, "BLOCKED": 12}


@pytest.mark.parametrize("matter,vacuum",
                         itertools.product(D.MATTER_OPTIONS, D.VACUUM_OPTIONS))
def test_every_option_balances_dimensions(matter, vacuum):
    bad = [c.id for c in check_action(_a4(matter, vacuum)) if not c.holds]
    assert bad == []


def test_vacuum_options_differ_only_in_the_potential():
    ids = {v: {t.id for t in _a4(D.NONE, v).terms} for v in D.VACUUM_OPTIONS}
    assert ids[D.TWO_SCALAR] - ids[D.NONE] == {"sigma_kin", "sigma_mass", "chi_kin", "chi_V"}
    assert ids[D.CONSTANT_LAMBDA] - ids[D.NONE] == {"sigma_kin", "sigma_mass", "lambda_const"}


@pytest.mark.parametrize("matter,vacuum", [("other", D.NONE), (D.NONE, "other")])
def test_an_unknown_option_is_refused(matter, vacuum):
    with pytest.raises(ValueError, match="unknown option"):
        _a4(matter, vacuum)


def test_every_declared_field_has_an_equation():
    from dataclasses import replace
    a4 = _a4(D.SM_DECLARED, D.TWO_SCALAR)
    closed = replace(a4, terms=tuple(t for t in a4.terms if not t.open))
    equations = FE.field_equations(closed)
    assert {f.name for f in closed.fields} <= set(equations)


def test_declared_checks_hold_by_input_and_are_not_reproduced(on, off):
    verdicts = [v["verdict"] for k, v in on["established"]["A4"].items() if k != "_skipped"]
    assert verdicts.count("HOLDS_BY_INPUT") == GAUGE_CHECKS and "BLOCKED" not in verdicts
    assert on["established_counts"]["REPRODUCED"] == off["established_counts"]["REPRODUCED"]
    assert on["established_counts"]["FAILS"] == 0


def test_geometry_still_supplies_no_gauge_source(on, off):
    assert on["failing_checks"] == off["failing_checks"]
    assert "nonabelian_gauge_source" in on["failing_checks"]


def test_declared_fields_are_not_counted_as_zero_modes():
    names = {f.name for f in Z.reduced_fields(_a4(D.SM_DECLARED, D.TWO_SCALAR))}
    assert names == {f.name for f in _a4(D.NONE, D.NONE).fields}


def test_ranking_does_not_improve_through_declared_inputs(on, off):
    from metaphysica.theories.pm.ranking import ladder_of
    assert ladder_of(on)[0] == ladder_of(off)[0]
    swapped = dict(on["established_counts"])
    swapped["BLOCKED"] += swapped.pop("HOLDS_BY_INPUT")
    assert swapped == off["established_counts"]


def test_ladder_signals_read_the_same_with_and_without_inputs(on, off, tmp_path, monkeypatch):
    def counts(doc):
        monkeypatch.setattr(pm, "_ladder", lambda root: doc)
        ctx = type("Ctx", (), {"root": tmp_path})()
        return {s.id: s.evaluate(ctx).count for s in pm._ladder_signals()}
    assert counts(on) == counts(off)


def test_the_report_states_the_input_and_what_it_leaves_out(on):
    stated = on["declared_sector"]
    assert stated["status"] == "declared input, not derived"
    assert len(stated["parameters"]) == 19 + 3
    assert "neutrino mass" in stated["not_covered"]
    assert any("chi" in a for a in stated["assumptions"])
