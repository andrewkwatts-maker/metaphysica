"""L3-01: one thawing w0 = -1 + 1/b3, b3 read from the seed path in force."""
import inspect

import pytest

from metaphysica.simulations.core.variants import selection
from metaphysica.simulations.PM.cosmology import dark_energy_thawing as det

_W0 = "cosmology.w0_thawing"


def _rows():
    sim = det.DarkEnergyEvolution()
    params = {p.path: p for p in sim.get_output_param_definitions()}
    certs = {c["id"]: c for c in sim.get_certificates()}
    return sim, params, certs


@pytest.mark.parametrize("seed,b3", [("seed_43_joyce", 43), ("seed_24", 24)])
def test_w0_follows_the_path(seed, b3):
    with selection.forced({"b3_seed": seed}):
        assert det.thawing_w0() == pytest.approx(-(b3 - 1) / b3)
        sim, params, certs = _rows()
        assert f"{-1 + 1 / b3:.6f}" in params[_W0].description
        assert f"{-1 + 1 / b3:.6f}" in certs["CERT_THAWING_W0_DESI"]["assertion"]
        gate = sim.get_gate_checks()[0]["details"]["w0_pm"]
        assert gate == pytest.approx(-1 + 1 / b3)


@pytest.mark.parametrize("seed,status",
                         [("seed_43_joyce", "FAIL"), ("seed_24", "PASS")])
def test_retired_certificate_is_kept_and_fails_off_seed_24(seed, status):
    with selection.forced({"b3_seed": seed}):
        _, _, certs = _rows()
        assert certs["CERT_THAWING_W0_EXACT_TOPOLOGY"]["status"] == status


def test_w0_is_labelled_an_assumption():
    sim, params, _ = _rows()
    assert params[_W0].status == "ANSATZ"
    assert "ASSUMPTION" in params[_W0].description
    formulas = {f.id: f for f in sim.get_formulas()}
    assert formulas["thawing-w0-derivation"].category == "ANSATZ"
    assert formulas["4face-w0-prediction"].category == "ANSATZ"
    assert "constants.k_gimel" not in formulas["4face-w0-prediction"].input_params


def test_no_retired_seed_literal_in_source():
    source = inspect.getsource(det)
    for literal in ("1.0/24.0", "1.0 / 24.0", "23.0 / 24.0", "-23/24",
                    "sqrt(24", r"\sqrt{24}", "k_gimel"):
        assert literal not in source, literal
