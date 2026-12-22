"""Consistency and expansion results of the declared 4D action, for `master_ladder.report()`.

Declared-input results (design MASTER_ACTION_2026-12-23.md s4-s6): they enter no count, no
failing list and no ranking. w_a is computed from the action and compared with the published
value; neither is changed, and no potential is chosen by w_a.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from metaphysica.actions.model import Action
from metaphysica.simulations.core.FormulasRegistry import FormulasRegistry
from metaphysica.simulations.core.variants import resolve
from metaphysica.simulations.PM.gauge import master_ladder_consistency as C
from metaphysica.simulations.PM.geometry.geometric_anchors import ANCHOR_FIT
from metaphysica.simulations.PM.geometry.geometric_anchors_core import GeometricAnchors

#: Rounding level of the published w_a.
W_A_TOLERANCE = 0.005


def _row(value: Optional[float], status: str, source: str) -> Dict[str, Any]:
    return {"value": value, "status": status, "source": source}


def path_inputs() -> Dict[str, Dict[str, Any]]:
    """w0, Omega_m and Omega_r of the path in force, each with its status and source."""
    anchors = GeometricAnchors()
    # A fresh registry: the shared one keeps the sigma_T of the forks it was built under.
    forks = ", ".join("%s = %s" % (f, resolve(f))
                      for f in ("dark_energy_mechanism", "dark_energy_betti"))
    return {
        "w0": _row(float(FormulasRegistry().w0_dark_energy), "input",
                   "FormulasRegistry.w0_dark_energy (%s)" % forks),
        "omega_m": _row(float(anchors.Omega_matter), "input",
                        "GeometricAnchors.Omega_matter (Planck 2018, no fork)"),
        "omega_r": _row(float(anchors.Omega_radiation), "input",
                        "GeometricAnchors.Omega_radiation (Planck 2018, no fork)"),
    }


def published_w_a() -> Dict[str, Any]:
    """The published w_a. Frozen at the fitted b3 = ANCHOR_FIT = 24; it follows no path."""
    return _row(float(GeometricAnchors(b3=ANCHOR_FIT).wa), "published",
                "GeometricAnchors(b3=ANCHOR_FIT=%d).wa, frozen at the fitted value" % ANCHOR_FIT)


def _comparison(kind: str, w_a: Optional[float], published: float,
                path_w0: float) -> Dict[str, Any]:
    """Difference, agreement flag and the sentences that say what differs."""
    notes = []
    if kind == "constant":
        notes.append("Under constant_lambda the computed history has w0 = -1, which differs "
                     "from the path's published w0 = %.6f." % path_w0)
    if w_a is None:
        notes.append("The action has no vacuum energy term, so there is no w_a to compare.")
        return {"difference": None, "agrees_with_published": None,
                "tolerance": W_A_TOLERANCE, "notes": notes}
    difference = w_a - published
    agrees = abs(difference) <= W_A_TOLERANCE
    if not agrees:
        notes.append("The computed w_a = %.4f does not agree with the published w_a = %.4f; "
                     "neither number is changed." % (w_a, published))
    return {"difference": difference, "agrees_with_published": agrees,
            "tolerance": W_A_TOLERANCE, "notes": notes}


def _expansion(action: Action, inputs: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    values = {k: v["value"] for k, v in inputs.items()}
    kind, history = C.background(action, values["omega_m"], values["omega_r"], values["w0"])
    fitted = {}
    if kind != "none":
        fitted["V0"] = _row(history.V0, "FITTED", "to 1 - Omega_m - Omega_r")
    if kind == "exp":
        fitted["lambda_chi"] = _row(history.lam_chi, "FITTED", "to w0")
    published = published_w_a()
    outputs = {"w0": history.w0, "w_a": history.w_a, "z_equality": history.z_equality,
               "z_acceleration": history.z_acceleration}
    out = {"vacuum_kind": kind, "inputs": {**inputs, **fitted}, "outputs": outputs,
           "published_w_a": published}
    out.update(_comparison(kind, history.w_a, published["value"], values["w0"]))
    return out


def blocks(action: Action, matter: str, vacuum: str) -> Dict[str, Any]:
    """The `consistency` and `expansion` entries of the report for the 4D action."""
    inputs = path_inputs()
    values = {k: v["value"] for k, v in inputs.items()}
    return {
        "consistency": {"checks": C.consistency(action, matter, vacuum, **values),
                        "controls": C.controls(action, matter, vacuum, **values)},
        "expansion": _expansion(action, inputs),
    }
