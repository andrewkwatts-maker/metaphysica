"""eml_mul, eml_div and eml_inv keep the sign of a negative operand.

The library's ops.mul/div/inv compute exp(ln|a| +- ln|b|), which drops it.
"""
from __future__ import annotations

import pytest

pytest.importorskip("eml_math")
pytest.importorskip("eml_spectral")

from metaphysica.simulations.core.eml_integration import (  # noqa: E402
    eml_compute, eml_div, eml_inv, eml_mul, eml_scalar, eml_sub)

PAIRS = [(3.0, 4.0), (-3.0, 4.0), (3.0, -4.0), (-3.0, -4.0)]


@pytest.mark.parametrize("a, b", PAIRS)
def test_product_and_quotient_match_float_arithmetic(a, b):
    assert eml_compute(eml_mul(a, b)) == pytest.approx(a * b)
    assert eml_compute(eml_div(a, b)) == pytest.approx(a / b)


@pytest.mark.parametrize("x", [4.0, -4.0])
def test_inverse_matches_float_arithmetic(x):
    assert eml_compute(eml_inv(x)) == pytest.approx(1.0 / x)


def test_negative_difference_keeps_its_sign_when_divided():
    """The hubble_tension case: (r_s_ede - r_s_lcdm) / r_s_lcdm with r_s_ede smaller."""
    ratio = eml_div(eml_sub(eml_scalar(143.0), eml_scalar(144.0)), eml_scalar(144.0))
    assert eml_compute(ratio) == pytest.approx(-1.0 / 144.0)
