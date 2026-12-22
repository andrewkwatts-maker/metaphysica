"""The scoring runner and its report, on synthetic records only."""
import importlib.util
import json
from pathlib import Path

import pytest

from metaphysica.modelspace import gates, prereg
from metaphysica.modelspace import layout as L
from metaphysica.modelspace.score import ScoreError, score_layouts
from metaphysica.modelspace.score_report import as_json, as_markdown

FLAT = (1, 0, 1, 7, 7, 1, 0, 1)
SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "score_layouts.py"


def _row(k, rank=None):
    return {"kind": "A", "k": k, "label": "A%d" % (k - 1),
            "exceptional": [k - 1 if rank is None else rank, 0, 0, 0],
            "free_normal": True, "crosses_orbits": []}


def _record(cls, rows=None, order=8):
    return {"class": cls, "order": order, "flat_betti": FLAT, "betti": None,
            "strata": [_row(3), _row(2)] if rows is None else rows, "codim7": [],
            "betti_valid": True}


def _fixed():
    return (L.build_l0(), L.build_l1(), L.build_l2())


def _fake_gates(monkeypatch, passes):
    """Every gate FAILs except those named in *passes*: layout id -> gate names."""
    def gate(name):
        def run(layout, record=None):
            status = L.Status.PASS if name in passes.get(layout.id, ()) else L.Status.FAIL
            return L.GateResult(status, reason="synthetic")
        return run

    monkeypatch.setattr(gates, "GATE_FUNCTIONS", {n: gate(n) for n in L.GATES})


def _run(records=None, expected=None, **kwargs):
    records = [_record(1), _record(2)] if records is None else records
    return score_layouts(_fixed(), records, expected or len(records), **kwargs)


def _first_line(result):
    return as_markdown(result).splitlines()[0]


def test_tie_keeps_the_current_default(monkeypatch):
    _fake_gates(monkeypatch, {"L0": ("G1",), "L4:1": ("G3",)})
    result = _run()
    assert result.selection.chosen == "L0" and as_json(result)["winning_margin"] is None
    assert _first_line(result).startswith("Default: L0 stays")


def test_clear_winner_changes_the_default(monkeypatch):
    _fake_gates(monkeypatch, {"L4:2": ("G1", "G3")})
    report = as_json(_run())
    assert report["default"] == "L4:2" and report["winning_margin"] == 2
    assert report["tie_break"] == "sole best score"
    assert "single PASS" not in report["headline"]
    assert {r["id"] for r in report["layouts"]} == {
        "L0", "L1", "L2", "L3:1", "L3:2", "L4:1", "L4:2"}


def test_single_pass_change_is_said_in_the_first_line(monkeypatch):
    _fake_gates(monkeypatch, {"L4:2": ("G3",)})
    line = _first_line(_run())
    assert "L4:2 replaces L0" in line and "single PASS" in line


def test_error_gate_blocks_any_change(monkeypatch):
    _fake_gates(monkeypatch, {"L4:2": ("G1", "G3")})

    def broken(layout, record=None):
        if layout.id == "L4:1":
            raise RuntimeError("boom")
        return L.GateResult(L.Status.FAIL)

    monkeypatch.setitem(gates.GATE_FUNCTIONS, "G5", broken)
    result = _run()
    assert result.selection.chosen == "L0" and "gate error in L4:1" in _first_line(result)


def test_altered_preregistration_is_refused_before_any_gate(monkeypatch):
    calls = []
    monkeypatch.setattr(gates, "run_gates", lambda *a: calls.append(a))
    monkeypatch.setitem(prereg.PINS, "LAYOUT_GATES_1.md", "0" * 64)
    with pytest.raises(prereg.PreregError):
        _run()
    assert not calls


def test_short_and_duplicated_records_are_refused():
    with pytest.raises(ScoreError, match="fewer than the 3"):
        _run(expected=3)
    with pytest.raises(ScoreError, match="duplicate class ids: 1"):
        _run([_record(1), _record("1")])


def test_sensitivity_lists_differences_and_never_alters_the_score():
    records = [_record(1, [_row(3), _row(3, rank=1)]),
               _record(2, [_row(3, rank=1), _row(2), _row(2)])]
    result = _run(records)
    assert [c for c, _, _ in result.sensitivity["folded_su2"]] == ["1"]
    assert [c for c, _, _ in result.sensitivity["ignore_folding"]] == ["1", "2"]
    for cls in ("1", "2"):
        row = result.row("L4:" + cls)
        assert row.statuses["G3"].status is L.Status.FAIL
        assert row.statuses == gates.run_gates(L.build_l4(int(cls), records[int(cls) - 1]),
                                               records[int(cls) - 1])
    assert "does not count" in as_markdown(result)


def test_same_output_for_one_and_two_processes():
    records = [_record(10), _record(2, [_row(5), _row(2)]), _record(3)]
    one, two = _run(records, procs=1), _run(records[::-1], procs=2)
    assert as_json(one) == as_json(two) and as_markdown(one) == as_markdown(two)
    report = as_json(one)
    assert "hypercharge" in report["g3_note"]
    assert all(("looser_G5_does_not_count" in r) != r["id"].startswith("L4:")
               for r in report["layouts"])
    assert not any(g["status"] == "ERROR" for r in report["layouts"]
                   for g in r["gates"].values())


def test_cli_writes_both_reports(tmp_path):
    spec = importlib.util.spec_from_file_location("score_cli", SCRIPT)
    cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cli)
    source = tmp_path / "records.jsonl"
    source.write_text(json.dumps(_record(1)) + "\n", encoding="utf-8")
    out, md = tmp_path / "s.json", tmp_path / "s.md"
    cli.main([str(source), "--expected", "1", "--json", str(out), "--md", str(md)])
    head = json.loads(out.read_text(encoding="utf-8"))["headline"]
    assert md.read_text(encoding="utf-8").splitlines()[0] == head
