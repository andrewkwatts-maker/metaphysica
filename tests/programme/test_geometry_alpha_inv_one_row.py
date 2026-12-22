"""L2-12: electromagnetic.alpha_inv is labelled as the fit it is.

The model is speculative and unvalidated; CALIBRATED claims no derivation.
geometry.alpha_inverse still publishes the same number (too many readers to
remove in this step), so the row must name it.
"""
import inspect
import re

import pytest

from metaphysica.simulations.PM.geometry import alpha_rigor, bridge_geometry

KEPT = "electromagnetic.alpha_inv"
FALSE_CLAIMS = re.compile(
    r"not a fitted value|zero adjustable|zero free|no magic|no fitted or|"
    r"no_fitted_parameters|honest (geometric|derivation)|HONEST geometric|"
    r"pure geometry|pure G2 topology\.|Genuine Prediction|is a REAL prediction",
    re.IGNORECASE,
)


@pytest.fixture(scope="module")
def sim():
    return alpha_rigor.AlphaRigorSimulation()


def _row(sim):
    return {p.path: p for p in sim.get_output_param_definitions()}[KEPT]


def test_row_and_formula_are_calibrated(sim):
    assert _row(sim).status == "CALIBRATED"
    assert sim.get_formulas()[0].category == "CALIBRATED"
    assert "geometry.alpha_inverse" in _row(sim).description


def test_published_text_drops_the_free_of_fitting_claims(sim):
    published = "\n".join(repr(x) for x in (
        sim.metadata, sim.get_section_content(), sim.get_formulas(),
        _row(sim), sim.get_certificates(), sim.get_learning_materials(),
        sim.get_discoveries(), inspect.getsource(alpha_rigor.run_alpha_derivation),
    ))
    assert FALSE_CLAIMS.findall(published) == []
    assert not FALSE_CLAIMS.search(inspect.getsource(alpha_rigor.AlphaRigorSimulation))


def test_no_fitted_parameters_certificate_does_not_pass(sim):
    certs = {c["id"]: c for c in sim.get_certificates()}
    assert certs["CERT_ALPHA_NO_MAGIC"]["status"] == "FAIL"


@pytest.mark.parametrize("error", [RuntimeError, KeyError, ValueError])
def test_rg_route_raises_on_failure(monkeypatch, error):
    def broken():
        raise error("forced")

    monkeypatch.setattr(bridge_geometry, "BridgeSystem", broken)
    with pytest.raises(error):
        alpha_rigor.AlphaRigorSolver()._compute_alpha_from_rg()


def test_rg_route_reports_a_missing_module(monkeypatch):
    monkeypatch.delattr(bridge_geometry, "BridgeSystem")
    out = alpha_rigor.AlphaRigorSolver()._compute_alpha_from_rg()
    assert out["status"] == "UNAVAILABLE"
