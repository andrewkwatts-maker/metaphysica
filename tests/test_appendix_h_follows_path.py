"""Appendix H states the root budget of the selection in force.

FOUND: run() reads n from b_3, so the default build (b_3 = 43) publishes 903
generators, 915 roots, 790 hidden supports, ratio 0.13661 and angle 7.8518 deg,
while the section, formulas, parameters, certificates, checks and gates all
stated 276 / 288 / 163 / 0.4340 / 25.72 deg and typed PASS or True whatever the
seed. _live_budget() also fell back to 24 when the seed could not be read.
The expected numbers below are typed per seed: n(n-1)/2, plus 12, minus 125,
125/roots and its arcsine (which does not exist on seed_7, where 125 > 33).
"""
import ast
import dataclasses
import inspect
import json
import math
import re

import pytest

from metaphysica.simulations.core.variants import forced
from metaphysica.simulations.PM.geometry import b3_path
from metaphysica.simulations.PM.paper import results_text
from metaphysica.simulations.PM.paper.appendices import (
    appendix_h_288_roots as module)
from metaphysica.simulations.PM.paper.appendices import appendix_h_text as text

CASES = {seed: {"b3_seed": seed} for seed in b3_path.PATHS}
CASES["all_plus_one"] = {"g2_form_convention": "all_plus_one"}
METHODS = ("get_section_content", "get_formulas",
           "get_output_param_definitions", "get_certificates",
           "get_learning_materials", "get_references", "validate_self",
           "get_gate_checks")
# seed: (b3, generators, roots, hidden, ratio, angle in deg)
SEED_VALUES = {
    "seed_7_joyce": (7, 21, 33, -92, 3.787878787878788, math.nan),
    "seed_19_joyce": (19, 171, 183, 58, 0.6830601092896175,
                      43.0832360658415),
    "seed_24": (24, 276, 288, 163, 0.4340277777777778, 25.723445992028616),
    "seed_31_joyce": (31, 465, 477, 352, 0.2620545073375262,
                      15.192004332468343),
    "seed_43_joyce": (43, 903, 915, 790, 0.1366120218579235,
                      7.8518456431673584),
}
# seed: (ratio cell, angle cell)
SEED_CELLS = {
    "seed_7_joyce": ("3.7879", "nan°"),
    "seed_19_joyce": ("0.6831", "43.08°"),
    "seed_24": ("0.4340", "25.72°"),
    "seed_31_joyce": ("0.2621", "15.19°"),
    "seed_43_joyce": ("0.1366", "7.85°"),
}
HEADERS = ["Quantity", "Formula", "Published on this path", "At n = 24",
           "Status"]
FORMULA_IDS = [
    "so24-generators", "shadow-torsion-sum", "ancestral-roots-derivation",
    "sterile-projection-filter", "hidden-support-count",
    "e8xe8-root-decomposition", "pressure-divisor-formula",
]
PARAM_PATHS = [
    "topology.ancestral_roots", "topology.torsion_per_shadow",
    "topology.sterile_angle", "topology.e8_root_count",
    "topology.e8_tilde_compactified_roots", "topology.so24_generators",
    "topology.shadow_torsion_total", "topology.hidden_supports",
    "topology.sterile_ratio",
]
CERT_IDS = [
    "cert-288-decomposition", "cert-so24-generators", "cert-288-formula",
    "cert-active-hidden-split",
]
CHECK_NAMES = [
    "root_count_288_e8", "so24_dimension_276", "active_hidden_partition",
    "sterile_saturation_ratio", "sterile_angle_consistency",
    "manifold_cost_torsion_half", "root_budget_equation",
    "torsion_isotropy_check",
]
GATE_IDS = ["G03", "G06", "G08"]
RETIRED = (r"(?i)\bprov(es|ing)\b", r"(?i)quaternionic",
           r"(?i)ensures the universe is isotropic", r"(?i)deep connection",
           r"(?i)mathematical foundation", r"(?i)geometrically fixed",
           r"(?i)re-?verification passes")
# Allowed only when denied, e.g. 'no anomaly cancellation is computed'.
ONLY_DENIED = ("anomaly cancellation", "metric lock")
B3_NAMED = r"(?:b₃|b_3|b_\{3\}|b<sub>3</sub>)\s*=\s*(\d+)\b(?!\.\d)"


class _Registry:
    """Just what run() reads; the shared PMRegistry is never written."""

    def __init__(self, b3):
        self._values = {"topology.elder_kads": b3, "registry.node_count": 125}

    def get(self, path, default=None):
        if path not in self._values and default is None:
            raise KeyError(path)
        return self._values.get(path, default)

    def set_param(self, *args, **kwargs):
        pass


def _plain(obj):
    return vars(obj) if dataclasses.is_dataclass(obj) else str(obj)


def _dump(value):
    return json.dumps(value, ensure_ascii=False, default=_plain)


def _render(sim):
    out = {m: _dump(getattr(sim, m)()) for m in METHODS}
    out["metadata"] = sim.metadata.description
    return out


