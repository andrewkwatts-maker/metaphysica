"""Consistency checks of the 4D default action (design MASTER_ACTION_2026-12-23.md s4).

Each result is read from the action's own fields and terms. Every check needs declared input,
so a pass says the declared action is consistent, not that anything is derived. Input
coefficients (mu2, lambda_H, V_0) are taken positive; the term signs are what is tested.
Reported by master_ladder_expansion; no verdict here enters the ladder counts.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import math
from dataclasses import replace
from functools import lru_cache
from typing import Any, Callable, Dict, Optional, Sequence, Tuple

import sympy as sp
from scipy import constants

from metaphysica.actions.established_gauge import anomaly_compute
from metaphysica.actions.field_equations import scalar_potential
from metaphysica.actions.model import EXP, Action, Term
from metaphysica.simulations.PM.cosmology.scalar_background import (
    ScalarBackground, epoch_order, fit_scalar_background, solve_scalar_background)
from metaphysica.simulations.PM.gauge import master_ladder_declared as D
from metaphysica.simulations.PM.gauge.master_ladder_steps import action_13

#: Declared choice for the mass of sigma, in GeV; NOT derived (the reduction gives sigma no
#: potential). Every value above about 1e-2 eV gives the same verdict in these checks, and
#: at 1e5 GeV a gravitationally coupled scalar decays before nucleosynthesis.
M_SIGMA_GEV = 1e5
#: IAU 2015 Resolution B3 nominal solar radius, in metres.
SUN_RADIUS_M = 6.957e8
#: hbar c in GeV m, from the SI values in scipy.
HBAR_C_GEV_M = constants.hbar * constants.c / constants.e * 1e-9

CHECK_IDS = ("declared_anomaly", "ppn_gamma_declared_mass", "no_ghost", "stable_minimum",
             "epoch_order")
Result = Dict[str, Any]


def _result(holds: Optional[bool], measured: Any, detail: str) -> Result:
    return {"holds": holds, "measured": measured, "needs_input": True, "detail": detail}


def _potential(action: Action) -> sp.Expr:
    """V of the closed terms, with the declared m_sigma and positive input coefficients."""
    closed = replace(action, terms=tuple(t for t in action.terms if not t.open))
    values = {}
    for t in closed.terms:
        name = t.coefficient.symbol
        values[sp.Symbol(name)] = (sp.Rational(int(M_SIGMA_GEV) ** 2, 2) if name == "c_sigma"
                                   else sp.Symbol(name, positive=True))
    return scalar_potential(closed).xreplace(values)


def _has_field(action: Action, name: str) -> bool:
    return any(f.name == name for f in action.fields)


def _sigma_mass_squared(action: Action) -> Optional[sp.Expr]:
    """V'' of sigma at 0; None when the action has no sigma field."""
    if not _has_field(action, "sigma"):
        return None
    sigma = sp.Symbol("sigma")
    return sp.diff(_potential(action), sigma, 2).subs(sigma, 0)


def _anomaly(action: Action) -> Result:
    shown, holds, detail = anomaly_compute(action)
    return _result(holds, shown, "anomaly sums over %s" % detail)


def _ppn(action: Action) -> Result:
    """gamma(r) of the volume modulus at the Sun's radius; massless without a sigma field."""
    from metaphysica.modelspace.gate_gravity import CASSINI_REF, cassini_excluded

    square = _sigma_mass_squared(action)
    if square is not None and square < 0:
        return _result(False, {"m_squared_GeV2": float(square)}, "sigma is tachyonic")
    mass = 0.0 if square is None else math.sqrt(float(square))
    n = action_13(action.convention).dim - action.dim
    yukawa = n / (n + 2) * math.exp(-mass * SUN_RADIUS_M / HBAR_C_GEV_M)
    gamma = (1.0 - yukawa) / (1.0 + yukawa)
    detail = "gamma(r) at the Sun's radius for n = %d, against %s" % (n, CASSINI_REF)
    if square is None:
        detail += "; no sigma: the volume modulus is still there and massless, a failure"
    measured = {"gamma": gamma, "gamma_minus_1": gamma - 1.0, "n": n, "m_sigma_GeV": mass}
    return _result(not cassini_excluded(gamma - 1.0), measured, detail)


def _bosonic_kinetic(action: Action) -> Sequence[Term]:
    """Closed two-derivative terms of one boson (scalar or form field) with itself."""
    from metaphysica.modelspace.gate_gravity import is_ghost

    # A term is judged by is_ghost under one of the two signs exactly when it is bosonic kinetic.
    return [t for t in action.terms
            if is_ghost(action, replace(t, sign=1)) or is_ghost(action, replace(t, sign=-1))]


def _no_ghost(action: Action) -> Result:
    from metaphysica.modelspace.gate_gravity import is_ghost

    terms = _bosonic_kinetic(action)
    if not terms:
        return _result(None, None, "n/a: the action has no closed bosonic kinetic term")
    ghosts = [t.id for t in terms if is_ghost(action, t)]
    measured = {"checked": [t.id for t in terms], "ghosts": ghosts}
    return _result(not ghosts, measured, "kinetic signs in the %s convention" % action.convention)


def _higgs_minimum(action: Action) -> Result:
    """Stationary point of V in x = |H|^2, with v^2 = 2x."""
    x = sp.Symbol("abs2_H")
    value = _potential(action)
    slope, curve = sp.diff(value, x), sp.diff(value, x, 2)
    points = sp.solve(slope, x) if curve != 0 else []
    holds = bool(curve.is_positive) and len(points) == 1 and bool(points[0].is_positive)
    v2 = str(2 * points[0]) if points else None
    return _result(holds, {"v^2": v2, "d2V/dx2": str(curve)}, "Higgs minimum in x = |H|^2")


