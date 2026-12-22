"""4D zero modes of a layout's bulk fields on its internal space (readings, item 1).

Only the bulk (untwisted) sector: a p-form gives b_k forms of degree p - k, the metric
gives the graviton, b1 vectors and the harmonic symmetric 2-tensors (the volume is one
of them), a spinor gives one spinor per parallel spinor. Products use Kunneth.

Per internal piece:
- flat torus: binomial Betti numbers, d(d+1)/2 moduli, all spinors parallel;
- G2 (Joyce): b3 moduli, one parallel spinor (Joyce 2000);
- flat T^7/Gamma, Gamma in G2: the Gamma-invariant forms are the record's flat_betti;
  Lambda^3 = 1 + 7 + 27 and Sym^2 = 1 + 27 give b3 - b1 invariant metric deformations,
  and the spinor 8 = 1 + 7 gives 1 + b1 invariant spinors.
Fields at singular loci, and anything else that no code computes, are named, not filled.

The 11D gravitino Psi_M, on one 7D G2 space (or a flat torus, or the bulk sector of
T^7/Gamma with Gamma in G2). Spinors of the space are 8 = 1 + 7 under G2.
- Psi_mu is spin 3/2 in 4D times an internal spinor: one gravitino per zero mode of the
  Dirac operator, 1 + b1 of them.
- Psi_m is spin 1/2 in 4D times an internal vector-spinor:
  7 x (1 + 7) = 1 + 7 + 7 + 14 + 27. On a Ricci-flat G2 space the twisted Dirac operator
  squares to the Laplacian of the same representations on forms, so its zero modes number
  b0 + b1 + b1 + (b2 - b1) + (b3 - b0 - b1) = b2 + b3 (14 is Lambda^2_14, 27 is
  Lambda^3_27). The gamma-trace 1 + 7 is kept: a parallel spinor eta gives the zero mode
  gamma_m eta (the fermion of the volume modulus), which is not a gauge mode D_m eps.
- Check: Homma and Semmelmann, "The kernel of the Rarita-Schwinger operator on Riemannian
  spin manifolds", arXiv:1804.10602 (doi:10.1007/s00220-019-03324-8), Theorem 4.10: on
  compact G2 manifolds (b1 = 0) the gamma-traceless part 7 + 14 + 27 has kernel dimension
  b2 + b3 - 1; with the one parallel spinor of the trace this is b2 + b3. b1 > 0 (T^7,
  invariant sectors) follows from the representation count above, not from that theorem.
For any other internal space the spin-1/2 modes are named as not built.

For a split layout the counts are per shadow; the split itself is not a zero-mode step.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import comb
from typing import Any, Dict, List, Mapping, Optional, Tuple, Union

from metaphysica.actions.controls.g2_zero_modes import SUGRA_11D
from metaphysica.actions.spinors import dirac_dim
from metaphysica.actions.zero_modes import dualise_forms, full_betti
from metaphysica.modelspace.layout import Layout, LayoutError, Piece

SPINOR_KINDS = ("spinor", "weyl_spinor", "dirac_spinor")
GRAVITINO_GAP = ("spin-1/2 modes of the 11D gravitino (internal vector-spinor zero modes) "
                 "not built")
G2_KINDS = ("g2_joyce", "flat_orbifold")


@dataclass(frozen=True)
class Sector:
    """Harmonic data of one internal factor or of their product."""

    betti: Tuple[int, ...]  # b_0 .. b_dim
    moduli: int  # harmonic metric deformations, volume included
    spinors: int  # parallel spinors

    @property
    def dim(self) -> int:
        return len(self.betti) - 1


@dataclass(frozen=True)
class Content:
    """4D field content per shadow; `counts` is None when it cannot be computed."""

    counts: Optional[Mapping[str, int]]
    metric_moduli: Optional[int]
    shadows: int
    internal_dim: int
    not_built: Tuple[str, ...] = ()  # fields outside the bulk sector, or unhandled parts
    missing: Tuple[str, ...] = ()  # why the bulk sector itself is not computable


def _orbifold_sector(piece: Piece) -> Union[Sector, str]:
    if piece.betti is None:
        return "no flat Betti numbers for %s (its record has an error)" % piece.name
    if piece.dim != 7:
        return "the flat orbifold rule needs dimension 7, not %d" % piece.dim
    betti = full_betti(dict(piece.betti), piece.dim)
    b1, b3 = betti[1], betti[3]
    if b3 < 1 + b1:
        raise LayoutError("b3 = %d < 1 + b1 = %d: Gamma does not preserve a G2 form"
                          % (b3, 1 + b1))
    return Sector(tuple(betti[k] for k in range(8)), b3 - b1, 1 + b1)


def piece_sector(piece: Piece) -> Union[Sector, str]:
    """The harmonic data of one piece, or the sentence saying why there is none."""
    d = piece.dim
    if piece.kind == "flat_torus":
        return Sector(tuple(comb(d, k) for k in range(d + 1)), d * (d + 1) // 2, dirac_dim(d))
    if piece.kind == "g2_joyce":
        if piece.betti is None or d != 7:
            return "%s has no Betti numbers for a 7D G2 space" % piece.name
        given = dict(piece.betti)
        betti = full_betti({0: 1, 1: 0, 2: given[2], 3: given[3]}, d)
        return Sector(tuple(betti[k] for k in range(d + 1)), betti[3], 1)
    if piece.kind == "flat_orbifold":
        return _orbifold_sector(piece)
    return "no zero-mode rule for %s of kind %r" % (piece.name, piece.kind)


def product(a: Sector, b: Sector) -> Sector:
    """Kunneth; the metric also gets one modulus per pair of parallel 1-forms."""
    betti = [0] * (a.dim + b.dim + 1)
    for i, x in enumerate(a.betti):
        for j, y in enumerate(b.betti):
            betti[i + j] += x * y
    return Sector(tuple(betti), a.moduli + b.moduli + a.betti[1] * b.betti[1],
                  a.spinors * b.spinors)


def _form_degree(kind: str) -> Optional[int]:
    if kind in ("scalar", "vector"):
        return ("scalar", "vector").index(kind)
    if kind.startswith("form:") and kind[5:].isdigit():
        return int(kind[5:])
    return None


def _kind(degree: int) -> str:
    return ("scalar", "vector")[degree] if degree < 2 else "form:%d" % degree


def _counts(fields: Tuple[str, ...], space: Sector) -> Tuple[Dict[str, int], List[str]]:
    out: Dict[str, int] = {}
    unknown: List[str] = []

    def add(kind: str, number: int) -> None:
        if number:
            out[kind] = out.get(kind, 0) + number

    for kind in fields:
        p = _form_degree(kind)
        if kind == "metric":
            add("metric", 1)
            add("vector", space.betti[1])
            add("scalar", space.moduli)
        elif kind in SPINOR_KINDS:
            add("spinor", space.spinors)
        elif p is not None:
            for k in range(min(p, space.dim) + 1):
                add(_kind(p - k), space.betti[k])
        else:
            unknown.append("no zero-mode rule for a bulk field of kind %r" % kind)
    return dualise_forms(out, 4), unknown


def _has_g2_structure(pieces: Tuple[Piece, ...]) -> bool:
    """One 7D G2 space or orbifold, or flat tori adding to seven dimensions."""
    if sum(p.dim for p in pieces) != 7:
        return False
    if all(p.kind == "flat_torus" for p in pieces):
        return True
    return len(pieces) == 1 and pieces[0].kind in G2_KINDS


def _gravitino_modes(space: Sector) -> Dict[str, int]:
    """4D modes of the 11D gravitino on a G2 structure (module docstring)."""
    b1, b2, b3 = space.betti[1:4]
    if space.spinors != 1 + b1:
        raise LayoutError("%d parallel spinors do not match 1 + b1 = %d"
                          % (space.spinors, 1 + b1))
    return {"gravitino": space.spinors, "spinor": b2 + b3}


def _replace_gravitino(pieces: Tuple[Piece, ...], space: Sector,
                       counts: Mapping[str, int]) -> Tuple[Dict[str, int], Tuple[str, ...]]:
    """The gravitino's modes in place of the generic spinor count, and what is unbuilt."""
    out = dict(counts)
    traced = out.pop("spinor")
    if not _has_g2_structure(pieces):
        out["gravitino"] = traced
        return out, (GRAVITINO_GAP,)
    out.update(_gravitino_modes(space))
    return out, ()


