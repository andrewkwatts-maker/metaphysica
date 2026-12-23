"""S1: the sign-pattern verdict against numerics, controls and the scaling screen."""
import random
from fractions import Fraction
from itertools import combinations, product

import numpy as np
import pytest
import sympy

from metaphysica.modelspace import volume_sources as vs
from metaphysica.simulations.PM.geometry import moduli_scaling_screen as screen

PATTERNS = [p for m in range(1, 6) for p in product((1, -1), repeat=m)]
SAMPLES = 3000


def _minima(coeffs, powers):
    """Signs of V at the local minima of V = sum c x^a, x > 0."""
    poly = np.zeros(max(powers))
    for c, a in zip(coeffs, powers):
        poly[max(powers) - a] = c * a          # V', highest power first
    roots = sorted(r.real for r in np.roots(poly)
                   if r.real > 0 and abs(r.imag) <= 1e-9 * abs(r))
    if not roots:
        return []
    probes = [roots[0] / 2] + [(u * v) ** 0.5 for u, v in zip(roots, roots[1:])]
    probes.append(roots[-1] * 2)
    slopes = [np.polyval(poly, x) for x in probes]
    found = []
    for x, left, right in zip(roots, slopes, slopes[1:]):
        if left < 0 < right:
            terms = [c * x ** a for c, a in zip(coeffs, powers)]
            value, scale = sum(terms), sum(map(abs, terms))
            found.append("V=0" if abs(value) <= 1e-9 * scale
                         else "V>0" if value > 0 else "V<0")
    return found


@pytest.mark.parametrize("signs", PATTERNS)
def test_random_coefficients_never_beat_the_verdict(signs):
    rng = random.Random(20261223)
    powers = list(range(1, len(signs) + 1))
    for _ in range(SAMPLES):
        coeffs = [s * 10 ** rng.uniform(-3, 3) for s in signs]
        assert set(_minima(coeffs, powers)) <= set(vs.verdict(signs)), coeffs


def _double_root(signs, powers, pivots):
    """Exact coefficients with V(1) = V'(1) = 0 on a + - + of *signs*."""
    i, j, k = pivots
    coeffs = [s * Fraction(1, 10 ** 6) for s in signs]
    coeffs[k] = Fraction(1)
    rest = [t for t in range(len(signs)) if t not in (i, j)]
    total = sum(coeffs[t] for t in rest)
    moment = sum(powers[t] * coeffs[t] for t in rest)
    coeffs[i] = (moment - powers[j] * total) / (powers[j] - powers[i])
    coeffs[j] = -total - coeffs[i]
    return coeffs


def _floats(coeffs):
    return [float(c) for c in coeffs]


@pytest.mark.parametrize("signs", [p for p in PATTERNS if "V>0" in vs.verdict(p)])
def test_each_non_negative_kind_has_an_example(signs):
    powers = list(range(1, len(signs) + 1))
    pivots = next(t for t in combinations(range(len(signs)), 3)
                  if [signs[i] for i in t] == [1, -1, 1])
    coeffs = _double_root(signs, powers, pivots)
    assert all(c * s > 0 for c, s in zip(coeffs, signs))
    assert sum(coeffs) == 0 == sum(a * c for a, c in zip(powers, coeffs))
    assert sum(a * (a - 1) * c for a, c in zip(powers, coeffs)) > 0      # V=0 minimum
    for factor, kind in ((Fraction(1001, 1000), "V>0"), (Fraction(999, 1000), "V<0")):
        moved = list(coeffs)
        moved[pivots[0]] *= factor
        assert kind in _minima(_floats(moved), powers)


@pytest.mark.parametrize("signs", [p for p in PATTERNS if "V<0" in vs.verdict(p)])
def test_negative_kind_has_an_example(signs):
    j, k = next(t for t in combinations(range(len(signs)), 2)
                if [signs[i] for i in t] == [-1, 1])
    coeffs = [s * 1e-6 for s in signs]
    coeffs[j], coeffs[k] = -1.0, 1.0
    assert "V<0" in _minima(coeffs, list(range(1, len(signs) + 1)))


def test_verdict_on_longer_and_minus_first_patterns():
    assert vs.verdict((-1, 1, -1, 1)) == vs.KINDS
    assert vs.verdict((1, -1, 1, -1)) == vs.KINDS
    assert vs.verdict((-1, 1, -1)) == ("V<0",)
    assert vs.verdict((1, 1, -1, -1)) == () == vs.verdict(())


def test_equal_exponents_branch():
    assert vs.pattern([(5, -1), (3, 1), (5, 1)]) == [(1, -1), (1,), (1, 1)]
    assert vs.pattern([(3, 1), (3, 1)]) == [(1,)]


def test_bad_input_raises():
    for call in (lambda: vs.exponent("flux", 3, q=4), lambda: vs.verdict((0,)),
                 lambda: vs.pattern([(3, 0)]), lambda: vs.exponent("torsion", 3)):
        with pytest.raises(ValueError):
            call()


def _allows(n, *terms):
    return vs.verdict(vs.pattern(terms)[0])


def test_freund_rubin_is_anti_de_sitter_only():
    got = _allows(7, (vs.exponent("curvature", 7), -1), (vs.exponent("flux", 7, q=7), 1))
    assert got == ("V<0",)


def test_six_dimensions_with_positive_cosmological_constant():
    got = _allows(2, (vs.exponent("cosmological", 2), 1),
                  (vs.exponent("curvature", 2), -1), (vs.exponent("flux", 2, q=2), 1))
    assert "V=0" in got and "V>0" in got


def test_ricci_flat_with_g4_only_has_no_minimum():
    assert _allows(7, (vs.exponent("flux", 7, q=4), 1)) == ()


def test_scaling_screen_window_is_recovered():
    powers = [-Fraction(vs.exponent(s, 7, q=q), 3) for s, q in
              (("flux", 4), ("casimir", 0), ("flux", 7))]
    assert powers == [-5, -6, -7]
    x, a = sympy.symbols("x a")
    V = x ** 5 * (a - x + x ** 2)
    merge = sympy.discriminant(sympy.cancel(V.diff(x) / x ** 4), x)
    assert sympy.solve(merge, a) == [sympy.Rational(9, 35)]
    zero = sympy.solve([V / x ** 5, sympy.diff(V / x ** 5, x)], [a, x], dict=True)
    assert zero[0][a] == sympy.Rational(1, 4)
    assert screen.minimum_window(5) == (Fraction(1, 4), Fraction(9, 35))
    for value, want in ((0.2, ["V<0"]), (0.253, ["V>0"]), (0.26, [])):
        assert _minima([value, -1.0, 1.0], [5, 6, 7]) == want


def _sugra(apply_s2, table="action"):
    return [r for r in vs.enumerate_actions(apply_s2)[table] if r["action"] == "sugra11"]


def test_counts_and_gravity_spinor_never_reaches_zero():
    tables = vs.enumerate_actions()
    assert (len(tables["action"]), len(tables["declared"])) == (234, 576)
    for row in tables["action"]:
        if row["action"] == "gravity_spinor":
            assert set(row["allows"]) <= {"V<0"}


def test_de_sitter_in_11d_before_and_after_s2():
    def keys(rows):
        return {(r["curvature"], r["casimir"], r["g4"], r["g7"])
                for r in rows if "V>0" in r["allows"]}

    assert keys(_sugra(False)) == {(-1, -1, False, True), (-1, -1, True, True),
                                   (0, -1, True, True), (1, -1, True, True)}
    assert keys(_sugra(True)) == {(-1, -1, False, True)}
