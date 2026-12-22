"""The introduction states only what is true on the selection in force.

FOUND: off the default seed the introduction still called the manifold's
existence a theorem, named Joyce's construction, cited certificate rows that
fail, and put w_0 "more than 3 sigma" from DESI where it is 1.8 sigma.
"""
import json
import re

import pytest

from metaphysica.simulations.PM.geometry import geometry_narration as narration
from metaphysica.simulations.PM.geometry.b3_path import (
    PATHS, n_gen_report, seed_values)
from metaphysica.simulations.PM.paper import core_text
from metaphysica.simulations.PM.paper import introduction, introduction_text
from metaphysica.simulations.core.variants import FORKS, forced

DEFAULT = FORKS["b3_seed"].default()
CASES = {seed: {"b3_seed": seed} for seed in PATHS}
CASES["all_plus_one"] = {"g2_form_convention": "all_plus_one"}
THEOREM = "its existence is a theorem (Section 2.4), not an assumption"
NOTE = "default-path-note"
ROW = re.compile(r"\(CG\.\d+\)")


def _render_case(selection):
    with forced(selection), pytest.MonkeyPatch.context() as patch:
        cert = core_text._cert()
        patch.setattr(core_text, "_cert", lambda: cert)
        sim = introduction.IntroductionV16()
        extended = introduction.IntroductionExtendedV16()
        return {
            "holds": {label: row["holds"] for label, row in cert.items()},
            "exists": bool(
                cert["(CG.13)"]["holds"]
                and narration.holonomy_claim()["may_claim_g2_holonomy"]),
            "core": json.dumps(core_text.intro_blocks_html(),
                               ensure_ascii=False),
            "beginner": json.dumps(sim.get_beginner_explanation(),
                                   ensure_ascii=False),
            "found": " ".join(sim.get_foundations().values()),
            "extended": [
                (b.type, b.label, b.content, b.items)
                for b in extended.get_section_content().content_blocks],
            "reachable": introduction_text.is_reachable(),
            "n_singular": introduction_text.n_singular(),
            "n_gen": n_gen_report()["n_gen"],
            "b": seed_values(),
            "fragments": narration.fragments("plain"),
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
def test_existence_is_a_theorem_only_when_it_holds(rendered, case):
    out = rendered(case)
    assert (THEOREM in out["core"]) is out["exists"]
    assert ("compact G<sub>2</sub> manifold" in out["core"]) is out["exists"]
    assert ("is not established on this path" in out["core"]) \
        is not out["exists"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_an_unreachable_manifold_is_a_postulate(rendered, case):
    out = rendered(case)
    assert ("The only postulate is the bulk" in out["core"]) \
        is out["reachable"]
    assert ("the manifold itself, and the bulk" in out["core"]) \
        is not out["reachable"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_foundations_cite_only_rows_that_hold(rendered, case):
    out = rendered(case)
    cited = set(ROW.findall(out["found"]))
    assert cited
    assert [row for row in sorted(cited) if not out["holds"][row]] == []


@pytest.mark.parametrize("case", sorted(CASES))
def test_reachability_agrees_with_the_certificate(rendered, case):
    out = rendered(case)
    assert out["holds"]["(CG.6)"] is out["reachable"]
    assert out["holds"]["(CG.5)"] is bool(out["n_singular"])


@pytest.mark.parametrize("case", sorted(CASES))
def test_joyce_and_the_folds_need_a_reachable_seed(rendered, case):
    out = rendered(case)
    text = out["beginner"] + out["found"]
    for words in ("Joyce&rsquo;s resolution", "singular involution",
                  "folds that leave creases", "built by Joyce's method"):
        assert (words in text) is out["reachable"], words


@pytest.mark.parametrize("case", sorted(CASES))
def test_beginner_counts_are_the_live_ones(rendered, case):
    out = rendered(case)
    b3, b2 = out["b"]
    assert ("has %d two-dimensional holes and %d three-dimensional holes"
            % (b2, b3)) in out["beginner"]
    n = out["n_gen"]
    assert "gives %g generation%s" % (n, "" if n == 1 else "s") \
        in out["beginner"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_an_alternative_path_is_named_in_the_core_text(rendered, case):
    row = "%s = %s" % next(iter(CASES[case].items()))
    named = "This build runs an alternative path (%s)" % row
    assert (named in rendered(case)["core"]) \
        is (CASES[case] != {"b3_seed": DEFAULT})


@pytest.mark.parametrize("case", sorted(CASES))
def test_the_extended_text_says_when_it_is_not_this_path(rendered, case):
    labels = [block[1] for block in rendered(case)["extended"]]
    assert (NOTE in labels) is (CASES[case].get("b3_seed", DEFAULT)
                                != DEFAULT)
    assert NOTE not in labels[1:]


@pytest.mark.parametrize("seed", sorted(set(PATHS) - {DEFAULT}))
def test_the_extended_text_itself_does_not_move_with_the_seed(rendered, seed):
    assert rendered(seed)["extended"][1:] == rendered(DEFAULT)["extended"]


@pytest.mark.parametrize("seed", sorted(PATHS))
def test_desi_distance_is_computed_from_the_seed(seed):
    with forced({"b3_seed": seed}):
        b3, _b2 = seed_values()
        text = introduction_text.w0_comparison()
    value, error = introduction_text.DESI_W0
    sigma = abs(-1 + 1 / b3 - value) / error
    if "more than 3&sigma;" in text:
        assert sigma > 3
    else:
        assert "%.1f&sigma;" % sigma in text


@pytest.mark.parametrize("case", sorted(CASES))
def test_b3_and_index_phrases_are_true_on_the_seed(rendered, case):
    out = rendered(case)
    b3, b2 = out["b"]
    phrases = out["fragments"]
    on_family = b3 == 7 + 3 * b2
    assert ("not 7 + 3 b_2" in phrases["b3_split"]) is not on_family
    assert phrases["b3_total"].startswith("b_3 = ")
    assert ("= %d" % b3) in phrases["b3_total"]
    assert ("K3 reading" in phrases["chi_eff"]) is out["reachable"]
