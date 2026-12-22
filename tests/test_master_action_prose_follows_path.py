"""The 4D action's prose states the path in force (plan 2026-12-23, Phase 3 item 2)."""
from __future__ import annotations

import itertools
import re

import pytest

from metaphysica.generators.generate_path_status import action_terms
from metaphysica.simulations.PM.gauge import master_ladder as L
from metaphysica.simulations.PM.gauge import master_ladder_declared as D
from metaphysica.simulations.PM.gauge import master_ladder_prose as P
from metaphysica.simulations.PM.gauge.master_action import MasterActionSimulationV22
from metaphysica.simulations.core import variants

CHOICES = [{"action_matter_sector": m, "action_vacuum_sector": v}
           for m, v in itertools.product(D.MATTER_OPTIONS, D.VACUUM_OPTIONS)]


def _formulas():
    return {f.id: f for f in MasterActionSimulationV22().get_formulas()}


def _text(formula) -> str:
    return " ".join([formula.plain_text, formula.description, formula.eml_tree_str]
                    + list(formula.derivation["steps"]) + list(formula.terms))


def _section_text() -> str:
    section = MasterActionSimulationV22().get_section_content()
    return " ".join([section.abstract] + [str(b.content) for b in section.content_blocks])


@pytest.mark.parametrize("choice", CHOICES, ids=lambda c: "+".join(c.values()))
def test_prose_statuses_are_those_of_the_status_record(choice):
    with variants.forced(choice):
        ladder = L.build_ladder(L.resolve_options())
        records = action_terms({"ladder": ladder.report(),
                                "open_terms": L._open_terms(ladder)})
        prose = P.sectors()
    status = {r["term"]: r for r in records if r["step"] == "4D"}
    seen = {"A4:" + t.id for terms in prose.values() for t in terms}
    assert seen == set(status)
    for terms in prose.values():
        assert ("OPEN" in P.standing(terms)) == any(
            status["A4:" + t.id]["open"] for t in terms)
        for t in terms:
            assert t.coefficient.source == status["A4:" + t.id]["coefficient"]


@pytest.mark.parametrize("choice", CHOICES, ids=lambda c: "+".join(c.values()))
def test_formulas_name_exactly_the_sectors_of_the_action(choice):
    with variants.forced(choice):
        present = {s.plain for s in P.sectors()}
        formulas = _formulas()
    every = {s.plain for _, s in P.SECTORS if s.plain.startswith("L_")}
    for fid in ("effective-action-4d-v23", "euler-lagrange-eom-v23"):
        named = set(re.findall(r"\bL_[A-Za-z_]+\b", _text(formulas[fid])))
        assert named & every == present & every, fid


def test_default_path_claims_neither_a_portal_nor_a_parameter_free_reduction():
    formulas = _formulas()
    for fid in ("effective-action-4d-v23", "euler-lagrange-eom-v23"):
        assert "portal" not in _text(formulas[fid]) + formulas[fid].latex
    text = _section_text()
    assert "no free parameters" not in text and "portal corrections" not in text.lower()
    assert "declared input, not derived" in text
    assert "%d parameters" % len(P.declared_parameters()) in text


def test_ricci_sign_agrees_with_the_ladder():
    formula = _formulas()["effective-action-4d-v23"]
    assert formula.latex.split(r"\left[")[1].strip().startswith(r"\frac{M_{\mathrm{Pl}}^{2}}{2}R")
    assert "[ (M_Pl^2/2) R" in formula.plain_text and "-(M_Pl^2/2)" not in _text(formula)


def test_constant_lambda_is_on_the_left_of_the_field_equation():
    with variants.forced({"action_vacuum_sector": D.CONSTANT_LAMBDA}):
        assert "(V_0 / M_Pl^2) g_{mu nu} =" in P.eom_plain()
        assert P.action_plain().endswith("- V_0")
    assert "V_0" not in P.eom_plain()


def test_an_unknown_term_is_an_error():
    term = next(iter(P.sectors().values()))[0]
    with pytest.raises(KeyError):
        P._sector_of(type(term)("new_term", term.coefficient, term.factors))


def test_html_marks_up_whole_indices():
    assert P.html("T^nuMass_{mu nu} M_Pl^2") == (
        "T<sup>nuMass</sup><sub>mu nu</sub> M<sub>Pl</sub><sup>2</sup>")
