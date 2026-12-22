"""The one place path ids are made (P9 section 1).

``main`` | ``<fork>--<option>`` (a single, also when it runs as a repaired
pair) | ``c_<slug>`` (owner-named) | ``x_<selection_id>`` (other combinations).
Ids come from the departures after the closed gates are dropped, so a new fork
whose default is its legacy option changes no id.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import importlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Mapping, Optional, Sequence

from metaphysica.testground.sweep.selections import (canon, constrained_singles,
                                                     label, single_selections,
                                                     sweep_forks)
from metaphysica.testground.switches.gates import canonical

PATH_ID = re.compile(r"^[A-Za-z0-9_]+(--[A-Za-z0-9_]+)?$")
SLUG = re.compile(r"^[A-Za-z0-9_]+$")
THEORIES = Path(__file__).resolve().parents[2] / "theories"
NAMED_FILE = "named_paths.json"

Sel = Dict[str, str]


def _selection_rules() -> Any:
    """The option catalogue's validator and digest, loaded late: the test
    ground imports no theory code."""
    return importlib.import_module(
        "metaphysica.simulations.core.variants.selection")


@dataclass(frozen=True)
class SweepContext:
    """What ids are computed against: forks, the named paths and the repairs."""

    forks: Mapping[str, Any]
    named: Mapping[str, Sel] = field(default_factory=dict)
    #: label of a repaired selection -> the single that asked for it.
    requested: Mapping[str, Sel] = field(default_factory=dict)

    def requested_for(self, selection: Mapping[str, str]) -> Optional[Sel]:
        """The single a run of ``selection`` repairs, or None."""
        return self.requested.get(label(canon(self.forks, selection)))

    def id_of(self, selection: Mapping[str, str]) -> str:
        return path_id(selection, self.named, self.requested_for(selection),
                       self.forks)


def departures_of(selection: Mapping[str, str], forks: Mapping[str, Any]) -> Sel:
    """Non-default, gate-open entries of ``selection``; unknown names fail."""
    out: Sel = {}
    for fid, oid in selection.items():
        if fid not in forks:
            raise ValueError("unknown fork %r; declared: %s" % (fid, sorted(forks)))
        forks[fid].option(oid)
        if oid != forks[fid].default():
            out[fid] = oid
    return canonical(forks, out)


def digest_of(selection: Mapping[str, str], forks: Mapping[str, Any]) -> str:
    """``selection_id`` of ``selection`` over ``forks``."""
    return _selection_rules().departures_digest(departures_of(selection, forks))


def path_id(selection: Mapping[str, str], named: Mapping[str, Mapping[str, str]],
            requested: Optional[Mapping[str, str]] = None,
            forks: Optional[Mapping[str, Any]] = None) -> str:
    """The id of a run. ``requested`` is the single a repaired run was asked for."""
    if forks is None:
        forks = _pm_switches().forks()
    dep = departures_of(selection, forks)
    if not dep:
        return "main"
    single = departures_of(requested, forks) if requested else dep
    if requested and (len(single) != 1 or not single.items() <= dep.items()):
        raise ValueError("requested %s is not a single inside %s"
                         % (label(single), label(dep)))
    if len(single) == 1:
        pid = "%s--%s" % next(iter(single.items()))
    else:
        slugs = [s for s, sel in named.items() if departures_of(sel, forks) == dep]
        pid = "c_" + slugs[0] if slugs else "x_" + _selection_rules().departures_digest(dep)
    if not PATH_ID.match(pid):
        raise ValueError("bad path id %r from %s" % (pid, label(dep)))
    return pid


def requested_singles(forks: Mapping[str, Any],
                      constraints: Sequence) -> Dict[str, Sel]:
    """Repaired selection label -> the single it repairs."""
    out: Dict[str, Sel] = {}
    for single in single_selections(forks):
        plan = constrained_singles(forks, [single], constraints)
        for rid in plan.repaired:
            if rid in out:
                raise ValueError("%s repairs both %s and %s"
                                 % (rid, label(out[rid]), label(single)))
            out[rid] = dict(single)
    return out


def load_named(path: Path, forks: Mapping[str, Any],
               requested: Mapping[str, Sel]) -> Dict[str, Sel]:
    """``{slug: {fork: option}}``; a bad entry fails with its slug."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("%s: expected a JSON object of named paths" % path)
    out: Dict[str, Sel] = {}
    seen: Dict[str, str] = {}
    for slug, entry in data.items():
        where = "named path %r in %s" % (slug, path)
        if not SLUG.match(slug):
            raise ValueError("%s: the slug must match %s" % (where, SLUG.pattern))
        _selection_rules().check_selection(entry, where, forks)
        dep = departures_of(entry, forks)
        key = label(dep)
        if len(dep) < 2 or key in requested:
            raise ValueError("%s: main, a single or a repaired single already "
                             "has an id (%s)" % (where, key))
        if key in seen:
            raise ValueError("%s: same selection as %r" % (where, seen[key]))
        seen[key] = slug
        out[slug] = dict(entry)
    return out


def context_for(theory_id: str, forks: Mapping[str, Any],
                constraints: Sequence) -> SweepContext:
    """The context of a theory; no ``named_paths.json`` means no names."""
    requested = requested_singles(forks, constraints)
    path = THEORIES / theory_id / NAMED_FILE
    named = load_named(path, forks, requested) if path.is_file() else {}
    return SweepContext(forks, named, requested)


def _pm_switches() -> Any:
    return importlib.import_module("metaphysica.theories.pm").PmSwitches()


def pm_context() -> SweepContext:
    """The PM context, for callers that hold no theory object (paths-publish)."""
    switches = _pm_switches()
    return context_for("pm", sweep_forks(SimpleNamespace(switches=switches)),
                       list(switches.constraints()))


def retired(previous: Sequence[Mapping[str, Any]],
            forks: Mapping[str, Any]) -> List[str]:
    """Previously published singles whose option is now the fork's default."""
    out = []
    for entry in previous:
        fork, sep, option = entry["id"].partition("--")
        if sep and fork in forks and forks[fork].default() == option:
            out.append(entry["id"])
    return sorted(out)


def check_named_unchanged(previous: Sequence[Mapping[str, Any]],
                          context: SweepContext) -> None:
    """Refuse a ``c_`` name whose selection differs from the previous index."""
    for entry in previous:
        slug = entry["id"][2:]
        if not entry["id"].startswith("c_") or slug not in context.named:
            continue
        now = digest_of(context.named[slug], context.forks)
        if entry.get("selection_id") != now:
            raise ValueError("%s changed its selection (selection_id %s -> %s);"
                             " give the new selection a new name"
                             % (entry["id"], entry.get("selection_id"), now))
