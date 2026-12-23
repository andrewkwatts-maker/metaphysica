"""S3: condensing A-type loci on flat G2 orbifolds T^7/Gamma.

Invariant 3-forms and the loci integrals f_Q are exact (lattice coordinates).
The span condition is decided by a cone argument:

* Gamma contains a diagonal Z2^3, so each invariant form is a combination of
  the 7 lines of phi0, with line coefficients s_l (checked, not assumed).
* On such forms Vol = const * prod s_l^(1/3), and the moduli cone (the
  component of phi0) is K = {s_l > 0}, a convex cone in the invariant space.
* -log Vol is a logarithmically homogeneous barrier of K, so grad log Vol maps
  int K onto int K*.  Each f_Q is >= 0 on K.  Hence some grad log Vol(phi) lies
  in span{f_Q} iff sum f_Q is in int K*, iff no u != 0 in the closure of K has
  f_Q(u) = 0 for every Q.  Such a u is an exact certificate of failure.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import functools
import hashlib
import itertools
from fractions import Fraction
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from metaphysica.simulations.PM.geometry import orbifold_gauge_scan as o

TRIPLES = tuple(itertools.combinations(range(7), 3))
_TRIPLE_ARRAY = np.array(TRIPLES)
_TOL = 1e-8


class CondensingError(ValueError):
    """A class that cannot be evaluated; the message says why."""


# ------------------------------------------------------------- exact algebra

def rref(rows: Sequence[Sequence], ncols: int) -> Tuple[list, list]:
    """Reduced row echelon form over Fraction: (nonzero rows, pivot columns)."""
    m = [[Fraction(x) for x in r] for r in rows]
    pivots: List[int] = []
    for col in range(ncols):
        r = len(pivots)
        hit = next((i for i in range(r, len(m)) if m[i][col]), None)
        if hit is None:
            continue
        m[r], m[hit] = m[hit], m[r]
        m[r] = [x / m[r][col] for x in m[r]]
        for i in range(len(m)):
            if i != r and m[i][col]:
                f = m[i][col]
                m[i] = [x - f * y for x, y in zip(m[i], m[r])]
        pivots.append(col)
    return m[:len(pivots)], pivots


def nullspace(rows: Sequence[Sequence], ncols: int) -> list:
    """Basis of {x : rows x = 0}."""
    red, piv = rref(rows, ncols)
    out = []
    for free in (c for c in range(ncols) if c not in piv):
        v = [Fraction(0)] * ncols
        v[free] = Fraction(1)
        for row, p in zip(red, piv):
            v[p] = -row[free]
        out.append(v)
    return out


def _rational(x: float) -> Fraction:
    q = Fraction(float(x)).limit_denominator(10000)
    if abs(float(q) - x) > _TOL:
        raise CondensingError("entry %r is not cleanly rational" % x)
    return q


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


# ------------------------------------------------------------- 3-form tools

def _det3(a: np.ndarray) -> np.ndarray:
    """Integer determinants of a stack (..., 3, 3)."""
    return (a[..., 0, 0] * (a[..., 1, 1] * a[..., 2, 2] - a[..., 1, 2] * a[..., 2, 1])
            - a[..., 0, 1] * (a[..., 1, 0] * a[..., 2, 2] - a[..., 1, 2] * a[..., 2, 0])
            + a[..., 0, 2] * (a[..., 1, 0] * a[..., 2, 1] - a[..., 1, 1] * a[..., 2, 0]))


def invariant_forms(elems: Sequence[o.Iso]) -> List[List[Fraction]]:
    """Exact basis (35 components, lattice coordinates) of Gamma-invariant 3-forms."""
    mats = np.array(list({g.M.tobytes(): g.M for g in elems}.values()))
    rows = _TRIPLE_ARRAY[:, None, :, None]
    cols = _TRIPLE_ARRAY[None, :, None, :]
    total = np.zeros((35, 35), dtype=np.int64)
    for M in mats:
        total += _det3(M[rows, cols])
    # (h^* e)_J = sum_I e_I det M[I, J]: the image of total^T is invariant.
    basis, _ = rref(total.tolist(), 35)
    return basis


def dense(form: Sequence) -> np.ndarray:
    """Antisymmetric (7,7,7) array of a 35-component 3-form."""
    out = np.zeros((7, 7, 7))
    for value, trip in zip(form, TRIPLES):
        for perm in itertools.permutations(range(3)):
            sign = np.linalg.det(np.eye(3)[list(perm)])
            out[tuple(trip[p] for p in perm)] = sign * float(value)
    return out


def pull_back(phi: np.ndarray, A: np.ndarray) -> np.ndarray:
    return np.einsum("ia,jb,kc,ijk->abc", A, A, A, phi, optimize=True)


@functools.lru_cache(maxsize=1)
def _perms() -> Tuple[np.ndarray, np.ndarray]:
    p = np.array(list(itertools.permutations(range(7))))
    signs = np.rint(np.linalg.det(np.eye(7)[p]))
    return p, signs


def g2_gram(phi: np.ndarray) -> np.ndarray:
    """B_ij = eps^{abcdefg} phi_iab phi_jcd phi_efg (general G2 formula)."""
    p, signs = _perms()
    T = np.zeros((7, 7, 7, 7))
    np.add.at(T, (p[:, 0], p[:, 1], p[:, 2], p[:, 3]),
              signs * phi[p[:, 4], p[:, 5], p[:, 6]])
    return np.einsum("iab,jcd,abcd->ij", phi, phi, T, optimize=True)


def g2_volume_density(phi: np.ndarray) -> float:
    """sqrt(det g_phi) up to one constant: det(B)^(1/9)."""
    return float(abs(np.linalg.det(g2_gram(phi))) ** (1.0 / 9.0))


def g2_metric(phi: np.ndarray, phi0: np.ndarray) -> np.ndarray:
    """g_phi = B / det(B)^(1/9), normalised so that phi0 gives the identity."""
    def raw(f):
        B = g2_gram(f)
        d = np.linalg.det(B)
        return B / (np.sign(d) * abs(d) ** (1.0 / 9.0))
    return raw(phi) / raw(phi0)[0, 0]


# -------------------------------------------------------- invariant structure

def lines_of(phi: np.ndarray) -> List[Tuple[int, int, int]]:
    lines = [t for t in TRIPLES if abs(phi[t]) > _TOL]
    if len(lines) != 7:
        raise CondensingError("phi0 does not have 7 lines")
    return lines


def line_coefficients(basis, lat: o.Lattice, phi: np.ndarray):
    """(C, scale): basis_i = sum_l C[i][l] scale[l] phi_line_l in Euclidean
    coordinates, with C exact and scale[l] > 0."""
    lines = lines_of(phi)
    raw = np.zeros((len(basis), 7))
    for i, form in enumerate(basis):
        eu = pull_back(dense(form), lat.Linv)
        raw[i] = [eu[t] / phi[t] for t in lines]
        rest = eu.copy()
        for t in lines:
            for perm in itertools.permutations(t):
                rest[perm] = 0.0
        if np.abs(rest).max() > _TOL:
            raise CondensingError("invariant form leaves the span of the lines")
    scale = []
    for col in raw.T:
        nz = [abs(x) for x in col if abs(x) > _TOL]
        if not nz:
            raise CondensingError("a line of phi0 is absent from the forms")
        scale.append(nz[0])
    C = tuple(tuple(_rational(x / s) for x, s in zip(row, scale)) for row in raw)
    return C, tuple(scale)


# ----------------------------------------------------------------- the loci

def integrals(basis, B: np.ndarray) -> List[Fraction]:
    """Exact integrals of the basis forms over the 3-torus with basis B."""
    mins = [int(x) for x in _det3(B[_TRIPLE_ARRAY])]
    return [_dot(form, mins) for form in basis]


def check_calibration(value: float, volume: float) -> None:
    """phi integrates to +volume on a correctly oriented associative locus."""
    if value <= 0:
        raise CondensingError("wrong orientation: phi integrates to %g" % value)
    if abs(value - volume) > _TOL * max(1.0, volume):
        raise CondensingError("phi(Q) = %g but the metric volume is %g"
                              % (value, volume))


def oriented_basis(B: np.ndarray, lat: o.Lattice, phi: np.ndarray) -> np.ndarray:
    """B with the orientation calibrated by phi, checked against the volume."""
    E = lat.L @ B.astype(float)
    value = float(np.einsum("ijk,i,j,k->", phi, *E.T))
    if value < 0:
        B = B[:, [1, 0, 2]]
        value = -value
    check_calibration(value, float(np.sqrt(np.linalg.det(E.T @ E))))
    return B


def stratum_data(elems, lat: o.Lattice):
    """(orbit rows in scan order, representatives, all loci, orbits)."""
    loci = o.unique_loci(elems)
    orbs = o.orbits_of_loci(elems, loci)
    reps = [loci[ob[0]] for ob in orbs]
    rows = [o.stratum_row(elems, loc, lat, len(ob)) for loc, ob in zip(reps, orbs)]
    return rows, reps, loci, orbs


def match_record(rows, reps, loci, orbs, record: Dict) -> None:
    """The recomputed orbits must be the record's, in the record's order."""
    keys = ("kind", "k", "b1", "orbit_size", "stabiliser_order")
    mine = [tuple(r[x] for x in keys) for r in rows]
    theirs = [tuple(r[x] for x in keys) for r in record["strata"]]
    if mine != theirs:
        raise CondensingError("recomputed strata differ from the record")
    hits = o.row_crossings(reps, loci, orbs)
    if hits != [r["crosses_orbits"] for r in record["strata"]]:
        raise CondensingError("recomputed crossings differ from the record")


def condensing_loci(rows, reps, basis, lat, phi) -> List[Dict[str, Any]]:
    """f_Q of every A-type orbit with b1 = 0."""
    out = []
    for index, (row, rep) in enumerate(zip(rows, reps)):
        if row["kind"] != "A" or row["b1"] != 0:
            continue
        order, rest = divmod(row["stabiliser_order"], row["k"])
        if rest:
            raise CondensingError("|S| is not a multiple of |H|")
        B = oriented_basis(rep["B"], lat, phi)
        f = [x / order for x in integrals(basis, B)]
        out.append({"orbit": index, "k": row["k"], "effective_order": order,
                    "f": f, "B": B,
                    "monodromy": int(round(row["exceptional"][0])) != row["k"] - 1})
    return out


# -------------------------------------------------------- the span condition

def _direction(f: Sequence[Fraction]) -> Tuple[Fraction, ...]:
    lead = next((abs(x) for x in f if x), None)
    if lead is None:
        raise CondensingError("a locus has f_Q = 0 on all invariant forms")
    return tuple(x / lead for x in f)


def blocking_direction(C, F) -> Optional[list]:
    """A ray u != 0 with s_l(u) >= 0 and f(u) = 0 for all f in F, or None."""
    dim = len(C)
    ineq = [[C[i][l] for i in range(dim)] for l in range(7)]
    free = dim - len(rref(F, dim)[1])
    if free == 0:
        return None
    for tight in itertools.combinations(range(7), free - 1):
        sol = nullspace(list(F) + [ineq[l] for l in tight], dim)
        if len(sol) != 1:
            continue
        for u in (sol[0], [-x for x in sol[0]]):
            if all(_dot(row, u) >= 0 for row in ineq):
                return u
    return None


def _newton(C: np.ndarray, w: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Minimise w.t - (1/3) sum log s_l(t): there grad log Vol = w."""
    def value(x):
        s = C.T @ x
        return np.inf if s.min() <= 0 else w @ x - np.log(s).sum() / 3.0
    for _ in range(500):
        s = C.T @ t
        grad = w - C @ (1.0 / s) / 3.0
        step = -np.linalg.solve((C / s ** 2) @ C.T / 3.0, grad)
        if np.abs(grad).max() < 1e-11:
            return t
        a = 1.0
        while value(t + a * step) > value(t) + 0.25 * a * (grad @ step) and a > 1e-14:
            a /= 2
        t = t + a * step
    raise CondensingError("Newton did not converge for the span witness")


