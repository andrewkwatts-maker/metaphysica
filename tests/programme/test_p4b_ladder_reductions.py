"""P4b-07: 26D -> 13D -> 4D, with no 6D rung and internal dimensions 7 + 2."""

from __future__ import annotations

import pytest

from metaphysica.simulations.core import variants
from metaphysica.simulations.PM.gauge import master_ladder as ML
from metaphysica.simulations.PM.gauge import master_ladder_render as R
from metaphysica.simulations.PM.gauge import master_ladder_steps as S


@pytest.fixture(scope="module")
def ladder():
    return ML.build_ladder(ML.resolve_options())


@pytest.fixture(scope="module")
def checks(ladder):
    return {s["step"]: {c["id"]: c for c in s["checks"]} for s in ladder.report()["steps"]}


def test_there_is_no_6d_rung(ladder):
    assert [s.action.id for s in ladder.steps] == ["A26", "A13", "A4"]
    assert [(r.parent.id, r.child.id) for r in (s.reduction for s in ladder.steps[1:])] == [
        ("A26", "A13"), ("A13", "A4")]
    assert set(R.step_actions()) == {"26D", "13D", "4D"}
    assert not hasattr(S, "action_6") and set(S.RUNG_RELATIONS) == {"M13_11", "M_Pl_2"}


def test_internal_space_is_7_plus_2_with_one_relation(ladder, checks):
    red = ladder.steps[-1].reduction
    assert ML.INTERNAL_FACTORS == (7, 2) and red.internal.dim == 9
    assert red.coefficient_map == {"M_Pl_2": "M13_11*Vol_7_Vol_2"}
    assert S.RUNG_RELATIONS["M_Pl_2"] == "M_Pl^2 = M_13^11 Vol_7 Vol_2"
    assert checks["4D"]["map:M_Pl_2"]["holds"]
    assert checks["4D"]["reduction_dim:A4"]["holds"]


def test_checks_of_the_old_rung_sit_on_the_4d_step(checks):
    four = checks["4D"]
    assert four["spinor_product:13D"]["holds"]
    assert four["spinor_product:13D"]["detail"].endswith("product rule gives 64")
    assert not four["nonabelian_gauge_source"]["holds"]
    assert four["zero_modes:G"]["holds"] and not four["zero_modes:Psi"]["holds"]
    assert not four["zero_modes:scalar"]["holds"] and not four["zero_modes:vector"]["holds"]


@pytest.mark.parametrize("option", ["flat_t2", "s2"])
def test_internal_space_follows_residual_space(option):
    with variants.forced({"residual_space": option}):
        internal = ML.build_ladder(ML.resolve_options()).steps[-1].reduction.internal
    assert option in internal.name and internal.ricci_flat == (option == "flat_t2")


@pytest.mark.parametrize("option", ["compact_time", "noncompact_product", "sp2r_invoked"])
def test_second_time_options_are_evaluated(option):
    with variants.forced({"second_time": option}):
        rep = ML.report()
    assert rep["second_time"]["option"] == option
    want = "ASSUMPTION" if option == "sp2r_invoked" else "FAILS"
    assert rep["second_time"]["verdict"] == want
    assert rep["ladder"]["verdict"] == "owner_item_6"