def _stable_minimum(action: Action) -> Result:
    parts, measured, notes = [], {}, []
    square = _sigma_mass_squared(action)
    if square is None:
        notes.append("no sigma field")
    else:
        parts.append(bool(square > 0))
        measured["sigma_V''_GeV2"] = float(square)
        notes.append("sigma: V'' = m^2 at 0")
    if _has_field(action, "H"):
        higgs = _higgs_minimum(action)
        parts.append(higgs["holds"])
        measured.update(higgs["measured"])
        notes.append("Higgs: v^2 = mu^2/lambda with lambda > 0")
    else:
        notes.append("no Higgs field")
    if _has_field(action, "chi"):
        notes.append("chi has no minimum by design (runaway exponential)")
    holds = all(parts) if parts else None
    return _result(holds, measured or None, "; ".join(notes))


def _vacuum_energy(action: Action) -> str:
    """"exp" (rolling), "constant" or "none", from the potential terms of positive energy."""
    kinds = set()
    for t in action.terms:
        if t.open or t.sign != -1:
            continue
        if t.function == EXP:
            kinds.add("exp")
        elif not t.factors:
            kinds.add("constant")
    if len(kinds) > 1:
        raise ValueError("%s has both a constant and an exponential vacuum term" % action.id)
    return kinds.pop() if kinds else "none"


@lru_cache(maxsize=8)
def _fitted(omega_m: float, omega_r: float, w0: float) -> ScalarBackground:
    """One fit takes seconds and the history is immutable, so each input is fitted once."""
    return fit_scalar_background(omega_m, omega_r, w0)


def background(action: Action, omega_m: float, omega_r: float,
               w0: float) -> Tuple[str, ScalarBackground]:
    """(vacuum kind, history) of the action; a constant Lambda is fitted at w0 = -1."""
    kind = _vacuum_energy(action)
    if kind == "none":
        return kind, solve_scalar_background(omega_m, omega_r, 0.0, 0.0)
    return kind, _fitted(omega_m, omega_r, w0 if kind == "exp" else -1.0)


def _epoch(action: Action, omega_m: float, omega_r: float, w0: float) -> Result:
    kind, history = background(action, omega_m, omega_r, w0)
    measured = {"z_equality": history.z_equality, "z_acceleration": history.z_acceleration,
                "w0": history.w0, "w_a": history.w_a, "lam_chi": history.lam_chi,
                "V0": history.V0}
    detail = {"exp": "exponential potential; V0 and lambda_chi FITTED, w_a is an output",
              "constant": "constant Lambda (the lambda_chi = 0 limit; w0 = -1)",
              "none": "no vacuum energy term"}[kind]
    return _result(epoch_order(history), measured, detail)


def _validate(action: Action, matter: str, vacuum: str) -> None:
    if matter not in D.MATTER_OPTIONS or vacuum not in D.VACUUM_OPTIONS:
        raise ValueError("unknown matter or vacuum option: %r, %r" % (matter, vacuum))
    if action.dim != 4:
        raise ValueError("consistency is for the 4D action, not %s (%dD)"
                         % (action.id, action.dim))


def _checks(omega_m: float, omega_r: float,
            w0: float) -> Dict[str, Callable[[Action], Result]]:
    return dict(zip(CHECK_IDS, (_anomaly, _ppn, _no_ghost, _stable_minimum,
                                lambda a: _epoch(a, omega_m, omega_r, w0))))


def consistency(action: Action, matter: str, vacuum: str, *, omega_m: float,
                omega_r: float, w0: float) -> Dict[str, Result]:
    """{check id: {holds, measured, needs_input, detail}}; holds None means not applicable."""
    _validate(action, matter, vacuum)
    return {cid: run(action) for cid, run in _checks(omega_m, omega_r, w0).items()}


def _without(action: Action, term_ids: Sequence[str]) -> Action:
    return replace(action, terms=tuple(t for t in action.terms if t.id not in term_ids))


def _flipped(action: Action, term_id: str) -> Action:
    return replace(action, terms=tuple(replace(t, sign=-t.sign) if t.id == term_id else t
                                       for t in action.terms))


def _drop_field(action: Action, name: str) -> Action:
    return replace(action, fields=tuple(f for f in action.fields if f.name != name),
                   terms=tuple(t for t in action.terms if name not in t.factors))


def _broken_actions(action: Action) -> Dict[str, Action]:
    """One sabotaged action per check that has something to sabotage."""
    ids = {t.id for t in action.terms}
    out = {}
    if _has_field(action, "ec"):
        out["declared_anomaly"] = _drop_field(action, "ec")
    if "sigma_mass" in ids:
        out["ppn_gamma_declared_mass"] = _without(action, ("sigma_mass",))
    scalar = [t for t in ("chi_kin", "sigma_kin", "higgs_kin") if t in ids]
    if scalar:
        out["no_ghost"] = _flipped(action, scalar[0])
    if "higgs_lam" in ids:
        out["stable_minimum"] = _flipped(action, "higgs_lam")
    elif "sigma_mass" in ids:
        out["stable_minimum"] = _flipped(action, "sigma_mass")
    if _vacuum_energy(action) != "none":
        out["epoch_order"] = _without(action, ("chi_V", "lambda_const"))
    return out


def controls(action: Action, matter: str, vacuum: str, *, omega_m: float,
             omega_r: float, w0: float) -> Dict[str, Result]:
    """Each check run on its sabotaged action; every returned result must have holds False."""
    _validate(action, matter, vacuum)
    checks = _checks(omega_m, omega_r, w0)
    return {cid: checks[cid](bad) for cid, bad in _broken_actions(action).items()}
