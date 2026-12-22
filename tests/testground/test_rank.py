"""`testground rank`: lexicographic order, tie-break, reasonable, missing (toy theory).

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import dataclasses
import json
from types import SimpleNamespace

import pytest

from metaphysica.testground import cli
from metaphysica.testground.rank import (REASONABLE_DELTA_CHI2, RankEntry,
                                         load_entries, rank_entries,
                                         validate_ranking)
from metaphysica.testground.rank_compare import changes_between, nogo_paths
from metaphysica.testground.switches.model import (ACTIVE, CONSIDERED,
                                                  DISABLED, Fork,
                                                  VariantOption)
from metaphysica.testground.theory import RunReading, ScoredRow
from metaphysica.theories.toy import THEORY, model


def _e(pid, **kw):
    base = dict(consistent=True, ladder_failed=0, ladder_total=2,
                gates_failed=0, gates_applicable=2, chi2=1.0, dof=2)
    base.update(kw)
    return RankEntry(pid, {} if pid == "sel" else {"f": pid}, RunReading(**base))


def _ids(doc):
    return [r["path_id"] for r in doc["rows"]]


def test_tiers_are_lexicographic_not_summed():
    entries = [_e("sel", chi2=50.0),
               _e("fits_best_but_inconsistent", consistent=False, chi2=0.0),
               _e("ladder_fail", ladder_failed=1, chi2=0.0),
               _e("gate_fail", gates_failed=1, chi2=0.0),
               _e("clean", chi2=9.0)]
    doc = rank_entries(entries, "sel")
    assert _ids(doc) == ["clean", "sel", "gate_fail", "ladder_fail",
                         "fits_best_but_inconsistent"]
    assert [r["rank"] for r in doc["rows"]] == [1, 2, 3, 4, 5]


def test_chi2_breaks_a_tie_and_equal_keys_share_a_rank():
    doc = rank_entries([_e("sel", chi2=3.0), _e("lower", chi2=2.0),
                        _e("same", chi2=3.0)], "sel")
    assert _ids(doc)[0] == "lower"
    ranks = {r["path_id"]: r["rank"] for r in doc["rows"]}
    assert ranks == {"lower": 1, "same": 2, "sel": 2}


def test_reasonable_needs_consistency_ladder_and_delta_chi2():
    far = 1.0 + REASONABLE_DELTA_CHI2 + 0.5
    doc = rank_entries([_e("sel", ladder_failed=1), _e("ok"),
                        _e("edge", chi2=1.0 + REASONABLE_DELTA_CHI2),
                        _e("too_far", chi2=far),
                        _e("worse_ladder", ladder_failed=2),
                        _e("inconsistent", consistent=False)], "sel")
    flags = {r["path_id"]: r["reasonable"] for r in doc["rows"]}
    assert flags == {"sel": True, "ok": True, "edge": True, "too_far": False,
                     "worse_ladder": False, "inconsistent": False}
    assert {r["path_id"]: r["delta_chi2"] for r in doc["rows"]}["ok"] == 0.0


def test_missing_input_sorts_last_and_is_never_filled_in():
    gap = RankEntry("gap", {"f": "gap"}, RunReading(
        consistent=True, ladder_failed=0, gates_failed=None, chi2=None,
        missing=("validation_report.json", "parameters.json")))
    doc = rank_entries([_e("sel", gates_failed=5, chi2=99.0), gap], "sel")
    row = next(r for r in doc["rows"] if r["path_id"] == "gap")
    assert _ids(doc) == ["sel", "gap"]
    assert row["chi2"] is None and row["gates_failed"] is None
    assert row["delta_chi2"] is None and row["reasonable"] is False
    assert row["missing"] == ["parameters.json", "validation_report.json"]


def test_unknown_consistency_is_not_claimed_either_way():
    doc = rank_entries([_e("sel"), _e("unknown", consistent=None)], "sel")
    row = next(r for r in doc["rows"] if r["path_id"] == "unknown")
    assert row["consistent"] is None and row["reasonable"] is False


def test_selected_must_be_a_finished_run():
    with pytest.raises(ValueError):
        rank_entries([_e("a")], "sel")


def test_validate_flags_a_broken_document():
    doc = rank_entries([_e("sel")], "sel")
    assert validate_ranking(doc) == []
    del doc["rows"][0]["chi2"]
    doc["searched"] = 7
    assert len(validate_ranking(doc)) == 2


def _finish(base, name, selection):
    root = base / name
    root.mkdir(parents=True)
    model.write_artifact(root, {**THEORY.selections.active().mapping, **selection})
    (root / "configuration.json").write_text(json.dumps(
        {"selection": selection}), encoding="utf-8")
    (root / "run_log.json").write_text(json.dumps({"status": "COMPLETED"}),
                                       encoding="utf-8")


def test_toy_runs_rank_through_the_cli(tmp_path):
    fp = tmp_path / "runs" / "toy" / "fp1"
    _finish(fp, "d0", {})
    _finish(fp, "d1", {"matching": "tree"})            # breaks the Ward identity
    _finish(fp, "d2", {"mass_rule": "dirac_only"})     # tachyonic: inconsistent
    (fp / "unfinished").mkdir()
    out = tmp_path / "path_ranking.json"
    code = cli.main(["rank", "--runs-dir", str(tmp_path / "runs"),
                     "--out", str(out)], theory=THEORY)
    assert code == 0
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert validate_ranking(doc) == []
    assert doc["searched"] == 3 and doc["selected"] == "main"
    assert _ids(doc) == ["main", "matching--tree", "mass_rule--dirac_only"]
    assert [r["consistent"] for r in doc["rows"]] == [True, True, False]
    assert doc["rows"][1]["ladder_failed"] == 1


def test_load_entries_skips_runs_without_a_finished_log(tmp_path):
    _finish(tmp_path, "done", {})
    (tmp_path / "done2").mkdir()
    (tmp_path / "done2" / "configuration.json").write_text(
        json.dumps({"selection": {}}), encoding="utf-8")
    assert [e.path_id for e in load_entries(THEORY, tmp_path)] == ["main"]


def test_two_fingerprints_need_a_choice(tmp_path):
    for fp in ("a", "b"):
        _finish(tmp_path / "runs" / "toy" / fp, "d0", {})
    code = cli.main(["rank", "--runs-dir", str(tmp_path / "runs"), "--out",
                     str(tmp_path / "o.json")], theory=THEORY)
    assert code != 0
    code = cli.main(["rank", "--runs-dir", str(tmp_path / "runs"),
                     "--fingerprint", "a", "--out", str(tmp_path / "o.json")],
                    theory=THEORY)
    assert code == 0


def _rows_entry(pid, sigmas, **kw):
    base = _e(pid, **kw)
    return RankEntry(pid, base.selection, base.reading, tuple(sigmas), 0,
                     tuple(sigmas.values()), len(sigmas) + 1)


def test_chi2_common_uses_one_keyed_row_set_and_never_the_order():
    entries = [_rows_entry("sel", {"a": 1.0, "b": 2.0, "c": 3.0}, chi2=14.0),
               _rows_entry("fewer", {"a": 3.0, "d": 5.0}, chi2=2.0)]
    doc = rank_entries(entries, "sel")
    rows = {r["path_id"]: r for r in doc["rows"]}
    assert _ids(doc) == ["fewer", "sel"]           # own-row chi2 still sorts
    assert rows["sel"]["chi2_common"] == 1.0 and rows["fewer"]["chi2_common"] == 9.0
    assert rows["sel"]["n_common"] == rows["fewer"]["n_common"] == 1
    assert rows["fewer"]["rows_lost"] == 2 and rows["sel"]["rows_lost"] == 0
    assert rows["fewer"]["rows_scored"] == 2 and rows["fewer"]["rows_total"] == 3


def test_unreadable_rows_are_none_and_do_not_empty_the_common_set():
    doc = rank_entries([_rows_entry("sel", {"a": 2.0}), _e("blind")], "sel")
    rows = {r["path_id"]: r for r in doc["rows"]}
    assert rows["sel"]["chi2_common"] == 4.0
    assert rows["blind"]["chi2_common"] is None
    assert rows["blind"]["rows_lost"] is None


def test_no_common_rows_claims_no_chi2():
    doc = rank_entries([_rows_entry("sel", {"a": 2.0}),
                        _rows_entry("other", {"b": 2.0})], "sel")
    assert all(r["chi2_common"] is None and r["n_common"] == 0
               for r in doc["rows"])


def test_row_ids_without_their_sigmas_are_refused():
    with pytest.raises(ValueError, match="sigmas"):
        RankEntry("x", {}, RunReading(), ("a",))


def test_index_id_rows_are_unkeyed_and_malformed_rows_raise(tmp_path):
    _finish(tmp_path, "d0", {})
    rows = [ScoredRow("m", "PASS", 2.0), ScoredRow("1", "PASS", 1.0),
            ScoredRow("n", "PASS", None)]
    theory = dataclasses.replace(THEORY, anchors=SimpleNamespace(
        scored_rows=lambda root: rows))
    entry = load_entries(theory, tmp_path)[0]
    assert (entry.row_ids, entry.row_sigmas) == (("m",), (2.0,))
    assert (entry.rows_unkeyed, entry.rows_total) == (1, 3)

    def broken(root):
        raise ValueError("repeats the row path")

    theory = dataclasses.replace(THEORY, anchors=SimpleNamespace(
        scored_rows=broken))
    with pytest.raises(ValueError, match="repeats"):
        load_entries(theory, tmp_path)


def _doc(*entries):
    return rank_entries(entries, "sel")


def test_moved_rank_and_moved_no_go_score_each_give_a_changes_row():
    before = _doc(_rows_entry("sel", {"a": 1.0}, chi2=1.0),
                  _rows_entry("nogo", {"a": 2.0}, chi2=9.0),
                  _rows_entry("up", {"a": 1.0}, chi2=5.0))
    after = _doc(_rows_entry("sel", {"a": 1.0}, chi2=1.0),
                 _rows_entry("nogo", {"a": 3.0}, chi2=9.0),
                 _rows_entry("up", {"a": 1.0}, chi2=0.5))
    got = changes_between(before, after, {"nogo"}, {}, "rank")
    assert [(c["id"], c["kind"]) for c in got] == [
        ("nogo", "no_go"), ("sel", "rank"), ("up", "rank")]
    assert got[0]["before"] == {"chi2_common": 4.0}
    assert got[0]["after"] == {"chi2_common": 9.0}
    assert changes_between(before, after, set(), {}, "rank")[0]["id"] == "sel"
    assert changes_between(None, after, {"nogo"}, {}, "rank") == []


def test_changes_name_new_missing_and_retired_paths():
    forks = THEORY.switches.forks()
    gone = _e("gone")
    lost = RankEntry("matching--tree", {"matching": "tree"}, gone.reading)
    retired = RankEntry("x_old", {"no_such_fork": "a"}, gone.reading)
    before = rank_entries([_e("sel"), lost, retired], "sel")
    after = rank_entries([_e("sel"), _e("fresh")], "sel")
    got = {c["id"]: (c["kind"], c["after"])
           for c in changes_between(before, after, set(), forks, "rank")
           if c["kind"] != "rank"}
    assert got == {"matching--tree": ("computed", False),
                   "fresh": ("computed", True), "x_old": ("retired", False)}


def test_nogo_is_a_disabled_departure_or_a_violated_constraint():
    opt = lambda o, s: VariantOption(id=o, summary=o, consequence=o,  # noqa: E731
                                     status=s, adopted=s == ACTIVE)
    fork = Fork(id="f", question="f", source="stub", status="OPEN",
                options=[opt("a", ACTIVE), opt("dead", DISABLED),
                         opt("b", CONSIDERED)])
    bad = SimpleNamespace(violated_by=lambda s: s["f"] == "b",
                          describe=lambda: "no b", rationale="r")
    entries = [RankEntry(o, {"f": o} if o != "a" else {}, RunReading())
               for o in ("a", "dead", "b")]
    assert nogo_paths(entries, {"f": fork}, [bad]) == {"dead", "b"}


def test_second_rank_reports_changes_and_refuses_a_foreign_file(tmp_path):
    fp = tmp_path / "runs" / "toy" / "fp1"
    _finish(fp, "d0", {})
    out = tmp_path / "path_ranking.json"
    argv = ["rank", "--runs-dir", str(tmp_path / "runs"), "--out", str(out)]
    assert cli.main(argv, theory=THEORY) == 0
    first = json.loads(out.read_text(encoding="utf-8"))
    assert first["changes"] == [] and first["rows"][0]["n_common"] > 0
    _finish(fp, "d1", {"matching": "tree"})
    assert cli.main(argv, theory=THEORY) == 0
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert [(c["id"], c["kind"]) for c in doc["changes"]] == [
        ("matching--tree", "computed")]
    out.write_text("{}", encoding="utf-8")
    assert cli.main(argv, theory=THEORY) != 0
    assert out.read_text(encoding="utf-8") == "{}"
