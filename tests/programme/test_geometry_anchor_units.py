"""L2-11: every dimensionful geometry.* anchor row carries its unit."""
import pytest

from metaphysica.simulations.base import PMRegistry
from metaphysica.simulations.PM.geometry import geometric_anchors_core as core
from metaphysica.simulations.PM.geometry.geometric_anchors import (
    GeometricAnchorsSimulation,
)

STATED = {
    "higgs_vev": "GeV",
    "M_GUT": "GeV",
    "m_KK": "GeV",
    "G_F": "GeV^-2",
    "tau_proton": "years",
    "T_CMB": "K",
}


@pytest.fixture
def registry():
    PMRegistry.reset_instance()
    yield PMRegistry.get_instance()
    PMRegistry.reset_instance()


def _units(registry, name):
    return registry.get_entry(f"geometry.{name}").metadata.get("units")


def test_registered_rows_carry_their_units(registry):
    GeometricAnchorsSimulation().execute(registry, verbose=False)
    for name, unit in STATED.items():
        assert _units(registry, name) == unit, name
    published = core.GeometricAnchors().get_all_anchors().keys()
    for name in set(published) - core.UNPUBLISHED_ANCHORS:
        assert _units(registry, name) == core.anchor_units(name), name


def test_core_registration_path_carries_units(registry):
    core.GeometricAnchors().register_anchors()
    for name, unit in STATED.items():
        assert _units(registry, name) == unit, name


def test_dimensionful_row_without_a_unit_fails(registry, monkeypatch):
    monkeypatch.delitem(core.ANCHOR_UNITS, "higgs_vev")
    with pytest.raises(ValueError, match="geometry.higgs_vev"):
        GeometricAnchorsSimulation().execute(registry, verbose=False)


def test_definitions_agree_with_the_table():
    for param in GeometricAnchorsSimulation().get_output_param_definitions():
        name = param.path.split(".", 1)[1]
        if param.path.startswith("geometry."):
            assert param.units == core.anchor_units(name), param.path


def test_the_two_tables_do_not_overlap():
    assert not core.DIMENSIONLESS_ANCHORS & set(core.ANCHOR_UNITS)
