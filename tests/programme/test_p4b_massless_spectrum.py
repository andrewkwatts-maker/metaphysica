"""P4b-08: the massless 4D spectrum of the 13D action is counted on Y_7 x K_2."""

from dataclasses import replace
from fractions import Fraction

import pytest

from metaphysica.actions.model import Field
from metaphysica.actions.zero_modes import chiral_index
from metaphysica.simulations.core import variants
from metaphysica.simulations.PM.gauge import master_ladder as ML
from metaphysica.simulations.PM.gauge import master_ladder_steps as S
from metaphysica.simulations.PM.gauge import master_ladder_zero as Z


def _betti(b2=12, b3=43):
    return {0: 1, 1: 0, 2: b2, 3: b3}


def _count(b2=12, b3=43, extra=()):
    a13 = S.action_13("mostly_plus")
    return Z.massless_spectrum(replace(a13, fields=a13.fields + extra), _betti(b2, b3),
                               "flat_t2")


@pytest.mark.parametrize("b3, scalars", [(43, 46), (31, 34)])
def test_scalars_follow_b3(b3, scalars):
    assert _count(b3=b3)["scalar"] == scalars


@pytest.mark.parametrize("b2", [12, 4])
def test_the_13d_action_has_no_vector_from_b2(b2):
    got = _count(b2=b2)
    assert got == {"metric": 1, "vector": 2, "scalar": 46, "spinor": 2}
    assert chiral_index(7, "G2") == 0


def test_control_a_form_field_makes_b2_give_vectors():
    form = (Field("C", "form:3", 1, Fraction(3)),)
    assert _count(b2=12, extra=form)["vector"] - _count(b2=4, extra=form)["vector"] == 8


@pytest.mark.parametrize("option", ["s2", "undeclared"])
def test_non_flat_k2_returns_no_torus_counts(option):
    with pytest.raises(ValueError, match="not evaluated"):
        Z.massless_spectrum(S.action_13("mostly_plus"), _betti(), option)
    with variants.forced({"residual_space": option}):
        ladder = ML.build_ladder(ML.resolve_options()).report()
    checks = {c["id"]: c for c in ladder["steps"][-1]["checks"]}
    assert not checks["zero_modes:not_evaluated"]["holds"]
    assert option in checks["zero_modes:not_evaluated"]["detail"]
    assert not {"zero_modes:scalar", "zero_modes:vector"} & set(checks)


def test_ladder_reports_the_disagreement_with_the_declared_4d_fields():
    with variants.forced({"residual_space": "flat_t2"}):
        steps = ML.build_ladder(ML.resolve_options()).report()["steps"]
    checks = {c["id"]: c for c in steps[-1]["checks"]}
    assert checks["zero_modes:G"]["holds"]
    assert "expected 8 components, child has 4" in checks["zero_modes:Psi"]["detail"]
    assert "expected 46 components, child has None" in checks["zero_modes:scalar"]["detail"]
    assert "expected 2 components, child has None" in checks["zero_modes:vector"]["detail"]
    assert "give 0 vectors" in checks["nonabelian_gauge_source"]["detail"]
