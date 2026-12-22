"""The G2 3-form has one source: the g2_form_convention fork."""
import numpy as np
import pytest

from metaphysica.simulations.PM.algebra.octonions import OctonionAlgebra
from metaphysica.simulations.PM.geometry.g2_differential import G2DifferentialGeometry
from metaphysica.simulations.PM.geometry.g2_geometry import G2GeometryV16
from metaphysica.simulations.PM.particle.octonionic_mixing import OctonionicMixing

ENV = "METAPHYSICA_VARIANT_G2_FORM_CONVENTION"
CASES = [(None, True), ("all_plus_one", False)]


def _set_branch(monkeypatch, branch):
    if branch is None:
        monkeypatch.delenv(ENV, raising=False)
    else:
        monkeypatch.setenv(ENV, branch)


@pytest.mark.parametrize("branch,compact", CASES)
def test_geometry_form_follows_the_fork(monkeypatch, branch, compact):
    _set_branch(monkeypatch, branch)
    phi = G2GeometryV16()._construct_g2_three_form()
    assert np.array_equal(phi, OctonionAlgebra().g2_structure_as_3form())
    report = G2DifferentialGeometry(phi).real_form_report()
    assert report["supports_g2_holonomy"] is compact


@pytest.mark.parametrize("branch,compact", CASES)
def test_geometry_consistency_can_fail(monkeypatch, branch, compact):
    _set_branch(monkeypatch, branch)
    checks = G2GeometryV16().verify_lattice_consistency()
    assert checks["phi_compact_real_form"] is compact
    # The quadratic contraction is blind to the signs.
    assert checks["phi_normalised"] is True
    # The lattice chain counts 24 against b3 = 43: a true mismatch.
    assert checks["b3_consistent"] is False
    assert checks["num_bridges_matches"] is False
    assert checks["all_consistent"] is False


@pytest.mark.parametrize("branch,compact", CASES)
def test_mixing_consistency_can_fail(monkeypatch, branch, compact):
    _set_branch(monkeypatch, branch)
    checks = OctonionicMixing().verify_lattice_octonions()
    assert checks["phi_compact_real_form"] is compact
    assert checks["phi_normalised"] is True
    assert checks["fano_triples_match"] is True
    if compact:
        assert checks["all_passed"] is True
    else:
        assert checks["all_passed"] is False
