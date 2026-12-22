"""What `testground rank` shows beside the order: like-for-like rows and changes.

``alignment`` puts every path's chi-squared over one keyed row set and counts
the selected path's rows a path did not score. ``changes_between`` lists what
moved since the previous ranking. Nothing here orders paths.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set

from metaphysica.testground.constraints import violations

__all__ = ["ALIGNMENT_KEYS", "CHANGE_KEYS", "alignment", "nogo_paths",
           "changes_between"]

ALIGNMENT_KEYS = ("chi2_common", "n_common", "rows_scored", "rows_total",
                  "rows_lost", "rows_unkeyed")
CHANGE_KEYS = ("id", "kind", "before", "after", "why")
#: A no-go path is listed when any of these moves, at any rank.
_NOGO_KEYS = ("chi2_common", "ladder_failed", "ladder_total", "gates_failed",
              "gates_applicable", "rows_scored", "rows_total", "rows_lost",
              "rows_unkeyed")


def _common_ids(entries: Sequence[Any]) -> Set[str]:
    """Row ids scored by every path whose rows are readable."""
    sets = [set(e.row_ids) for e in entries if e.row_ids is not None]
    return set.intersection(*sets) if sets else set()


def _aligned(e: Any, common: Set[str], main: Optional[Set[str]]
             ) -> Dict[str, Any]:
    if e.row_ids is None:
        return dict.fromkeys(ALIGNMENT_KEYS)
    sigmas = dict(zip(e.row_ids, e.row_sigmas))
    chi2 = round(math.fsum(sigmas[i] ** 2 for i in common), 9) \
        if common else None
    return {"chi2_common": chi2, "n_common": len(common),
            "rows_scored": len(e.row_ids) + e.rows_unkeyed,
            "rows_total": e.rows_total,
            "rows_lost": None if main is None else len(main - set(e.row_ids)),
            "rows_unkeyed": e.rows_unkeyed}


def alignment(entries: Sequence[Any], selected: str
              ) -> Dict[str, Dict[str, Any]]:
    """path id -> its `ALIGNMENT_KEYS`; all None when its rows are unreadable."""
    common = _common_ids(entries)
    chosen = next(e for e in entries if e.path_id == selected).row_ids
    main = None if chosen is None else set(chosen)
    return {e.path_id: _aligned(e, common, main) for e in entries}


def nogo_paths(entries: Sequence[Any], forks: Mapping[str, Any],
               constraints: Sequence[Any]) -> Set[str]:
    """Paths with a DISABLED departure or a violated constraint."""
    defaults = {fid: f.default() for fid, f in forks.items()}
    return {e.path_id for e in entries
            if any(forks[f].option(o).refuted
                   for f, o in e.selection.items())
            or violations({**defaults, **e.selection}, constraints)}


def _is_retired(path_id: str, selection: Mapping[str, str],
                forks: Mapping[str, Any]) -> bool:
    """The path can no longer be run: its departure is gone or now the default."""
    if any(f not in forks or o not in forks[f].option_ids()
           for f, o in selection.items()):
        return True
    fork, sep, option = path_id.partition("--")
    return bool(sep) and fork in forks and forks[fork].default() == option


def _change(pid: str, kind: str, before: Any, after: Any,
            why: str) -> Dict[str, Any]:
    return {"id": pid, "kind": kind, "before": before, "after": after,
            "why": why}


def _moved(pid: str, old: Mapping[str, Any], new: Mapping[str, Any],
           nogo: bool, position: str) -> List[Dict[str, Any]]:
    """Changes of a path in both documents (position None = not ordered)."""
    out = []
    if old.get(position) != new.get(position):
        out.append(_change(pid, position, old.get(position), new.get(position),
                           "%s moved" % position))
    keys = [k for k in _NOGO_KEYS if old.get(k) != new.get(k)] if nogo else []
    if keys:
        out.append(_change(pid, "no_go", {k: old.get(k) for k in keys},
                           {k: new.get(k) for k in keys},
                           "no-go path moved: %s" % ", ".join(keys)))
    return out


def _by_id(doc: Mapping[str, Any]) -> Dict[str, Mapping[str, Any]]:
    return {r["path_id"]: r for r in [*doc["rows"], *doc["unranked"]]}


def changes_between(previous: Optional[Mapping[str, Any]],
                    doc: Mapping[str, Any], nogo: Set[str],
                    forks: Mapping[str, Any],
                    position: str) -> List[Dict[str, Any]]:
    """`CHANGE_KEYS` rows from *previous* to *doc*; none without a previous.

    ``position`` is the row key that holds a path's place in the order.
    """
    if previous is None:
        return []
    old, new = _by_id(previous), _by_id(doc)
    out: List[Dict[str, Any]] = []
    for pid in sorted(set(old) | set(new)):
        if pid in old and pid in new:
            out += _moved(pid, old[pid], new[pid], pid in nogo, position)
        elif pid in new:
            out.append(_change(pid, "computed", False, True, "newly computed"))
        elif _is_retired(pid, old[pid]["selection"], forks):
            out.append(_change(pid, "retired", True, False,
                               "the path id is no longer declared"))
        else:
            out.append(_change(pid, "computed", True, False, "no finished run"))
    return out
