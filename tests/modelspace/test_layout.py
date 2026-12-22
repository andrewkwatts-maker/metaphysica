"""Layout construction and its checks. Records are synthetic; nothing is scored."""
import dataclasses

import pytest

from metaphysica.modelspace import layout as L

RECORD = {"class": 7, "order": 24, "flat_betti": [1, 0, 0, 7, 7, 0, 0, 1],
          "betti": None, "error": None}


def test_builders_match_the_gates_table():
    l0, l1, l2 = L.build_l0(), L.build_l1(), L.build_l2()
    assert (l0.bulk, l0.split) == ((24, 2), ((12, 1), (12, 1)))
    assert (l1.bulk, l1.split) == ((12, 1), ((12, 1),))
    assert (l2.bulk, l2.split) == ((10, 1), ((10, 1),))
    assert dict(l0.internal[0].betti) == {2: 12, 3: 43}
    assert l0.gamma_order == l1.gamma_order == l2.gamma_order == 8
    assert [x.reduced_action for x in (l0, l1, l2)] == [None, None, None]
    assert l0.declared_inputs == (L.TIME_REMOVAL,)
    assert l1.declared_inputs == l2.declared_inputs == ()
    assert set(l2.fields) == {"metric", "form:3", "spinor"}


def test_orbifold_builders_read_the_record():
    l3, l4 = L.build_l3(7, RECORD), L.build_l4("7", RECORD)
    assert (l3.id, l4.id, l3.class_id) == ("L3:7", "L4:7", "7")
    assert l3.gamma_order == l4.gamma_order == 24
    assert dict(l4.internal[0].betti)[3] == 7
    assert l3.declared_inputs == (L.TIME_REMOVAL,) and l4.declared_inputs == ()
    assert l3.gauge_source == "singular_loci"


def test_error_record_builds_without_betti():
    got = L.build_l4(3, {"class": 3, "order": 6, "error": "refused"})
    assert got.internal[0].betti is None


@pytest.mark.parametrize("class_id, record", [
    (8, RECORD),                                   # another class's record
    (7, {"class": 7}),                             # no order
    (7, {"class": 7, "order": 24}),                # no flat_betti and no error
])
def test_bad_records_refused(class_id, record):
    with pytest.raises(L.LayoutError):
        L.build_l3(class_id, record)


@pytest.mark.parametrize("change", [
    {"bulk": (24, 3)},                             # shadows do not sum to the bulk
    {"split": ((24, 2),)},                         # a shadow with two times
    {"split": ((13, 1), (11, 1))},                 # not 4 + internal
    {"internal": ()},
    {"gauge_source": "bulk"},
    {"class_id": "1"},
    {"id": "L9"},
    {"id": "L3:1"},
    {"gamma_order": 0},
    {"fields": ()},
    {"declared_inputs": ("a", "a")},
    {"reduced_action": "A4"},
])
def test_malformed_layouts_refused(change):
    good = L.build_l0()
    with pytest.raises(L.LayoutError):
        dataclasses.replace(good, **change)


def test_cause_goes_with_not_evaluable_only():
    L.GateResult(L.Status.NOT_EVALUABLE, L.Cause.PHYSICS)
    with pytest.raises(L.LayoutError):
        L.GateResult(L.Status.NOT_EVALUABLE)
    with pytest.raises(L.LayoutError):
        L.GateResult(L.Status.PASS, L.Cause.MISSING_CODE)
