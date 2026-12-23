"""Round 3: can a flat codimension-7 point R^7/H carry chiral matter?

The rules are docs/plan/programme/search/CODIM7_GATES_3.md. The map s: x -> -x commutes
with every finite H, reverses orientation, and with C -> -C is a symmetry of M-theory that
does not move the 4D space. Where s commutes with Z_k it keeps the exceptional spheres, so
the SU(k) field A (the integral of C over them) becomes -A: the matter at the point equals its own
conjugate. Where a map inverts Z_k the spheres change sign too and A is unchanged.

Everything here is exact integer arithmetic in lattice coordinates. The M-theory symmetry
itself is taken from the literature.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from math import lcm
from typing import Any, Dict, List, Mapping, Sequence, Tuple

import numpy as np

from metaphysica.simulations.PM.geometry import orbifold_gauge_scan as o

__all__ = ["Codim7Error", "sphere_sign", "gauge_field_sign", "a_loci_at", "judge_point",
           "find_points", "analyse_class", "unfolded_ks", "is_target"]

_E = np.eye(7, dtype=np.int64)
_MAX_ROUNDS = 3


class Codim7Error(ValueError):
    """The lattice computation does not reproduce the record."""


def _order(M: np.ndarray) -> int:
    P = M
    for n in range(1, o.MAX_ORDER + 1):
        if (P == np.eye(len(M), dtype=np.int64)).all():
            return n
        P = P @ M
    raise Codim7Error("element of unbounded order")


def sphere_sign(n: np.ndarray, gen: np.ndarray) -> int:
    """How an orientation-preserving map n of C^2 acts on the exceptional classes of
    C^2/<gen>, up to the Weyl group: +1 if it commutes with gen, -1 if it inverts it, 0 if
    neither. For order 2 the two agree, because SU(2) has no outer automorphism."""
    if (n @ gen == gen @ n).all():
        return 1
    return -1 if (gen @ n @ gen == n).all() else 0


def gauge_field_sign(n: np.ndarray, gen: np.ndarray, flips_c: bool) -> int:
    """Sign of A = (integral of C over the spheres) under n, with C -> -C if flips_c."""
    return sphere_sign(n, gen) * (-1 if flips_c else 1)


def a_loci_at(H: Sequence[np.ndarray]) -> Dict[str, Any]:
    """Codimension-4 loci through the point: the fixed 3-planes of elements of H.

    Each is {k, folded, moves_plane}: folded if some element of H inverts Z_k, moves_plane if
    some element maps the plane to itself without fixing it."""
    stack = np.array(H)
    seen, loci, other = set(), [], 0
    for h in H:
        n = _order(h)
        total = sum(np.linalg.matrix_power(h, j) for j in range(n))
        if np.trace(total) != 3 * n:
            continue
        inside = np.flatnonzero((stack @ total == total).all(axis=(1, 2)))
        if inside.tobytes() in seen:
            continue
        seen.add(inside.tobytes())
        gens = [H[i] for i in inside if _order(H[i]) == len(inside)]
        if not gens:
            other += 1
            continue
        k, group = len(inside), {H[i].tobytes() for i in inside}
        inv = np.rint(np.linalg.inv(stack)).astype(np.int64)
        norm = [g for g, gi in zip(H, inv) if (g @ gens[0] @ gi).tobytes() in group]
        loci.append({"k": k, "gen": gens[0], "moves_plane": len(norm) > k,
                     "folded": k > 2 and any(sphere_sign(g, gens[0]) == -1 for g in norm)})
    return {"a": loci, "noncyclic": other}


def judge_point(H: Sequence[np.ndarray], s: np.ndarray = -_E) -> Dict[str, Any]:
    """Verdict of the gates file for one stabiliser, with s the reflection of the point."""
    keys = {h.tobytes() for h in H}
    si = np.rint(np.linalg.inv(s)).astype(np.int64)
    normal = all((s @ h @ si).tobytes() in keys for h in H)
    reverses = round(float(np.linalg.det(s))) == -1
    loci = a_loci_at(H)
    signs = [gauge_field_sign(s, x["gen"], flips_c=True) for x in loci["a"]]
    conjugates = all(v == -1 for v in signs)
    clear = {x["k"] for x in loci["a"] if not x["folded"]}
    return {"order": len(H), "noncyclic": loci["noncyclic"],
            "loci": sorted([x["k"], x["folded"], x["moves_plane"]] for x in loci["a"]),
            "su3_su2_unfolded": {2, 3} <= clear,
            "verdict": "FAIL" if normal and reverses and conjugates else "OPEN"}


# ------------------------------------------------------------ points of a class

def _orbit(Ms: np.ndarray, cs: np.ndarray, u: Sequence[Fraction]
           ) -> Tuple[set, np.ndarray]:
    """(orbit of the point u, indices of the elements that fix it), exactly."""
    den = lcm(o.DEN, *(x.denominator for x in u))
    v = np.array([int(x * den) for x in u], dtype=np.int64) % den
    img = (Ms @ v + cs * (den // o.DEN)) % den
    orbit = {tuple(Fraction(int(x), den) for x in w) for w in np.unique(img, axis=0)}
    return orbit, np.flatnonzero((img == v).all(axis=1))


def _record_points(record: Mapping[str, Any]) -> Counter:
    return Counter((p["orbit_size"], p["stabiliser_order"]) for p in record["codim7"])


def _generators(elems: Sequence[o.Iso]) -> List[o.Iso]:
    """A small generating set, chosen greedily in the given order."""
    gens: List[o.Iso] = []
    have = {o.identity()}
    for g in elems:
        if g in have:
            continue
        gens.append(g)
        front = list(have)
        while front:
            new = {o.compose(x, y) for x in gens for y in front} - have
            have |= new
            front = list(new)
        if len(have) == len(elems):
            break
    return gens


def _permutations(elems: Sequence[o.Iso], loci: Sequence[Dict]) -> np.ndarray:
    """Row i is the permutation of the loci by one element; one row per element."""
    index = {x["key"]: i for i, x in enumerate(loci)}
    gens = [(g, np.array([index[o.image_locus(g, x)["key"]] for x in loci], dtype=np.int32))
            for g in _generators(elems)]
    perms = {o.identity(): np.arange(len(loci), dtype=np.int32)}
    front = list(perms)
    while front:
        new = []
        for h in front:
            for g, perm in gens:
                gh = o.compose(g, h)
                if gh not in perms:
                    perms[gh] = perm[perms[h]]
                    new.append(gh)
        front = new
    if len(perms) != len(elems):
        raise Codim7Error("the elements do not form a group")
    return np.array(list(perms.values()))


def _pairs(perms: np.ndarray) -> List[Tuple[int, int]]:
    """One pair of distinct loci (a, b) per orbit of the group on ordered pairs, with a the
    first locus of its orbit. Any point on two loci is equivalent to one on such a pair."""
    count = perms.shape[1]
    reps = np.flatnonzero(perms.min(axis=0) == np.arange(count))
    out = []
    for a in reps:
        stab = perms[perms[:, a] == a]
        firsts = np.flatnonzero(stab.min(axis=0) == np.arange(count))
        out += [(int(a), int(b)) for b in firsts if b != a]
    return out


def _one_per_orbit(elems: Sequence[o.Iso], curves: Sequence[Dict]) -> List[Dict]:
    """The curves without those that are images of an earlier one."""
    out, seen = [], set()
    for m in curves:
        if m["key"] not in seen:
            out.append(m)
            seen |= {o.image_locus(g, m)["key"] for g in elems}
    return out


def _meet_all(pairs, known: set) -> Tuple[list, list]:
    """New intersections: (points, loci of higher dimension). `known` is updated."""
    points, higher = [], []
    for a, b in pairs:
        for m in o.meet(a, b):
            key = m["key"] if m["dim"] else tuple(m["u0"])
            if key not in known:
                known.add(key)
                (higher if m["dim"] else points).append(m)
    return points, higher


def find_points(elems: Sequence[o.Iso], record: Mapping[str, Any]) -> List[List[np.ndarray]]:
    """One stabiliser per orbit of codimension-7 points; must reproduce the record.

    Intersects one pair of loci per orbit of pairs, then the new curves with every locus, and
    stops when every orbit of the record is found."""
    want = _record_points(record)
    loci = o.unique_loci(elems)
    pairs = [(loci[a], loci[b]) for a, b in _pairs(_permutations(elems, loci))]
    Ms, cs = np.array([g.M for g in elems]), np.array([g.c for g in elems])
    got: Counter = Counter()
    found: List[List[np.ndarray]] = []
    known, seen = {x["key"] for x in loci}, set()
    for _ in range(_MAX_ROUNDS):
        points, curves = _meet_all(pairs, known)
        for p in points:
            if tuple(p["u0"]) in seen:
                continue
            orbit, fixers = _orbit(Ms, cs, p["u0"])
            seen |= orbit
            if not Ms[fixers].sum(axis=0).any():      # no invariant vector
                got[(len(orbit), len(fixers))] += 1
                found.append([Ms[i] for i in fixers])
        if got == want:
            return found
        if got - want:
            break
        pairs = [(m, x) for m in _one_per_orbit(elems, curves) for x in loci]
    raise Codim7Error("points %s differ from the record's %s" % (dict(got), dict(want)))


def analyse_class(elems: Sequence[o.Iso], lat: o.Lattice, phi: np.ndarray,
                  record: Mapping[str, Any]) -> Dict[str, Any]:
    """Every codimension-7 point of one class, judged by the gates file."""
    if not all(o.preserves_phi(o.euclid_A(g, lat), phi) for g in elems):
        raise Codim7Error("an element does not preserve the 3-form")
    points = [judge_point(H) for H in find_points(elems, record)]
    failed = all(p["verdict"] == "FAIL" for p in points)
    return {"points": points, "result": "FAIL" if failed else "OPEN"}


def unfolded_ks(record: Mapping[str, Any]) -> set:
    """k of the A-type loci whose full SU(k) survives in 4D."""
    return {r["k"] for r in record["strata"]
            if r["kind"] == "A" and round(r["exceptional"][0]) == r["k"] - 1}


def is_target(record: Mapping[str, Any]) -> bool:
    """Unfolded SU(3) and SU(2) loci together with codimension-7 points."""
    return bool(record.get("codim7")) and {2, 3} <= unfolded_ks(record)
