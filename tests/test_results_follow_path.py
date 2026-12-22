"""The results section states only what is true on the selection in force.

FOUND: the section printed the same H_0, w_0, sigmas and PASS verdicts on every
selection. The certificate for H_0 said PASS at 1.43 sigma even under
ricci_flow, where the engine gives 76.34 (3.2 sigma). The superseded callout
told a seed_24 build that seed_43_joyce was active.
"""
import dataclasses
import json

import pytest

from metaphysica.simulations.PM.geometry.b3_path import PATHS
from metaphysica.simulations.PM.paper import results_text as text
from metaphysica.simulations.PM.paper.results import ResultsV16_2
from metaphysica.simulations.PM.paper.superseded import superseded_text
from metaphysica.simulations.core.variants import FORKS, forced

DEFAULT = FORKS["b3_seed"].default()
CASES = {seed: {"b3_seed": seed} for seed in PATHS}
CASES.update({
    "all_plus_one": {"g2_form_convention": "all_plus_one"},
    "ricci_flow": {"h0_route": "ricci_flow"},
    "kk_bridge": {"h0_route": "kk_bridge"},
    "b3_live": {"dark_energy_betti": "b3_live"},
    "mep_11_13": {"dark_energy_mechanism": "mep_11_13"},
})


def _render_case(selection):
    with forced(selection):
        sim = ResultsV16_2()
        section = sim.get_section_content()
        return {
            "abstract": section.abstract,
            "blocks": json.dumps(
                [dataclasses.asdict(b) for b in section.content_blocks],
                ensure_ascii=False, default=str),
            "formulas": {f.id: f for f in sim.get_formulas()},
            "certs": sim.get_certificates(),
            "passed": sim.validate_self()["passed"],
            "callout": superseded_text(),
            "b3": text.live_b3(), "h0": text.h0(),
            "w0": text.w0_published(), "w0_live": text.w0_live(),
            "basis": text.w0_basis(),
        }


@pytest.fixture(scope="module")
def rendered():
    cache = {}

    def get(case):
        if case not in cache:
            cache[case] = _render_case(CASES[case])
        return cache[case]

    return get


def _status(out, fragment):
    found = [c["status"] for c in out["certs"] if fragment in c["assertion"]]
    assert len(found) == 1, found
    return found[0]


@pytest.mark.parametrize("case", sorted(CASES))
def test_the_section_prints_the_h0_this_build_computes(rendered, case):
    out = rendered(case)
    assert "H₀ = %.2f km/s/Mpc" % out["h0"] in out["abstract"]
    assert "H₀ = %.2f km/s/Mpc" % out["h0"] in out["blocks"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_the_h0_verdict_is_computed(rendered, case):
    out = rendered(case)
    near = abs(out["h0"] - 73.04) / 1.04 < 2.0
    assert _status(out, "H0") == ("PASS" if near else "FAIL")
    assert near or not out["passed"]


def test_the_h0_verdict_can_fail(rendered):
    assert _status(rendered(DEFAULT), "H0") == "PASS"
    assert _status(rendered("ricci_flow"), "H0") == "FAIL"
    assert _status(rendered("kk_bridge"), "H0") == "FAIL"


@pytest.mark.parametrize("case", sorted(CASES))
def test_the_w0_verdict_is_computed(rendered, case):
    out = rendered(case)
    near = abs(out["w0"] + 0.957) / 0.067 < 1.0
    assert _status(out, "w0") == ("PASS" if near else "FAIL")


@pytest.mark.parametrize("case", sorted(CASES))
def test_the_w0_formula_uses_the_live_seed(rendered, case):
    out = rendered(case)
    row = out["formulas"]["w0-derivation"]
    fraction = "-%d/%d" % (out["b3"] - 1, out["b3"])
    assert row.value == pytest.approx(out["w0_live"])
    assert fraction in row.plain_text
    assert fraction in row.eml_description


def test_an_input_w0_is_not_called_a_prediction(rendered):
    assert "not a prediction" in rendered(DEFAULT)["basis"]
    assert "not a prediction" not in rendered("b3_live")["basis"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_off_path_wording_only_off_seed_24(rendered, case):
    out = rendered(case)
    row = out["formulas"]["vacuum-floor"]
    assert ("OFF-PATH" in row.description) is (out["b3"] != 24)


@pytest.mark.parametrize("case", sorted(CASES))
def test_the_callout_names_the_seed_this_build_runs(rendered, case):
    callout = rendered(case)["callout"]
    seed = CASES[case].get("b3_seed", DEFAULT)
    if seed == DEFAULT:
        assert "The active path is %s" % DEFAULT in callout
    else:
        assert "This build runs %s" % seed in callout
        assert "The active path is" not in callout


@pytest.mark.parametrize("case", sorted(CASES))
def test_withdrawn_global_fit_is_not_claimed(rendered, case):
    row = rendered(case)["formulas"]["chi-squared-alignment"]
    assert "0.48" not in repr((row.description, row.derivation,
                               row.eml_description))
