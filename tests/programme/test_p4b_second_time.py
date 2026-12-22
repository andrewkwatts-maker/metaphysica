"""P4b-02: how the second time enters is a fork; Sp(2,R) is an assumption."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from metaphysica.actions.model import Field
from metaphysica.simulations.core import variants
from metaphysica.simulations.PM.gauge import master_ladder as ML
from metaphysica.simulations.PM.gauge import master_ladder_steps as S

FORK = "second_time"
FAILING = ["compact_time", "noncompact_product"]


def _bulk():
    return S.action_26("weyl", 24, "mostly_plus")


def _gate():
    ladder = ML.build_ladder(ML.resolve_options())
    checks = [c for s in ladder.report()["steps"] for c in s["checks"]]
    return ladder.report(), next(c for c in checks if c["id"] == "owner_item_6")


def test_sp2r_is_in_force_and_reported_as_an_assumption():
    from metaphysica.simulations.PM.gauge import second_time as ST

    assert variants.resolve(FORK) == "sp2r_invoked"
    assert ML.ruled_choices()[FORK] == "sp2r_invoked"
    assert ST.evaluate("sp2r_invoked", _bulk())["verdict"] == "ASSUMPTION"


def test_compact_time_has_a_tachyonic_tower():
    from metaphysica.simulations.PM.gauge import second_time as ST

    out = ST.evaluate("compact_time", _bulk())
    assert out["verdict"] == "FAILS"
    assert out["measured"] == ["-1/R**2", "-4/R**2", "-9/R**2"]
    assert all(m.is_positive for m in ST.kk_mass_squared(metric_sign=1))


def test_noncompact_product_has_infinite_volume():
    from metaphysica.simulations.PM.gauge import second_time as ST

    out = ST.evaluate("noncompact_product", _bulk())
    assert out["verdict"] == "FAILS"
    assert out["measured"] == "oo"
    assert "13" in out["detail"]


def test_the_sp2r_check_reads_the_action():
    from metaphysica.simulations.PM.gauge import second_time as ST

    bulk = _bulk()
    gauged = replace(bulk, fields=bulk.fields
                     + (Field(ST.SP2R_FIELD, "form:1", 1, Fraction(1)),))
    with pytest.raises(NotImplementedError):
        ST.evaluate("sp2r_invoked", gauged)


@pytest.mark.parametrize("option", FAILING + ["sp2r_invoked"])
def test_owner_item_6_keeps_failing_under_every_option(option):
    with variants.forced({FORK: option}):
        report, gate = _gate()
    assert not gate["holds"]
    assert report["verdict"] == "owner_item_6"
    assert option in gate["detail"]


def test_an_unknown_option_raises():
    from metaphysica.simulations.PM.gauge import second_time as ST

    with pytest.raises(ValueError):
        ST.evaluate("closed_time", _bulk())
    with pytest.raises(ValueError):
        variants.resolve(FORK, "closed_time")
