"""Pack the round 1 layout scores into the data file of the `layout` fork.

Reads the JSON that `score_layouts.py` writes and the records it scored, and writes
one option per fixed layout and one per family group with identical gate outcomes
(design/P8_LAYOUT_SWITCH.md). It must not import `layout` or `variants`: the fork
catalogue reads the file written here, so that import fails while it is missing.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from metaphysica.modelspace import switch

_L4_GROUP = {"NOT_EVALUABLE": "group_open", "FAIL": "no_group", "PASS": "sm_group"}
_POINTS = {"FAIL": "no_points", "NOT_EVALUABLE": "open_points"}


def option_id(row: Dict[str, Any]) -> str:
    """The option a scored row belongs to: its layout id, or its family group."""
    if row["class"] is None:
        return row["id"]
    family = row["id"].split(":")[0]
    g3, g4 = (row["gates"][g]["status"] for g in ("G3", "G4"))
    if family == "L3":
        return "L3_%s" % _POINTS[g4]
    if g3 == "PASS":
        return "L4_%s" % _L4_GROUP[g3]
    return "L4_%s_%s" % (_L4_GROUP[g3], _POINTS[g4])


def _outcome(row: Dict[str, Any]) -> Dict[str, Any]:
    return {g: {k: got[k] for k in ("status", "cause")}
            for g, got in row["gates"].items()}


def _reasons(rows: List[Dict[str, Any]], gate: str) -> List[Dict[str, Any]]:
    table: Dict[str, List[str]] = {}
    for row in rows:
        classes = table.setdefault(row["gates"][gate]["reason"], [])
        if row["class"] is not None:
            classes.append(row["class"])
    return [{"reason": reason, "classes": classes} for reason, classes in table.items()]


def _option(name: str, rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    gates = _outcome(rows[0])
    if any(_outcome(r) != gates or r["score"] != rows[0]["score"] for r in rows):
        raise ValueError("option %s covers different gate outcomes or scores" % name)
    rows = sorted(rows, key=lambda r: int(r["class"] or 0))
    return {"gates": gates, "score": rows[0]["score"],
            "class_ids": [r["class"] for r in rows if r["class"] is not None],
            "reasons": {g: _reasons(rows, g) for g in gates}}


def pack(scores: Dict[str, Any], input_sha256: str) -> Dict[str, Any]:
    """The packed data of `scores`, the output of `score_report.as_json`."""
    order = sorted(scores["layouts"][0]["gates"])
    groups: Dict[str, List[Dict[str, Any]]] = {}
    seen = set()
    for row in scores["layouts"]:
        if row["id"] in seen:
            raise ValueError("layout %s is scored twice" % row["id"])
        seen.add(row["id"])
        if sorted(row["gates"]) != order:
            raise ValueError("layout %s has other gates than %s" % (row["id"], order))
        groups.setdefault(option_id(row), []).append(row)
    if scores["default"] not in groups:
        raise ValueError("default %r is not an option" % scores["default"])
    return {"default": scores["default"], "selection_reason": scores["selection_reason"],
            "tied": scores["tied"], "input_sha256": input_sha256,
            "gate_order": order,
            "options": {name: _option(name, rows) for name, rows in groups.items()}}


def dumps(data: Dict[str, Any]) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n"


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("scores", type=Path, help="JSON written by score_layouts.py")
    parser.add_argument("records", type=Path, help="the records that were scored")
    parser.add_argument("--out", type=Path, default=switch.DATA_PATH)
    args = parser.parse_args(argv)
    scores = json.loads(args.scores.read_text(encoding="utf-8"))
    digest = hashlib.sha256(args.records.read_bytes()).hexdigest()
    data = pack(scores, digest)
    args.out.parent.mkdir(exist_ok=True)
    args.out.write_text(dumps(data), encoding="utf-8", newline="\n")
    print("%d options, default %s, records sha256 %s"
          % (len(data["options"]), data["default"], digest))


if __name__ == "__main__":
    main()
