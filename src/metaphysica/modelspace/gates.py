"""The five gates of round 1, run together: `select.Entry.statuses` for one layout.

All five run on every layout. A gate that raises gives ERROR, which stops any change of
default (readings, item 10).

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Mapping, Optional

from metaphysica.modelspace.gate_background import G1
from metaphysica.modelspace.gate_gauge import G3
from metaphysica.modelspace.gate_gravity import G2
from metaphysica.modelspace.gate_matter import G4
from metaphysica.modelspace.gate_prediction import G5
from metaphysica.modelspace.layout import GATES, GateResult, Layout, Status

GATE_FUNCTIONS: Mapping[str, Callable[..., GateResult]] = dict(zip(GATES, (G1, G2, G3, G4, G5)))


def run_gates(layout: Layout,
              record: Optional[Mapping[str, Any]] = None) -> Dict[str, GateResult]:
    results = {}
    for name, gate in GATE_FUNCTIONS.items():
        try:
            results[name] = gate(layout, record)
        except Exception as exc:  # reading 10: an error is reported, never a result
            results[name] = GateResult(Status.ERROR,
                                       reason="%s: %s" % (type(exc).__name__, exc))
    return results
