"""What speaks for and against a PM path, compared with main row by row.

``for`` lists the scored rows whose |sigma| fell. ``against`` lists the rows
whose |sigma| rose or that the path no longer scores, every ladder check it
fails, and the gates it fails and main passes. These are comparisons of a
speculative model with itself, not validations.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Mapping, Optional, Sequence

from metaphysica.theories.pm.ranking import _load, ladder_of, prediction_sigma

REL_TOL = 1e-9              # below this two sigmas are the same number


def _sigmas(root: Path) -> Optional[Dict[str, float]]:
    """|sigma| of each predicting row by its path; None without a report."""
    rows = (_load(root, "validation_report.json") or {}).get("validations")
    if not isinstance(rows, list):
        return None
    pairs = ((r["path"], prediction_sigma(r)) for r in rows)
    return {p: abs(s) for p, s in pairs if s is not None}


def _failing_checks(ladder: Optional[Mapping[str, Any]]) -> Optional[set]:
    """Ids of the checks `ladder_of` counts as failed."""
    if ladder is None:
        return None
    failed = set(ladder["failing_checks"])
    for step, checks in ladder["established"].items():
        failed |= {"%s:%s" % (step, cid) for cid, c in checks.items()
                   if isinstance(c, dict) and c["verdict"] == "FAILS"}
    return failed


def _row_changes(main: Mapping[str, float], path: Mapping[str, float],
                 volatile: FrozenSet[str]) -> Dict[str, List[dict]]:
    out: Dict[str, List[dict]] = {"for": [], "against": []}
    for pid in sorted(main):
        if pid not in path:
            out["against"].append({"kind": "row_lost", "id": pid,
                                   "main": main[pid], "path": None})
        elif pid not in volatile and not math.isclose(
                main[pid], path[pid], rel_tol=REL_TOL):
            side = "for" if path[pid] < main[pid] else "against"
            out[side].append({"kind": "row", "id": pid, "main": main[pid],
                              "path": path[pid]})
    return out


def _new_gate_failures(main: Optional[Sequence[dict]],
                       path: Optional[Sequence[dict]]) -> List[dict]:
    """Matched on gate id and simulation: one gate can have several rows."""
    key = lambda g: (g["id"], g.get("simulation"))  # noqa: E731
    held = {key(g) for g in main or () if g["passed"]}
    held -= {key(g) for g in main or () if not g["passed"]}
    lost = {key(g) for g in path or () if not g["passed"]} & held
    return [{"kind": "gate", "id": gid, "simulation": sim}
            for gid, sim in sorted(lost, key=str)]


def compare(main_dir: Path, path_dir: Path, main_gates: Optional[list],
            path_gates: Optional[list],
            volatile: FrozenSet[str] = frozenset()) -> Dict[str, Any]:
    """``ladder``, ``for`` and ``against``; the lists are null without rows."""
    ladder = _load(path_dir, "action_ladder.json")
    counts = dict(zip(("failed", "total"), ladder_of(ladder))) if ladder else None
    mine, theirs = _sigmas(path_dir), _sigmas(main_dir)
    if mine is None or theirs is None:
        return {"ladder": counts, "for": None, "against": None}
    out = _row_changes(theirs, mine, volatile)
    before = _failing_checks(_load(main_dir, "action_ladder.json"))
    out["against"] += [
        {"kind": "ladder", "id": cid,
         "main_fails": None if before is None else cid in before}
        for cid in sorted(_failing_checks(ladder) or ())]
    out["against"] += _new_gate_failures(main_gates, path_gates)
    return {"ladder": counts, "for": out["for"], "against": out["against"]}
