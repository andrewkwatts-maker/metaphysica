"""Flat FRW background with one minimally coupled, exponential-potential scalar chi.

Section 5 of docs/plan/programme/design/MASTER_ACTION_2026-12-23.md. Pure
functions, no registry; every physical input is passed in.

Units: H0 = 1, reduced Planck mass = 1, N = ln a. Then 3 H^2 = rho_m + rho_r
+ H^2 phi'^2 / 2 + V, with rho_m = 3 Omega_m a^-3, rho_r = 3 Omega_r a^-4,
V = V0 exp(-lam_chi phi) and ' = d/dN.

FITTED: V0 (to the dark energy density 1 - Omega_m - Omega_r, that is H(a=1)=1)
and lam_chi (to w0). They reproduce their targets by construction.
COMPUTED: w_a = -dw/da at a = 1, read off the solution. It is never fitted,
and nothing is tuned towards it.
ASSUMED: chi is minimally coupled (no coupling to matter), and it starts
frozen (phi = 0, phi' = 0) at a_start, deep in the radiation era. phi = 0 costs
nothing: a shift of phi is a rescaling of V0.
"""

from dataclasses import dataclass
from typing import Callable, Optional

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, newton

A_START = 1e-6
_RTOL = 1e-11
_ATOL = 1e-13
_MAX_LAM = 8.0
_SAMPLES = 2001


@dataclass(frozen=True, eq=False)
class ScalarBackground:
    """One solved history. w0 and w_a are None when there is no dark energy (V0 = 0)."""

    omega_m: float
    omega_r: float
    V0: float
    lam_chi: float
    a_start: float
    w0: Optional[float]
    w_a: Optional[float]
    z_acceleration: Optional[float]  # None if the universe does not accelerate today
    z_equality: Optional[float]  # None if equality is not inside the solved range
    solution: Callable  # N -> (phi, dphi/dN)

    def state(self, z):
        """(phi, phi', H, kinetic density, potential) at redshift z (scalar or array)."""
        N = -np.log1p(np.asarray(z, dtype=float))
        if np.any(N > 1e-12) or np.any(N < np.log(self.a_start) - 1e-12):
            raise ValueError("z is outside the solved range [0, 1/a_start - 1]")
        phi, dphi = self.solution(N)
        H2, K, V = _densities(N, phi, dphi, self.omega_m, self.omega_r, self.V0, self.lam_chi)
        return phi, dphi, np.sqrt(H2), K, V

    def hubble(self, z):
        """E(z) = H/H0."""
        return self.state(z)[2]

    def w(self, z):
        """Equation of state of chi; nan where it carries no density."""
        _, _, _, K, V = self.state(z)
        with np.errstate(invalid="ignore"):
            return (K - V) / (K + V)

    def omega_de(self, z):
        _, _, H, K, V = self.state(z)
        return (K + V) / (3.0 * H**2)

    def omega_matter(self, z):
        return 3.0 * self.omega_m * (1.0 + np.asarray(z, dtype=float))**3 / (3.0 * self.hubble(z)**2)

    def omega_radiation(self, z):
        return 3.0 * self.omega_r * (1.0 + np.asarray(z, dtype=float))**4 / (3.0 * self.hubble(z)**2)


def _densities(N, phi, dphi, omega_m, omega_r, V0, lam):
    """H^2 from the Friedmann constraint, then scalar kinetic and potential densities."""
    V = V0 * np.exp(-lam * phi)
    fluid = 3.0 * omega_m * np.exp(-3.0 * N) + 3.0 * omega_r * np.exp(-4.0 * N)
    H2 = (fluid + V) / (3.0 - 0.5 * dphi**2)
    return H2, 0.5 * H2 * dphi**2, V


def _dlnH_dN(N, phi, dphi, omega_m, omega_r, V0, lam):
    H2, K, _ = _densities(N, phi, dphi, omega_m, omega_r, V0, lam)
    rho_plus_p = (3.0 * omega_m * np.exp(-3.0 * N)
                  + 4.0 * omega_r * np.exp(-4.0 * N) + 2.0 * K)
    return -rho_plus_p / (2.0 * H2)


def _rhs(N, y, omega_m, omega_r, V0, lam):
    phi, dphi = y
    H2, _, V = _densities(N, phi, dphi, omega_m, omega_r, V0, lam)
    friction = 3.0 + _dlnH_dN(N, phi, dphi, omega_m, omega_r, V0, lam)
    return [dphi, -friction * dphi + lam * V / H2]


def _integrate(omega_m, omega_r, V0, lam, a_start):
    """Dense solution from a_start (frozen) to a = 1. The system is not stiff."""
    sol = solve_ivp(_rhs, (np.log(a_start), 0.0), [0.0, 0.0], method="DOP853",
                    rtol=_RTOL, atol=_ATOL, dense_output=True,
                    args=(omega_m, omega_r, V0, lam))
    if not sol.success:
        raise ValueError(f"scalar background integration failed: {sol.message}")
    return sol


def _check_inputs(omega_m, omega_r, a_start):
    if not all(np.isfinite([omega_m, omega_r, a_start])):
        raise ValueError("omega_m, omega_r and a_start must be finite")
    if omega_m <= 0.0 or omega_r < 0.0 or omega_m + omega_r >= 1.0:
        raise ValueError("need omega_m > 0, omega_r >= 0 and omega_m + omega_r < 1")
    if not 0.0 < a_start <= 1e-3:
        raise ValueError("a_start must lie in (0, 1e-3]")