@pytest.fixture(scope="module", params=sorted(CASES))
def case(request):
    with forced(CASES[request.param]):
        sim = module.AppendixH288Roots()
        seed = b3_path.resolve_path()
        run = sim.run(_Registry(SEED_VALUES[seed][0]))
        return {
            "name": request.param, "seed": seed,
            "parts": dict(_render(sim), run=_dump(run)), "run": run,
            "b3": results_text.live_b3(), "chi": results_text.chi_eff(),
            "live": text.live(), "bulk": text.bulk(),
            "formulas": {f.id: f for f in sim.get_formulas()},
            "params": [p.path for p in sim.get_output_param_definitions()],
            "certs": {c["id"]: c for c in sim.get_certificates()},
            "checks": {c["name"]: c for c in sim.validate_self()["checks"]},
            "gates": {g["gate_id"]: g for g in sim.get_gate_checks()},
            "section": sim.get_section_content(),
            "refs": list(sim.FORMULA_REFS),
        }


def _says(body, number):
    """`body` states the integer (sign aside) as a whole number."""
    return re.search(r"(?<![\d.])%d(?!\d|\.\d)" % abs(number), body)


def test_run_gives_the_values_of_the_seed(case):
    b3, gens, roots, hidden, ratio, angle = SEED_VALUES[case["seed"]]
    assert case["b3"] == b3
    expected = {
        "topology.ancestral_roots": roots,
        "topology.so24_generators": gens,
        "topology.shadow_torsion_total": 24,
        "topology.hidden_supports": hidden,
        "topology.sterile_ratio": ratio,
        "topology.sterile_angle": angle,
        "topology.torsion_per_shadow": 12.0,
        "topology.e8_root_count": 240.0,
        "topology.e8_tilde_compactified_roots": 48.0,
    }
    exact = {
        "validation.288_root_verified": roots == 288,
        "topology.ancestral_group_label": "SO(%d)" % b3,
        "topology.ancestral_budget_label": "%d + 24 - 12 = %d" % (gens, roots),
        "validation.so24_reading_holds": b3 == 24,
    }
    run = case["run"]
    assert set(run) == set(expected) | set(exact) | {
        "topology.ancestral_reading_note"}
    for path, value in expected.items():
        assert run[path] == pytest.approx(
            value, rel=1e-12, abs=0, nan_ok=True), path
    for path, value in exact.items():
        assert run[path] == value, path
    assert isinstance(run["topology.ancestral_reading_note"], str)


def test_the_budgets_are_the_typed_ones(case):
    b3, gens, roots, hidden, ratio, angle = SEED_VALUES[case["seed"]]
    live, bulk = case["live"], case["bulk"]
    assert (live.n, live.generators, live.torsion, live.cost, live.roots,
            live.active, live.hidden) == (b3, gens, 24, 12, roots, 125, hidden)
    assert (live.ratio, live.angle) == pytest.approx(
        (ratio, angle), rel=1e-12, nan_ok=True)
    assert (live.pressure, live.chi) == (b3 * b3 / 4, case["chi"])
    assert (bulk.n, bulk.generators, bulk.roots, bulk.hidden) == (
        24, 276, 288, 163)
    assert (live.so24_holds, live.closes, live.pressure_holds) == (
        b3 == 24, roots == 288, b3 * b3 / 4 == case["chi"])


def test_the_table_sets_the_live_value_beside_n_24(case):
    _, gens, roots, hidden = SEED_VALUES[case["seed"]][:4]
    cells = [str(gens), "24", str(roots), "125", str(hidden),
             *SEED_CELLS[case["seed"]]]
    bulk_cells = ["276", "24", "288", "125", "163", *SEED_CELLS["seed_24"]]
    tables = [b for b in case["section"].content_blocks if b.type == "table"]
    assert len(tables) == 1
    assert tables[0].headers == HEADERS == text.TABLE_HEADERS
    rows = tables[0].rows
    assert len(rows) == 7 and {len(row) for row in rows} == {5}
    assert [row[2] for row in rows] == cells == text._cells(case["live"])
    assert [row[3] for row in rows] == bulk_cells == text._cells(case["bulk"])


def test_certificates_agree_with_the_live_budget(case):
    _, gens, roots, hidden = SEED_VALUES[case["seed"]][:4]
    certs = case["certs"]
    passes = {key: c["status"] == "PASS" for key, c in certs.items()}
    assert passes == dict(zip(CERT_IDS, [
        roots == 240 + 48, True, roots == 288, True]))
    assert passes["cert-288-formula"] == (case["seed"] == "seed_24")
    for key, number in (("cert-288-decomposition", roots),
                        ("cert-so24-generators", gens),
                        ("cert-288-formula", roots),
                        ("cert-active-hidden-split", hidden)):
        assert _says(certs[key]["assertion"], number), (key, number)
    assert "by construction" in certs["cert-active-hidden-split"]["assertion"]


def test_checks_agree_with_the_live_budget(case):
    closes = case["seed"] == "seed_24"
    checks = case["checks"]
    passed = {name: bool(c["passed"]) for name, c in checks.items()}
    assert passed == dict(zip(CHECK_NAMES, [
        closes, closes, True, closes, closes, True, closes, True]))
    for name, check in checks.items():
        if not check["passed"]:
            assert check["log_level"] == "ERROR", name


