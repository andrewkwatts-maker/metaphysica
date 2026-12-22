"""`path_status.json`: one status source per path (plan 2026-12-23, Phase 3 item 1)."""
import importlib
import json

import pytest

from metaphysica.generators import generate_path_status as ps
from metaphysica.modelspace import switch
from metaphysica.simulations.PM.gauge import master_ladder as M
from metaphysica.simulations.core import variants


def _check(cid, holds=True, measured="INPUT"):
    return {"id": cid, "holds": holds, "measured": measured, "detail": "why " + cid}


def _ladder():
    """A small report, written under the selection in force."""
    opts = M.resolve_options()
    forks = {f: variants.resolve(f) for f in M.SECTOR_FORKS}
    return {"ladder": {"verdict": "gap", "steps": [{"step": "4D", "checks": [
                _check("source:A4:R", measured="DECLARED"), _check("dim:A4:R"),
                _check("source:A4:L_x"), _check("gap", holds=False)]}]},
            "open_terms": {"A4:L_x": "ref"}, "ruled_choices": M.ruled_choices(),
            "owner_items_used": {str(k): opts[k] for k in (2, 4, 5)},
            "established": {"A4": {"gr": {"verdict": "REPRODUCED"}, "_skipped": []}},
            "established_counts": {"REPRODUCED": 1}, "declared_sector": {"forks": forks}}


@pytest.fixture
def root(tmp_path):
    cert = {"certificates": [{"gate_id": 12, "gate_name": "g",
                              "verification_status": "VERIFIED",
                              "evaluation_status": "COMPUTED_FAIL"},
                             {"gate_id": 2, "gate_name": "h",
                              "verification_status": "NOT_TESTABLE"}],
            "evaluation_summary": {"failed_gate_ids": [12], "seal_gate_id": 72,
                                   "computed_pass": 0, "computed_fail": 1,
                                   "computed_info": 0, "declarative": 0}}
    for name, doc in (("action_ladder.json", _ladder()),
                      ("GATES_CERTIFICATES.json", cert)):
        (tmp_path / name).write_text(json.dumps(doc), encoding="utf-8")
    switch.write_report(tmp_path / "layout.json")
    return tmp_path


def test_the_default_path_is_reported_from_its_sources(root):
    rec = ps.write_report(root)
    assert json.loads((root / ps.OUTPUT).read_text(encoding="utf-8")) == rec
    assert rec["path"] == {"id": "active", "standing": "default", "departures": [],
                           "broken_constraints": []}
    assert rec["topology"]["b3"] == 43 and rec["topology"]["refused"] is None
    assert [(t["term"], t["coefficient"], t["open"]) for t in rec["action"]["terms"]] \
        == [("A4:R", "DECLARED", False), ("A4:L_x", "INPUT", True)]
    assert rec["action"]["failing_checks"] == [
        {"step": "4D", "id": "gap", "detail": "why gap"}]
    assert rec["action"]["established"] == {"A4": {"gr": "REPRODUCED"}}
    assert rec["gates"]["failed_excluding_seal"] == [12]
    assert [(g["id"], g["verification"], g["evaluation"]) for g in rec["gates"]["gates"]] \
        == [(12, "VERIFIED", "COMPUTED_FAIL"), (2, "NOT_TESTABLE", None)]


def test_every_option_off_the_path_is_listed_with_its_reason(root):
    rows = ps.build_status(root)["off_path"]
    assert len(rows) == sum(len(f.options) - 1 for f in variants.FORKS.values())
    assert all(r["consequence"] and r["replaced_by"] != r["option"] for r in rows)


def test_a_refuted_path_is_no_go_and_says_why(root):
    with variants.forced({"b3_seed": "seed_19_joyce"}):
        rec = ps.build_status(root)
    assert rec["path"]["standing"] == "no_go" and rec["path"]["id"] != "active"
    row, = rec["path"]["departures"]
    assert (row["fork"], row["option"], row["refuted"]) == ("b3_seed", "seed_19_joyce", True)
    assert row["consequence"] == variants.FORKS["b3_seed"].option("seed_19_joyce").consequence
    assert any(r["option"] == "seed_43_joyce" and r["replaced_by"] == "seed_19_joyce"
               for r in rec["off_path"])


def test_a_live_rival_is_an_alternative():
    rec = ps.path_record({"lattice_24d": next(
        o.id for o in variants.FORKS["lattice_24d"].options
        if o.status == variants.CONSIDERED)})
    assert rec["standing"] == "alternative" and rec["broken_constraints"] == []


def test_a_broken_constraint_is_no_go(monkeypatch):
    monkeypatch.setattr(variants, "violations", lambda sel: ["a requires b"])
    rec = ps.path_record({})
    assert rec["standing"] == "no_go" and rec["broken_constraints"] == ["a requires b"]


def test_a_topology_its_reader_refuses_is_recorded(monkeypatch):
    from metaphysica.simulations.core import active_path

    def refuse():
        raise ValueError("not a generation count")
    monkeypatch.setattr(active_path, "topology", refuse)
    assert ps.topology_record() == {"refused": "not a generation count"}


@pytest.mark.parametrize("choice", [{"action_matter_sector": "none"},
                                    {"layout": "L4_sm_group"}])
def test_reports_from_another_selection_are_refused(root, choice):
    with variants.forced(choice), pytest.raises(ValueError):
        ps.build_status(root)


@pytest.mark.parametrize("name", ["action_ladder.json", "layout.json",
                                  "GATES_CERTIFICATES.json"])
def test_a_missing_report_is_an_error(root, name):
    (root / name).unlink()
    with pytest.raises(FileNotFoundError):
        ps.build_status(root)


def test_listing_the_forks_does_not_count_as_reading_them(root):
    before = variants.reads().get("lattice_24d", 0)
    ps.build_status(root)
    assert variants.reads().get("lattice_24d", 0) == before


def test_the_build_writes_it_after_the_reports_it_reads():
    cmds = [" ".join(c) for _, c, _ in importlib.import_module("metaphysica.build").STEPS]
    at = {k: next(i for i, c in enumerate(cmds) if k in c) for k in (
        "generate_path_status", "master_ladder", "modelspace.switch",
        "generate_72_certificates")}
    assert at["generate_path_status"] == max(at.values())
