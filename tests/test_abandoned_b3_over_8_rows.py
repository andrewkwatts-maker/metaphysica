"""The two rows of the abandoned b3/8 route publish it unrounded, as FALSIFIED."""
from __future__ import annotations

import pytest
from eml_math.evaluator import EMLEvaluator

from metaphysica.simulations.PM.paper.appendices.appendix_p_g2_holonomy import (
    AppendixPG2Holonomy,
)
from metaphysica.simulations.PM.particle.chirality import (
    _REG,
    ChiralitySpinorSimulation,
)

_B3 = float(_REG.elder_kads)


class _Seeds:
    """Just the reads the two run() methods make, at the live seed."""

    VALUES = {"topology.elder_kads": int(_B3),
              "topology.mephorash_chi": int(_REG.chi_eff_total),
              "topology.b2": 12}

    def get_param(self, path: str):
        return self.VALUES[path]


def _param(simulation, path: str):
    return {p.path: p for p in simulation.get_output_param_definitions()}[path]


def _evaluate(description: str) -> float:
    evaluator = EMLEvaluator({"topology.elder_kads": _B3}, strict=False)
    value = evaluator.eval(description)
    assert not evaluator.missing_refs
    return value


@pytest.mark.parametrize("simulation, path", [
    (ChiralitySpinorSimulation(), "chirality.generation_count"),
    (AppendixPG2Holonomy(), "g2_holonomy.n_gen"),
])
def test_row_is_unrounded_falsified_and_its_eml_agrees(simulation, path):
    value = simulation.run(_Seeds())[path]
    assert value == _B3 / 8 == 5.375
    param = _param(simulation, path)
    assert param.status == "FALSIFIED"
    assert param.experimental_bound == 3
    assert "ABANDONED" in param.description
    assert _evaluate(param.eml_description) == pytest.approx(value, rel=1e-12)


def test_saturation_ratio_eml_is_the_live_identity():
    simulation = ChiralitySpinorSimulation()
    param = _param(simulation, "chirality.saturation_ratio")
    assert "topology.elder_kads" in param.eml_description
    assert _evaluate(param.eml_description) == pytest.approx(1.0, rel=1e-12)


def test_saturation_formula_is_categorised_falsified():
    found = {f.id: f for f in ChiralitySpinorSimulation().get_formulas()}
    assert found["spinor-saturation-generations"].category == "FALSIFIED"
