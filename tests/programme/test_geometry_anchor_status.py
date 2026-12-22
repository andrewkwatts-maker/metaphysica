"""L2-10: the anchor registration loop stamps each Parameter definition's status."""
import pytest

from metaphysica.simulations.base import PMRegistry
from metaphysica.simulations.PM.geometry import geometric_anchors as ga
from metaphysica.simulations.PM.paper import abstract, conclusions


@pytest.fixture(scope="module")
def run():
    saved = PMRegistry._instance
    PMRegistry._instance = None
    sim, registry = ga.GeometricAnchorsSimulation(), PMRegistry()
    sim.execute(registry, verbose=False)
    yield sim, registry
    PMRegistry._instance = saved


def _status(run, path):
    return run[1].get_entry(path).status


@pytest.mark.parametrize("path, expected", [
    ("geometry.alpha_inverse", "CALIBRATED"),
    ("geometry.Omega_baryon", "ANSATZ"),
    ("geometry.Omega_DM", "ANSATZ"),
    ("geometry.alpha_gut", "ANSATZ"),
    ("geometry.alpha_gut_inv", "ANSATZ"),
    ("geometry.n_s", "ANSATZ"),
    ("geometry.unity_seal", "ANSATZ"),
    ("geometry.elder_kads", "CALIBRATED"),
])
def test_status_equals_the_parameter_status(run, path, expected):
    declared = {p.path: p.status for p in run[0].get_output_param_definitions()}
    assert declared[path] == expected
    assert _status(run, path) == expected


def test_every_definition_is_honoured_and_no_other_row_claims_geometry(run):
    sim, registry = run
    declared = {p.path: p.status for p in sim.get_output_param_definitions()}
    for path, status in declared.items():
        assert _status(run, path) == status, path
    for path in sim.undeclared_rows:
        assert _status(run, path) == "UNDECLARED", path
        assert "tuning_free" not in registry.get_entry(path).metadata, path
    assert "geometry.phi" in sim.undeclared_rows


def test_alias_takes_its_source_status(run):
    assert _status(run, "constants.alpha_inverse_pred") == "CALIBRATED"


def test_every_geometry_conclusion_has_a_taggable_status(run):
    paths = [c.path for c in conclusions.CONCLUSIONS
             if c.path.startswith("geometry.")]
    assert paths
    for path in paths:
        conclusions.status_tag(_status(run, path))


def test_measured_input_defined_otherwise_raises():
    definition = ga.Parameter(
        path="geometry.theta_13", name="t", units="deg", status="GEOMETRIC",
        description="t", no_experimental_value=True)
    with pytest.raises(ValueError, match="theta_13"):
        ga.resolve_anchor_statuses(["theta_13"], [definition], {"theta_13"})


def test_undeclared_survives_the_export_whitelist_and_the_ledger():
    from metaphysica.generators.parameter_ledger import LABEL_CLASS
    from metaphysica.simulations.run_all_simulations import (
        PRESERVED_PARAMETER_STATUSES)
    assert "UNDECLARED" in PRESERVED_PARAMETER_STATUSES
    assert "UNDECLARED" in LABEL_CLASS


def test_spectral_index_formula_does_not_claim_a_derivation(run):
    formula = next(f for f in run[0].get_formulas()
                   if f.id == "spectral-index-anchor")
    assert formula.category == "ANSATZ"


@pytest.mark.parametrize("key, value", [("D_bulk", 26), ("D_G2", 7)])
def test_dimension_twins_share_value_and_status(run, key, value):
    sim = abstract.AbstractV17_2()
    declared = {p.path: p.status for p in sim.get_output_param_definitions()}
    entry = run[1].get_entry(f"geometry.{key}")
    assert entry.value == value == sim.run(run[1])[f"dimensions.{key}"]
    assert entry.status == declared[f"dimensions.{key}"]
    assert "ANCHOR_FIT" not in entry.metadata["derivation"]


def test_d_bulk_text_claims_no_anomaly_cancellation(run):
    metadata = run[1].get_entry("geometry.D_bulk").metadata
    texts = [metadata["eml_description"], metadata["derivation"],
             ga.GeometricAnchors.D_bulk.__doc__]
    for text in texts:
        assert "anomaly" not in text.lower() and "Virasoro" not in text, text
        assert "not derived" in text and "withdrawn" in text, text
