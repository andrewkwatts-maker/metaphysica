"""Appendix Z states the ledger of the selection in force.

FOUND: the appendix printed the b3 = 24 arithmetic on every seed, served typed
PASS certificates for closure, the gauge sum and the hierarchy ratio whatever
the seed, and claimed "zero free parameters" beside a factor 4040 fitted to the
SH0ES value. It also said 288//b3 gives 12 only at b3 = 24, which b3 = 23 also
does, so the sentence is now limited to the seeds of this model.
"""
import ast
import dataclasses
import inspect
import json
import re

import pytest

from metaphysica.simulations.core.variants import FORKS, forced
from metaphysica.simulations.PM.geometry.b3_path import PATHS, resolve_path
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route)
from metaphysica.simulations.PM.paper import results_text
from metaphysica.simulations.PM.paper.appendices import (
    appendix_z_terminal_ledger as module)
from metaphysica.simulations.PM.paper.appendices import appendix_z_text as text

DEFAULT = FORKS["b3_seed"].default()
CASES = {seed: {"b3_seed": seed} for seed in PATHS}
CASES["all_plus_one"] = {"g2_form_convention": "all_plus_one"}
METHODS = ("get_section_content", "get_formulas",
           "get_output_param_definitions", "get_certificates",
           "get_learning_materials", "get_references", "validate_self",
           "get_gate_checks")
# seed: (H0, c ratio, Cabibbo angle, gauge sum, hierarchy ratio)
SEED_VALUES = {
    "seed_7_joyce": (250.49603174603178, 41, 22.207654298596484,
                     1.476190476190476, 1692.7346938775513),
    "seed_19_joyce": (92.28801169590643, 15, 13.262676008304846,
                      0.7543859649122807, 229.76177285318556),
    "seed_24": (73.0613425925926, 12, 11.778232154550615,
                0.6666666666666666, 144.0),
    "seed_31_joyce": (56.56362007168459, 9, 10.346770615592984,
                      0.5913978494623656, 86.31009365244537),
    "seed_43_joyce": (40.77842377260982, 6, 8.771750236347492,
                      0.5193798449612403, 44.858842617631154),
}
CONSTANTS = {
    "terminal.manifold_tax": 12, "terminal.generation_count": 3,
    "physics.theta_qcd": 0.0, "cosmology.omega_total": 1.0,
    "physics.g_residue": 0.00012321898108661332,
    "cosmology.h0_unwinding_scale": 10.1,
}
FORMULA_IDS = [
    "c05m-manifold-tax", "c30s-shell-saturation", "c37cp-strong-cp-lock",
    "c38v7-curvature-invariant", "c42g-gravitational-anchor",
    "gauge-unification-sum", "hierarchy-ratio-squared",
    "speed-of-light-geometric", "cabibbo-angle-geometric",
    "terminal-closure-equation", "h0-unwinding-scale",
]
CERT_IDS = [
    "cert-zero-free-parameters", "cert-288-roots-complete",
    "cert-24-pins-complete", "cert-terminal-closure",
    "cert-gauge-unification-sum", "cert-hierarchy-ratio",
    "cert-h0-physical-range",
]
GATE_IDS = ["G72", "G01", "G03"]
RETIRED = (r"(?i)free parameters:\s*0", r"(?i)zero free parameters",
           r"(?i)exact unification", r"(?i)hierarchy problem solved",
           r"(?i)no inflation needed", r"(?i)axion eliminated",
           r"\b(Aleph|Alef|Bet|Beth|Gimel|Dalet|Hei|Vav|Zayin|Chet|Tet|Yod"
           r"|Kaf|Lamed|Mem|Samekh|Ayin|Tsadi|Qof|Resh|Shin|Tav)\b")


class _Registry:
    def set_param(self, *args):
        pass


def _plain(obj):
    return vars(obj) if dataclasses.is_dataclass(obj) else str(obj)


def _render(sim):
    out = {m: json.dumps(getattr(sim, m)(), ensure_ascii=False,
                         default=_plain) for m in METHODS}
    out["metadata"] = sim.metadata.description
    return out


@pytest.fixture(scope="module", params=sorted(CASES))
def case(request):
    with forced(CASES[request.param]):
        sim = module.AppendixZTerminalLedger()
        seed = resolve_path()
        return {
            "name": request.param, "seed": seed, "parts": _render(sim),
            "b3": results_text.live_b3(),
            "led": text.ledger(results_text.live_b3()),
            "run": sim.run(_Registry()), "route": generation_route(),
            "formulas": {f.id: f for f in sim.get_formulas()},
            "certs": {c["id"]: c for c in sim.get_certificates()},
            "checks": {c["name"]: c["passed"]
                       for c in sim.validate_self()["checks"]},
            "gates": {g["gate_id"]: g for g in sim.get_gate_checks()},
            "section": sim.get_section_content(),
        }


def _section_text(case):
    return case["parts"]["get_section_content"]