def test_gates_agree_with_the_live_budget(case):
    closes = case["seed"] == "seed_24"
    gates = case["gates"]
    assert {key: bool(g["result"]) for key, g in gates.items()} == {
        "G03": closes, "G06": False, "G08": closes}
    assert "not evaluated" in gates["G06"]["assertion"].lower()
    ratio_cell = SEED_CELLS[case["seed"]][0]
    roots = SEED_VALUES[case["seed"]][2]
    assertion = gates["G08"]["assertion"]
    assert ratio_cell in assertion or "125/%d" % roots in assertion


def test_formula_categories(case):
    b3 = SEED_VALUES[case["seed"]][0]
    expected = dict.fromkeys(FORMULA_IDS, "ANSATZ")
    expected["so24-generators"] = "GEOMETRIC"
    if b3 * b3 / 4 != case["chi"]:
        expected["pressure-divisor-formula"] = "FALSIFIED"
    assert {k: f.category for k, f in case["formulas"].items()} == expected


def test_descriptions_say_what_the_build_publishes(case):
    if case["seed"] == "seed_24":
        return
    b3, gens, roots, hidden = SEED_VALUES[case["seed"]][:4]
    described = {k: f.description for k, f in case["formulas"].items()}
    for key, number in (("so24-generators", gens),
                        ("ancestral-roots-derivation", roots),
                        ("hidden-support-count", hidden),
                        ("e8xe8-root-decomposition", roots)):
        assert _says(described[key], number), (key, number)
    ratio, angle = SEED_CELLS[case["seed"]]
    sterile = described["sterile-projection-filter"]
    assert ratio in sterile or angle.rstrip("°") in sterile
    assert "%g" % (b3 * b3 / 4) in described["pressure-divisor-formula"]


def test_off_seed_24_the_section_states_the_live_counts(case):
    b3, gens, roots = SEED_VALUES[case["seed"]][:3]
    prose = _dump([b for b in case["section"].content_blocks
                   if b.type != "table"])
    assert "%g" % (b3 * b3 / 4) in prose and _says(prose, case["chi"])
    if case["seed"] != "seed_24":
        assert _says(prose, roots) and _says(prose, gens)


def test_every_part_names_only_the_live_seed_or_24(case):
    allowed = {str(case["b3"]), "24"}
    for part, body in case["parts"].items():
        assert set(re.findall(B3_NAMED, body)) <= allowed, part


def test_removed_claims_are_gone(case):
    for part, body in case["parts"].items():
        for pattern in RETIRED:
            assert not re.search(pattern, body), (part, pattern)
        for phrase in ONLY_DENIED:
            for match in re.finditer("(?i)" + phrase, body):
                before = body[max(0, match.start() - 8):match.start()]
                assert re.search(r"(?i)\bno\b", before), (part, phrase, before)


def test_ids_and_their_order_are_unchanged(case):
    assert case["refs"] == FORMULA_IDS
    assert list(case["formulas"]) == FORMULA_IDS
    assert [f.label for f in case["formulas"].values()] == [
        "(H.%d)" % n for n in range(1, 8)]
    assert case["params"] == PARAM_PATHS
    assert list(case["certs"]) == CERT_IDS
    assert list(case["checks"]) == CHECK_NAMES
    assert list(case["gates"]) == GATE_IDS
    assert case["section"].section_id == "H"


def test_the_section_runs_status_table_then_h1_to_h8(case):
    blocks = case["section"].content_blocks
    heads = {b.content.split()[0]: i for i, b in enumerate(blocks)
             if b.type == "heading" and b.content.startswith("H.")}
    assert list(heads) == ["H.%d" % n for n in range(1, 9)]
    kinds = [b.type for b in blocks]
    assert kinds.index("paragraph") < kinds.index("table") < heads["H.1"]
    assert [b.formula_id for b in blocks
            if b.type == "formula"] == FORMULA_IDS


def test_no_title_is_cut_at_a_decimal_point(case):
    for formula in json.loads(case["parts"]["get_formulas"]):
        title, description = formula["title"], formula["description"]
        assert title, formula["id"]
        if description.startswith(title):
            rest = description[len(title):]
            assert not re.match(r"\.\d", rest), (formula["id"], title)
        assert not re.search(r"= \d+$", title), (formula["id"], title)


class _Unresolved(RuntimeError):
    pass


def test_live_budget_raises_when_the_seed_cannot_be_resolved(monkeypatch):
    def fail(*args, **kwargs):
        raise _Unresolved("seed cannot be resolved")

    monkeypatch.setattr(b3_path, "resolve_path", fail)
    monkeypatch.setattr(b3_path, "seed_values", fail)
    with pytest.raises(_Unresolved):
        module._live_budget()


@pytest.mark.parametrize("source_module", [module, text])
def test_sources_read_per_call_and_functions_are_short(source_module):
    source = inspect.getsource(source_module)
    assert not re.search(r"\b_REG\b", source)
    assert "get_registry(" not in source
    long = [node.name for node in ast.walk(ast.parse(source))
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.end_lineno - node.lineno + 1 > 60]
    assert not long
