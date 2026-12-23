"""The volume-modulus scaling screen: powers, window, verdicts, spin count."""
from fractions import Fraction

import numpy as np
import pytest

from metaphysica.modelspace.flux_relaxation import relax
from metaphysica.simulations.PM.geometry import moduli_scaling_screen as ms
from metaphysica.simulations.PM.geometry.joyce_resolution import (
    representative_point,
)


@pytest.mark.parametrize("p, lam", [(8, -5), (11, -6), (14, -7), (2, -3)])
def test_einstein_frame_powers(p, lam):
    assert ms.einstein_frame_power(p) == (-7 - p, Fraction(lam))


@pytest.mark.parametrize("n, high", [(5, Fraction(9, 35)), (6, Fraction(49, 192))])
def test_minimum_window(n, high):
    assert ms.minimum_window(n) == (Fraction(1, 4), high)


@pytest.mark.parametrize("n", [0, -1, 2.5])
def test_window_rejects_a_bad_power(n):
    with pytest.raises(ValueError):
        ms.minimum_window(n)


def _scan(a, b, c, n):
    """Verdict read off a grid: a fall followed by a rise is a minimum."""
    x = np.linspace(1e-3, 3.0, 300001)
    v = x ** n * (a - b * x + c * x ** 2)
    step = np.diff(v)
    found = np.nonzero((step[:-1] < 0) & (step[1:] > 0))[0]
    if not len(found):
        return "no_minimum"
    return "de_sitter_minimum" if v[found[0] + 1] > 0 else "ads_minimum"


@pytest.mark.parametrize("n", [5, 6])
@pytest.mark.parametrize("ratio", [0.05, 0.2, 0.249, 0.251, 0.253, 0.255,
                                   0.2565, 0.26, 0.4])
def test_classify_agrees_with_a_root_scan(n, ratio):
    for b, c in ((1.0, 1.0), (2.0, 3.0)):
        a = ratio * b * b / c
        assert ms.classify(a, b, c, n) == _scan(a, b, c, n)


def test_window_ends():
    assert ms.classify(1, 2, 1, 5) == "minkowski_minimum"
    assert ms.classify(9, 35, 35, 5) == "no_minimum"


@pytest.mark.parametrize("coeffs", [(1, 0, 1), (0, 0, 1), (1, 0, 0), (0, 0, 0),
                                    (1, 1, 0), (0, 1, 0)])
def test_no_minimum_without_both_b_and_c(coeffs):
    assert ms.classify(*coeffs, 5) == "no_minimum"


def test_zero_a_gives_a_negative_minimum():
    assert ms.classify(0, 1, 1, 5) == _scan(0.0, 1.0, 1.0, 5) == "ads_minimum"


@pytest.mark.parametrize("coeffs", [(-1, 1, 1), (1, -1, 1), (1, 1, -1),
                                    (float("nan"), 1, 1), (1, float("inf"), 1)])
def test_classify_rejects_bad_coefficients(coeffs):
    with pytest.raises(ValueError):
        ms.classify(*coeffs, 5)


def test_adopted_point_has_no_minimum():
    assert ms.spin_structure_count() == 1
    report = ms.screen_report()
    assert report["spin_structure_count"] == 1
    assert report["leading_casimir_allowed"] is False
    assert report["verdict"] == "no_minimum"
    for phrase in ("11D", "26D", "fixed shape", "leading order", "flux-induced",
                   "membrane instantons"):
        assert phrase in report["scope"]


def test_member_with_infinite_pi1_has_more_spin_structures():
    """Two singular involutions: H_1 = (Z/2)^2, so four spin structures."""
    point = representative_point(2)
    assert ms.spin_structure_count(point) == 4
    report = ms.screen_report(point)
    assert report["leading_casimir_allowed"] is True
    assert report["verdict"] == "no_de_sitter_minimum"


@pytest.mark.parametrize("n7, n4", [(3, [0, 0]), (3, [1, 0]), (0, [2, 1]), (5, [2, 3])])
def test_axions_keep_y7_out_of_the_de_sitter_window(n7, n4):
    """Whatever the fluxes, A or C vanishes; free A, B, C (the control) do reach it."""
    _, effective = relax(n7, n4, [[0, 1], [1, 0]])
    a, c = sum(v * v for v in n4), effective ** 2
    assert a == 0 or c == 0
    for b in (Fraction(1, 10), 1, 10):
        assert ms.classify(a, b, c, 5) in ("ads_minimum", "no_minimum")
    assert ms.classify(Fraction(51, 200), 1, 1, 5) == "de_sitter_minimum"
