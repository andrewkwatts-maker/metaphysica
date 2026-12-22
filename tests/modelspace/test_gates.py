"""G1 and G2 on synthetic layouts: each check with a passing and a failing control."""
from dataclasses import replace

import pytest

from metaphysica.actions.model import Action, Coefficient, Field, Term
from metaphysica.modelspace import layout as L
from metaphysica.modelspace import reduction
from metaphysica.modelspace.gate_background import G1, internal_factor
from metaphysica.modelspace.gate_gravity import (G2, MASS_INPUT, cassini_excluded, is_ghost)

TORUS = L.Piece("T^1", "flat_torus", 1)


def _term(tid, factors, sign=1, is_open=False):
    source = "OPEN" if is_open else "DECLARED"
    return Term(tid, Coefficient("k_" + tid, 0, source, None if is_open else "test"),
                factors, sign=sign, open=is_open)


def _action(signature=(4, 1), extra=(), gravity=1):
    fields = (Field("g", "metric", 1, 0), Field("phi", "scalar", 1, 0))
    return Action("syn", sum(signature), signature, fields,
                  (_term("R", ("R",), gravity),) + tuple(extra))


def _layout(action=None, piece=TORUS, inputs=(), **changes):
    bulk = (3 + piece.dim, 1)
    base = L.Layout("L1", bulk, (bulk,), (piece,), ("metric", "scalar"), "none", None, 1,
                    inputs, actions=(action or _action(bulk),))
    return replace(base, **changes)


def _split():
    t9 = L.Piece("T^9", "flat_torus", 9)
    return L.Layout("L0", (24, 2), ((12, 1), (12, 1)), (t9,), ("metric",), "none", None, 1,
                    (L.TIME_REMOVAL,), actions=(_action((24, 2)), _action((12, 1))))


def test_g1_passes_on_a_flat_torus():
    got = G1(_layout())
    assert got.status is L.Status.PASS and got.reason


def test_g1_fails_on_a_curved_internal_space():
    got = G1(_layout(piece=L.Piece("s2", "surface", 2)))
    assert got.status is L.Status.FAIL and "vacuum_ricci_flat" in got.reason


def test_g1_fails_when_a_potential_spoils_the_vacuum():
    got = G1(_layout(_action(extra=(_term("V", ("phi",), -1),))))
    assert got.status is L.Status.FAIL


def test_g1_open_term_is_not_evaluable_and_fail_beats_it():
    open_term = _term("X", (), is_open=True)
    got = G1(_layout(_action(extra=(open_term,))))
    assert (got.status, got.cause) == (L.Status.NOT_EVALUABLE, L.Cause.PHYSICS)
    both = G1(_layout(_action(extra=(open_term, _term("V", ("phi",), -1)))))
    assert both.status is L.Status.FAIL and both.cause is None


def test_g1_fails_on_an_assumed_second_time():
    got = G1(_split())
    assert got.status is L.Status.FAIL and "second time" in got.reason


def test_g1_reduced_action_must_hold_the_zero_modes():
    def four_d(scalars):
        fields = (Field("g", "metric", 1, 0), Field("v", "vector", 1, 1),
                  Field("s", "scalar", 1, 1, copies=scalars))
        return Action("four", 4, (3, 1), fields, (_term("R", ("R",)),))

    assert G1(_layout(reduced_action=four_d(2))).status is L.Status.PASS
    assert G1(_layout(reduced_action=four_d(1))).status is L.Status.FAIL


def test_g1_without_an_action_is_missing_code():
    got = G1(_layout(actions=()))
    assert (got.status, got.cause) == (L.Status.NOT_EVALUABLE, L.Cause.MISSING_CODE)


def test_cassini_rule():
    assert not cassini_excluded(2.1e-5) and not cassini_excluded(-2.4e-5)
    assert cassini_excluded(-2.6e-5) and cassini_excluded(6.8e-5) and cassini_excluded(-0.9)


@pytest.mark.parametrize("sign,ghost", [(-1, False), (1, True)])
def test_ghost_sign(sign, ghost):
    term = _term("kin", ("phi", "phi", "d", "d"), sign)
    action = _action(extra=(term,))
    assert is_ghost(action, term) is ghost
    got = G2(_layout(action, inputs=(MASS_INPUT,)))
    assert got.status is (L.Status.FAIL if ghost else L.Status.HOLDS_BY_INPUT)


def test_g2_einstein_sign():
    good = G2(_layout(inputs=(MASS_INPUT,)))
    bad = G2(_layout(_action(gravity=-1), inputs=(MASS_INPUT,)))
    assert good.status is L.Status.HOLDS_BY_INPUT and good.reason
    assert bad.status is L.Status.FAIL and "wrong sign" in bad.reason


def test_g2_massless_volume_modulus_fails_unless_a_mass_is_declared():
    got = G2(_layout(piece=L.Piece("T^2", "flat_torus", 2)))
    assert got.status is L.Status.FAIL and "gamma = 1/3" in got.reason


def test_g2_assumed_second_time_blocks_a_declared_mass():
    got = G2(replace(_split(), declared_inputs=(L.TIME_REMOVAL, MASS_INPUT)))
    assert (got.status, got.cause) == (L.Status.NOT_EVALUABLE, L.Cause.PHYSICS)


def test_g2_constant_term_is_missing_code():
    got = G2(_layout(_action(extra=(_term("Lambda", (), -1),)), inputs=(MASS_INPUT,)))
    assert (got.status, got.cause) == (L.Status.NOT_EVALUABLE, L.Cause.MISSING_CODE)


def test_joyce_theorem_is_accepted_only_for_the_space_it_checked():
    y7 = L.build_l2().internal[0]
    assert not isinstance(internal_factor(y7), str)
    other = replace(y7, betti=((2, 0), (3, 1)))
    assert "checked for seed" in internal_factor(other)


def _l4(betti=(1, 0, 0, 7, 7, 0, 0, 1)):
    record = {"class": 1, "order": 8, "flat_betti": list(betti)}
    return L.build_l4(1, record), record


def test_g1_unbuilt_loci_fields_are_missing_code():
    got = G1(*_l4())
    assert (got.status, got.cause) == (L.Status.NOT_EVALUABLE, L.Cause.MISSING_CODE)
    assert "singular loci" in got.reason and "gravitino" not in got.reason


def test_g1_unbuilt_gravitino_is_missing_code(monkeypatch):
    assert G1(L.build_l2()).status is L.Status.PASS
    monkeypatch.setattr(reduction, "_has_g2_structure", lambda pieces: False)
    got = G1(L.build_l2())
    assert (got.status, got.cause) == (L.Status.NOT_EVALUABLE, L.Cause.MISSING_CODE)
    assert reduction.GRAVITINO_GAP in got.reason


def test_g1_fail_beats_an_unbuilt_part(monkeypatch):
    monkeypatch.setattr(reduction, "_has_g2_structure", lambda pieces: False)
    layout, record = _l4()
    spoiled = replace(layout.actions[0],
                      terms=layout.actions[0].terms + (_term("V", (), -1),))
    assert G1(replace(layout, actions=(spoiled,)), record).status is L.Status.FAIL


def test_g2_unbuilt_loci_fields_are_missing_code_even_with_a_declared_mass():
    layout, record = _l4()
    result = G2(replace(layout, declared_inputs=(MASS_INPUT,)), record)
    assert (result.status, result.cause) == (L.Status.NOT_EVALUABLE, L.Cause.MISSING_CODE)
    assert "singular loci" in result.reason
