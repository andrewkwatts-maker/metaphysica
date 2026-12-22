"""L2-02: K_MATCHING and d/R are off-path ANSATZ rows, never path values."""
import pytest

from metaphysica.simulations.base import PMRegistry
from metaphysica.simulations.PM.geometry.g2_geometry import G2GeometryV16
from metaphysica.simulations.PM.particle.proton_decay import ProtonDecaySimulation

ROWS = ("topology.K_MATCHING", "topology.d_over_R")


@pytest.fixture()
def registry():
    PMRegistry.reset_instance()
    reg = PMRegistry()
    sim = G2GeometryV16()
    sim.inject_outputs(reg, sim.run(reg))
    yield reg
    PMRegistry.reset_instance()


@pytest.mark.parametrize("path", ROWS)
def test_row_is_a_sourced_off_path_ansatz(registry, path):
    entry = registry.get_entry(path)
    assert entry.status == "ANSATZ"
    assert entry.metadata["off_path"] is True
    assert entry.metadata["input_source"]
    assert entry.experimental_value is None and entry.bound_type is None


def test_matching_formula_is_not_derived():
    formula = next(f for f in G2GeometryV16().get_formulas()
                   if f.id == "cycle-matching")
    assert formula.category != "DERIVED"


def test_proton_decay_uses_its_own_name_for_its_separation():
    sim = ProtonDecaySimulation()
    formula = next(f for f in sim.get_formulas()
                   if f.id == "cycle-separation-suppression")
    paths = {p.path for p in sim.get_output_param_definitions()}
    for names in (sim.output_params, formula.output_params, paths):
        assert "proton_decay.d_over_R" in names
        assert "topology.d_over_R" not in names
