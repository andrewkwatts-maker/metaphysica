"""The abstract states only what is true on the variant selection in force.

FOUND: off the default seed it said n_gen counted singular involutions, named
Joyce's resolution of a manifold Joyce cannot reach, claimed existence by a
theorem whose hypotheses did not all hold, and cited failing certificate rows.
"""
import html
import re

import pytest

from metaphysica.simulations.PM.geometry import geometry_narration as narration
from metaphysica.simulations.PM.geometry.b3_path import PATHS, n_gen_report
from metaphysica.simulations.PM.paper import core_text
from metaphysica.simulations.core.variants import forced

CASES = {seed: {"b3_seed": seed} for seed in PATHS}
CASES["all_plus_one"] = {"g2_form_convention": "all_plus_one"}
SOURCES = ("b2_over_faces", "b3_over_dim_O", "chi_over_24", "chi_eff_over_48")
CLAIM = "A metric of holonomy exactly G<sub>2</sub> exists by"
DENIAL = "is not established on this path"


def _render_case(selection):
    with forced(selection), pytest.MonkeyPatch.context() as patch:
        cert = core_text._cert()
        patch.setattr(core_text, "_cert", lambda: cert)
        holonomy = narration.holonomy_claim()
        seed = selection.get("b3_seed", "seed_43_joyce")
        return {
            "holds": {label: row["holds"] for label, row in cert.items()},
            "exists": bool(cert["(CG.13)"]["holds"]
                           and holonomy["may_claim_g2_holonomy"]),
            "html": core_text.abstract_html(),
            "summary": core_text.abstract_summary(),
            "route": narration.generation_route(),
            "n_gen": n_gen_report()["n_gen"],
            "reachable": PATHS[seed]["reachable_by_joyce"],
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
def test_existence_is_claimed_only_when_it_holds(rendered, case):
    out = rendered(case)
    assert (CLAIM in out["html"]) is out["exists"]
    assert (DENIAL in out["html"].split("<strong>What follows.")[0]) \
        is not out["exists"]
    assert ("existing by" in out["summary"]) is out["exists"]
    assert ("not established" in out["summary"]) is not out["exists"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_certificate_rows_are_named_only_when_they_hold(rendered, case):
    out = rendered(case)
    for label in ("(CG.5)", "(CG.9)", "(CG.10)", "(CG.11)"):
        assert (label in out["html"]) is out["holds"][label], label
    negatives = sum(out["holds"][k] for k in ("(CG.10)", "(CG.11)"))
    assert ("Two results are negative" in out["html"]) is (negatives == 2)
    assert ("One result is negative" in out["html"]) is (negatives == 1)


@pytest.mark.parametrize("case", sorted(CASES))
def test_construction_and_route_follow_the_seed(rendered, case):
    out = rendered(case)
    route = out["route"]
    assert route["numerator"] / route["denominator"] == out["n_gen"]
    assert ("Joyce&rsquo;s resolution" in out["html"]) is out["reachable"]
    if not out["reachable"]:
        assert "singular involutions" not in route["meaning"]


@pytest.mark.parametrize("case", sorted(CASES))
def test_abstract_is_250_words_or_fewer_on_every_path(rendered, case):
    text = html.unescape(re.sub(r"</?(sub|sup)>", "", rendered(case)["html"]))
    assert 0 < len(re.sub(r"<[^>]+>", " ", text).split()) <= 250


@pytest.mark.parametrize("seed", ["seed_43_joyce", "seed_24"])
@pytest.mark.parametrize("source", SOURCES)
def test_every_generation_source_gives_a_consistent_route(seed, source):
    with forced({"b3_seed": seed, "n_gen_source": source}):
        route = narration.generation_route()
        n_gen = n_gen_report()["n_gen"]
        phrases = {r: narration.fragments(r)["n_gen_route"]
                   for r in ("plain", "html", "latex")}
    assert route["source"] == source
    assert route["numerator"] / route["denominator"] == n_gen == route["n_gen"]
    for register, phrase in phrases.items():
        assert "%s/%d = %g" % (route["symbol_" + register],
                               route["denominator"], n_gen) in phrase


def test_unknown_generation_source_is_refused(monkeypatch):
    from metaphysica.simulations.PM.geometry import b3_path

    monkeypatch.setattr(b3_path, "n_gen_report",
                        lambda seed=None: {"declared_source": "x", "n_gen": 3})
    with pytest.raises(ValueError):
        narration.generation_route("seed_43_joyce")


def test_default_route_strings_are_unchanged():
    tail = ", the number of singular involutions"
    expected = {
        "plain": "n_gen = b_2/4 = 3" + tail,
        "html": "n<sub>gen</sub> = b<sub>2</sub>/4 = 3" + tail,
        "latex": r"$n_{\rm gen} = b_2/4 = 3$" + tail,
    }
    for register, phrase in expected.items():
        got = narration.fragments(register, "seed_43_joyce")["n_gen_route"]
        assert got == phrase
