"""Appendix Q states the index theorem correctly and follows the path in force.

FOUND: the appendix gave a "G2 specialization" that set the index to
chi_eff/48, though an elliptic differential operator on a smooth closed
7-manifold has index 0; called b_3/8 a family index; typed the counts of one
seed; and passed gates on Dirac zero modes that nothing computes.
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
    appendix_q_index_theorem as module)
from metaphysica.simulations.PM.paper.appendices import appendix_q_text as text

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
# case: (b3, chi_eff, n_gen, title of Q.11)
VALUES = {
    "default": (43, 144, 3, "Q.11 Three Generations on the Adopted Path"),
    "seed_24": (24, 144, 3, "Q.11 Three Generations on the Path in Force"),
    "seed_7_joyce": (7, 0, 0, "Q.11 No Generations on the Path in Force"),
    "seed_19_joyce": (19, 48, 1, "Q.11 One Generation on the Path in Force"),
    "seed_31_joyce": (31, 96, 2, "Q.11 Two Generations on the Path in Force"),
    "all_plus_one": (43, 144, 3, "Q.11 Three Generations on the Adopted Path"),
}


def _plain(value):
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {f.name: getattr(value, f.name)
                for f in dataclasses.fields(value)}
    return str(value)


@pytest.fixture(scope="module", params=list(CASES))
def case(request):
    with forced(CASES[request.param]):
        appendix = module.AppendixQIndexTheorem()
        parts = {name: json.loads(json.dumps(
            getattr(appendix, name)(), default=_plain, ensure_ascii=False))
            for name in METHODS}
    return request.param, parts


def test_numbers_follow_the_selection(case):
    name, parts = case
    b3, chi, n_gen, title = VALUES[name]
    formulas = {f["id"]: f for f in parts["get_formulas"]}
    assert formulas["principia-3-generations-v19"]["value"] == n_gen
    assert formulas["euler-index-relation-v19"]["value"] == 6 * b3
    assert formulas["topological-constraint-v19"]["value"] == b3 / 8
    assert ("chi_eff = %d, 6 * b_3 = %d" % (chi, 6 * b3)
            == formulas["euler-index-relation-v19"]["plain_text"])
    assert title in [b["content"] for b in
                     parts["get_section_content"]["content_blocks"]]


def test_the_index_of_a_smooth_seven_manifold_is_zero(case):
    parts = case[1]
    dump = json.dumps(parts["get_section_content"], ensure_ascii=False)
    assert "it is 0 for every bundle" in dump
    formulas = {f["id"]: f for f in parts["get_formulas"]}
    assert formulas["g2-index-specialization-v19"]["latex"].startswith(
        r"\text{ind}(D_{Y_7}) = 0")


def test_retired_relations_are_falsified_off_seed_24(case):
    name, parts = case
    category = {f["id"]: f["category"] for f in parts["get_formulas"]}
    expected = "ANSATZ" if name == "seed_24" else "FALSIFIED"
    assert category["euler-index-relation-v19"] == expected
    assert category["topological-constraint-v19"] == expected


def test_no_count_is_called_a_prediction(case):
    parts = case[1]
    assert {p["status"] for p in parts["get_output_param_definitions"]} == {
        "ANSATZ"}
    assert not [f["id"] for f in parts["get_formulas"]
                if f["category"] in ("PREDICTED", "DERIVED")]


def test_certificates_checks_and_gates_are_evaluated(case):
    name, parts = case
    three = VALUES[name][2] == 3
    assert [c["status"] for c in parts["get_certificates"]] == [
        "PASS" if three else "FAIL", "OFFLINE", "OFFLINE"]
    report = parts["validate_self"]
    assert [c["passed"] for c in report["checks"]] == [
        name != "seed_24", three, True, True]
    gates = {g["gate_id"]: g for g in parts["get_gate_checks"]}
    assert {k: g["result"] for k, g in gates.items()} == {
        "G17": three, "G16": False, "G66": False}
    assert all("not evaluated" in gates[k]["assertion"] for k in ("G16", "G66"))


def test_ids_labels_and_section_order_are_unchanged(case):
    parts = case[1]
    assert [f["label"] for f in parts["get_formulas"]] == [
        "(Q.%d)" % n for n in range(1, 13)]
    assert {f["id"] for f in parts["get_formulas"]} == set(module.FORMULA_IDS)
    heads = [b["content"].split()[0]
             for b in parts["get_section_content"]["content_blocks"]
             if b["type"] == "heading"]
    assert heads == ["Q.%d" % n for n in range(1, 14)]


def test_run_values_are_unchanged():
    class Inputs:
        values = {"topology.mephorash_chi": 144, "topology.elder_kads": 43}

        def get_param(self, path):
            return self.values[path]

    found = module.AppendixQIndexTheorem().run(Inputs())
    assert {k: v for k, v in found.items() if k.startswith("index.")} == {
        "index.dirac_index": 3.0, "index.n_plus": 3, "index.n_minus": 0,
        "index.n_generations": 3, "index.family_index": 5.375,
        "index.chiral_anomaly_coefficient": pytest.approx(6 / math.pi ** 2),
    }


@pytest.mark.parametrize("source_module", [module, text])
def test_sources_read_per_call_and_functions_are_short(source_module):
    source = inspect.getsource(source_module)
    assert not re.search(r"\b_REG\b", source)
    assert "get_registry(" not in source
    assert not [node.name for node in ast.walk(ast.parse(source))
                if isinstance(node, ast.FunctionDef)
                and node.end_lineno - node.lineno + 1 > 60]
