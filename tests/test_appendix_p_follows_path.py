"""Appendix P states G2 geometry correctly and follows the selection in force.

FOUND: the appendix called G2 the unique Ricci-flat geometry with a parallel
spinor, derived the 3-form on Y_7 from E8, gave SU(3) and SU(2) to wrapped
branes, printed chi_eff/2 = 144/2 = 24, and typed PASS on four certificates and
three gates whatever the seed or real form.
"""
import ast
import dataclasses
import inspect
import itertools
import json
import re

import numpy as np
import pytest

from metaphysica.simulations.core.variants import forced
from metaphysica.simulations.PM.paper.appendices import (
    appendix_p_g2_holonomy as module)
from metaphysica.simulations.PM.paper.appendices import appendix_p_text as text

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
# case: (b2, b3, chi_eff, n_gen, holonomy-G2 metric established)
VALUES = {
    "default": (12, 43, 144, 3, True),
    "seed_24": (4, 24, 144, 3, False),
    "seed_7_joyce": (0, 7, 0, 0, False),
    "seed_19_joyce": (4, 19, 48, 1, False),
    "seed_31_joyce": (8, 31, 96, 2, False),
    "all_plus_one": (12, 43, 144, 3, False),
}
FORMULA_IDS = [
    "g2-3form-definition-v19", "g2-4form-definition-v19",
    "g2-as-so7-subgroup-v19", "g2-holonomy-condition-v19",
    "g2-ricci-flat-v19", "octonion-multiplication-v19",
    "g2-automorphism-v19", "associative-3cycle-v19",
    "coassociative-4cycle-v19", "betti-number-relation-v19",
    "b3-from-euler-v19", "generations-b3-over-8-abandoned",
    "su3-from-3cycles-v19", "su2-from-4cycles-v19",
]
CERT_IDS = ["CERT_APPENDIX_P_G2_DIM", "CERT_APPENDIX_P_RICCI_FLAT",
            "CERT_APPENDIX_P_BETTI", "CERT_APPENDIX_P_CHIRAL_SPECTRUM"]
REMOVED = (
    "UNIQUE", "without any tuning", "no cosmological constant contribution",
    "unit sphere bundle", "emerges from the E", "support SU(3)",
    "support SU(2)", "= 24 \\quad", "chi(\\Sigma^4) = 2 \\text",
    "both together determine", "are not free parameters",
)


def _plain(value):
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {f.name: getattr(value, f.name)
                for f in dataclasses.fields(value)}
    return str(value)


@pytest.fixture(scope="module", params=list(CASES))
def case(request):
    with forced(CASES[request.param]):
        appendix = module.AppendixPG2Holonomy()
        parts = {name: json.loads(json.dumps(
            getattr(appendix, name)(), default=_plain, ensure_ascii=False))
            for name in METHODS}
    return request.param, parts


def _dump(parts):
    return json.dumps(parts, ensure_ascii=False)


