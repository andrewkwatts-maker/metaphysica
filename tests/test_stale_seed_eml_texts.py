"""EML texts that had kept the off-path b_3 = 24 evaluate to the value in force."""

import math

import pytest
from eml_math.evaluator import EMLEvaluator

from metaphysica.simulations.base.registry import PMRegistry
from metaphysica.simulations.core.FormulasRegistry import FormulasRegistry
from metaphysica.simulations.PM.algebra.gaugino_condensation import (
    GauginoCondensationSimulation,
)
from metaphysica.simulations.PM.algebra.neutrino_algebraic import (
    NeutrinoAlgebraicSimulation,
)
from metaphysica.simulations.PM.cosmology.f_r_t_tau_gravity import FRTTauGravityV18
from metaphysica.simulations.PM.particle.neutrino_mixing import NeutrinoMixingSimulation

TOLERANCE = 0.001  # the cross-check's

ROWS = {
    GauginoCondensationSimulation: [
        "algebra.gaugino_%s" % n for n in
        ("W_np_1", "W_np_2", "lambda_eff", "racetrack_T_min", "cabibbo_derived")],
    NeutrinoAlgebraicSimulation: [
        "neutrino.%s" % n for n in
        ("theta13_derived", "sin_theta13_derived", "cycles_per_gen", "phi_assoc")],
    NeutrinoMixingSimulation: ["neutrino.delta_CP_pred", "neutrino.C_kaf"],
    FRTTauGravityV18: ["gravity.alpha_F_r2"],
}


def _inputs():
    reg = FormulasRegistry()
    b3 = int(reg.elder_kads)
    chi = float(reg.mephorash_chi)
    return {
        "topology.elder_kads": b3,
        "topology.mephorash_chi": chi,
        "topology.b2": 12,
        "topology.n_gen": 3,
        "topology.orientation_sum": 12,
        "geometry.alpha_leak": 1.0 / math.sqrt(chi / b3),
    }


@pytest.fixture(scope="module")
def fresh():
    registry = PMRegistry()
    values = _inputs()
    for path, value in values.items():
        registry.set_param(path, value, "test", "GEOMETRIC")
    texts = {}
    for cls, paths in ROWS.items():
        sim = cls()
        values.update({k: v for k, v in sim.run(registry).items() if k in paths})
        texts.update({p.path: p.eml_description
                      for p in sim.get_output_param_definitions() if p.path in paths})
    return values, texts


def _agrees(text, path, values):
    got = EMLEvaluator(values, strict=False).eval(text)
    return got is not None and math.isclose(got, values[path], rel_tol=TOLERANCE)


@pytest.mark.parametrize("path", [p for paths in ROWS.values() for p in paths])
def test_the_text_evaluates_to_the_value(fresh, path):
    values, texts = fresh
    assert _agrees(texts[path], path, values), texts[path]


def test_control_the_old_off_path_text_is_caught(fresh):
    values, _ = fresh
    old = "EML: ops.div(eml_scalar(24.0), eml_scalar(3.0)) — off-path"
    assert not _agrees(old, "neutrino.cycles_per_gen", values)
