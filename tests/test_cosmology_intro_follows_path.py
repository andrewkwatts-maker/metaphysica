"""Section 5.1 states only what is true on the selection in force.

FOUND: the section printed one seed's facts on every path. On seed_24 it called
b_3 = 24 "off-path", named Joyce's construction and cited CG.5, CG.6 and CG.8,
which fail there; b_3 came from the first registry built in the process, so a
later selection still printed 43.
"""
import dataclasses
import json
import re

import pytest

from metaphysica.simulations.PM.cosmology import cosmology_intro_text as text
from metaphysica.simulations.PM.cosmology.cosmology_intro import (
    CosmologyIntroV16)
from metaphysica.simulations.PM.geometry.b3_path import PATHS
from metaphysica.simulations.PM.geometry.geometry_narration import (
    fragments, holonomy_claim)
from metaphysica.simulations.PM.paper import core_text
from metaphysica.simulations.core.variants import FORKS, forced

DEFAULT = FORKS["b3_seed"].default()
CASES = {seed: {"b3_seed": seed} for seed in PATHS}
CASES.update({
    "all_plus_one": {"g2_form_convention": "all_plus_one"},
    "b3_live": {"dark_energy_betti": "b3_live"},
    "mep_11_13": {"dark_energy_mechanism": "mep_11_13"},
})
ROW = re.compile(r"CG\.\d+")
METHODS = ("get_section_content", "get_formulas",
           "get_output_param_definitions", "get_references",
           "get_certificates", "get_learning_materials", "validate_self",
           "get_beginner_explanation")


def _plain(obj):
    # vars, not asdict: asdict deep-copies, and Arithma expressions refuse.
    return vars(obj) if dataclasses.is_dataclass(obj) else str(obj)


def _render_case(selection):
    with forced(selection), pytest.MonkeyPatch.context() as patch:
        cert = core_text._cert()
        patch.setattr(core_text, "_cert", lambda: cert)
        sim = CosmologyIntroV16()
        checks = sim.validate_self()["checks"]
        return {
            "text": json.dumps([getattr(sim, m)() for m in METHODS],
                               ensure_ascii=False, default=_plain),
            "holds": {k.strip("()"): v["holds"] for k, v in cert.items()},
            "exists": bool(cert["(CG.13)"]["holds"]
                           and holonomy_claim()["may_claim_g2_holonomy"]),
            "b3": text.live_b3(),
            "bridges": text.bridges("Y_7"),
            "pairs": [c for c in checks if "pair off" in c["name"]],
            "calibrated": fragments("plain")["calibrated_at_24"],
            "w0_note": text.published_w0_note(),
        }


@pytest.fixture(scope="module")
def rendered():
    cache = {}

    def get(case):
        if case not in cache:
            cache[case] = _render_case(CASES[case])
        return cache[case]

    return get


@pytest.mark.parametrize("case", sorted(CASES))
def test_only_certificate_rows_that_hold_are_cited(rendered, case):
    out = rendered(case)
    cited = set(ROW.findall(out["text"]))
    assert "CG.11" in cited
    assert {row for row in cited if not out["holds"][row]} == set()


@pytest.mark.parametrize("case", sorted(CASES))
def test_joyces_construction_is_named_only_where_it_reaches(rendered, case):
    named = "Joyce's resolution" in rendered(case)["text"]
    seed = CASES[case].get("b3_seed", DEFAULT)
    assert named is PATHS[seed]["reachable_by_joyce"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_b3_24_is_off_path_only_off_that_seed(rendered, case):
    out = rendered(case)
    off = out["b3"] != 24
    assert ("the off-path seed" in out["text"]) is off
    assert ("the retired seed b₃ = 24" in out["text"]) is not off
    assert ("off-path" in out["calibrated"]) is off


@pytest.mark.parametrize("case", sorted(CASES))
def test_b3_is_the_live_one(rendered, case):
    out = rendered(case)
    assert "b_3 = %d of them" % out["b3"] in out["text"]
    assert len(out["pairs"]) == 1
    assert out["pairs"][0]["passed"] is (out["b3"] % 2 == 0)
    assert "the %d associative" % out["b3"] in out["pairs"][0]["name"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_bridge_correspondence_is_claimed_only_when_it_holds(rendered, case):
    out = rendered(case)
    assert ("does not hold here" in out["bridges"]) is not out["holds"]["CG.8"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_missing_holonomy_metric_is_said(rendered, case):
    out = rendered(case)
    assert ("so this step is an assumption" in out["text"]
            or "and this step is an assumption" in out["text"]) \
        is not out["exists"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_another_published_w0_is_stated(rendered, case):
    out = rendered(case)
    differs = case in ("b3_live", "mep_11_13")
    assert bool(out["w0_note"]) is differs
    assert ("publishes a different w₀" in out["text"]) is differs
