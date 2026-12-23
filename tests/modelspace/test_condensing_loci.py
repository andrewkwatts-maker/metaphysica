"""S3 condensing loci: invariant forms, f_Q, orientation and span condition.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np
import pytest

from metaphysica.modelspace import condensing_loci as cl
from metaphysica.simulations.PM.geometry import orbifold_gauge_scan as o


@pytest.fixture(scope="module")
def small():
    """A D-028 class of order 32 with b3 = 5 and b1 = 0 A1 loci."""
    phi, lat = o.phi_active(), o.z7_lattice()
    A = np.zeros((7, 7))
    for row, col, sign in ((0, 0, 1), (1, 1, 1), (2, 2, 1), (3, 5, -1),
                           (4, 6, -1), (5, 3, 1), (6, 4, 1)):
        A[row, col] = sign
    delta = o.from_euclid(A, [0, 0, 0, 0, 0, 0.5, 0], lat, phi)
    G = o.close_group(o.active_generators(lat, phi) + [delta])
    basis = cl.invariant_forms(G)
    C, scale = cl.line_coefficients(basis, lat, phi)
    rows, reps, _, _ = cl.stratum_data(G, lat)
    loci = cl.condensing_loci(rows, reps, basis, lat, phi)
    return {"phi": phi, "lat": lat, "G": G, "basis": basis, "C": C,
            "scale": scale, "reps": reps, "loci": loci}


def _identity_structure():
    """b3 = 7: one invariant form per line (Joyce's Z2^3)."""
    lat, gens = o.joyce_z2_cubed()
    phi = o.joyce_phi0()
    C, scale = cl.line_coefficients(cl.invariant_forms(o.close_group(gens)),
                                    lat, phi)
    return C, scale, phi


def _locus_form(C, *lines):
    """f = sum of s_l over `lines`, in the coordinates of the invariant basis."""
    return [Fraction(sum(row[l] for l in lines)) for row in C]


def test_joyce_has_no_condensing_locus():
    lat, gens = o.joyce_z2_cubed()
    out = cl.analyse_class(o.close_group(gens), lat, o.joyce_phi0())
    assert out["b3"] == 7 and out["rank"] == 0
    assert out["condensing"] == [] and out["pairs"] == []
    assert all(a["b1"] == 3 for a in out["a_orbits"])
    assert out["result"] == "FAIL" and not out["span"]["ok"]


def _phi_at(small, t):
    """The invariant phi with coordinates t, as a Euclidean (7,7,7) array."""
    form = [sum(float(x) * b[i] for x, b in zip(t, small["basis"]))
            for i in range(35)]
    return cl.pull_back(cl.dense(form), small["lat"].Linv)


def _effective_order(small, locus):
    """Distinct images of a generic point of Q under its setwise stabiliser."""
    rep = small["reps"][locus["orbit"]]
    u = np.array([float(x) for x in rep["u0"]])
    u = u + rep["B"] @ np.array([0.1234, 0.2718, 0.4142])
    images = set()
    for h in small["G"]:
        if o.same_locus(o.image_locus(h, rep), rep):
            v = (h.M @ u + h.c / o.DEN) % 1.0
            images.add(tuple(np.round(v, 6) % 1.0))
    return len(images)


def test_f_q_equals_the_volume_from_the_metric(small):
    assert small["loci"]
    scaled = np.array([[float(x) for x in r] for r in small["C"]])
    rng = np.random.default_rng(3)
    t0 = np.linalg.lstsq(scaled.T, 1 / np.array(small["scale"]), rcond=None)[0]
    for t in (t0, t0 * rng.uniform(0.7, 1.4, len(t0))):
        s = scaled.T @ t
        assert s.min() > 0
        g = cl.g2_metric(_phi_at(small, t), small["phi"])
        for q in small["loci"]:
            E = small["lat"].L @ q["B"]
            volume = np.sqrt(np.linalg.det(E.T @ g @ E)) / _effective_order(small, q)
            assert float(np.dot([float(x) for x in q["f"]], t)) == pytest.approx(volume)


def test_volume_is_the_product_of_line_coefficients(small):
    scaled = np.array([[float(x) for x in r] for r in small["C"]])
    base = cl.g2_volume_density(small["phi"])
    t0 = np.linalg.lstsq(scaled.T, 1 / np.array(small["scale"]), rcond=None)[0]
    rng = np.random.default_rng(7)
    for _ in range(3):
        t = t0 * rng.uniform(0.6, 1.6, len(t0))
        s = np.array(small["scale"]) * (scaled.T @ t)
        ratio = cl.g2_volume_density(_phi_at(small, t)) / base
        assert ratio == pytest.approx(np.prod(s) ** (1 / 3))


def test_span_condition_holds_when_every_line_is_reached():
    C, scale, phi = _identity_structure()
    out = cl.span_condition(C, scale, [_locus_form(C, *range(7))], phi)
    assert out["ok"] and out["witness"]["residual"] < 1e-5
    out = cl.span_condition(C, scale, [_locus_form(C, i) for i in range(7)], phi)
    assert out["ok"]
    with pytest.raises(cl.CondensingError, match="negative"):
        cl.span_condition(C, scale, [[-x for x in _locus_form(C, 0)]], phi)


def test_span_condition_fails_with_a_certificate():
    C, scale, phi = _identity_structure()
    fs = [_locus_form(C, i) for i in range(6)]
    out = cl.span_condition(C, scale, fs, phi)
    assert not out["ok"]
    u = [Fraction(x) for x in out["certificate"]]
    lines = [sum(C[i][l] * u[i] for i in range(7)) for l in range(7)]
    assert min(lines) >= 0 and max(lines) > 0
    assert all(sum(a * b for a, b in zip(f, u)) == 0 for f in fs)


def test_wrong_orientation_is_rejected(small):
    q = small["loci"][0]
    swapped = q["B"][:, [1, 0, 2]]
    assert cl.integrals(small["basis"], swapped) == [
        -x for x in cl.integrals(small["basis"], q["B"])]
    E = small["lat"].L @ swapped.astype(float)
    value = float(np.einsum("ijk,i,j,k->", small["phi"], *E.T))
    with pytest.raises(cl.CondensingError, match="wrong orientation"):
        cl.check_calibration(value, abs(value))
    fixed = cl.oriented_basis(swapped, small["lat"], small["phi"])
    assert cl.integrals(small["basis"], fixed) == cl.integrals(small["basis"], q["B"])


def test_racetrack_and_result_rules():
    def locus(orbit, k, f):
        return {"orbit": orbit, "k": k, "f": [Fraction(x) for x in f]}
    pairs = cl.racetrack_pairs([locus(0, 2, (1, 0)), locus(1, 3, (2, 0)),
                                locus(2, 4, (0, 1))])
    assert pairs == [{"orbits": [0, 1], "k": [2, 3], "ratio": "1/2"}]
    rows = [{"kind": "A", "k": k, "crosses_orbits": []} for k in (2, 3, 2, 3)]
    assert cl.judge(True, pairs, rows)["result"] == "PASS"
    assert cl.judge(False, pairs, rows)["result"] == "FAIL"
    assert cl.judge(True, pairs, rows[:3])["result"] == "FAIL"
    rows[0]["crosses_orbits"] = [2]
    assert cl.judge(True, pairs, rows)["result"] == "PROVISIONAL"
