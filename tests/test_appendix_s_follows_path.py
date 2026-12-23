"""Appendix S says which spectral statements are theorems and which numbers the
model chose, on every path.

FOUND: the appendix claimed that the Laplacian spectrum of Y_7 yields all 125
Standard Model parameters with none free, though no eigenvalue is computed;
stated a residue at 5/2 as b_3/(4 pi)^2 where a Ricci-flat metric gives 0;
stated Selberg's identity for a general manifold; and typed PASS on
certificates and gates that evaluate nothing.
"""
import ast
import dataclasses
import inspect
import json
import math
import re

import pytest

from metaphysica.simulations.core.variants import forced
from metaphysica.simulations.PM.paper.appendices import (
    appendix_s_spectral_residue as module)
from metaphysica.simulations.PM.paper.appendices import appendix_s_text as text

METHODS = ("get_section_content", "get_formulas",
           "get_output_param_definitions", "get_certificates",
           "get_learning_materials", "validate_self", "get_gate_checks")
CASES = {
    "default": {}, "seed_24": {"b3_seed": "seed_24"},
    "seed_7_joyce": {"b3_seed": "seed_7_joyce"},
    "seed_19_joyce": {"b3_seed": "seed_19_joyce"},
    "seed_31_joyce": {"b3_seed": "seed_31_joyce"},
    "all_plus_one": {"g2_form_convention": "all_plus_one"},
}
# case: (b3, chi_eff, k_gimel to six places)
VALUES = {
    "default": (43, 144, "21.818310"), "seed_24": (24, 144, "12.318310"),
    "seed_7_joyce": (7, 0, "3.818310"), "seed_19_joyce": (19, 48, "9.818310"),
    "seed_31_joyce": (31, 96, "15.818310"),
    "all_plus_one": (43, 144, "21.818310"),
}
REMOVED = (
    "not coincidence", "emerge from spectral data", "No free parameters",
    "geometry determines spectrum", "Spectral Bootstrap", "bijection",
    "matches exactly the parameter count",
)


def _plain(value):
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {f.name: getattr(value, f.name)
                for f in dataclasses.fields(value)}
    return str(value)


@pytest.fixture(scope="module", params=list(CASES))
def case(request):
    with forced(CASES[request.param]):
        appendix = module.AppendixSSpectralResidueV19()
        parts = {name: json.loads(json.dumps(
            getattr(appendix, name)(), default=_plain, ensure_ascii=False))
            for name in METHODS}
    return request.param, parts


def _dump(parts):
    return json.dumps(parts, ensure_ascii=False)


def test_numbers_follow_the_selection(case):
    name, parts = case
    b3, chi, k_gimel = VALUES[name]
    dump = _dump(parts["get_section_content"])
    assert "b₃/2 + 1/π = %s at b₃ = %d" % (k_gimel, b3) in dump
    assert "puts χ<sub>eff</sub> = %d where the volume belongs" % chi in dump
    assert "= %.6f at b₃ = %d" % (b3 / (4 * math.pi) ** 2, b3) in dump


def test_false_claims_are_gone(case):
    dump = _dump(case[1])
    assert not [claim for claim in REMOVED if claim in dump]


def test_uncomputed_spectrum_is_stated(case):
    dump = _dump(case[1]["get_section_content"])
    assert "no Laplacian spectrum of Y<sub>7</sub> has been computed" in dump
    assert "125 is an input" in dump


def test_curvature_residue_vanishes_on_a_ricci_flat_metric(case):
    formulas = {f["id"]: f for f in case[1]["get_formulas"]}
    assert formulas["spectral-curvature-residue-v19"]["value"] == 0.0


def test_chosen_normalisations_are_not_called_derived(case):
    status = {p["path"]: p["status"]
              for p in case[1]["get_output_param_definitions"]}
    assert [status["spectral.%s_residue" % slot]
            for slot in ("volume", "curvature", "euler")] == ["ANSATZ"] * 3


def test_nothing_unevaluated_passes(case):
    name, parts = case
    calibrated = name == "seed_24"
    assert [(c["id"], c["status"]) for c in parts["get_certificates"]] == [
        ("cert-zeta-regularization", "OFFLINE"),
        ("cert-heat-kernel-expansion", "OFFLINE"),
        ("cert-k-gimel-scale", "PASS" if calibrated else "FAIL")]
    report = parts["validate_self"]
    assert [c["passed"] for c in report["checks"]] == [calibrated, True, True]
    assert report["passed"] is calibrated
    gates = parts["get_gate_checks"]
    assert [g["gate_id"] for g in gates] == ["G70", "G65", "G62"]
    assert all(g["result"] is False and "not evaluated" in g["assertion"]
               for g in gates)


def test_split_form_path_says_the_spectral_statements_do_not_follow(case):
    name, parts = case
    said = "Its Laplacian is not elliptic" in _dump(parts)
    assert said is (name == "all_plus_one")


def test_ids_labels_and_mode_count_are_unchanged(case):
    formulas = case[1]["get_formulas"]
    assert [f["id"] for f in formulas] == module.FORMULA_IDS
    assert [f["label"] for f in formulas] == [
        "(S.%d)" % n for n in range(1, 11)]
    assert text.ACTIVE == 125


def test_run_values_are_unchanged():
    class Inputs:
        values = {"topology.mephorash_chi": 144, "topology.elder_kads": 43,
                  "topology.k_gimel": 43 / 2 + 1 / math.pi,
                  "constants.M_PLANCK": 2.435e18}

        def get(self, path, default=None):
            return self.values.get(path, default)

    found = module.AppendixSSpectralResidueV19().run(Inputs())
    four_pi = 4 * math.pi
    assert found["spectral.n_eigenvalues"] == 125
    assert found["spectral.zeta_pole_dim"] == 3.5
    assert found["spectral.volume_residue"] == pytest.approx(
        144 / (four_pi ** 3.5 * math.gamma(3.5)), rel=1e-12)
    assert found["spectral.curvature_residue"] == pytest.approx(
        43 / four_pi ** 2, rel=1e-12)
    assert found["spectral.euler_residue"] == pytest.approx(
        144 / (four_pi ** 1.5 * math.gamma(1.5)), rel=1e-12)
    assert found["spectral.regularization_scale"] == 43 / 2 + 1 / math.pi


@pytest.mark.parametrize("source_module", [module, text])
def test_sources_read_per_call_and_functions_are_short(source_module):
    source = inspect.getsource(source_module)
    assert not re.search(r"\b_REG\b", source)
    assert "get_registry(" not in source
    assert not [node.name for node in ast.walk(ast.parse(source))
                if isinstance(node, ast.FunctionDef)
                and node.end_lineno - node.lineno + 1 > 60]
