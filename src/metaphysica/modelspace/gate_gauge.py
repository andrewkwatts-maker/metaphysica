"""G3: the geometry supplies a group containing SU(3)xSU(2)xU(1) (LAYOUT_GATES_1.md;
readings 11 to 16).

A row of a D-028 record is one orbit of loci. An A_{k-1} orbit gives SU(k) in 4D only if it
has k-1 invariant exceptional classes; otherwise it is folded and is credited with no SU(2)
or SU(3). SU(3) and SU(2) come from two orbits, or from one SU(k), k >= 5, through a block
embedding checked here. The U(1) is asked for containment only, not to be hypercharge.

G3's `crediting` other than "scored" is for the report's sensitivity section only.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from typing import Any, List, Mapping, Optional, Sequence

import numpy as np

from metaphysica.modelspace.layout import Cause, GateResult, Layout, Status
from metaphysica.modelspace.reduction import check_record

THREE_FORM = "form:3"
HYPERCHARGE_NOTE = "it is not checked that this U(1) acts as hypercharge"
#: "scored" is reading 11; the other two never score.
CREDITING = ("scored", "folded_su2", "ignore_folding")


def _rank(row: Mapping[str, Any]) -> int:
    return int(round(row["exceptional"][0]))


def _unfolded(row: Mapping[str, Any]) -> bool:
    return _rank(row) == row["k"] - 1


def _su_block(k: int, start: int, n: int) -> List[np.ndarray]:
    """A basis of su(n) on the indices start..start+n-1 of k x k matrices."""
    def unit(a: int, b: int) -> np.ndarray:
        m = np.zeros((k, k), dtype=complex)
        m[start + a, start + b] = 1
        return m

    basis = [1j * (unit(a, a) - unit(a + 1, a + 1)) for a in range(n - 1)]
    for a in range(n):
        for b in range(a + 1, n):
            basis += [unit(a, b) - unit(b, a), 1j * (unit(a, b) + unit(b, a))]
    return basis


def _spans(basis: Sequence[np.ndarray], extra: Sequence[np.ndarray] = ()) -> int:
    rows = [np.concatenate([m.real.ravel(), m.imag.ravel()]) for m in (*basis, *extra)]
    return int(np.linalg.matrix_rank(np.array(rows)))


def embeds_su3_su2(k: int) -> bool:
    """Whether the block embedding of su(3)+su(2) in su(k) is verified."""
    if k < 5:
        return False
    a, b = _su_block(k, 0, 3), _su_block(k, 3, 2)
    in_su_k = all(np.allclose(m, -m.conj().T) and abs(np.trace(m)) < 1e-12 for m in a + b)
    commute = all(np.allclose(x @ y, y @ x) for x in a for y in b)
    closed = all(_spans(g, [x @ y - y @ x for x in g for y in g]) == len(g) for g in (a, b))
    return in_su_k and commute and closed and _spans(a + b) == 8 + 3


def _sources(rows: Sequence[Mapping[str, Any]], crediting: str) -> List[tuple]:
    """Sets of orbit indices that together hold SU(3)xSU(2)."""
    good = [i for i, r in enumerate(rows) if crediting == "ignore_folding" or _unfolded(r)]
    second = [j for j, r in enumerate(rows)
              if (j in good and r["k"] >= 2) or (crediting == "folded_su2" and not _unfolded(r))]
    pairs = [(i, j) for i in good for j in second if i != j and rows[i]["k"] >= 3]
    return pairs + [(i,) for i in good if embeds_su3_su2(rows[i]["k"])]


def _u1(rows: Sequence[Mapping[str, Any]], used: tuple,
        record: Mapping[str, Any], crediting: str) -> Optional[str]:
    """Where a U(1) comes from once the orbits *used* stay singular."""
    others = [r for i, r in enumerate(rows) if i not in used]
    if record.get("betti_valid"):
        b2 = record["flat_betti"][2] + sum(_rank(r) for r in others)
        if b2 > 0:
            return "b_2 = %d with the other loci resolved" % b2
    ignore = crediting == "ignore_folding"
    if any((r["k"] - 1 if ignore else _rank(r)) >= 1 for r in others):
        return "a further locus orbit of rank at least 1"
    return None


def _folded(rows: Sequence[Mapping[str, Any]]) -> str:
    names = ["A_%d with %d invariant classes (folded)" % (r["k"] - 1, _rank(r))
             for r in rows if not _unfolded(r)]
    return "; folded loci not credited: %s" % ", ".join(names) if names else ""


def _from_loci(record: Mapping[str, Any], crediting: str) -> GateResult:
    rows = [r for r in record["strata"] if r["kind"] != "codim7"]
    odd = sorted({str(r.get("label", r["kind"])) for r in rows if r["kind"] != "A"})
    if odd:
        return GateResult(Status.NOT_EVALUABLE, Cause.PHYSICS,
                          "strata with no assigned group: %s." % ", ".join(odd))
    for used in _sources(rows, crediting):
        u1 = _u1(rows, used, record, crediting)
        if u1:
            groups = " and ".join("SU(%d)" % rows[i]["k"] for i in used)
            how = " by a checked block embedding" if len(used) == 1 else ""
            return GateResult(Status.PASS, reason="SU(3)xSU(2) from %s%s, U(1) from %s; %s%s."
                              % (groups, how, u1, HYPERCHARGE_NOTE, _folded(rows)))
    return GateResult(Status.FAIL, reason="the loci do not contain SU(3)xSU(2)xU(1)%s."
                      % _folded(rows))


def G3(layout: Layout, record: Optional[Mapping[str, Any]] = None,
       crediting: str = "scored") -> GateResult:
    if crediting not in CREDITING:
        raise ValueError("unknown crediting %r" % (crediting,))
    check_record(layout, record)
    if layout.gauge_source != "singular_loci":
        return GateResult(Status.FAIL, reason="no singular loci: the internal space gives "
                          "an abelian group only.")
    if THREE_FORM not in layout.fields:
        return GateResult(Status.NOT_EVALUABLE, Cause.PHYSICS, "gauge fields at a singular "
                          "locus need the three-form, which the bulk fields lack.")
    if record is None or record.get("error") or "strata" not in record:
        return GateResult(Status.NOT_EVALUABLE, Cause.MISSING_CODE,
                          "no usable D-028 record with the loci.")
    return _from_loci(record, crediting)
