"""G4: matter is chiral and anomaly-free (LAYOUT_GATES_1.md; readings 17 to 19).

No code matches a flat point R^7/G with finite G to the published local models (the cones
of Atiyah and Witten, the unfoldings of Acharya and Witten), so every codimension-7 point
of a record is unclassified. No index or generation count is therefore computed.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from typing import Any, Mapping, Optional

from metaphysica.modelspace.layout import Cause, GateResult, Layout, Status
from metaphysica.modelspace.reduction import check_record


def G4(layout: Layout, record: Optional[Mapping[str, Any]] = None) -> GateResult:
    check_record(layout, record)
    if layout.gauge_source != "singular_loci":
        return GateResult(Status.FAIL, reason="a smooth internal space has no "
                          "codimension-7 point, so no chiral matter.")
    if record is None or record.get("error") or "codim7" not in record:
        return GateResult(Status.NOT_EVALUABLE, Cause.MISSING_CODE,
                          "no usable D-028 record with the codimension-7 points.")
    points = record["codim7"]
    if not points:
        return GateResult(Status.FAIL, reason="no codimension-7 point, so no chiral matter.")
    names = ", ".join("point orbit of size %d with stabiliser order %d"
                      % (p["orbit_size"], p["stabiliser_order"]) for p in points)
    return GateResult(Status.NOT_EVALUABLE, Cause.MISSING_CODE,
                      "unclassified codimension-7 points: %s." % names)
