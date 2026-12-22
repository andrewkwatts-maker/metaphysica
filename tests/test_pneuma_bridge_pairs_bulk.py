"""D-018 OT13: pneuma's bridge-pair count is bulk (D_space/2), not b3//2."""

import math

import pytest
from eml_math.evaluator import EMLEvaluator

from metaphysica.simulations.base.registry import PMRegistry
from metaphysica.simulations.core.FormulasRegistry import FormulasRegistry, get_registry
from metaphysica.simulations.PM.field_dynamics.pneuma_mechanism import PneumaMechanismV16

PATHS = ("run", "run_eml")


def _publish(method, b3):
    registry = PMRegistry()
    for path, value in (("constants.M_PLANCK", 2.435e18), ("pdg.m_higgs", 125.2),
                        ("topology.elder_kads", b3), ("topology.mephorash_chi", 144)):
        registry.set_param(path, value, "test", "GEOMETRIC")
    return getattr(PneumaMechanismV16(), method)(registry)


@pytest.mark.parametrize("method", PATHS)
@pytest.mark.parametrize("b3", [24, 43])
def test_count_is_bulk_whatever_b3_is(method, b3):
    out = _publish(method, b3)
    assert out["pneuma.n_bridge_pairs"] == get_registry().D_space_24 // 2
    assert out["pneuma.neural_gate_active"] is True


@pytest.mark.parametrize("method", PATHS)
def test_count_follows_the_bulk_space_directions(method, monkeypatch):
    monkeypatch.setattr(FormulasRegistry, "D_space_24", property(lambda self: 26))
    out = _publish(method, 43)
    assert out["pneuma.n_bridge_pairs"] == 13
    assert out["pneuma.neural_gate_active"] is False


@pytest.mark.parametrize("method", PATHS)
def test_control_the_b3_consumers_still_follow_b3(method):
    low, high = _publish(method, 24), _publish(method, 43)
    assert high["pneuma.coupling"] / low["pneuma.coupling"] == pytest.approx(math.sqrt(43 / 24))


def test_the_rows_texts_evaluate_to_the_published_values():
    values = _publish("run", 43)
    rows = {p.path: p for p in PneumaMechanismV16().get_output_param_definitions()}
    for path in ("pneuma.n_bridge_pairs", "pneuma.neural_gate_active"):
        got = EMLEvaluator(values, strict=False).eval(rows[path].eml_description)
        assert got is not None and float(got) == float(values[path]), path
