"""T12: a sweep fingerprint directory becomes publish records; rank agrees."""
import json

import pytest

from metaphysica.testground.constraints import Excludes
from metaphysica.testground.rank import load_entries
from metaphysica.testground.results.path_ids import SweepContext, context_for
from metaphysica.testground.results.publish import enumerate_runs
from metaphysica.testground.theory import RunReading, ScoredRow
from tests.testground import test_2c_support as tiny

_WHY = dict(rationale="t", source="t")
CONSTRAINTS = [Excludes("mode", "b", "seed", "low", **_WHY)]


def _context():
    return context_for("tiny", tiny.forks(), CONSTRAINTS)


def _finish(fp, name, selection, status="COMPLETED", codes=(0,), stderr=""):
    root = fp / name
    root.mkdir(parents=True)
    (root / "configuration.json").write_text(
        json.dumps({"selection": selection}), encoding="utf-8")
    (root / "run_log.json").write_text(json.dumps(
        {"status": status, "reason": "why " + name, "wall_s": 12.5,
         "stages": [{"exit_code": c, "stderr_tail": stderr} for c in codes]}),
        encoding="utf-8")


def test_records_map_exit_secs_reason_and_ids(tmp_path):
    _finish(tmp_path, "d0", {})
    _finish(tmp_path, "d1", {"mode": "c"}, "COMPLETED_WITH_FAILURES", (0, 3, 4))
    _finish(tmp_path, "d2", {"mode": "b", "seed": "high"}, "NOT_RUNNABLE",
            (1,), "x\nValueError: boom\n")
    (tmp_path / "unfinished").mkdir()
    recs = {r["path"]: r for r in enumerate_runs(tmp_path, _context())}
    assert sorted(recs) == ["main", "mode--b", "mode--c"]
    c = recs["mode--c"]
    assert (c["exit"], c["secs"], c["reason"]) == (3, 12.5, "why d1")
    assert (c["fork"], c["option"], c["repair"]) == ("mode", "c", {})
    b = recs["mode--b"]                       # a repaired single keeps its id
    assert b["departures"] == {"mode": "b", "seed": "high"}
    assert b["repair"] == {"seed": "high"} and b["error"] == "ValueError: boom"
    assert recs["main"]["exit"] == 0 and recs["main"]["selection_id"] == "active"


def test_two_runs_of_one_path_fail(tmp_path):
    _finish(tmp_path, "a", {"mode": "c"})
    _finish(tmp_path, "b", {"mode": "c"})
    with pytest.raises(ValueError, match="two runs for path mode--c"):
        enumerate_runs(tmp_path, _context())


class _Ranking:
    def read(self, root, selection):
        return RunReading()


class _Anchors:
    def scored_rows(self, root):
        return [ScoredRow("m_h", "PASS", 0.5), ScoredRow("1", "PASS", 1.0),
                ScoredRow("skipped", "PASS", None)]


def test_rank_and_publish_give_the_same_ids_and_rank_carries_row_ids(tmp_path):
    theory = tiny.make_theory()
    object.__setattr__(theory, "ranking", _Ranking())
    object.__setattr__(theory, "anchors", _Anchors())
    _finish(tmp_path, "d0", {})
    _finish(tmp_path, "d1", {"seed": "high", "mode": "c"})
    _finish(tmp_path, "d2", {"mode": "c"})
    context = SweepContext(tiny.forks())
    entries = load_entries(theory, tmp_path)
    assert sorted(e.path_id for e in entries) == \
        sorted(r["path"] for r in enumerate_runs(tmp_path, context))
    assert entries[0].row_ids == ("m_h",) and entries[0].rows_unkeyed == 1