def _w_today(phi, dphi, omega_m, omega_r, V0, lam):
    """(w0, w_a) at a = 1. w_a = -dw/dN, using dK/dN = -6K + lam V phi'."""
    _, K, V = _densities(0.0, phi, dphi, omega_m, omega_r, V0, lam)
    if K + V == 0.0:
        return None, None
    dV = -lam * V * dphi
    dK = -6.0 * K - dV
    dw_dN = 2.0 * (dK * V - K * dV) / (K + V)**2
    return float((K - V) / (K + V)), float(-dw_dN)


def _acceleration_redshift(solution, a_start, params):
    """Redshift of the last onset of acceleration (d ln H/dN = -1), if accelerating today."""
    def excess(N):
        phi, dphi = solution(N)
        return 1.0 + _dlnH_dN(N, phi, dphi, *params)

    grid = np.linspace(np.log(a_start), 0.0, _SAMPLES)
    values = excess(grid)
    if values[-1] <= 0.0:
        return None
    decelerating = np.nonzero(values <= 0.0)[0]
    if decelerating.size == 0:
        return None
    i = decelerating[-1]
    N_acc = brentq(excess, grid[i], grid[i + 1], xtol=1e-12)
    return float(np.expm1(-N_acc))


def solve_scalar_background(omega_m, omega_r, V0, lam_chi, a_start=A_START):
    """History for a given potential; nothing is fitted."""
    _check_inputs(omega_m, omega_r, a_start)
    if not (np.isfinite(V0) and V0 >= 0.0 and np.isfinite(lam_chi)):
        raise ValueError("need a finite V0 >= 0 and a finite lam_chi")
    params = (omega_m, omega_r, V0, lam_chi)
    sol = _integrate(*params, a_start)
    w0, w_a = _w_today(sol.y[0, -1], sol.y[1, -1], *params)
    a_eq = omega_r / omega_m
    return ScalarBackground(
        omega_m=omega_m, omega_r=omega_r, V0=float(V0), lam_chi=float(lam_chi),
        a_start=a_start, w0=w0, w_a=w_a,
        z_acceleration=_acceleration_redshift(sol.sol, a_start, params),
        z_equality=float(1.0 / a_eq - 1.0) if a_start < a_eq < 1.0 else None,
        solution=sol.sol)


def _fit_V0(omega_m, omega_r, lam, a_start):
    """V0 giving H(a=1) = 1, by the secant method in ln V0."""
    def residual(ln_V0):
        if not ln_V0 < 50.0:
            raise ValueError(f"no V0 reproduces the density at lam_chi = {lam:g}")
        V0 = np.exp(ln_V0)
        sol = _integrate(omega_m, omega_r, V0, lam, a_start)
        H2, _, _ = _densities(0.0, *sol.y[:, -1], omega_m, omega_r, V0, lam)
        return H2 - 1.0

    guess = np.log(3.0 * (1.0 - omega_m - omega_r))
    if lam == 0.0:
        return float(np.exp(guess))
    try:
        ln_V0 = newton(residual, guess, x1=guess + 0.1, tol=1e-12, maxiter=40)
    except (RuntimeError, OverflowError) as err:
        raise ValueError(f"no V0 reproduces the density at lam_chi = {lam:g}") from err
    if not abs(residual(ln_V0)) < 1e-8:
        raise ValueError(f"the V0 fit failed at lam_chi = {lam:g}")
    return float(np.exp(ln_V0))


def _fit_lam(omega_m, omega_r, w0, a_start):
    """lam_chi >= 0 giving w0, with V0 refitted at every trial."""
    def residual(lam):
        V0 = _fit_V0(omega_m, omega_r, lam, a_start)
        sol = _integrate(omega_m, omega_r, V0, lam, a_start)
        return _w_today(*sol.y[:, -1], omega_m, omega_r, V0, lam)[0] - w0

    low = 0.0
    high = np.sqrt(3.0 * (1.0 + w0) / (1.0 - omega_m - omega_r))  # slow-roll estimate
    high = min(1.3 * high, _MAX_LAM)
    while residual(high) < 0.0:
        if high >= _MAX_LAM:
            raise ValueError(f"no lam_chi <= {_MAX_LAM} reaches w0 = {w0}")
        low, high = high, min(1.5 * high, _MAX_LAM)
    return float(brentq(residual, low, high, xtol=1e-11, rtol=1e-12))


def fit_scalar_background(omega_m, omega_r, w0, a_start=A_START):
    """Fit V0 to the density and lam_chi to w0; w_a is then an output."""
    _check_inputs(omega_m, omega_r, a_start)
    if not np.isfinite(w0) or w0 < -1.0:
        raise ValueError("w0 must be finite and >= -1: a canonical scalar cannot cross -1")
    lam = 0.0 if w0 == -1.0 else _fit_lam(omega_m, omega_r, w0, a_start)
    V0 = _fit_V0(omega_m, omega_r, lam, a_start)
    history = solve_scalar_background(omega_m, omega_r, V0, lam, a_start)
    if abs(history.w0 - w0) > 1e-7 or abs(history.hubble(0.0) - 1.0) > 1e-7:
        raise ValueError(f"the fit to w0 = {w0} did not converge")
    return history


def epoch_order(history):
    """True when radiation, then matter, then acceleration today, in that order."""
    z_eq, z_acc = history.z_equality, history.z_acceleration
    if z_eq is None or z_acc is None or not z_eq > z_acc:
        return False
    z_start = 1.0 / history.a_start - 1.0
    between = np.expm1(0.5 * (np.log1p(z_eq) + np.log1p(z_acc)))
    return bool(history.omega_radiation(z_start) > 0.5
                and history.omega_matter(between) > 0.5)