def test_run_gives_the_values_of_the_seed(case):
    led, run = case["led"], case["run"]
    h0, c_geo, cabibbo, gauge, hierarchy = SEED_VALUES[case["seed"]]
    expected = dict(CONSTANTS, **{
        "cosmology.H0_physical": h0, "physics.c_geometric": c_geo,
        "physics.cabibbo_angle": cabibbo, "physics.gauge_sum": gauge,
        "physics.hierarchy_ratio": hierarchy})
    assert set(run) == set(expected) | {"terminal.closure_verified"}
    assert run["terminal.closure_verified"] is True
    for path, value in expected.items():
        assert run[path] == pytest.approx(value, rel=1e-12, abs=0), path
    assert (led.h0, led.c_geo, led.theta_c, led.gauge_sum,
            led.hierarchy) == pytest.approx(
                (h0, c_geo, cabibbo, gauge, hierarchy), rel=1e-12)


def test_every_part_names_only_the_live_seed_or_24(case):
    allowed = {str(case["b3"]), "24"}
    for part, body in case["parts"].items():
        found = set(re.findall(r"(?<!/)b₃ = (\d+)\b(?!\.\d)", body))
        assert found <= allowed, part
    everything = "".join(case["parts"].values())
    assert ("the adopted seed" in everything) == (case["seed"] == DEFAULT)


def test_the_twelve_claim_is_limited_to_the_seeds_of_the_model(case):
    for part in ("get_formulas", "get_output_param_definitions"):
        assert ("Among the seeds of this model it gives 12 only at"
                in case["parts"][part]), part


def test_the_table_sets_the_live_value_beside_b3_24(case):
    table = [b for b in case["section"].content_blocks if b.type == "table"]
    rows = table[0].rows
    assert len(rows) == 11 and {len(row) for row in rows} == {5}
    assert [row[2] for row in rows] == text._cells(case["led"])
    assert [row[3] for row in rows] == text._cells(text.ledger(24))
    h0, c_geo = SEED_VALUES[case["seed"]][:2]
    assert rows[10][2] == "%.2f" % h0 and rows[7][2] == str(c_geo)
    assert rows[10][3] == "73.06" and rows[7][3] == "12"


def test_certificates_gate_and_checks_agree_with_the_ledger(case):
    led = case["led"]
    status = {key: c["status"] == "PASS" for key, c in case["certs"].items()}
    assert status == dict(zip(CERT_IDS, [
        False, True, led.pins_complete, led.closes, led.gauge_holds,
        led.hierarchy_holds, led.h0_in_range]))
    assert status["cert-terminal-closure"] == (case["seed"] == "seed_24")
    assert case["gates"]["G03"]["result"] == led.closes
    checks = case["checks"]
    assert checks["pins_24"] == led.pins_complete
    assert checks["terminal_closure_equation"] == led.closes
    assert checks["gauge_unification_sum"] == led.gauge_holds
    assert checks["hierarchy_ratio_144"] == led.hierarchy_holds
    assert checks["h0_physical_shoes_range"] == led.h0_in_range
    assert checks["roots_288"] and checks["active_hidden_sum"]


def test_falsified_categories_agree_with_the_ledger(case):
    led = case["led"]
    holds = {"gauge-unification-sum": led.gauge_holds,
             "hierarchy-ratio-squared": led.hierarchy_holds,
             "speed-of-light-geometric": led.c_holds,
             "cabibbo-angle-geometric": False,
             "terminal-closure-equation": led.closes,
             "h0-unwinding-scale": led.h0_in_range}
    for formula_id, formula in case["formulas"].items():
        assert (formula.category == "FALSIFIED") == (
            not holds.get(formula_id, True)), formula_id


def test_off_seed_24_the_section_says_closure_fails(case):
    section = _section_text(case)
    assert "The closure flag is typed True" in section
    assert ("so it FAILS" in section) == (case["seed"] != "seed_24")
    assert ("so it closes" in section) == (case["seed"] == "seed_24")


def test_the_generation_count_is_the_live_one(case):
    route, section = case["route"], _section_text(case)
    assert "n_gen = %s/%s = %g" % (
        route["symbol_plain"], route["denominator"],
        route["n_gen"]) in section
    assert ("disagrees with it" in section) == (route["n_gen"] != 3)


def test_retired_claims_are_gone(case):
    for part, body in case["parts"].items():
        for pattern in RETIRED:
            assert not re.search(pattern, body), (part, pattern)


def test_no_title_is_cut_at_a_decimal_point(case):
    titles = [f["title"] for f in
              json.loads(case["parts"]["get_formulas"])]
    assert len(titles) == len(FORMULA_IDS)
    assert not [t for t in titles if re.search(r"= \d+$", t)]


def test_ids_are_unchanged(case):
    assert list(case["formulas"]) == FORMULA_IDS
    assert list(case["certs"]) == CERT_IDS
    assert list(case["gates"]) == GATE_IDS


@pytest.mark.parametrize("source_module", [module, text])
def test_sources_read_per_call_and_functions_are_short(source_module):
    source = inspect.getsource(source_module)
    assert not re.search(r"\b_REG\b", source)
    assert "get_registry(" not in source
    long = [node.name for node in ast.walk(ast.parse(source))
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.end_lineno - node.lineno + 1 > 60]
    assert not long
