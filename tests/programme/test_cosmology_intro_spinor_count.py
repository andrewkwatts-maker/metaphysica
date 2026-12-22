"""The bulk Pneuma field is one Weyl spinor of Cl(24,2): 4096 components."""

import json

from metaphysica.simulations.PM.cosmology import cosmology_intro as ci
from metaphysica.simulations.PM.geometry.geometric_anchors_core import GeometricAnchors
from metaphysica.simulations.core.triple_validator import triple_assert


def _published_text() -> str:
    sim = ci.CosmologyIntroV16()
    parts = [sim.get_section_content(), sim.get_formulas(),
             sim.get_output_param_definitions(), sim.get_certificates(),
             sim.validate_self(), sim.get_gate_checks()]
    return json.dumps(parts, default=lambda o: getattr(o, "__dict__", None) or str(o), ensure_ascii=False) + ci.__doc__


def test_no_8192_component_bulk_field_or_majorana_weyl_claim():
    text = _published_text()
    assert "4096" in text
    assert "(Majorana-Weyl" not in text and "Majorana-Weyl condition" not in text
    assert "2^12 = 4096 \\\\times 2" not in text
    assert "8192 components" not in text
    # 8192 survives only as the size of the full Dirac representation.
    assert text.count("8192") == text.count("the full Dirac representation has 8192")


def test_counts_are_computed():
    c = ci.spinor_counts()
    assert (c["bulk"], c["bulk_dirac"], c["shadow"], c["reduction"]) == (4096, 8192, 64, 64)
    assert c["matched"] == 64 and c["majorana_weyl"] is False


def _gate(sim):
    return sim.get_gate_checks()[0]["result"]


def test_gate_fails_when_the_anchor_disagrees(monkeypatch):
    sim = ci.CosmologyIntroV16()
    assert _gate(sim) == "PASS"
    monkeypatch.setattr(GeometricAnchors, "spinor_26d", property(lambda self: 8192))
    assert _gate(sim) == "FAIL"
    assert sim.validate_self()["checks"][1]["passed"] is False
    assert sim.get_certificates()[0]["status"] == "FAIL"


def test_the_count_formula_is_triple_checked():
    """4096 (Weyl, D = 26) against 64 x 64 (Dirac, D = 13, squared)."""
    formula = ci._pneuma_formula()
    assert formula.value == 4096.0
    assert formula.triple_env == {"dim_Psi_13D": 64.0}
    triple_assert(formula.arithma, formula.eml, formula.value,
                  env=formula.triple_env)