def log_volume_gradient(C, scale, t: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """grad log Vol in t by finite differences of the general G2 formula."""
    lines = lines_of(phi)
    parts = []
    for line in lines:
        part = np.zeros((7, 7, 7))
        for perm in itertools.permutations(line):
            part[perm] = phi[perm]
        parts.append(part)
    full = np.array([[float(x) * s for x, s in zip(row, scale)] for row in C])

    def logv(x):
        return np.log(g2_volume_density(
            np.einsum("l,lijk->ijk", full.T @ x, np.array(parts))))
    h = 1e-5 * np.abs(t).max()
    return np.array([(logv(t + h * e) - logv(t - h * e)) / (2 * h)
                     for e in np.eye(len(t))])


def _witness(C, scale, F, phi) -> Dict[str, Any]:
    num = np.array([[float(x) for x in row] for row in C])
    w = np.array([float(sum(col)) for col in zip(*F)])
    t0 = np.linalg.lstsq(num.T, 1.0 / np.array(scale), rcond=None)[0]
    t = _newton(num, w, t0)
    # s_l = scale_l * (C^T t)_l differs from C^T t by constants: same gradient.
    residual = float(np.abs(log_volume_gradient(C, scale, t, phi) - w).max()
                     / np.abs(w).max())
    if residual > 1e-5:
        raise CondensingError("numeric check of the witness failed: %g" % residual)
    return {"t": [float(x) for x in t], "residual": residual}


@functools.lru_cache(maxsize=None)
def _decide(C, scale, F, phi_bytes: bytes) -> Dict[str, Any]:
    phi = np.frombuffer(phi_bytes).reshape(7, 7, 7)
    if not F:
        return {"ok": False, "reason": "no condensing locus"}
    for f in F:
        ineq = [[C[i][l] for i in range(len(C))] for l in range(7)]
        if _negative_on_cone(f, ineq):
            raise CondensingError("an f_Q is negative on the moduli cone")
    u = blocking_direction(C, F)
    if u is not None:
        return {"ok": False, "reason": "a cone direction is killed by every f_Q",
                "certificate": [str(x) for x in u]}
    return {"ok": True, "witness": _witness(C, scale, F, phi)}


def _negative_on_cone(f, ineq) -> bool:
    """f < 0 on some extreme ray of the cone {ineq u >= 0}."""
    dim = len(f)
    for tight in itertools.combinations(range(len(ineq)), dim - 1):
        sol = nullspace([ineq[l] for l in tight], dim)
        if len(sol) != 1:
            continue
        for u in (sol[0], [-x for x in sol[0]]):
            if all(_dot(r, u) >= 0 for r in ineq) and _dot(f, u) < 0:
                return True
    return False


def span_condition(C, scale, fs, phi: np.ndarray) -> Dict[str, Any]:
    """Does some phi in the cone have grad log Vol in span(fs)? Cached per
    structure (invariant forms, set of f_Q directions)."""
    F = tuple(sorted({_direction(f) for f in fs}))
    scale = tuple(round(float(s), 12) for s in scale)
    out = dict(_decide(C, scale, F, np.ascontiguousarray(phi, float).tobytes()))
    out["structure"] = hashlib.sha1(repr((C, F)).encode()).hexdigest()[:12]
    return out


# ------------------------------------------------- racetracks and the result

def racetrack_pairs(loci: Sequence[Dict]) -> List[Dict[str, Any]]:
    """Pairs with parallel f_Q and k1 < k2; ratio = f_Q1 / f_Q2."""
    out = []
    for a, b in itertools.permutations(loci, 2):
        if a["k"] >= b["k"] or _direction(a["f"]) != _direction(b["f"]):
            continue
        i = next(i for i, x in enumerate(b["f"]) if x)
        out.append({"orbits": [a["orbit"], b["orbit"]], "k": [a["k"], b["k"]],
                    "ratio": str(a["f"][i] / b["f"][i])})
    return out


def judge(span_ok: bool, pairs, rows) -> Dict[str, Any]:
    """Result by the S3 rules; crossings are those of the pair's loci."""
    good = []
    for p in pairs:
        rest = {r["k"] for i, r in enumerate(rows)
                if r["kind"] == "A" and i not in p["orbits"]}
        p["su3_su2_besides"] = {2, 3} <= rest
        p["crosses"] = any(rows[i]["crosses_orbits"] for i in p["orbits"])
        if p["su3_su2_besides"]:
            good.append(p)
    if not (span_ok and good):
        result = "FAIL"
    else:
        result = "PROVISIONAL" if all(p["crosses"] for p in good) else "PASS"
    return {"result": result, "racetrack": bool(pairs),
            "su3_su2_besides": bool(good),
            "crossing_free_pair": any(not p["crosses"] for p in pairs)}


def a_orbits(rows) -> List[Dict[str, Any]]:
    """Every A-type orbit, with monodromy (an element of the setwise stabiliser
    inverts the local group, so the gauge group is smaller than SU(k))."""
    return [{"orbit": i, "k": r["k"], "b1": r["b1"],
             "crosses": bool(r["crosses_orbits"]),
             "monodromy": int(round(r["exceptional"][0])) != r["k"] - 1}
            for i, r in enumerate(rows) if r["kind"] == "A"]


def analyse_class(elems, lat: o.Lattice, phi: np.ndarray,
                  record: Optional[Dict] = None) -> Dict[str, Any]:
    """The S3 record of one group. `record` is its D-028 scan record; without
    it crossings and codimension-7 points are computed here."""
    rows, reps, loci, orbs = stratum_data(elems, lat)
    if record is None:
        for row, hit in zip(rows, o.row_crossings(reps, loci, orbs)):
            row["crosses_orbits"] = hit
        codim7 = len(o.codim7_points(elems, reps, loci, lat))
    else:
        match_record(rows, reps, loci, orbs, record)
        rows, codim7 = record["strata"], len(record["codim7"])
    basis = invariant_forms(elems)
    if len(basis) != o.flat_betti(elems, lat)[3]:
        raise CondensingError("invariant basis does not have dimension b3")
    C, scale = line_coefficients(basis, lat, phi)
    cond = condensing_loci(rows, reps, basis, lat, phi)
    fs = [q["f"] for q in cond]
    span = span_condition(C, scale, fs, phi)
    pairs = racetrack_pairs(cond)
    verdict = judge(span["ok"], pairs, rows)
    return {"b3": len(basis), "rank": len(rref(fs, len(basis))[1]),
            "condensing": [{"orbit": q["orbit"], "k": q["k"],
                            "effective_order": q["effective_order"],
                            "monodromy": q["monodromy"],
                            "f": [str(x) for x in q["f"]]} for q in cond],
            "span": span, "pairs": pairs, "codim7": codim7,
            "a_orbits": a_orbits(rows), **verdict}
