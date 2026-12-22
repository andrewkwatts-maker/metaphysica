"""Explanatory EML texts evaluate to the value their own row publishes."""

import pytest
from eml_math.evaluator import EMLEvaluator

from metaphysica.generators.eml_param_crosscheck import DEFAULT_TOLERANCE
from metaphysica.generators.generate_statistics import _eml_parameter_rows
from metaphysica.generators.headline_stats import tally_gates
from metaphysica.simulations.PM.cosmology.evolution_engine import EvolutionEngineV16
from metaphysica.simulations.PM.cosmology.multi_sector import MultiSectorV16
from metaphysica.simulations.PM.cosmology.ricci_flow_h0 import RicciFlowH0V16
from metaphysica.simulations.PM.field_dynamics.thermal_time import ThermalTimeV16
from metaphysica.simulations.PM.paper.abstract import AbstractV17_2
from metaphysica.simulations.PM.paper.appendices.appendix_s_spectral_residue import (
    AppendixSSpectralResidueV19,
)
from metaphysica.simulations.base.registry import PMRegistry
from metaphysica.simulations.core.FormulasRegistry import get_registry

_REG = get_registry()
_B3 = _REG.elder_kads
_CHI = _REG.chi_eff_total
_K_GIMEL = _B3 / 2.0 + 1.0 / 3.141592653589793


def _text(simulation, path):
    for param in simulation.get_output_param_definitions():
        if param.path == path:
            return param.eml_description
    raise KeyError(path)


def _evaluate(text, context):
    return float(EMLEvaluator(context=context, strict=True).eval(text))


def _agrees(value, expected):
    return abs(value - expected) <= DEFAULT_TOLERANCE * abs(expected)


@pytest.fixture(scope="module")
def context():
    return {"topology.elder_kads": _B3, "topology.mephorash_chi": _CHI,
            "topology.k_gimel": _K_GIMEL}


def _fresh_values():
    """Each row's value from the method its own module computes it with."""
    registry = PMRegistry()
    sector = MultiSectorV16()
    evolution = EvolutionEngineV16(b3=_B3)
    ricci = RicciFlowH0V16()
    return [
        (sector, "cosmology.modulation_width",
         sector._derive_geometric_width(registry, _CHI)["width"]),
        (evolution, "cosmology.relaxation_z1100",
         evolution.calculate_relaxation_factor(1100.0)),
        (ricci, "cosmology.ricci_flow_rate",
         ricci._compute_ricci_params(_B3, ricci._compute_k_gimel(_B3))["flow_rate"]),
    ]


def test_cosmology_texts_evaluate_to_the_computed_values(context):
    for simulation, path, value in _fresh_values():
        assert _agrees(_evaluate(_text(simulation, path), context), value), path


@pytest.mark.parametrize("simulation, path, expected", [
    (ThermalTimeV16(), "thermal.alpha_T_base", 2.0 * 3.141592653589793 / _B3),
    (AppendixSSpectralResidueV19(), "spectral.regularization_scale", _K_GIMEL),
])
def test_thermal_and_spectral_texts(context, simulation, path, expected):
    assert _agrees(_evaluate(_text(simulation, path), context), expected)


def test_count_aliases_read_the_ledger_row():
    context = {"validation.free_variable_count": 112.0}
    for path in ("abstract.calibration_inputs", "validation.calibrated_count"):
        assert _evaluate(_text(AbstractV17_2(), path), context) == 112.0, path


def test_not_testable_text_is_the_residual_of_the_gate_partition():
    def cert(gate_id, status, evaluation):
        return {"gate_id": gate_id, "verification_status": status,
                "evaluation_status": evaluation}

    certs = ([cert(i, "VERIFIED", "COMPUTED_PASS") for i in range(5)]
             + [cert(5, "VERIFIED", "COMPUTED_FAIL"), cert(6, "VERIFIED", "")]
             + [cert(i, "NOT_TESTABLE", "") for i in range(7, 11)])
    gates = tally_gates(certs)
    fs = {"total_gates": gates["total"], "not_testable_count": gates["axiom"],
          "testable_count": gates["testable"], "not_run_count": gates["not_run"],
          "other_count": gates["other"], "status": "x"}
    vs = {"success_rate": 0.0}
    row = _eml_parameter_rows(fs, vs)["framework_statistics.not_testable_count"]
    context = {"framework_statistics.pass_count": gates["locked"],
               "framework_statistics.open_count": gates["open"]}
    assert _evaluate(row["eml_description"], context) == gates["axiom"] == 4


def test_the_detector_fires_on_the_old_relaxation_text(context):
    old = ("EML: ops.add(eml_scalar(1.0), "
           "ops.div(ops.log(eml_scalar(1101.0)), eml_scalar(24.0)))")
    value = EvolutionEngineV16(b3=_B3).calculate_relaxation_factor(1100.0)
    assert not _agrees(_evaluate(old, context), value)
