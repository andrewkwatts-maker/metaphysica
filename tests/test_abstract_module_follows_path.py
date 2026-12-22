"""The abstract module's claims follow the variant selection in force."""
import re
from functools import lru_cache

import pytest

from metaphysica.simulations.core import variants
from metaphysica.simulations.PM.geometry.b3_path import (
    PATHS, n_gen_report)
from metaphysica.simulations.PM.geometry.geometry_narration import (
    fragments, generation_route)
from metaphysica.simulations.PM.paper import abstract, core_text

JOYCE_WORDS = ("Joyce", "7 + 3 b_2", "7 + 3b_2", "CG.1", "A1 famil")
RETIRED = ("27", "125", "126,748", "41 of 67", "144/48")


@lru_cache(maxsize=None)
def _on(path):
    with variants.forced({"b3_seed": path}):
        sim = abstract.AbstractV17_2()
        return {
            "formula": sim.get_formulas()[0],
            "route": generation_route(),
            "report": n_gen_report(),
            "beginner": sim.get_beginner_explanation(),
            "pair": fragments("plain")["betti_pair"],
            "fit": core_text._fit_text(),
        }


def _formula_text(formula):
    steps = [s["description"] for s in formula.derivation["steps"]]
    return " ".join([formula.description, formula.eml_description]
                    + steps + list(formula.terms.values()))


def _beginner_text(beginner):
    parts = [beginner["title"], beginner["summary"], beginner["explanation"],
             beginner["why_it_matters"]]
    for concept in beginner["key_concepts"]:
        parts += [concept["name"], concept["explanation"]]
    return " ".join(parts)


@pytest.mark.parametrize("path", sorted(PATHS))
def test_formula_follows_the_route(path):
    got = _on(path)
    formula, route = got["formula"], got["route"]
    assert formula.value == got["report"]["n_gen"]
    assert formula.input_params == [route["input_param"]]
    expected = "n_gen = %s/%d = %d/%d = %g" % (
        route["symbol_plain"].replace("_", ""), route["denominator"],
        route["numerator"], route["denominator"], route["n_gen"])
    assert formula.plain_text.endswith(expected)


@pytest.mark.parametrize("path", sorted(PATHS))
def test_joyce_wording_only_on_reachable_seeds(path):
    formula = _on(path)["formula"]
    text = _formula_text(formula)
    if PATHS[path]["reachable_by_joyce"]:
        assert "Joyce" in text
    else:
        assert [w for w in JOYCE_WORDS if w in text] == []
        assert "joyce2000" not in formula.references


def test_default_formula_is_unchanged():
    formula = abstract.AbstractV17_2().get_formulas()[0]
    assert formula.plain_text == (
        "M^26(24,2) -> 2 x 13D(12,1) -> 2 x 4D on Y_7 => n_gen = b2/4 = 12/4 = 3")
    assert formula.latex.endswith(r"\frac{b_2}{4} = \frac{12}{4} = 3")
    assert formula.eml_tree_str == "ops.div(eml_scalar(b2), eml_scalar(4.0))"
    assert formula.input_params == ["topology.b2"]
    assert formula.value == 3.0


@pytest.mark.parametrize("path", sorted(PATHS))
def test_beginner_text_is_live(path):
    got = _on(path)
    text = _beginner_text(got["beginner"])
    assert got["pair"] in text
    own = text.replace(got["fit"], "")
    hits = [n for n in RETIRED
            if re.search(r"(?<![\d.])%s(?![\d])" % re.escape(n), own)]
    assert hits == []
    assert "does not fit the data" in text
    assert ("Joyce" in text) == PATHS[path]["reachable_by_joyce"]


@pytest.mark.parametrize("path", sorted(PATHS))
def test_required_terms_pass_and_can_fail(path):
    with variants.forced({"b3_seed": path}):
        live = core_text.abstract_html()
        assert abstract._missing_terms(live) == []
        for term in abstract._required_terms():
            broken = abstract._strip_tags(live).replace(term, "")
            assert term in abstract._missing_terms(broken)


def test_checks_pass_on_live_abstract_and_fail_on_a_missing_term(monkeypatch):
    sim = abstract.AbstractV17_2()
    assert sim.validate_self()["passed"]
    assert sim.get_gate_checks()[0]["result"] == "PASS"
    assert {c["status"] for c in sim.get_certificates()} == {"PASS"}
    broken = core_text.abstract_html().replace("speculative", "")
    monkeypatch.setattr(core_text, "abstract_html", lambda: broken)
    assert not sim.validate_self()["passed"]
    assert sim.get_gate_checks()[0]["result"] == "FAIL"
    terms = [c for c in sim.get_certificates()
             if c["id"] == "CERT_ABSTRACT_KEY_TERMS"]
    assert terms[0]["status"] == "FAIL"
