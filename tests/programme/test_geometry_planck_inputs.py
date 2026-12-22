"""L2-13: the 4D Planck mass restates the measurement, so it is MEASURED."""
import pytest

from metaphysica.simulations.base import PMRegistry
from metaphysica.simulations.PM.geometry import geometric_anchors as ga


@pytest.fixture(scope="module")
def registry():
    saved = PMRegistry._instance
    PMRegistry._instance = None
    fresh = PMRegistry()
    ga.GeometricAnchorsSimulation().execute(fresh, verbose=False)
    yield fresh
    PMRegistry._instance = saved


@pytest.mark.parametrize("path", [
    "geometry.m_planck_4d", "cosmology.M_Pl_4D", "geometry.M_star"])
def test_planck_rows_are_unscored_measurements(registry, path):
    entry = registry.get_entry(path)
    assert entry.status == "MEASURED"
    assert entry.experimental_value is None
    assert entry.sigma_deviation is None
    assert entry.validation_status == "NO_DATA"


def test_g_newton_corrected_is_retired(registry):
    assert not registry.has_param("geometry.g_newton_corrected")
    anchors = ga.GeometricAnchorsSimulation()._anchors
    assert "g_newton_corrected" not in anchors.get_all_anchors()
