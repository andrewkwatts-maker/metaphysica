"""Consistency checks of the 4D default action, each with a control that fails."""

from dataclasses import replace

import pytest

from metaphysica.actions.model import MOSTLY_MINUS, MOSTLY_PLUS
from metaphysica.simulations.PM.gauge import master_ladder_consistency as C
from metaphysica.simulations.PM.gauge import master_ladder_declared as D
from metaphysica.simulations.PM.gauge.master_ladder_steps import action_4

# Round example values, not a cosmology of record.
COSMO = {"omega_m": 0.3, "omega_r": 1e-4, "w0": -0.95}
CONVENTIONS = (MOSTLY_PLUS, MOSTLY_MINUS)


def _run(function, convention, matter, vacuum):
    return function(action_4(convention, matter, vacuum), matter, vacuum, **COSMO)


@pytest.fixture(scope="module", params=CONVENTIONS)
def default(request):
    args = (request.param, D.SM_DECLARED, D.TWO_SCALAR)
    return _run(C.consistency, *args), _run(C.controls, *args)


@pytest.fixture(scope="module")
def bare():
    return _run(C.consistency, MOSTLY_PLUS, D.NONE, D.NONE)


@pytest.fixture(scope="module")
def constant():
    args = (MOSTLY_PLUS, D.SM_DECLARED, D.CONSTANT_LAMBDA)
    return _run(C.consistency, *args), _run(C.controls, *args)


@pytest.mark.parametrize("check", C.CHECK_IDS)
def test_holds_on_default_and_needs_input(default, check):
    result = default[0][check]
    assert result["holds"] is True, result
    assert result["needs_input"] is True
    assert result["detail"]


@pytest.mark.parametrize("check", C.CHECK_IDS)
def test_control_fails(default, check):
    assert default[1][check]["holds"] is False, default[1][check]


def test_measured_values(default):
    results, controls = default
    ppn = results["ppn_gamma_declared_mass"]["measured"]
    assert (ppn["n"], ppn["gamma"], ppn["m_sigma_GeV"]) == (9, 1.0, C.M_SIGMA_GEV)
    assert controls["ppn_gamma_declared_mass"]["measured"]["gamma"] == pytest.approx(0.1)
    minimum = results["stable_minimum"]["measured"]
    assert minimum["v^2"] == "mu2/lambda_H"
    assert minimum["sigma_V''_GeV2"] == pytest.approx(C.M_SIGMA_GEV ** 2)
    assert "runaway" in results["stable_minimum"]["detail"]
    epochs = results["epoch_order"]["measured"]
    assert epochs["w0"] == pytest.approx(COSMO["w0"], abs=1e-6)
    assert epochs["z_equality"] > epochs["z_acceleration"] > 0
    assert controls["epoch_order"]["measured"]["z_acceleration"] is None


def test_none_options(bare):
    ppn = bare["ppn_gamma_declared_mass"]
    assert ppn["holds"] is False and "massless" in ppn["detail"]
    assert ppn["measured"]["gamma"] == pytest.approx(0.1)
    assert bare["declared_anomaly"]["holds"] is False
    assert bare["no_ghost"]["holds"] is None
    assert bare["stable_minimum"]["holds"] is None
    assert bare["epoch_order"]["holds"] is False
    assert _run(C.controls, MOSTLY_PLUS, D.NONE, D.NONE) == {}


def test_constant_lambda(constant):
    results, controls = constant
    assert all(r["holds"] is True for r in results.values()), results
    assert results["epoch_order"]["measured"]["lam_chi"] == 0.0
    assert all(r["holds"] is False for r in controls.values()), controls
    assert set(controls) == set(C.CHECK_IDS)


def test_gauge_kinetic_ghost_is_seen():
    action = action_4(MOSTLY_MINUS, D.SM_DECLARED, D.TWO_SCALAR)
    assert C._no_ghost(C._flipped(action, "ym_su2"))["measured"]["ghosts"] == ["ym_su2"]


def test_fails_early():
    action = action_4(MOSTLY_PLUS, D.NONE, D.NONE)
    with pytest.raises(ValueError):
        C.consistency(action, "other", D.NONE, **COSMO)
    with pytest.raises(ValueError):
        C.consistency(replace(action, dim=5), D.NONE, D.NONE, **COSMO)
