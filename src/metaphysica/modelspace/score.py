"""Score every layout of round 1 on G1 to G5 and select the default.

L0, L1 and L2 are given by the caller. Each D-028 record gives `L3:<class>` and
`L4:<class>` (LAYOUT_GATES_1.md: <class> runs over every class of the scan). The pinned
pre-registration is verified before anything is evaluated. The sensitivity lists never
enter the scores.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from typing import Any, Iterable, List, Mapping, Optional, Sequence, Tuple

from metaphysica.modelspace import gates, prereg, select
from metaphysica.modelspace.gate_gauge import G3
from metaphysica.modelspace.gate_prediction import looser_G5
from metaphysica.modelspace.layout import (GateResult, Layout, Status, build_l3, build_l4)

FIXED = ("L0", "L1", "L2")
#: Sensitivity readings of G3 that do not count.
ALTERNATIVES = ("folded_su2", "ignore_folding")


class ScoreError(ValueError):
    """Input that cannot be scored."""


@dataclass(frozen=True)
class Row:
    """One scored layout; `looser_g5` is None for L4, which the report does not print."""

    layout_id: str
    family: str
    class_id: Optional[str]
    statuses: Mapping[str, GateResult]
    declared_inputs: Tuple[str, ...]
    gamma_order: int
    looser_g5: Optional[str] = None

    def entry(self) -> select.Entry:
        return select.Entry(self.layout_id, self.statuses, len(self.declared_inputs),
                            self.gamma_order, self.class_id)


@dataclass(frozen=True)
class ScoreResult:
    selection: select.Selection
    rows: Tuple[Row, ...]  # L0, L1, L2, then every L3, then every L4
    #: alternative -> ((class id, scored G3 status, status under the alternative), ...)
    sensitivity: Mapping[str, Tuple[Tuple[str, str, str], ...]]

    def row(self, layout_id: str) -> Row:
        return next(r for r in self.rows if r.layout_id == layout_id)


def _looser(layout: Layout, record: Optional[Mapping[str, Any]],
            statuses: Mapping[str, GateResult]) -> str:
    if statuses["G5"].status is Status.ERROR:
        return "not computed: G5 gave an error"
    return looser_G5(layout, record)


def _score(layout: Layout, record: Optional[Mapping[str, Any]] = None) -> Row:
    statuses = gates.run_gates(layout, record)
    family = layout.id.split(":")[0]
    looser = None if family == "L4" else _looser(layout, record, statuses)
    return Row(layout.id, family, layout.class_id, statuses, layout.declared_inputs,
               layout.gamma_order, looser)


def _score_record(record: Mapping[str, Any]) -> tuple:
    """Worker: the L3 and L4 rows of one record and its G3 sensitivity."""
    cls = record["class"]
    l3, l4 = build_l3(cls, record), build_l4(cls, record)
    rows = (_score(l3, record), _score(l4, record))
    scored = rows[1].statuses["G3"].status
    changed = {}
    if scored is not Status.ERROR:
        for name in ALTERNATIVES:
            other = G3(l4, record, crediting=name).status
            if other is not scored:
                changed[name] = (str(cls), scored.value, other.value)
    return rows[0], rows[1], changed


def _class_key(record: Mapping[str, Any]) -> tuple:
    cls = str(record["class"])
    return (0, int(cls), cls) if cls.isdigit() else (1, 0, cls)


def _checked(records: Iterable[Mapping[str, Any]], expected: int) -> List[Mapping[str, Any]]:
    if type(expected) is not int or expected < 1:
        raise ScoreError("expected record count must be a positive integer, not %r" % (expected,))
    table = list(records)
    if any("class" not in r for r in table):
        raise ScoreError("a record has no class id")
    seen, twice = set(), set()
    for record in table:
        cls = str(record["class"])
        (twice if cls in seen else seen).add(cls)
    if twice:
        raise ScoreError("duplicate class ids: %s" % ", ".join(sorted(twice)))
    if len(table) < expected:
        raise ScoreError("%d records, fewer than the %d expected" % (len(table), expected))
    return sorted(table, key=_class_key)


def _evaluate(records: Sequence[Mapping[str, Any]], procs: int) -> List[tuple]:
    if procs == 1:
        return [_score_record(r) for r in records]
    with ProcessPoolExecutor(max_workers=procs) as pool:
        return list(pool.map(_score_record, records, chunksize=4))


def score_layouts(fixed: Sequence[Layout], records: Iterable[Mapping[str, Any]],
                  expected: int, procs: int = 1) -> ScoreResult:
    """Run the gates on every layout and apply the selection rule."""
    prereg.verify()
    if tuple(sorted(x.id for x in fixed)) != FIXED:
        raise ScoreError("fixed layouts must be exactly %s" % ", ".join(FIXED))
    if type(procs) is not int or procs < 1:
        raise ScoreError("procs must be a positive integer, not %r" % (procs,))
    table = _checked(records, expected)
    scored = _evaluate(table, procs)
    rows = tuple(_score(x) for x in sorted(fixed, key=lambda x: x.id))
    rows += tuple(s[0] for s in scored) + tuple(s[1] for s in scored)
    sensitivity = {name: tuple(s[2][name] for s in scored if name in s[2])
                   for name in ALTERNATIVES}
    return ScoreResult(select.select(r.entry() for r in rows), rows, sensitivity)