def test_numbers_follow_the_selection(case):
    name, parts = case
    b2, b3, chi, n_gen, _ = VALUES[name]
    table = [b for b in parts["get_section_content"]["content_blocks"]
             if b["type"] == "table"]
    rows = {row[1]: row[2] for row in table[0]["rows"]}
    assert [rows[k] for k in ("b_2", "b_3", "chi_eff", "n_gen")] == [
        str(b2), str(b3), str(chi), str(n_gen)]
    formulas = {f["id"]: f for f in parts["get_formulas"]}
    assert formulas["generations-b3-over-8-abandoned"]["value"] == b3 / 8
    euler = formulas["b3-from-euler-v19"]
    assert "= %d \\neq b_3 = %d" % (chi // 2, b3) in euler["latex"]
    assert euler["category"] == "FALSIFIED"


def test_certificates_checks_and_gates_are_evaluated(case):
    name, parts = case
    b3, established = VALUES[name][1], VALUES[name][4]
    compact = name != "all_plus_one"
    certs = parts["get_certificates"]
    assert [c["id"] for c in certs] == CERT_IDS
    assert [c["status"] for c in certs] == [
        "PASS", "PASS" if established else "OFFLINE",
        "PASS" if b3 == 24 else "FAIL", "OFFLINE"]
    assert "not evaluated" in certs[3]["assertion"]
    report = parts["validate_self"]
    assert [c["passed"] for c in report["checks"]] == [
        True, established, compact, established]
    assert report["passed"] is (established and compact)
    gates = parts["get_gate_checks"]
    assert [g["result"] for g in gates] == [established, False, False]
    assert all("ot evaluated" in g["assertion"] for g in gates[1:])


def test_false_claims_are_gone(case):
    dump = _dump(case[1])
    assert not [claim for claim in REMOVED if claim in dump]


def test_ids_and_section_order_are_unchanged(case):
    parts = case[1]
    assert [f["id"] for f in parts["get_formulas"]] == FORMULA_IDS
    heads = [found[1]
             for b in parts["get_section_content"]["content_blocks"]
             if (found := re.match(r"(?:<[^>]+>)*(P\.\d+) ",
                                   str(b.get("content"))))]
    assert heads == ["P.%d" % n for n in range(1, 11)]


def test_b3_over_8_is_called_off_path_only_where_it_is(case):
    name, parts = case
    dump = _dump(parts["get_section_content"])
    in_force = "This path uses the b_3/8 route" in dump
    assert in_force is (name == "seed_24")
    assert ("OFF-PATH (n_gen_source" in dump) is not in_force


def test_no_su3_source_is_claimed(case):
    dump = _dump(case[1]["get_section_content"])
    assert "None of these carries a 4D gauge field" in dump
    assert ("at the orbifold point (CG.5)" in dump) is (
        case[0] in ("default", "seed_19_joyce", "seed_31_joyce"))


def test_split_form_path_says_the_forms_are_not_the_models():
    with forced(CASES["all_plus_one"]):
        dump = _dump(json.loads(json.dumps(
            module.AppendixPG2Holonomy().get_section_content(),
            default=_plain)))
    assert "SPLIT real form" in dump
    assert "not the model's 3-form on this path" in dump


def test_printed_forms_are_a_compact_g2_structure():
    """phi has a 14-dimensional stabiliser, induces the flat metric, and the
    printed psi is its Hodge dual."""
    assert text.stabiliser_dim() == 14
    assert np.allclose(text.metric_from_phi(), np.eye(7))
    dual = {}
    for indices, sign in text.PHI_TERMS:
        rest = tuple(sorted(set(range(1, 8)) - set(indices)))
        dual[rest] = sign * text._sign(indices + rest)
    printed = {tuple(int(d) for d in digits): -1 if mark == "-" else 1
               for mark, digits in re.findall(
                   r"([+-]?)\s*dx\^\{(\d{4})\}", module.PSI_LATEX)}
    assert printed == dual
    phi = {tuple(int(d) for d in digits): -1 if mark == "-" else 1
           for mark, digits in re.findall(
               r"([+-]?)\s*dx\^\{(\d{3})\}", module.PHI_LATEX)}
    assert phi == dict(text.PHI_TERMS)
    assert len(list(itertools.chain(phi, dual))) == 14


def test_run_values_are_unchanged():
    class Inputs:
        values = {"topology.mephorash_chi": 144, "topology.elder_kads": 43,
                  "topology.b2": 12}

        def get_param(self, path):
            return self.values[path]

    assert module.AppendixPG2Holonomy().run(Inputs()) == {
        "g2_holonomy.dim_g2": 14, "g2_holonomy.dim_so7": 21,
        "g2_holonomy.num_octonion_units": 7, "g2_holonomy.b2": 12,
        "g2_holonomy.n_gen": 5.375, "g2_holonomy.mephorash_chi": 144,
        "g2_holonomy.elder_kads": 43,
    }


@pytest.mark.parametrize("source_module", [module, text])
def test_sources_read_per_call_and_functions_are_short(source_module):
    source = inspect.getsource(source_module)
    assert not re.search(r"\b_REG\b", source)
    assert "get_registry(" not in source
    assert not [node.name for node in ast.walk(ast.parse(source))
                if isinstance(node, ast.FunctionDef)
                and node.end_lineno - node.lineno + 1 > 60]
