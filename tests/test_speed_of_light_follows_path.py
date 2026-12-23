"""Section 5.8 states the speed-of-light chain of the selection in force.

FOUND: numbers typed for b_3 = 24 (18/24, 264/164, 12.4) were printed beside
live results, so other seeds showed arithmetic that did not give their value.
A fit of chosen integers was presented as a derivation and a prediction, and c
was called "exact since 2019" (it has been exact since 1983).
"""
import ast
import dataclasses
import inspect
import json
import re

import pytest

from metaphysica.simulations.base import PMRegistry
from metaphysica.simulations.core.variants import FORKS, forced
from metaphysica.simulations.PM.cosmology import speed_of_light as sol
from metaphysica.simulations.PM.cosmology import speed_of_light_text as text
from metaphysica.simulations.PM.geometry.b3_path import PATHS
from metaphysica.simulations.PM.paper import results_text

DEFAULT = FORKS["b3_seed"].default()
CASES = {seed: {"b3_seed": seed} for seed in PATHS}
CASES["all_plus_one"] = {"g2_form_convention": "all_plus_one"}
METHODS = ("get_section_content", "get_formulas",
           "get_output_param_definitions", "get_certificates",
           "get_learning_materials", "validate_self", "get_gate_checks",
           "get_foundations", "get_references")
FORMULA_IDS = {
    "speed-of-light-derivation", "harmonic-cycle-fraction",
    "bulk-metric-ratio", "metric-conversion", "pneuma-tensioner-z6",
    "decad3-projection", "speed-of-light-chain"}
ROWS = ("stretching_factor", "gnostic_conversion", "speed_of_light_derived")
STALE = ("18/24", "10/24", "264/164", "= 12.4")
BANNED = ("since 2019", "48 weyl", "photon propagation",
          "drag of the shadow")
NUMBER = r"([\d.]+)"


def _plain(obj):
    return vars(obj) if dataclasses.is_dataclass(obj) else str(obj)


def _render(sim):
    out = {m: json.dumps(getattr(sim, m)(), ensure_ascii=False,
                         default=_plain) for m in METHODS}
    out["metadata"] = sim.metadata.description
    return out


