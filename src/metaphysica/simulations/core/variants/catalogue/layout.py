"""Catalogue: the layouts of scoring round 1 (design/P8_LAYOUT_SWITCH.md).

One option per fixed layout and one per family group with identical gate outcomes.
Outcomes, counts and reasons come from the packed scores; the adopted option is
their `default`. `modelspace.switch.selected_layout` reads the fork.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from typing import Any, Dict

from metaphysica.modelspace import switch

from ..model import Fork, VariantOption
from ..adopted import _layout_adopted

_SOURCE = "metaphysica.modelspace.switch"

_SUMMARIES = {
    "L0": "bulk (24,2), two shadows, internal Y_7 x T^2, no singular loci",
    "L1": "one shadow (12,1) as the bulk, internal Y_7 x T^2",
    "L2": "11D supergravity on Y_7",
    "L3_no_points": "two shadows, T^7/Gamma x T^2, no codimension-7 points",
    "L3_open_points": "two shadows, T^7/Gamma x T^2, codimension-7 points unclassified",
    "L4_group_open_no_points": "11D on T^7/Gamma, gauge group open, no codimension-7 points",
    "L4_group_open_open_points":
        "11D on T^7/Gamma, gauge group open, codimension-7 points unclassified",
    "L4_no_group_no_points":
        "11D on T^7/Gamma, no Standard Model group, no codimension-7 points",
    "L4_no_group_open_points":
        "11D on T^7/Gamma, no Standard Model group, codimension-7 points unclassified",
    "L4_sm_group": "11D on T^7/Gamma containing the Standard Model group",
}


def _stopped(option: Dict[str, Any]) -> str:
    gate = switch.stopping_gate(option["gates"])
    if gate is None:
        return "No gate fails."
    reasons = " / ".join(r["reason"] for r in option["reasons"][gate])
    text = "Stopped at %s: %s" % (gate, reasons)
    ahead = switch.open_gates_before(option["gates"])
    if ahead:
        text += " Open before it: %s." % ", ".join(ahead)
    return text


def _option(name: str, data: Dict[str, Any]) -> VariantOption:
    option = data["options"][name]
    summary = _SUMMARIES[name]
    if option["class_ids"]:
        summary = "%d classes: %s" % (len(option["class_ids"]), summary)
    consequence = "Score %d. %s" % (option["score"], _stopped(option))
    if name != switch.NUMBERS_FROM:
        consequence += (" No published quantity is computed for it: selecting it "
                        "moves no published number.")
    return VariantOption(id=name, summary=summary, consequence=consequence,
                         adopted=name == data["default"])


def _layout_fork() -> Fork:
    data = switch.load_scores()
    notes = ("Round 1 scores: %s. second_time has no meaning for the one-time layouts "
             "(L1, L2, L4); bulk_signature and second_time are unchanged."
             % data["selection_reason"])
    return Fork(
        id="layout",
        question="Which layout (bulk, split, internal space, gauge source) is in force?",
        source=_SOURCE, status="OPEN", read_adopted=_layout_adopted,
        options=[_option(name, data) for name in sorted(data["options"])],
        notes=notes, consumers=(_SOURCE,), kind="physics", binding="call_time")


FORKS: Dict[str, Fork] = {"layout": _layout_fork()}
