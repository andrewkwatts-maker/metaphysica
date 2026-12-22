"""L2-01: chi_eff is 48 * n_gen from the fork; the Hodge route is a cross-check only."""
import pytest

from metaphysica.simulations.PM.geometry import b3_path
from metaphysica.simulations.PM.geometry.g2_geometry import G2GeometryV16

SEED = "METAPHYSICA_VARIANT_B3_SEED"
SOURCE = "METAPHYSICA_VARIANT_N_GEN_SOURCE"


@pytest.mark.parametrize("seed,source", [("seed_24", "b3_over_dim_O"),
                                         ("seed_43_joyce", "b2_over_faces")])
def test_chi_eff_is_48_n_gen_on_each_path(monkeypatch, seed, source):
    monkeypatch.setenv(SEED, seed)
    monkeypatch.setenv(SOURCE, source)
    sim = G2GeometryV16()
    assert sim._chi_eff == 48 * sim._n_gen == 144


def test_chi_eff_follows_n_gen_and_not_h31(monkeypatch):
    monkeypatch.setattr(b3_path, "require_three_generations", lambda path: 5)
    sim = G2GeometryV16()
    assert sim.run(None)["topology.mephorash_chi"] == 240
    assert sim.run_eml(None)["topology.mephorash_chi"] == 240


def test_formula_2_2_is_not_derived():
    formula = next(f for f in G2GeometryV16().get_formulas()
                   if f.id == "euler-characteristic")
    assert formula.category != "DERIVED"
    assert formula.plain_text == "chi_eff = 48 n_gen"
