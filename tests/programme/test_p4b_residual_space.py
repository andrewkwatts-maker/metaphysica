"""P4b-01: the residual surface K_2 is a fork, flat torus in force."""

from __future__ import annotations

import pytest

from metaphysica.simulations.core import variants
from metaphysica.simulations.PM.gauge import master_ladder as ML


def test_flat_torus_is_in_force():
    assert variants.resolve("residual_space") == "flat_t2"
    assert ML.ruled_choices()["residual_space"] == "flat_t2"


@pytest.mark.parametrize("option", ["s2", "undeclared"])
def test_the_other_options_stay_selectable(option):
    with variants.forced({"residual_space": option}):
        assert variants.resolve("residual_space") == option
        assert ML.ruled_choices()["residual_space"] == option


def test_an_unknown_option_raises():
    with pytest.raises(ValueError):
        variants.resolve("residual_space", "k3")
