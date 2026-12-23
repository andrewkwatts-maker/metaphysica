"""Section 5.6 states the thawing numbers of the selection in force.

FOUND: the section printed the first seed the process loaded, typed the
b_3 = 24 leakage (0.133, "13.3%"), named Joyce's construction on seeds it does
not reach, called b_3 = 24 falsified on seed_24, said w tends to -1 at high
redshift where it tends to w0 + wa, and gave Ricci flow as the cause.
"""
import dataclasses
import inspect
import json
import re

import pytest

from metaphysica.simulations.base.established import EstablishedPhysics
from metaphysica.simulations.core.variants import FORKS, forced
from metaphysica.simulations.PM.cosmology import dark_energy_thawing as det
from metaphysica.simulations.PM.cosmology import (
    dark_energy_thawing_text as text)
from metaphysica.simulations.PM.geometry.b3_path import PATHS
from metaphysica.simulations.PM.paper import core_text, results_text

DEFAULT = FORKS["b3_seed"].default()
CASES = {seed: {"b3_seed": seed} for seed in PATHS}
CASES["all_plus_one"] = {"g2_form_convention": "all_plus_one"}
CASES["mep_11_13"] = {"dark_energy_mechanism": "mep_11_13"}
CASES["b3_live"] = {"dark_energy_betti": "b3_live"}
ROW = re.compile(r"CG\.\d+")
METHODS = ("get_section_content", "get_formulas",
           "get_output_param_definitions", "get_certificates",
           "get_learning_materials", "validate_self", "get_gate_checks",
           "get_foundations", "get_references", "get_beginner_explanation")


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
        sim = det.DarkEnergyEvolution()
        parts = _render(sim)
        seed = CASES[request.param].get("b3_seed", DEFAULT)
        return {"name": request.param, "seed": seed, "parts": parts,
                "b3": results_text.live_b3(), "chi": results_text.chi_eff(),
                "text": "".join(parts.values()),
                "checks": sim.validate_self()["checks"],
                "certs": {c["id"]: c for c in sim.get_certificates()},
                "published": results_text.w0_value()}


def test_every_part_uses_the_live_seed(case):
    b3 = case["b3"]
    for part in ("get_section_content", "get_formulas", "metadata",
                 "get_beginner_explanation"):
        found = set(re.findall(r"b₃ = (\d+)\b", case["parts"][part]))
        assert found <= {str(b3), "24"}, part
        if part == "metadata":
            assert found == {str(b3)}
    assert "-%d/%d" % (b3 - 1, b3) in case["parts"]["get_formulas"]


def test_the_leakage_is_the_live_one_or_undefined(case):
    b3, chi = case["b3"], case["chi"]
    section = case["parts"]["get_section_content"]
    check = [c for c in case["checks"] if "leakage" in c["name"]][0]
    if chi == 0:
        assert "ε_T is undefined" in section
        assert "undefined" in check["message"] and not check["passed"]
        return
    value = b3 / chi * (1 - b3 ** -0.5)
    assert "ε_T = %.4f" % value in section
    assert "%.4f" % value in check["message"]
    assert "%.4f" % value in case["parts"]["get_output_param_definitions"]


def test_the_leakage_check_passes_before_a_run_on_the_default():
    checks = det.DarkEnergyEvolution().validate_self()["checks"]
    assert [c["passed"] for c in checks if "leakage" in c["name"]] == [True]


def test_no_rate_and_no_stale_leakage(case):
    assert "13.3%" not in case["text"]
    assert "0.133" not in case["text"].replace("0.1326", "") \
        or case["b3"] == 24


def test_high_redshift_limit_is_w0_plus_wa(case):
    b3 = case["b3"]
    limit = (-1 + 1 / b3) - 4 / b3 ** 0.5
    section = case["parts"]["get_section_content"]
    assert "tends to w₀ + wₐ = %.3f" % limit in section
    assert "falls below −1 beyond" in section
    assert "approaches -1 at high z" not in case["text"]


def test_crossing_redshift_solves_the_cpl_line():
    w0, wa = det.thawing_w0(43), -4 / 43 ** 0.5
    z = text.crossing_redshift(w0, wa)
    assert w0 + wa * z / (1 + z) == pytest.approx(-1.0)
    assert text.crossing_redshift(-0.9, 0.1) is None
    assert text.crossing_redshift(-0.9, 0.0) is None


def test_ricci_flow_is_not_given_as_the_cause(case):
    assert "is Ricci-flat, so Ricci flow leaves it" in \
        case["parts"]["get_section_content"]
    for claim in ("signature of G₂ Ricci flow", "precise geometric origin",
                  "relaxation IS the thawing", "is relaxing under Ricci flow",
                  "The 'thawing' is Ricci flow"):
        assert claim not in case["text"], claim
    formulas = json.loads(case["parts"]["get_formulas"])
    row = [f for f in formulas if f["id"] == "ricci-thawing-mechanism"][0]
    assert row["category"] == "ANSATZ"


def test_the_retired_identity_is_falsified_only_off_its_seed(case):
    off = case["b3"] != 24
    assert ("FALSIFIED" in case["text"]) is off
    assert ("does equal b3/2" in case["text"]) is not off
    assert case["certs"]["CERT_THAWING_W0_EXACT_TOPOLOGY"]["status"] \
        == ("FAIL" if off else "PASS")


def test_oddness_is_computed(case):
    assert ("left unpaired" in case["text"]) is bool(case["b3"] % 2)


def test_joyces_construction_is_named_only_where_it_reaches(case):
    reached = PATHS[case["seed"]]["reachable_by_joyce"]
    assert ("no construction is known" in case["text"]) is not reached
    assert ("T^7/(Z/2)^3" in case["text"]) is reached


def test_the_published_w0_is_told_apart_from_this_one(case):
    section = case["parts"]["get_section_content"]
    assert case["published"] in section
    assert ("not the mechanism selected" in section) \
        is (case["name"] == "mep_11_13")


def test_the_scored_row_is_the_established_one():
    from metaphysica.simulations.base import PMRegistry

    registry = PMRegistry()
    EstablishedPhysics.load_into_registry(registry)
    for key, row in text.THAWING_ROW.items():
        entry = registry.get_entry("desi.%s_thawing" % key)
        assert (entry.value, entry.uncertainty) == row


def test_the_unsourced_error_is_gone(case):
    assert not re.search(r"0\.99 (±|\+/-) 0\.32", case["text"])
    assert "UNVERIFIED" in case["certs"]["CERT_THAWING_W0_DESI"]["assertion"]


@pytest.mark.parametrize("name", sorted(CASES))
def test_only_certificate_rows_that_hold_are_cited(name):
    with forced(CASES[name]):
        cited = set(ROW.findall("".join(
            _render(det.DarkEnergyEvolution()).values())))
        if not cited:
            return
        holds = {k.strip("()"): v["holds"]
                 for k, v in core_text._cert().items()}
        assert {row for row in cited if not holds[row]} == set()


def test_the_section_keeps_no_cached_registry():
    source = inspect.getsource(det)
    assert "_REG" not in source and "get_registry" not in source


def test_formula_titles_are_not_cut_mid_word(case):
    for row in json.loads(case["parts"]["get_formulas"]):
        title = row.get("title") or ""
        assert not re.search(r", \w$", title), title


def test_four_faces_are_not_called_h11(case):
    assert "h^{1,1} = 4" not in case["text"]
