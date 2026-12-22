"""Selection of the default layout: "Selection" in LAYOUT_GATES_1.md, readings 7 to 10.

The only inputs are the five gate statuses, the declared-input count, the order of
Gamma and the class id. Agreement with data has no way in.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Mapping, Optional, Tuple

from metaphysica.modelspace import prereg
from metaphysica.modelspace.layout import GATES, GateResult, Status, class_of

DEFAULT = "L0"


class SelectionError(ValueError):
    """Entries that cannot be selected from."""


@dataclass(frozen=True)
class Entry:
    layout_id: str
    statuses: Mapping[str, GateResult]  # exactly the five gates
    declared_inputs: int
    gamma_order: int
    class_id: Optional[str] = None

    def __post_init__(self) -> None:
        if class_of(self.layout_id) != self.class_id:
            raise SelectionError("class id %r does not match %s"
                                 % (self.class_id, self.layout_id))
        if set(self.statuses) != set(GATES):
            raise SelectionError("%s needs exactly the gates %s, got %s" % (
                self.layout_id, ", ".join(GATES), sorted(self.statuses)))
        if not all(isinstance(r, GateResult) for r in self.statuses.values()):
            raise SelectionError("%s has a status that is not a GateResult" % self.layout_id)
        for name, low in (("declared_inputs", 0), ("gamma_order", 1)):
            value = getattr(self, name)
            if type(value) is not int or value < low:
                raise SelectionError("%s: %s = %r" % (self.layout_id, name, value))

    @property
    def score(self) -> int:
        return sum(r.status is Status.PASS for r in self.statuses.values())


@dataclass(frozen=True)
class Selection:
    chosen: str
    reason: str
    tied: Tuple[str, ...] = ()  # layouts left level after every tie-break


def select(entries: Iterable[Entry]) -> Selection:
    """The default layout after round 1, with the reason."""
    prereg.verify()
    table = _indexed(entries)
    errored = sorted(i for i, e in table.items()
                     if any(r.status is Status.ERROR for r in e.statuses.values()))
    if errored:
        return Selection(DEFAULT, "gate error in %s; no default changes until it is fixed"
                         % ", ".join(errored))
    base = table[DEFAULT].score
    best = max(e.score for e in table.values())
    if best <= base:
        return Selection(DEFAULT, "no layout beats L0 (best score equals L0's, %d)" % base)
    return _break_tie([e for e in table.values() if e.score == best], base)


def _indexed(entries: Iterable[Entry]) -> Mapping[str, Entry]:
    table = {}
    for entry in entries:
        if not isinstance(entry, Entry):
            raise SelectionError("not an Entry: %r" % (entry,))
        if entry.layout_id in table:
            raise SelectionError("layout %s entered twice" % entry.layout_id)
        table[entry.layout_id] = entry
    if DEFAULT not in table:
        raise SelectionError("no entry for the current default L0")
    return table


def _break_tie(level: List[Entry], base: int) -> Selection:
    """Fewest declared inputs, smallest Gamma, class id in dictionary order."""
    head = "score %d beats L0's %d" % (level[0].score, base)
    steps = (("sole best score", None),
             ("fewest declared inputs", lambda e: e.declared_inputs),
             ("smallest order of Gamma", lambda e: e.gamma_order),
             ("first class id in dictionary order", lambda e: e.class_id))
    for rule, key in steps:
        if key is not None:
            values = [key(e) for e in level]
            if None in values:  # L1 and L2 have no class id to order by
                break
            level = [e for e in level if key(e) == min(values)]
        if len(level) == 1:
            return Selection(level[0].layout_id, "%s; %s" % (head, rule))
    tied = tuple(sorted(e.layout_id for e in level))
    return Selection(DEFAULT, "%s; tie unresolved between %s, so L0 stays"
                     % (head, ", ".join(tied)), tied)
