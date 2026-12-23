"""Section 6.2.1 states the baryon asymmetry of the selection in force.

FOUND: the section printed the b_3 = 24 arithmetic on every path and quoted
6.05e-10 for a formula that gives 6.19e-10 there. Three other sections said the
published value sits "within 3%" of the measurement; at b_3 = 43 it is 18 sigma
off.
"""
import dataclasses
import importlib
import inspect
import json
import math
import re

import pytest

from metaphysica.simulations.core.variants import FORKS, forced
from metaphysica.simulations.PM.cosmology import baryon_asymmetry_text as text
from metaphysica.simulations.PM.cosmology.baryon_asymmetry import (
    BaryonAsymmetryV18)
from metaphysica.simulations.PM.geometry.b3_path import PATHS
from metaphysica.simulations.PM.paper import core_text

DEFAULT = FORKS["b3_seed"].default()
CASES = {seed: {"b3_seed": seed} for seed in PATHS}
CASES["all_plus_one"] = {"g2_form_convention": "all_plus_one"}
CASES["computed_vacuum"] = {"re_t_adoption": "computed_vacuum"}
ROW = re.compile(r"CG\.\d+")
METHODS = ("get_section_content", "get_formulas",
           "get_output_param_definitions", "get_certificates",
           "get_learning_materials", "validate_self", "get_gate_checks")


def _plain(obj):
    return vars(obj) if dataclasses.is_dataclass(obj) else str(obj)


def _render(sim):
    return {m: json.dumps(getattr(sim, m)(), ensure_ascii=False,
                          default=_plain) for m in METHODS}


def expected(b3):
    """The formula, written out independently of the module."""
    return (0.12 * b3 * (b3 / 72) * 0.5 * math.exp(-7.086)
            * 3.08e-5 / (2 * (b3 - 14)))


@pytest.fixture(scope="module", params=sorted(CASES))
def case(request):
    with forced(CASES[request.param]):
        sim = BaryonAsymmetryV18()
        parts = _render(sim)
        return {"name": request.param, "b3": text.live_b3(), "parts": parts,
                "text": "".join(parts.values()),
                "eta": sim.compute_baryon_asymmetry(),
                "gate": sim.get_gate_checks()[0]["result"],
                "quote": text.quoted_elsewhere()}


def test_the_value_is_the_live_seeds(case):
    assert case["eta"].eta_b == pytest.approx(expected(case["b3"]), rel=1e-9)
    assert text.sci(expected(case["b3"])) \
        in case["parts"]["get_section_content"]


def test_the_wrong_quote_is_gone(case):
    assert "6.05" not in case["text"]
    assert text.sci(expected(24)) == "6.19 × 10⁻¹⁰"


def test_b3_24_is_off_path_only_off_that_seed(case):
    off = case["b3"] != 24
    assert ("off-path seed" in case["text"]) is off
    assert ("retired seed" in case["text"]) is not off


def test_formulas_show_the_live_cycle_count(case):
    count = 2 * (case["b3"] - 14)
    assert "J / (2*(b3 - 14)) = 3.08e-5 / %d\"" % count \
        in case["parts"]["get_formulas"]


def test_a_negative_asymmetry_is_called_a_failure(case):
    assert ("excess of antimatter" in case["text"]) is (case["b3"] < 14)


def test_agreement_is_claimed_only_where_it_holds(case):
    content = case["parts"]["get_section_content"]
    agrees = bool(case["eta"].sigma_deviation < 3.0)
    assert ("path agrees with the measurement" in content) is agrees
    assert ("path disagrees with the measurement" in content) is not agrees
    assert case["gate"] == ("PASS" if agrees else "FAIL")


def test_the_missing_vacuum_is_said_where_it_was_asked_for(case):
    assert ("no minimum for re_t_adoption" in case["text"]) \
        is (case["name"] == "computed_vacuum")


def test_other_sections_quote_the_live_value(case):
    assert "%.1fσ" % case["eta"].sigma_deviation in case["quote"]
    mantissa = ("%.2e" % expected(case["b3"])).split("e")[0]
    assert "= %s&times;10" % mantissa.replace("-", "−") in case["quote"]


def test_joyces_construction_is_named_only_where_it_reaches(case):
    seed = CASES[case["name"]].get("b3_seed", DEFAULT)
    assert ("Joyce's resolution" in case["text"]) \
        is PATHS[seed]["reachable_by_joyce"]


@pytest.mark.parametrize("name", sorted(CASES))
def test_only_certificate_rows_that_hold_are_cited(name):
    with forced(CASES[name]):
        cited = set(ROW.findall("".join(_render(BaryonAsymmetryV18()).values())))
        if not cited:
            return
        holds = {k.strip("()"): v["holds"]
                 for k, v in core_text._cert().items()}
        assert {row for row in cited if not holds[row]} == set()


@pytest.mark.parametrize("name", ["results", "discussion", "integrity"])
def test_no_other_section_types_the_value(name):
    source = inspect.getsource(importlib.import_module(
        "metaphysica.simulations.PM.paper." + name))
    assert "eta_baryon_geometric = 6" not in source
    assert "quoted_elsewhere()" in source
