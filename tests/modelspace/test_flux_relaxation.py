"""S2: the axion shift screens the seven-form flux iff the free class of G4 is non-zero."""
import random
from fractions import Fraction
from itertools import product

import pytest

from metaphysica.modelspace.flux_relaxation import effective_flux, relax


def _unimodular(b, rng):
    """Random integer matrix of determinant +-1 from row operations."""
    m = [[int(i == j) for j in range(b)] for i in range(b)]
    for _ in range(4 * b):
        i, j = rng.randrange(b), rng.randrange(b)
        if i != j:
            f = rng.randint(-3, 3)
            m[i] = [u + f * v for u, v in zip(m[i], m[j])]
    rng.shuffle(m)
    return m


@pytest.mark.parametrize("kappa", [Fraction(1, 2), Fraction(1), Fraction(-7, 3)])
def test_screened_iff_g4_class_is_non_zero(kappa):
    rng = random.Random(7)
    for b in (1, 2, 3, 5):
        pairing = _unimodular(b, rng)
        for _ in range(40):
            n4 = [rng.randint(-2, 2) for _ in range(b)]
            n7 = Fraction(rng.choice([-5, -1, 1, 4]), rng.choice([1, 3]))
            shift, left = relax(n7, n4, pairing, kappa)
            assert left == (0 if any(n4) else n7)
            assert effective_flux(n7, n4, pairing, shift, kappa) == left


def test_zero_class_is_unmoved_by_any_shift():
    for shift in product((Fraction(-9, 2), Fraction(0), Fraction(11, 7)), repeat=2):
        assert effective_flux(3, [0, 0], [[0, 1], [1, 0]], list(shift)) == 3


def test_every_single_period_is_enough_and_b_zero_screens_nothing():
    for i in range(3):
        n4 = [int(j == i) for j in range(3)]
        assert relax(1, n4, [[1, 0, 0], [0, 1, 0], [0, 0, 1]])[1] == 0
    assert relax(2, [], [])[1] == 2


def test_bad_input_raises():
    with pytest.raises(ValueError):
        relax(1, [1], [[2]])              # not unimodular
    with pytest.raises(ValueError):
        relax(1, [1, 0], [[1]])
    with pytest.raises(TypeError):
        relax(1, [Fraction(1, 2)], [[1]])
    with pytest.raises(ValueError):
        relax(1, [1], [[1]], kappa=Fraction(0))
