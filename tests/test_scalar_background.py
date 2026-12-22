"""Tests for the exponential-potential scalar background (MASTER_ACTION section 5)."""

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from metaphysica.simulations.PM.cosmology.scalar_background import (
    epoch_order, fit_scalar_background, solve_scalar_background)

OM, OR = 0.3111, 8.5e-5
OL = 1.0 - OM - OR
W0S = (-0.9583333, -0.9767442)
Z = np.concatenate([[0.0], np.logspace(-3, 5.9, 200)])


@pytest.fixture(scope="module")
def fits():
    return {w0: fit_scalar_background(OM, OR, w0) for w0 in W0S}


def test_lam_zero_is_lambda_cdm():
    h = fit_scalar_background(OM, OR, -1.0)
    exact = np.sqrt(OM * (1 + Z)**3 + OR * (1 + Z)**4 + OL)
    assert h.lam_chi == 0.0
    assert np.max(np.abs(h.hubble(Z) / exact - 1.0)) < 1e-6
    assert h.w0 == -1.0 and h.w_a == 0.0
    assert epoch_order(h)


@pytest.mark.parametrize("w0", W0S)
def test_fit_returns_targets(fits, w0):
    h = fits[w0]
    assert h.w0 == pytest.approx(w0, abs=1e-8)
    assert h.w(0.0) == pytest.approx(w0, abs=1e-8)
    assert h.omega_de(0.0) == pytest.approx(OL, abs=1e-8)
    assert h.hubble(0.0) == pytest.approx(1.0, abs=1e-8)
    assert h.z_equality == pytest.approx(OM / OR - 1.0)
    assert 0.4 < h.z_acceleration < 0.9
    assert epoch_order(h)


def _autonomous(N, u):
    """Copeland-Liddle-Wands variables: x, y, sqrt(Omega_r), lam."""
    x, y, r, lam = u
    q = 1.5 * (1 + x**2 - y**2 + r**2 / 3)  # -d ln H / dN
    s = np.sqrt(1.5) * lam
    return [-3 * x + s * y**2 + x * q, -s * x * y + y * q, r * (q - 2), 0.0]


@pytest.mark.parametrize("w0", W0S)
def test_w_a_agrees_with_independent_variables(fits, w0):
    h = fits[w0]
    a = h.a_start
    H2 = OM * a**-3 + OR * a**-4 + h.V0 / 3
    u0 = [0.0, np.sqrt(h.V0 / (3 * H2)), np.sqrt(OR * a**-4 / H2), h.lam_chi]
    sol = solve_ivp(_autonomous, (np.log(a), 0.0), u0, method="DOP853",
                    rtol=1e-12, atol=1e-14)
    x, y, _, lam = sol.y[:, -1]
    w = (x**2 - y**2) / (x**2 + y**2)
    dx, dy, _, _ = _autonomous(0.0, sol.y[:, -1])
    w_a = -4 * x * y * (y * dx - x * dy) / (x**2 + y**2)**2
    assert w == pytest.approx(w0, abs=1e-6)
    assert x**2 + y**2 == pytest.approx(OL, abs=1e-6)
    assert h.w_a == pytest.approx(w_a, abs=1e-6)


@pytest.mark.parametrize("w0", W0S)
def test_w_a_agrees_with_finite_differences(fits, w0):
    h = fits[w0]
    for step in (1e-3, 3e-4):  # one-sided, second order, in a
        w = [h.w(1.0 / (1.0 - k * step) - 1.0) for k in range(3)]
        slope = (3 * w[0] - 4 * w[1] + w[2]) / (2 * step)
        assert h.w_a == pytest.approx(-slope, abs=1e-5)


@pytest.mark.parametrize("w0", W0S)
def test_constraint_and_energy_conservation(fits, w0):
    h, eps = fits[w0], 1e-4
    N = np.linspace(-12.0, -2 * eps, 300)
    at = lambda n: h.state(np.expm1(-n))
    _, _, H, K, V = at(N)
    fluid = 3 * OM * np.exp(-3 * N) + 3 * OR * np.exp(-4 * N)
    assert np.allclose(3 * H**2, fluid + K + V, rtol=1e-12)
    (_, _, Hm, Km, Vm), (_, _, Hp, Kp, Vp) = at(N - eps), at(N + eps)
    dH2 = (Hp**2 - Hm**2) / (2 * eps)
    rho_p = 3 * OM * np.exp(-3 * N) + 4 * OR * np.exp(-4 * N) + 2 * K
    assert np.allclose(dH2, -rho_p, rtol=1e-6)
    drho = (Kp + Vp - Km - Vm) / (2 * eps)
    assert np.allclose(drho, -6 * K, rtol=0, atol=1e-7)


def test_starting_point_does_not_matter(fits):
    h = fits[W0S[0]]
    for a_start in (1e-5, 1e-7):
        other = fit_scalar_background(OM, OR, W0S[0], a_start=a_start)
        assert other.lam_chi == pytest.approx(h.lam_chi, abs=1e-6)
        assert other.w_a == pytest.approx(h.w_a, abs=1e-6)


@pytest.mark.parametrize("omega_m", [OM, 1.0 - OR - 1e-9])
def test_control_without_potential_never_accelerates(omega_m):
    h = solve_scalar_background(omega_m, OR, 0.0, 0.5)
    q_excess = h.omega_matter(Z) / 2 + h.omega_radiation(Z)
    assert np.all(q_excess > 0)
    assert h.z_acceleration is None and h.w0 is None and h.w_a is None
    assert not epoch_order(h)


@pytest.mark.parametrize("w0", [-1.0000001, -1.2, float("nan")])
def test_phantom_or_nan_w0_raises(w0):
    with pytest.raises(ValueError, match="w0"):
        fit_scalar_background(OM, OR, w0)


def test_unreachable_w0_raises():
    with pytest.raises(ValueError):
        fit_scalar_background(OM, OR, 0.9)


@pytest.mark.parametrize("args", [(0.0, OR), (-0.1, OR), (OM, -1e-5), (0.8, 0.3)])
def test_bad_densities_raise(args):
    with pytest.raises(ValueError):
        fit_scalar_background(*args, -0.95)


def test_bad_potential_start_and_redshift_raise(fits):
    with pytest.raises(ValueError):
        solve_scalar_background(OM, OR, -1.0, 0.5)
    with pytest.raises(ValueError):
        solve_scalar_background(OM, OR, 2.0, 0.5, a_start=0.5)
    with pytest.raises(ValueError):
        fits[W0S[0]].w(-0.5)
