"""L2-03: k_gimel = b3/2 + 1/pi is published as one row, topology.k_gimel.

The model is speculative and unvalidated; CALIBRATED claims no derivation.
"""
import math
import re
from pathlib import Path

import pytest

import metaphysica
from metaphysica.simulations.base.registry import PMRegistry
from metaphysica.simulations.PM.validation.CERTIFICATES import PrincipiaValidator

SRC = Path(metaphysica.__file__).parent
PUBLISHED = "topology.k_gimel"
RETIRED = "geometry." + "k_gimel"


@pytest.fixture
def registry():
    PMRegistry.reset_instance()
    yield PMRegistry.get_instance()
    PMRegistry.reset_instance()


@pytest.mark.parametrize("b3", [24, 43])
def test_row_follows_the_b3_it_is_given(b3):
    from metaphysica.simulations.PM.geometry.k_gimel_row import k_gimel_row

    row = k_gimel_row(b3)
    assert row.value == pytest.approx(b3 / 2 + 1 / math.pi, rel=1e-12)
    assert row.status == "CALIBRATED"
    assert "b3 = %d" % b3 in row.description


@pytest.mark.parametrize("b3", [None, 0, -1])
def test_row_raises_without_a_b3(b3):
    from metaphysica.simulations.PM.geometry.k_gimel_row import k_gimel_row

    with pytest.raises(ValueError):
        k_gimel_row(b3)


def test_both_registrars_publish_the_same_row(registry):
    from metaphysica.simulations.PM.geometry.g2_geometry import G2GeometryV16
    from metaphysica.simulations.run_all_simulations import SimulationRunner

    runner = SimulationRunner.__new__(SimulationRunner)
    runner.registry, runner.verbose = registry, False
    runner._load_geometric_anchors()
    early = registry.get_entry(PUBLISHED)

    sim = G2GeometryV16()
    definition = {p.path: p for p in sim.get_output_param_definitions()}[PUBLISHED]
    PMRegistry.reset_instance()
    sim.inject_outputs(registry, {PUBLISHED: sim._k_gimel})
    late = registry.get_entry(PUBLISHED)

    assert early.value == pytest.approx(late.value, rel=1e-12)
    assert early.status == late.status == definition.status == "CALIBRATED"
    assert early.metadata["description"] == definition.description
    assert (early.metadata["eml_description"] == late.metadata["eml_description"]
            == definition.eml_description)


def test_anchors_simulation_publishes_no_geometry_row(registry):
    from metaphysica.simulations.PM.geometry.geometric_anchors import (
        GeometricAnchorsSimulation)

    results = GeometricAnchorsSimulation().execute(registry, verbose=False)
    assert "k_gimel" not in results and RETIRED not in results
    assert registry.has_param("geometry.alpha_inverse")
    assert not registry.has_param(RETIRED)


def test_no_source_file_names_the_retired_path():
    # The module PM.geometry.k_gimel_row is not the retired registry path.
    retired = re.compile(re.escape(RETIRED) + r"(?!_row)")
    hits = [str(path.relative_to(SRC)) for path in SRC.rglob("*.py")
            if retired.search(path.read_text(encoding="utf-8"))]
    assert hits == []


def test_abstract_rows_are_the_documented_exception_at_the_fit_anchor(registry):
    """constants.* stay at ANCHOR_FIT = 24, NOT at the published row's b3.

    About 20 EML cross-check rows are computed at seed 24 and read them.
    """
    from metaphysica.simulations.PM.geometry.geometric_anchors import ANCHOR_FIT
    from metaphysica.simulations.PM.paper.abstract import AbstractV17_2

    sim = AbstractV17_2()
    values = sim.run(registry)
    definitions = {p.path: p for p in sim.get_output_param_definitions()}
    assert ANCHOR_FIT == 24
    for path in ("constants.k_gimel", "constants.demiurgic_coupling"):
        assert values[path] == pytest.approx(ANCHOR_FIT / 2 + 1 / math.pi, abs=1e-9)
        assert definitions[path].status == "CALIBRATED"
        assert PUBLISHED in definitions[path].description


def test_fit_values_are_unchanged():
    from metaphysica.simulations.PM.geometry.geometric_anchors_core import (
        GeometricAnchors)

    anchors = GeometricAnchors(b3=24)
    assert anchors.alpha_inverse == pytest.approx(137.03670177575597, rel=1e-14)
    assert anchors.mu_pe == pytest.approx(1836.1526738332332, rel=1e-14)


def test_the_two_seed_24_gates_report_the_published_row_honestly():
    gates = PrincipiaValidator.__new__(PrincipiaValidator)
    gates.reg = {PUBLISHED: 43 / 2 + 1 / math.pi, "geometry.elder_kads": 24}
    gates.results, gates.global_tension, gates.pairs = {}, 0.0, 12

    gates.cert_c004_k_gimel()
    gates.cert_cosmo_014_neutrino_sum()

    assert gates.results["C004-KGIM"]["status"] == "DRIFT"
    assert gates.results["COSMO-014"]["status"] == "FAILED"
    assert "k_gimel cross-check failed" in gates.results["COSMO-014"]["metric"]
    assert gates.global_tension == 0.0
