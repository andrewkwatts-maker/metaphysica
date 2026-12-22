"""The three tracks of four generation/index formulas compute what each states."""
from __future__ import annotations

import pytest

from metaphysica.simulations.core.ruled_divergences import divergence_reason
from metaphysica.simulations.core.triple_validator import _ARITHMA_OK, triple_assert
from metaphysica.simulations.PM.geometry.g2_geometry import G2GeometryV16
from metaphysica.simulations.PM.particle.chirality import (
    _REG,
    ChiralitySpinorSimulation,
)

_IDS = ("three-generations", "dirac-zero-modes",
        "chirality-index-theorem", "spinor-saturation-generations")


@pytest.fixture(scope="module")
def formulas():
    found = G2GeometryV16().get_formulas() + ChiralitySpinorSimulation().get_formulas()
    return {f.id: f for f in found if f.id in _IDS}


def _expected(formula_id: str) -> float:
    chi_eff = float(_REG.chi_eff_total)
    return {"three-generations": chi_eff / 48.0,
            "dirac-zero-modes": chi_eff / 24.0,
            "chirality-index-theorem": chi_eff / 24.0,
            "spinor-saturation-generations": float(_REG.elder_kads) / 8.0}[formula_id]


@pytest.mark.parametrize("formula_id", _IDS)
def test_three_tracks_agree_with_the_statement(formulas, formula_id):
    formula = formulas[formula_id]
    assert formula.value == pytest.approx(_expected(formula_id), rel=1e-12)
    assert formula.eml is not None
    assert not _ARITHMA_OK or formula.arithma is not None
    triple_assert(formula.arithma, formula.eml, float(formula.value), name=formula_id)
    assert divergence_reason(formula_id) is None


def test_saturation_route_is_non_integral_and_abandoned(formulas):
    formula = formulas["spinor-saturation-generations"]
    assert int(_REG.elder_kads) == 43
    assert formula.value == 5.375
    for text in (formula.latex, formula.plain_text, formula.eml_description,
                 formula.description):
        assert "ABANDONED" in text
    assert "eml_scalar(5.375)" in formula.eml_description


def test_index_trees_name_a_literal_24_not_b3(formulas):
    formula = formulas["chirality-index-theorem"]
    for text in (formula.eml_tree_str, formula.eml_latex, formula.eml_description):
        assert "b3" not in text
