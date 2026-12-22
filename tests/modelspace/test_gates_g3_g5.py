"""G3, G4, G5 and the runner on small synthetic records and parameter sets."""
import json
from dataclasses import replace

import pytest

from metaphysica.modelspace import layout as L
from metaphysica.modelspace import gates
from metaphysica.modelspace.gate_gauge import G3, embeds_su3_su2
from metaphysica.modelspace.gate_matter import G4
from metaphysica.modelspace.gate_prediction import G5, chain_problem, looser_G5

FLAT = (1, 0, 0, 7, 7, 0, 0, 1)


def _row(k, rank=None, kind="A"):
    return {"kind": kind, "k": k, "label": "%s%d" % (kind, k),
            "exceptional": [k - 1 if rank is None else rank, 0, 0, 0],
            "free_normal": True, "crosses_orbits": []}


def _record(rows, codim7=(), valid=True):
    return {"class": 1, "order": 8, "flat_betti": FLAT, "betti": None,
            "strata": list(rows), "codim7": list(codim7), "betti_valid": valid}


def _l4(record):
    return L.build_l4(1, record)


def _g3(rows, **kwargs):
    record = _record(rows, **kwargs)
    return G3(_l4(record), record)


def test_g3_passes_with_two_orbits_and_b2():
    got = _g3([_row(3), _row(2), _row(2)])
    assert got.status is L.Status.PASS and "hypercharge" in got.reason


def test_g3_passes_with_third_orbit_when_b2_formula_does_not_apply():
    assert _g3([_row(3), _row(2), _row(2)], valid=False).status is L.Status.PASS
    assert _g3([_row(3), _row(2)], valid=False).status is L.Status.FAIL


def test_g3_folded_su3_does_not_supply_su3():
    got = _g3([_row(3, rank=1), _row(2), _row(2)])
    assert got.status is L.Status.FAIL and "folded" in got.reason


def test_g3_one_orbit_is_not_used_twice():
    assert _g3([_row(3)], valid=False).status is L.Status.FAIL
    assert _g3([_row(4)]).status is L.Status.FAIL


def test_g3_single_su5_uses_a_checked_embedding():
    assert embeds_su3_su2(5) and not embeds_su3_su2(4)
    got = _g3([_row(5), _row(2)])
    assert got.status is L.Status.PASS


def test_g3_non_a_stratum_blocks():
    got = _g3([_row(3), _row(2), _row(4, kind="ADE-noncyclic")])
    assert (got.status, got.cause) == (L.Status.NOT_EVALUABLE, L.Cause.PHYSICS)


def test_g3_l3_is_not_evaluable_and_smooth_fails():
    record = _record([_row(3), _row(2), _row(2)])
    got = G3(L.build_l3(1, record), record)
    assert (got.status, got.cause) == (L.Status.NOT_EVALUABLE, L.Cause.PHYSICS)
    for build in (L.build_l0, L.build_l1, L.build_l2):
        assert G3(build()).status is L.Status.FAIL


def test_g4_fails_without_points_and_blocks_on_unclassified_points():
    empty = _record([_row(3)])
    assert G4(_l4(empty), empty).status is L.Status.FAIL
    assert G4(L.build_l2()).status is L.Status.FAIL
    pointed = _record([_row(3)], [{"orbit_size": 4, "stabiliser_order": 8}])
    got = G4(_l4(pointed), pointed)
    assert got.status is L.Status.NOT_EVALUABLE and "stabiliser order 8" in got.reason


def _entry(value=2.0, status="DERIVED", chain=(), **extra):
    base = {"value": value, "status": status, "derivation_chain": list(chain),
            "metadata": {}}
    base.update(extra)
    return base


def _good(**changes):
    base = _entry(chain=("a",), sm_gr_reference={"value": 1.0, "status": "DERIVED"},
                  experimental_source="planned run", experimental_uncertainty=0.1,
                  experimental_value=1.0, falsification_threshold=1.5)
    base.update(changes)
    return base


def _file(tmp_path, q, **others):
    params = {"q": q, "a": _entry(chain=("b",)), "b": _entry()}
    params.update(others)
    path = tmp_path / "parameters.json"
    path.write_text(json.dumps({"parameters": params}), encoding="utf-8")
    return path


def test_g5_passes_and_prints_the_exclusion(tmp_path):
    got = G5(L.build_l0(), parameters=_file(tmp_path, _good()))
    assert got.status is L.Status.PASS and "excludes" in got.reason


@pytest.mark.parametrize("q, others", [
    (_good(), {"b": _entry(status="FITTED")}),
    (_good(), {"b": _entry(status=None)}),
    (_good(), {"b": _entry(chain=("a",))}),
    (_good(sm_gr_reference={"value": 1.0, "status": "MEASURED"}), {}),
    (_good(sm_gr_reference=None), {}),
    (_good(value=1.1), {}),
    (_good(falsification_threshold=None), {}),
])
def test_g5_rejects(tmp_path, q, others):
    got = G5(L.build_l0(), parameters=_file(tmp_path, q, **others))
    assert got.status is L.Status.FAIL


def test_g5_names_the_deep_barred_step(tmp_path):
    path = _file(tmp_path, _good(), b=_entry(status="ANSATZ"))
    params = json.loads(path.read_text(encoding="utf-8"))["parameters"]
    assert chain_problem("q", params) == "b: status ANSATZ"


def test_g5_one_time_layouts_read_only_internal_space_quantities(tmp_path):
    assert G5(L.build_l2(), parameters=_file(tmp_path, _good())).status is L.Status.FAIL
    path = _file(tmp_path, _good(metadata={"internal_space_only": True}))
    assert G5(L.build_l2(), parameters=path).status is L.Status.PASS


def test_g5_not_evaluable_without_file_or_build(tmp_path):
    missing = G5(L.build_l0(), parameters=tmp_path / "none.json")
    record = _record([_row(3)])
    unbuilt = G5(_l4(record), record)
    for got in (missing, unbuilt):
        assert (got.status, got.cause) == (L.Status.NOT_EVALUABLE, L.Cause.MISSING_CODE)


def test_looser_reading_is_separate_from_the_status(tmp_path):
    path = _file(tmp_path, _entry())
    assert G5(L.build_l2(), parameters=path).status is L.Status.FAIL
    assert "gamma = 1/8" in looser_G5(L.build_l2(), parameters=path)


def test_run_gates_gives_all_five_and_turns_an_exception_into_error():
    record = _record([_row(3), _row(2), _row(2)])
    layout = _l4(record)
    assert set(gates.run_gates(layout, record)) == set(L.GATES)
    other = gates.run_gates(replace(layout), dict(record, **{"class": 2}))
    assert all(r.status is L.Status.ERROR for r in other.values())
