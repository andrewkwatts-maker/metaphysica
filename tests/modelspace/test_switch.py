"""The `layout` switch: packed scores, fork and selected layout (P8_LAYOUT_SWITCH.md).

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import re
from pathlib import Path

import pytest

from metaphysica.modelspace import switch
from metaphysica.modelspace.layout import GATES, LayoutError
from metaphysica.simulations.core import preferred_path, variants

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "docs" / "plan" / "programme" / "search" / "LAYOUT_SCORES_1_FULL.md"
DATA = switch.load_scores()
OPTIONS = DATA["options"]
FORK = variants.FORKS["layout"]


def _packer():
    path = ROOT / "scripts" / "pack_layout_scores.py"
    spec = importlib.util.spec_from_file_location("pack_layout_scores", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _status(got):
    return got["status"] + (" (%s)" % got["cause"] if got["cause"] else "")


def _report_groups():
    """(family, class ids, score, {gate: (status, {reason: count})}) per report group."""
    text = REPORT.read_text(encoding="utf-8")
    head = re.compile(r"^### (L[34]) group \d+: (\d+) classes, score (\d+)$", re.M)
    for found in head.finditer(text):
        body = text[found.end():].split("\n##", 1)[0]
        classes = re.search(r"^Classes: (.+)$", body, re.M).group(1).split(", ")
        assert len(classes) == int(found.group(2))
        gates = {}
        for gate, status, listed in re.findall(
                r"^\| (G\d) \| ([^|]+) \| (.+) \|$", body, re.M):
            pairs = (re.fullmatch(r"(.*) \((\d+)\)", part.replace("\\|", "|"))
                     for part in listed.split("<br>"))
            gates[gate] = (status, {m.group(1): int(m.group(2)) for m in pairs})
        yield found.group(1), classes, int(found.group(3)), gates


# ------------------------------------------------------------- the packed data

def test_the_data_covers_every_layout_exactly_once():
    assert [n for n, o in OPTIONS.items() if not o["class_ids"]] == ["L0", "L1", "L2"]
    for family in ("L3", "L4"):
        ids = [c for n, o in OPTIONS.items() if n.startswith(family + "_")
               for c in o["class_ids"]]
        assert len(ids) == len(set(ids)) == 740
    assert DATA["gate_order"] == list(GATES)
    assert re.fullmatch(r"[0-9a-f]{64}", DATA["input_sha256"])
    assert DATA["default"] == "L0" and DATA["tied"] == ["L1", "L2"]


def test_every_reason_list_covers_its_own_classes():
    for name, option in OPTIONS.items():
        for gate in GATES:
            listed = [c for r in option["reasons"][gate] for c in r["classes"]]
            assert sorted(listed) == sorted(option["class_ids"]), (name, gate)


def test_the_family_options_agree_with_the_full_report():
    groups = list(_report_groups())
    assert len(groups) == len(OPTIONS) - 3
    for family, classes, score, gates in groups:
        option = OPTIONS[switch.option_for("%s:%s" % (family, classes[0]))]
        assert sorted(option["class_ids"]) == sorted(classes)
        assert option["score"] == score
        for gate in GATES:
            status, reasons = gates[gate]
            assert _status(option["gates"][gate]) == status
            assert {r["reason"]: len(r["classes"])
                    for r in option["reasons"][gate]} == reasons


def test_the_fixed_options_agree_with_the_full_report():
    rows = re.findall(r"^\| (L[012]) \| (\d+) \| (G\d) \| ([^|]+) \| (.+) \|$",
                      REPORT.read_text(encoding="utf-8"), re.M)
    assert len(rows) == 3 * len(GATES)
    for name, score, gate, status, reason in rows:
        option = OPTIONS[name]
        assert option["score"] == int(score)
        assert _status(option["gates"][gate]) == status
        assert [r["reason"] for r in option["reasons"][gate]] == [reason]


# ------------------------------------------------------------------- the fork

def test_options_statuses_and_scores_agree_with_the_data():
    assert FORK.option_ids() == sorted(OPTIONS) and len(OPTIONS) == 10
    assert FORK.default() == FORK.read_adopted() == DATA["default"]
    for option in FORK.options:
        want = variants.ACTIVE if option.id == "L0" else variants.CONSIDERED
        assert option.status == want, option.id
        assert option.consequence.startswith("Score %d." % OPTIONS[option.id]["score"])
        moves_nothing = "moves no published number" in option.consequence
        assert moves_nothing == (option.id != "L0")


def test_the_stopping_gate_skips_open_gates_before_the_first_fail():
    gates = OPTIONS["L4_sm_group"]["gates"]
    assert gates["G1"]["status"] == "NOT_EVALUABLE"
    assert switch.stopping_gate(gates) == "G2"
    assert switch.open_gates_before(gates) == ["G1"]
    text = FORK.option("L4_sm_group").consequence
    assert "Stopped at G2: the massless volume modulus" in text
    assert "Open before it: G1." in text
    assert "Stopped at G1:" in FORK.option("L0").consequence


def test_layout_ids_map_to_their_option():
    assert switch.option_for("L1") == "L1"
    assert switch.option_for("L4:163") == next(
        n for n, o in OPTIONS.items() if n.startswith("L4_") and "163" in o["class_ids"])


@pytest.mark.parametrize("layout_id", ["L5", "L3", "L3:999999", "L4_sm_group", ""])
def test_an_unknown_layout_id_is_refused(layout_id):
    with pytest.raises(LayoutError):
        switch.option_for(layout_id)


def test_selecting_each_option_changes_the_record_and_no_observable():
    observe = preferred_path._default_observables()
    baseline = preferred_path._evaluate(observe)
    records = []
    for name in FORK.option_ids():
        with variants.forced({"layout": name}):
            record = switch.selected_layout()
            assert preferred_path._evaluate(observe) == baseline, name
        assert record["option"] == name
        assert record["numbers_from"] == "L0" and record["default"] == "L0"
        assert record["class_ids"] == OPTIONS[name]["class_ids"]
        records.append((record["option"], record["stopped_by"]))
    assert len(set(records)) == len(OPTIONS)


def test_the_build_publishes_the_selected_layout_and_counts_the_read(tmp_path):
    out = tmp_path / "layout.json"
    before = variants.reads().get("layout", 0)
    with variants.forced({"layout": "L4_sm_group"}):
        switch.write_report(out)
    assert json.loads(out.read_text(encoding="utf-8"))["option"] == "L4_sm_group"
    assert variants.reads()["layout"] == before + 1
    assert "metaphysica.modelspace.switch" in (
        ROOT / "src" / "metaphysica" / "build.py").read_text(encoding="utf-8")


def test_a_record_is_a_copy():
    switch.selected_layout()["gates"]["G1"]["status"] = "PASS"
    assert OPTIONS["L0"]["gates"]["G1"]["status"] == "FAIL"


def test_the_switch_does_not_import_the_fork_registry_at_module_level():
    tree = ast.parse(Path(switch.__file__).read_text(encoding="utf-8"))
    top = [n.module for n in tree.body if isinstance(n, ast.ImportFrom)]
    assert not [m for m in top if m.startswith("metaphysica")]


# ----------------------------------------------------------------- the packer

def _row(layout_id, class_id, status="FAIL", score=0):
    gates = {g: {"status": status, "cause": None, "reason": g} for g in GATES}
    return {"id": layout_id, "class": class_id, "score": score, "gates": gates}


def _scores(rows):
    return {"default": "L0", "selection_reason": "r", "tied": [], "layouts": rows}


def test_the_packer_groups_classes_and_is_deterministic():
    packer = _packer()
    rows = [_row("L0", None), _row("L3:10", "10"), _row("L3:2", "2")]
    data = packer.pack(_scores(rows), "ab")
    assert data["options"]["L3_no_points"]["class_ids"] == ["2", "10"]
    assert data["options"]["L0"]["class_ids"] == []
    assert packer.dumps(data) == packer.dumps(packer.pack(_scores(rows[::-1]), "ab"))


@pytest.mark.parametrize("rows", [
    [_row("L0", None), _row("L0", None)],
    [_row("L0", None), _row("L3:1", "1"), _row("L3:2", "2", score=1)],
    [_row("L1", None)],
])
def test_the_packer_refuses_bad_scores(rows):
    with pytest.raises(ValueError):
        _packer().pack(_scores(rows), "ab")
