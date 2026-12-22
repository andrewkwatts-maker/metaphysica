"""The 13D vacuum step of the PM ladder: R^(3,1) x K_2 x Y_7 through `vacuum_checks`.

K_2 is the option of the `residual_space` fork. R^(3,1) and K_2 are explicit metrics; Y_7
rests on the closed-geometry certificate (`g2_closure.closure_report`, cached there per
path) with the citation "G2 holonomy implies Ricci-flat". No explicit Y_7 metric is checked.
Design: ACTION_SOLUTION_DESIGN.md, "Vacuum".

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from functools import lru_cache
from typing import List, Tuple

import sympy as sp

from metaphysica.actions.correspondence import Correspondence
from metaphysica.actions.field_equations import Factor, vacuum_checks
from metaphysica.actions.model import Action, Check
from metaphysica.actions.surfaces import flat_torus, sphere

Y7_REF = ("Bonan 1966: G2 holonomy implies Ricci-flat; existence by Joyce 2000, hypotheses "
          "measured by g2_closure.closure_report")
_SURFACES = {"flat_t2": flat_torus, "s2": sphere}


def _spacetime() -> Factor:
    coords = sp.symbols("x0:4")
    return Factor("R31", 4, sp.diag(-1, 1, 1, 1), coords)


def _residual_factor(option: str) -> Factor:
    """K_2 under one `residual_space` option; `undeclared` carries a certificate that fails."""
    if option in _SURFACES:
        metric, coords, _ranges = _SURFACES[option]()
        return Factor("K2", 2, metric, tuple(coords))
    if option != "undeclared":
        raise ValueError("unknown residual_space option %r" % (option,))
    missing = Check("residual_surface_undeclared", "undeclared", False, True,
                    "residual_space fork", "no surface is declared for K_2")
    return Factor("K2", 2, certificate=missing)


def _y7_factor() -> Factor:
    from metaphysica.simulations.PM.geometry.g2_closure import closure_report

    report = closure_report()
    verdict = report["verdict"]
    cert = Check("g2_closure", verdict, verdict == "CLOSED_BY_THEOREM", True, Y7_REF)
    return Factor("Y7", 7, certificate=cert)


@lru_cache(maxsize=None)
def _results(action: Action, option: str, y7: Factor) -> Tuple[Check, ...]:
    return tuple(vacuum_checks(action, [_spacetime(), _residual_factor(option), y7]))


def results(action: Action, option: str) -> Tuple[Check, ...]:
    """The vacuum checks of *action* with K_2 = *option* on the active Y_7 path."""
    return _results(action, option, _y7_factor())


def _check_ids(action: Action) -> List[str]:
    """The ids `vacuum_checks` returns, known without running it (and without Y_7)."""
    ids = ["vacuum_ricci_flat:%s:%s" % (action.id, n) for n in ("R31", "K2", "Y7")]
    ids += ["vacuum_matter:%s:%s" % (action.id, f.name)
            for f in action.fields if f.kind != "metric"]
    return ids + ["vacuum_potential:%s" % action.id]


def _lookup(action: Action, option: str, cid: str) -> Tuple[object, bool, str]:
    check = next(c for c in results(action, option) if c.id == cid)
    return check.measured, check.holds, check.detail


def correspondences(action: Action, option: str) -> Tuple[Correspondence, ...]:
    """The vacuum checks as step checks, computed only when the ladder report runs."""
    return tuple(
        Correspondence(cid, action.id, Y7_REF if cid.endswith(":Y7") else "field_equations",
                       lambda cid=cid: _lookup(action, option, cid))
        for cid in _check_ids(action))


def summary(action: Action, option: str) -> str:
    """One sentence on the vacuum, for the owner item 6 gate."""
    bad = [c.id for c in results(action, option) if not c.holds]
    return "13D vacuum R^(3,1) x K_2 x Y_7 (K_2 = %s): %s" % (
        option, "fails " + ", ".join(bad) if bad else "all vacuum checks hold")
