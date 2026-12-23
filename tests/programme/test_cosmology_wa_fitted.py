"""L3-04: w_a is FITTED (dim(Psi) = 4 chosen), and its text uses live values."""
import inspect

import pytest

from metaphysica.simulations.base import PMRegistry
from metaphysica.simulations.core.eml_integration import EML_AVAILABLE
from metaphysica.simulations.PM.cosmology import dark_energy_thawing as det

_WA = "cosmology.wa_thawing"
_RETIRED = ("0.8165", "0.125", "041667", "0.2041", "24.25", "1.63", "6.5x",
            "2 \\times 24")
_DENIALS = ("no derivation", "not derived", "not a prediction",
            "derivation_formula", "-derivation")


def retired_numbers(text):
    return [n for n in _RETIRED if n in text]


def claims(text):
    """'deriv'/'theorem' left once the denials and ids are removed."""
    text = " ".join(text.lower().split())
    for phrase in _DENIALS:
        text = text.replace(phrase, "")
    return [w for w in ("deriv", "theorem") if w in text]


@pytest.fixture(scope="module")
def ran():
    # A registry of its own: an ESTABLISHED b_3 left in the shared one stops
    # every later module from setting its own.
    saved, PMRegistry._instance = PMRegistry._instance, None
    reg = PMRegistry()
    for path, value in (("topology.elder_kads", det.path_b3()),
                        ("topology.mephorash_chi", 144),
                        ("desi.w0", -0.752), ("desi.wa", -0.86),
                        ("geometry.Omega_matter", 0.315)):
        reg.set_param(path, value, source="TEST", status="ESTABLISHED",
                      uncertainty=0.1)
    sim = det.DarkEnergyEvolution()
    out = sim.run(reg)
    params = {p.path: p for p in sim.get_output_param_definitions()}
    certs = {c["id"]: c for c in sim.get_certificates()}
    yield sim, out, params, certs
    PMRegistry._instance = saved


def test_statuses(ran):
    _, _, params, _ = ran
    assert params[_WA].status == "FITTED"
    if EML_AVAILABLE:
        formulas = {f.id: f for f in ran[0].get_formulas()}
        assert formulas["thawing-wa-derivation"].category == "FITTED"
        assert formulas["wa-nonlinear-correction"].category == "FITTED"


def test_wa_value_is_unchanged(ran):
    _, out, _, _ = ran
    assert out[_WA] == pytest.approx(-4.0 / det.path_b3() ** 0.5)


def test_no_derivation_claim_for_wa(ran):
    sim, _, params, certs = ran
    texts = [params[_WA].description, params[_WA].eml_description,
             certs["CERT_THAWING_WA_DESI"]["assertion"],
             sim.calculate_w_params_wa.__doc__]
    if EML_AVAILABLE:
        row = {f.id: f for f in sim.get_formulas()}["thawing-wa-derivation"]
        texts += [row.description, row.eml_description, str(row.terms),
                  str(row.derivation["steps"]),
                  str(row.derivation["references"])]
    for text in texts:
        assert claims(text) == [], text
    assert "chosen" in params[_WA].description


def test_band_check_still_fails_and_quotes_live_values(ran):
    _, out, params, _ = ran
    low = out["cosmology.wa_thawing_band_min"]
    high = out["cosmology.wa_thawing_band_max"]
    assert out["cosmology.wa_in_thawing_band"] == 0.0
    assert not low <= out[_WA] <= high
    for path in (_WA, "cosmology.wa_in_thawing_band",
                 "cosmology.wa_thawing_band_min"):
        assert f"{low:.6f}" in params[path].description, path
    for path in (_WA, "cosmology.wa_in_thawing_band",
                 "cosmology.wa_thawing_band_max"):
        assert f"{high:.6f}" in params[path].description, path
    mass = out["cosmology.m_phi_over_H0"]
    assert f"{mass:.2f}" in params["cosmology.m_phi_over_H0"].description


def test_no_retired_numbers(ran):
    sim, _, params, _ = ran
    for path, param in params.items():
        assert retired_numbers(param.description) == [], path
    if EML_AVAILABLE:
        for row in sim.get_formulas():
            text = f"{row.description} {row.latex} {row.plain_text}"
            assert retired_numbers(text) == [], row.id
    assert retired_numbers(inspect.getsource(det)) == []


def test_control_the_checks_catch_the_old_text():
    old = "Theorem: wa = -1/sqrt(b3) = -0.2041 exceeds -0.125"
    assert retired_numbers(old) == ["0.125", "0.2041"]
    assert claims(old) == ["theorem"]
    assert claims("Derived wa from projection") == ["deriv"]


@pytest.mark.skipif(not EML_AVAILABLE, reason="eml-math not installed")
def test_eml_tree_evaluates_to_wa(ran):
    from metaphysica.simulations.core.eml_integration import (
        b3_leaf, eml_scalar, ops)
    row = {f.id: f for f in ran[0].get_formulas()}["thawing-wa-derivation"]
    names = {"ops": ops, "eml_scalar": eml_scalar, "b3_leaf": b3_leaf}
    node = eval(row.eml_tree_str, names)
    assert float(node.tension()) == pytest.approx(ran[1][_WA])
    text = ran[2][_WA].eml_description.removeprefix("EML: ").split(" — ")[0]
    names["eml_vec"] = lambda path: eml_scalar(float(det.path_b3()))
    assert float(eval(text, names).tension()) == pytest.approx(ran[1][_WA])


def test_other_rows_keep_their_category(ran):
    if EML_AVAILABLE:
        formulas = {f.id: f for f in ran[0].get_formulas()}
        assert formulas["cpl-parametrization"].category == "DERIVED"
