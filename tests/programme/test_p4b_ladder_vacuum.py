"""P4b-06: owner item 6 and the 13D vacuum step are computed from `vacuum_checks`."""

from __future__ import annotations

import pytest

from metaphysica.simulations.core import variants
from metaphysica.simulations.PM.gauge import master_ladder as ML
from metaphysica.simulations.PM.gauge import master_ladder_vacuum as V

K2 = "vacuum_ricci_flat:A13:K2"


def _ladder(option):
    with variants.forced({"residual_space": option}):
        return ML.build_ladder(ML.resolve_options()).report()


def _checks(rep):
    return {c["id"]: c for s in rep["steps"] for c in s["checks"]}


def test_flat_t2_passes_every_vacuum_check():
    got = _checks(_ladder("flat_t2"))
    vacuum = {k: c for k, c in got.items() if k.startswith("vacuum_")}
    assert {K2, "vacuum_ricci_flat:A13:R31", "vacuum_ricci_flat:A13:Y7",
            "vacuum_matter:A13:Psi", "vacuum_potential:A13"} == set(vacuum)
    assert all(c["holds"] for c in vacuum.values())


@pytest.mark.parametrize("option, measured", [("s2", "2/r**2"), ("undeclared", "undeclared")])
def test_other_surfaces_fail_the_ricci_flat_check(option, measured):
    got = _checks(_ladder(option))
    assert not got[K2]["holds"] and got[K2]["measured"] == measured
    assert K2 in got["owner_item_6"]["detail"]


def test_owner_item_6_stays_unresolved_on_a_ricci_flat_vacuum():
    gate = _checks(_ladder("flat_t2"))["owner_item_6"]
    assert not gate["holds"] and gate["measured"] == "unresolved"
    assert "Sp(2,R) is invoked, not derived" in gate["detail"]
    assert "does not close the item" in gate["detail"]


@pytest.mark.parametrize("option", ["flat_t2", "s2"])
def test_default_verdict_is_unchanged(option):
    assert _ladder(option)["verdict"] == "owner_item_6"


def test_unknown_surface_raises():
    with pytest.raises(ValueError):
        V.results(ML.build_ladder(ML.resolve_options()).steps[1].action, "k3")