def _loci_gap(record: Optional[Mapping[str, Any]]) -> str:
    text = "fields at the singular loci of Gamma not built"
    if record is None or record.get("error") or "strata" not in record:
        return text + " (no locus data given)"
    labels = sorted(str(row["label"]) for row in record["strata"])
    return text + " (locus orbits: %s; codimension-7 points: %d)" % (
        ", ".join(labels) or "none", len(record.get("codim7") or ()))


def check_record(layout: Layout, record: Optional[Mapping[str, Any]]) -> None:
    """A record handed to a gate must be the one of the layout's class."""
    if record is not None and str(record.get("class")) != layout.class_id:
        raise LayoutError("record of class %r given for layout %s"
                          % (record.get("class"), layout.id))


def reduce_layout(layout: Layout, record: Optional[Mapping[str, Any]] = None) -> Content:
    """The bulk-sector 4D zero modes of *layout*, per shadow."""
    check_record(layout, record)
    sectors = [piece_sector(p) for p in layout.internal]
    gaps = []
    if any(p.kind == "flat_orbifold" for p in layout.internal):
        gaps.append(_loci_gap(record))
    head = (len(layout.split), sum(p.dim for p in layout.internal))
    missing = [s for s in sectors if isinstance(s, str)]
    if record is not None and record.get("error"):
        missing.append("the D-028 record has an error: %s" % record["error"])
    if missing:
        return Content(None, None, *head, tuple(gaps), tuple(missing))
    space = sectors[0]
    for sector in sectors[1:]:
        space = product(space, sector)
    counts, unknown = _counts(layout.fields, space)
    if unknown:
        return Content(None, None, *head, tuple(gaps), tuple(unknown))
    if layout.fields == tuple(f.kind for f in SUGRA_11D):
        counts, unbuilt = _replace_gravitino(layout.internal, space, counts)
        gaps.extend(unbuilt)
    return Content(counts, space.moduli, *head, tuple(gaps))
