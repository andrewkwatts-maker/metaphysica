"""L2-16: the bulk field is one Weyl spinor of Cl(24,2), 4096 components."""
from metaphysica.simulations.base import PMRegistry
from metaphysica.simulations.PM.geometry.geometric_anchors import (
    GeometricAnchorsSimulation,
)
from metaphysica.simulations.PM.geometry.geometric_anchors_core import (
    GeometricAnchors,
)


def test_bulk_spinor_is_one_weyl_spinor():
    anchors = GeometricAnchors()
    assert anchors.spinor_26d == 4096
    assert anchors.spinor_13d == 64


def test_reduction_factor_follows_the_bulk_spinor(monkeypatch):
    assert GeometricAnchors().spinor_reduction_factor == 1024
    monkeypatch.setattr(GeometricAnchors, "spinor_26d", property(lambda s: 400))
    assert GeometricAnchors().spinor_reduction_factor == 100


def test_registered_rows_and_descriptions():
    PMRegistry.reset_instance()
    try:
        registry = PMRegistry.get_instance()
        GeometricAnchorsSimulation().execute(registry, verbose=False)
        for name, value in (("spinor_26d", 4096),
                            ("spinor_reduction_factor", 1024)):
            entry = registry.get_entry(f"geometry.{name}")
            assert entry.value == value
            assert str(value) in entry.metadata["eml_description"]
            assert "8192" not in entry.metadata["eml_description"]
    finally:
        PMRegistry.reset_instance()
