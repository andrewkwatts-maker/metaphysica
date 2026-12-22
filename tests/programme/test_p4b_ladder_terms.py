"""P4b-05: the adopted ladder drops the scalar term; rung coefficients are DECLARED."""

from __future__ import annotations

from fractions import Fraction

import pytest

from metaphysica.actions import model as AM
from metaphysica.simulations.PM.gauge import master_ladder as ML

XI = "A26:xi_R_phi2"


@pytest.fixture(scope="module")
def report():
    return ML.report()


def _bulk(overrides=None):
    return ML.build_ladder(ML.resolve_options(overrides)).steps[0].action


def test_default_bulk_has_no_scalar_term_or_field(report):
    bulk = _bulk()
    assert "xi_R_phi2" not in [t.id for t in bulk.terms]
    assert "phi" not in [f.name for f in bulk.fields]
    assert XI not in report["open_terms"]


def test_forced_sector_brings_the_scalar_term_back_open():
    over = {1: "E8xE8 YM"}
    term = next(t for t in _bulk(over).terms if t.id == "xi_R_phi2")
    assert term.open and term.coefficient.source == "OPEN"
    assert "phi" in [f.name for f in _bulk(over).fields]
    assert XI in ML.report(over)["open_terms"]


def test_no_rung_coefficient_is_derived():
    steps = ML.build_ladder(ML.resolve_options()).steps
    closed = [t for s in steps[1:] for t in s.action.terms if not t.open]
    sector = [t for t in closed if t.origin == AM.DECLARED_SECTOR]
    assert sector and {t.coefficient.source for t in sector} == {AM.DECLARED, AM.INPUT}
    rungs = [t for t in closed if t.origin != AM.DECLARED_SECTOR]
    assert {t.coefficient.symbol for t in rungs} == {
        "M13_11", "M_Pl_2", "c_kin_A13", "c_kin_A4"}
    assert {t.coefficient.source for t in rungs} == {AM.DECLARED}
    assert not [t for s in steps for t in s.action.terms if t.coefficient.source == AM.DERIVED]


def test_declared_needs_a_provider_and_is_not_derived():
    with pytest.raises(AM.ModelError):
        AM.Coefficient("c", Fraction(0), AM.DECLARED, None)
    assert AM.DECLARED != AM.DERIVED


def test_rung_relations_are_reported_as_assumptions(report):
    notes = report["assumptions"]
    assert set(notes) == {"M13_11", "M_Pl_2"}
    assert "M_*^24" in notes["M13_11"] and "Vol_13" in notes["M13_11"]
    assert all("assumed, not derived" in n.lower() for n in notes.values())
    checks = [c for s in report["ladder"]["steps"] for c in s["checks"]
              if c["id"].startswith("map:")]
    assert len(checks) == 2 and all("assumed" in c["detail"] for c in checks)


def test_the_ladder_still_stops_at_item_6(report):
    assert report["ladder"]["verdict"] == "owner_item_6"
