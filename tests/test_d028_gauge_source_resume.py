"""The gauge-source step keeps finished classes when it is stopped."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

PATH = Path(__file__).resolve().parents[1] / "scripts" / "d028_gauge_source.py"
spec = importlib.util.spec_from_file_location("d028_gauge_source", PATH)
gs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gs)

TODO = [{"class": 3, "order": 8}, {"class": 5, "order": 16}]


def _line(c):
    return json.dumps({"class": c, "points": [{"a_loci_through": {3: 1, 2: 2}}],
                       "su3_su2_crossings": {}})


def test_finished_classes_are_kept_and_a_torn_line_is_dropped(tmp_path):
    f = tmp_path / "p.jsonl"
    f.write_text(_line(3) + "\n" + _line(5)[:20], encoding="utf8")
    done = gs._done(str(f), TODO)
    assert list(done) == [3]
    assert done[3]["points"][0]["a_loci_through"] == {3: 1, 2: 2}  # keys are ints again


def test_partial_file_of_another_record_set_is_refused(tmp_path):
    f = tmp_path / "p.jsonl"
    f.write_text(_line(9) + "\n", encoding="utf8")
    with pytest.raises(ValueError, match="not in this record set"):
        gs._done(str(f), TODO)
