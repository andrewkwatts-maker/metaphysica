"""The round 1 scoring report, as a JSON dict and as markdown (reading 24).

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

from metaphysica.modelspace.gate_gauge import HYPERCHARGE_NOTE
from metaphysica.modelspace.layout import GATES
from metaphysica.modelspace.score import FIXED, Row, ScoreResult
from metaphysica.modelspace.select import DEFAULT

G3_NOTE = "G3 asks for containment only: %s." % HYPERCHARGE_NOTE
SENSITIVITY_TITLES = {
    "folded_su2": "(a) a folded locus still credited with SU(2)",
    "ignore_folding": "(b) folding ignored entirely",
}


def headline(result: ScoreResult) -> str:
    """The report's first line."""
    chosen = result.selection.chosen
    if chosen == DEFAULT:
        return "Default: %s stays. %s." % (DEFAULT, result.selection.reason)
    line = "Default: %s replaces %s." % (chosen, DEFAULT)
    if _margin(result) == 1:
        line += " The default changes on a single PASS."
    return line


def _margin(result: ScoreResult):
    """PASS results by which the new default beats L0; None if L0 stays."""
    chosen = result.selection.chosen
    if chosen == DEFAULT:
        return None
    return result.row(chosen).entry().score - result.row(DEFAULT).entry().score


def _tie_break(result: ScoreResult) -> str:
    reason = result.selection.reason
    return reason.split("; ", 1)[1] if reason.startswith("score ") else "not reached"


def _gate_dict(row: Row) -> Dict[str, Any]:
    return {g: {"status": row.statuses[g].status.value,
                "cause": row.statuses[g].cause.value if row.statuses[g].cause else None,
                "reason": row.statuses[g].reason} for g in GATES}


def _row_dict(row: Row) -> Dict[str, Any]:
    out = {"id": row.layout_id, "class": row.class_id, "score": row.entry().score,
           "declared_inputs": list(row.declared_inputs), "gamma_order": row.gamma_order,
           "gates": _gate_dict(row)}
    if row.looser_g5 is not None:
        out["looser_G5_does_not_count"] = row.looser_g5
    return out


def as_json(result: ScoreResult) -> Dict[str, Any]:
    selection = result.selection
    return {
        "headline": headline(result),
        "default": selection.chosen,
        "selection_reason": selection.reason,
        "tied": list(selection.tied),
        "winning_margin": _margin(result),
        "tie_break": _tie_break(result),
        "g3_note": G3_NOTE,
        "layouts": [_row_dict(r) for r in result.rows],
        "g3_sensitivity_does_not_count": {
            name: [{"class": c, "scored": s, "alternative": a} for c, s, a in changed]
            for name, changed in result.sensitivity.items()},
    }


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def _status(row: Row, gate: str) -> str:
    got = row.statuses[gate]
    return got.status.value + (" (%s)" % got.cause.value if got.cause else "")


def _fixed_table(rows: Sequence[Row]) -> List[str]:
    out = ["## L0, L1, L2", "", "| Layout | Score | Gate | Status | Reason |",
           "|---|---|---|---|---|"]
    for row in rows:
        out += ["| %s | %d | %s | %s | %s |" % (row.layout_id, row.entry().score, gate,
                                               _status(row, gate),
                                               _cell(row.statuses[gate].reason))
                for gate in GATES]
    return out + [""]


def _groups(rows: Sequence[Row]) -> List[List[Row]]:
    table: Dict[tuple, List[Row]] = {}
    for row in rows:
        table.setdefault(tuple(_status(row, g) for g in GATES), []).append(row)
    return list(table.values())


def _family_section(family: str, rows: Sequence[Row]) -> List[str]:
    out = ["## %s classes, grouped by identical five statuses" % family, ""]
    for number, group in enumerate(_groups(rows), 1):
        out += ["### %s group %d: %d classes, score %d"
                % (family, number, len(group), group[0].entry().score), "",
                "Classes: %s" % ", ".join(r.class_id for r in group), "",
                "| Gate | Status | Reasons (number of classes) |", "|---|---|---|"]
        for gate in GATES:
            reasons: Dict[str, int] = {}
            for row in group:
                text = row.statuses[gate].reason
                reasons[text] = reasons.get(text, 0) + 1
            listed = "<br>".join("%s (%d)" % (_cell(t), n) for t, n in reasons.items())
            out.append("| %s | %s | %s |" % (gate, _status(group[0], gate), listed))
        out.append("")
    return out


def _looser_section(rows: Sequence[Row]) -> List[str]:
    out = ["## Looser G5 reading (does not count)", ""]
    texts: Dict[str, List[str]] = {}
    for row in rows:
        if row.looser_g5 is None:
            continue
        if row.family in FIXED:
            out.append("- %s: %s" % (row.layout_id, row.looser_g5))
        else:
            texts.setdefault(row.looser_g5, []).append(row.layout_id)
    out += ["- %s: %s" % (", ".join(ids), text) for text, ids in texts.items()]
    return out + [""]


def _sensitivity_section(result: ScoreResult) -> List[str]:
    out = ["## G3 sensitivity (does not count)", ""]
    for name, changed in result.sensitivity.items():
        out += ["### %s: %d L4 classes differ" % (SENSITIVITY_TITLES[name], len(changed)), ""]
        moves: Dict[tuple, List[str]] = {}
        for cls, scored, other in changed:
            moves.setdefault((scored, other), []).append(cls)
        out += ["- %s -> %s: %s" % (s, o, ", ".join(ids)) for (s, o), ids in moves.items()]
        out.append("")
    return out


def as_markdown(result: ScoreResult) -> str:
    margin = _margin(result)
    out = [headline(result), "", "# Layout gates, round 1: scores", "",
           "- Selection: %s" % result.selection.reason,
           "- Winning margin: %s" % ("none, L0 stays" if margin is None else margin),
           "- Tie-break: %s" % _tie_break(result),
           "- %s" % G3_NOTE, ""]
    out += _fixed_table([r for r in result.rows if r.family in FIXED])
    for family in ("L3", "L4"):
        out += _family_section(family, [r for r in result.rows if r.family == family])
    out += _looser_section(result.rows) + _sensitivity_section(result)
    return "\n".join(out)