def _find_rows(node, found):
    """The named-constant rows, wherever the manifest nests them."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ROWS and isinstance(value, dict) and "formula" in value:
                found[key] = value
            else:
                _find_rows(value, found)
    return found


def _run(sim, b3):
    """Run on a registry of its own, so no other test sees this b_3."""
    saved, PMRegistry._instance = PMRegistry._instance, None
    try:
        registry = PMRegistry()
        registry.set_param("topology.elder_kads", b3, source="test")
        return sim.run(registry)
    finally:
        PMRegistry._instance = saved


@pytest.fixture(scope="module", params=sorted(CASES))
def case(request):
    with forced(CASES[request.param]):
        sim = sol.SpeedOfLightV17()
        b3 = results_text.live_b3()
        source = results_text._registry()
        return {
            "name": request.param,
            "seed": CASES[request.param].get("b3_seed", DEFAULT),
            "b3": b3, "parts": _render(sim), "chain": text.chain(b3),
            "live": text.live_chain(), "run": _run(sim, b3),
            "registry": {name: getattr(source, name) for name in (
                "speed_of_light_derived", "spatial_projection",
                "stretching_factor", "gnostic_conversion",
                "geometric_ratio", "bulk_viscosity")},
            "rows": _find_rows(source.generate_named_constants_json(), {}),
            "formulas": sim.get_formulas(),
            "section": sim.get_section_content(),
            "certs": sim.get_certificates(),
            "gates": sim.get_gate_checks(),
            "valid": sim.validate_self()["passed"]}


def test_the_chain_is_the_registry(case):
    chain, reg = case["chain"], case["registry"]
    assert case["live"] == chain
    product = (reg["geometric_ratio"] * reg["stretching_factor"]
               * reg["bulk_viscosity"] * reg["gnostic_conversion"]
               * 10 ** 7 * reg["spatial_projection"])
    for got, want in (
            (chain.c, reg["speed_of_light_derived"]),
            (chain.proj, reg["spatial_projection"]),
            (chain.stretch, reg["stretching_factor"]),
            (chain.chi, reg["gnostic_conversion"]),
            (chain.c_geo, reg["geometric_ratio"]),
            (chain.c, product)):
        assert got == pytest.approx(want, rel=1e-12)


def test_run_returns_the_live_registry_values(case):
    run, reg = case["run"], case["registry"]
    c = reg["speed_of_light_derived"]
    gap = abs(c - text.CODATA_C)
    assert run == pytest.approx({
        "cosmology.speed_of_light_derived": c,
        "cosmology.c_variance_ms": gap,
        "cosmology.c_accuracy_percent": (1 - gap / text.CODATA_C) * 100,
        "cosmology.c_sigma_deviation": gap / text.BAND,
        "cosmology.spatial_projection": reg["spatial_projection"],
    }, rel=1e-12)


def test_every_part_uses_the_live_seed(case):
    for part, body in case["parts"].items():
        # "18/b₃ = ..." and "Z₆·b₃ = 10" are expressions, not statements of b₃.
        found = set(re.findall(r"(?<![/·])b₃ = (\d+)\b", body))
        assert found <= {str(case["b3"]), "24"}, part
        used = set(re.findall(r"\d+/b₃ = \d+/(\d+)", body))
        assert used <= {str(case["b3"])}, part


def test_no_typed_arithmetic_on_other_seeds(case):
    if case["b3"] == 24:
        return
    bodies = dict(case["parts"], rows=json.dumps(case["rows"],
                                                 ensure_ascii=False))
    for part, body in bodies.items():
        for stale in STALE:
            assert stale not in body, (part, stale)


def test_the_registry_rows_show_their_own_value(case):
    rows, reg = case["rows"], case["registry"]
    assert set(rows) == set(ROWS)
    for name, row in rows.items():
        assert row["value"] == pytest.approx(reg[name], rel=1e-12)
    a, b, total = map(float, re.search(
        r"= %s \+ %s = %s$" % ((NUMBER,) * 3),
        rows["stretching_factor"]["formula"]).groups())
    assert a + b == pytest.approx(total, rel=1e-3)
    assert total == pytest.approx(reg["stretching_factor"], rel=1e-3)
    top, bottom, shown = map(float, re.search(
        r"= %s/%s ≈ %s$" % ((NUMBER,) * 3),
        rows["gnostic_conversion"]["formula"]).groups())
    for got in (top / bottom, shown):
        assert got == pytest.approx(reg["gnostic_conversion"], abs=5e-5)


def test_the_registry_speed_row_multiplies_out(case):
    factors, result = case["rows"]["speed_of_light_derived"][
        "expanded"].split(" = ")
    product = 1.0
    for factor in factors.split(" × "):
        product *= 10 ** 7 if factor == "10^7" else float(factor)
    c = case["registry"]["speed_of_light_derived"]
    assert float(result.replace(",", "")) == pytest.approx(c, abs=0.01)
    assert product == pytest.approx(c, rel=5e-4)


def test_the_verdict_passes_on_seed_24_only(case):
    fitted = case["seed"] == "seed_24"
    assert fitted == (case["b3"] == 24)
    status = "PASS" if fitted else "FAIL"
    callouts = [b.callout_type for b in case["section"].content_blocks
                if b.type == "callout"]
    assert callouts == ["success" if fitted else "warning"]
    assert [c["status"] for c in case["certs"]] == [status, status]
    assert [g["result"] for g in case["gates"]] == [status]
    assert case["valid"] is fitted


def test_certificate_conditions_evaluate_to_their_status(case):
    for cert in case["certs"]:
        condition = cert["condition"]
        assert not re.search(r"\d,\d", condition)
        assert eval(condition) is (cert["status"] == "PASS"), condition


def test_no_retired_wording(case):
    for part, body in case["parts"].items():
        for phrase in BANNED:
            assert phrase not in body.lower(), (part, phrase)


def test_every_formula_is_fitted_and_resolves(case):
    ids = [f.id for f in case["formulas"]]
    assert sorted(ids) == sorted(FORMULA_IDS)
    assert {f.category for f in case["formulas"]} == {"FITTED"}
    section = case["section"]
    cited = set(section.formula_refs)
    cited |= {b.formula_id for b in section.content_blocks if b.formula_id}
    assert cited <= FORMULA_IDS


@pytest.mark.parametrize("module", [sol, text])
def test_no_cached_registry(module):
    source = inspect.getsource(module)
    assert not re.search(r"\b_REG\b", source)
    assert "get_registry" not in source


def test_the_match_exists_only_at_the_fitted_seed():
    assert text.chain(24).gap < text.BAND
    for b3 in (23, 25):
        assert text.chain(b3).gap > 0.03 * text.CODATA_C


@pytest.mark.parametrize("module", [sol, text])
def test_no_function_is_longer_than_60_lines(module):
    tree = ast.parse(inspect.getsource(module))
    long = {node.name: node.end_lineno - node.lineno + 1
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.end_lineno - node.lineno + 1 > 60}
    assert not long


def test_no_formula_title_is_cut_at_a_decimal_point():
    """A title is the description up to its first full stop."""
    for formula in sol.SpeedOfLightV17().get_formulas():
        assert not re.search(r"= \d+$", formula.title), formula.id
