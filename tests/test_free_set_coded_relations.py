"""One quantity is counted once, and only for a reason read in the code.

`coded_relations` names rows that the code computes from, or identically to,
another row. These tests check the reasons against the producing code, not the
values alone, and that equal values by themselves remove nothing.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import copy
import json
import math
import pathlib

import pytest

from metaphysica.simulations.core.coded_relations import CODED_RELATIONS
from metaphysica.simulations.core.free_set import build_free_set

_BUNDLED = (
    pathlib.Path(__file__).resolve().parents[1]
    / "src" / "metaphysica" / "data" / "parameters.json"
)

PAIRS = {
    "geometry.alpha_gut": "geometry.alpha_gut_inv",
    "geometry.M_star": "geometry.m_planck_4d",
    "constants.demiurgic_coupling": "constants.k_gimel",
    "electromagnetic.alpha_inv": "geometry.alpha_inverse",
    "geometry.mu_pe": "fermion.mass_ratio_proton_electron",
    "algebra.e8_hidden_condensate": "algebra.gaugino_W_np_1",
    "algebra.gaugino_lambda_eff": "algebra.gaugino_W_np_1",
    "algebra.e8_portal_coupling": "algebra.e7_alpha_leak",
}


@pytest.fixture(scope="module")
def bundled():
    return json.loads(_BUNDLED.read_text(encoding="utf-8"))["parameters"]


@pytest.fixture(scope="module")
def free_set(bundled):
    return build_free_set(params=bundled)


class _Registry:
    def __init__(self, **values):
        self.values = values

    def get_param(self, name):
        return self.values.get(name)


def test_the_table_is_the_reviewed_one():
    assert {r.removed: r.kept for r in CODED_RELATIONS} == PAIRS
    assert all(r.why for r in CODED_RELATIONS)


@pytest.mark.parametrize("removed,kept", sorted(PAIRS.items()))
def test_each_pair_is_counted_once_with_its_reason(free_set, removed, kept):
    why = next(r.why for r in CODED_RELATIONS if r.removed == removed)
    record = free_set["removed"][removed]
    assert kept in record["detail"] and why in record["detail"]
    assert kept in free_set["free_set"], "the quantity is counted no times"


@pytest.mark.parametrize("removed,kept", sorted(PAIRS.items()))
def test_a_relation_the_values_break_is_withdrawn(bundled, removed, kept):
    params = copy.deepcopy(bundled)
    params[removed]["value"] *= 1.001
    fs = build_free_set(params=params)
    assert removed in fs["free_set"]
    assert fs["unverified_claims"][removed]["reason"] == "CLAIMED_UNVERIFIED"


def test_equal_values_from_independent_code_stay_separate(bundled, free_set):
    """delta_b3_asymmetry (baryon_asymmetry) and d_over_R (typed in
    g2_geometry) are both 0.12 and share no code."""
    pair = ("cosmology.delta_b3_asymmetry", "topology.d_over_R")
    assert bundled[pair[0]]["value"] == bundled[pair[1]]["value"]
    for name in pair:
        assert name in free_set["free_set"]


# ------------------------------------------- the reasons, read off the code


@pytest.mark.parametrize("b3", [24, 30, 43])
def test_the_two_codings_of_each_closed_form_are_one_function(b3):
    """Varying the anchor separates a shared formula from a shared value."""
    from metaphysica.simulations.PM.geometry.alpha_rigor import AlphaRigorSolver
    from metaphysica.simulations.PM.geometry.geometric_anchors_core import (
        GeometricAnchors)
    from metaphysica.simulations.PM.particle.mass_ratio import MassRatioSolver

    anchors = GeometricAnchors(b3=b3)
    assert math.isclose(AlphaRigorSolver(b3=b3).derive_alpha_inverse(),
                        anchors.alpha_inverse, rel_tol=1e-12)
    assert math.isclose(MassRatioSolver(b3=b3).derive_proton_electron_ratio(),
                        anchors.mu_pe, rel_tol=1e-12)
    assert math.isclose(anchors.alpha_gut * anchors.alpha_gut_inv, 1.0)
    assert math.isclose(anchors.M_star * math.sqrt(8 * math.pi),
                        anchors.m_planck_4d)


def test_the_condensate_and_leak_aliases_follow_their_source():
    from metaphysica.simulations.PM.algebra.e8x8_splitting import (
        E8xE8SplittingSimulation)
    from metaphysica.simulations.PM.algebra.gaugino_condensation import (
        GauginoCondensationSimulation)

    split = E8xE8SplittingSimulation().run(_Registry(**{
        "topology.elder_kads": 24, "algebra.gaugino_W_np_1": 0.123}))
    assert split["algebra.e8_hidden_condensate"] == 0.123
    for b3 in (24, 43):
        out = GauginoCondensationSimulation().run(
            _Registry(**{"topology.elder_kads": b3}))
        assert out["algebra.gaugino_lambda_eff"] == out["algebra.gaugino_W_np_1"]


def test_the_portal_coupling_is_the_e7_constant():
    pytest.importorskip("eml_spectral")
    from eml_spectral.exceptional.e7_56 import E7_56
    from eml_spectral.exceptional.e8_248 import E8xE8

    assert E8xE8().portal_coupling() is E7_56.ALPHA_LEAK
