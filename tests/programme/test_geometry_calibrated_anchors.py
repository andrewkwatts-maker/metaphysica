"""L2-14: fitted anchors are CALIBRATED and never scored against a tolerance."""
import pytest

from metaphysica.simulations.base import PMRegistry
from metaphysica.simulations.core.closure_ledger import classify_row
from metaphysica.simulations.PM.geometry import geometric_anchors as ga
from metaphysica.simulations.PM.geometry.geometric_anchors_core import (
    GeometricAnchors,
)

SCORED = {"geometry.G_F_matched": "G_F_matched", "geometry.T_CMB": "T_CMB"}


@pytest.fixture(scope="module")
def registry():
    saved = PMRegistry._instance
    PMRegistry._instance = None
    fresh = PMRegistry()
    ga.GeometricAnchorsSimulation().execute(fresh, verbose=False)
    yield fresh
    PMRegistry._instance = saved


@pytest.mark.parametrize("path, expected", [
    ("geometry.mu_pe", "CALIBRATED"),
    ("constants.mu_pe_pred", "CALIBRATED"),
    ("geometry.T_CMB", "CALIBRATED"),
    ("cosmology.T_CMB_pred", "CALIBRATED"),
    ("geometry.G_F_matched", "CALIBRATED"),
    ("geometry.unity_seal", "ANSATZ"),
    ("geometry.elder_kads", "CALIBRATED"),
])
def test_status(registry, path, expected):
    assert registry.get_entry(path).status == expected


def test_mu_pe_is_not_compared_with_the_value_it_was_fitted_to(registry):
    entry = registry.get_entry("geometry.mu_pe")
    assert entry.experimental_value is None
    assert entry.sigma_deviation is None


@pytest.mark.parametrize("path", sorted(SCORED))
def test_sigma_uses_the_experimental_uncertainty_only(registry, path):
    entry = registry.get_entry(path)
    assert "theory_uncertainty" not in entry.metadata
    true_sigma = (abs(entry.value - entry.experimental_value)
                  / entry.experimental_uncertainty)
    assert entry.sigma_deviation == pytest.approx(true_sigma)
    assert entry.validation_status != "PASS"


@pytest.mark.parametrize("path", sorted(SCORED))
def test_docstring_sigma_matches_the_registry(registry, path):
    doc = getattr(GeometricAnchors, SCORED[path]).__doc__
    sigma = registry.get_entry(path).sigma_deviation
    assert f"{sigma:.1f} sigma" in doc


@pytest.mark.parametrize("name", [
    "geometry.alpha_inverse", "electromagnetic.alpha_inv"])
def test_both_alpha_rows_share_a_closure_class(name):
    assert classify_row(name, {})["layer"] == "FLUX_DEPENDENT"


@pytest.mark.parametrize("name", [
    "electromagnetic.alpha_invariant", "other.alpha_inv",
    "electromagnetic.alpha_inv_x"])
def test_the_alpha_pattern_catches_no_neighbour(name):
    assert classify_row(name, {})["layer"] == "UNCLASSIFIED"
