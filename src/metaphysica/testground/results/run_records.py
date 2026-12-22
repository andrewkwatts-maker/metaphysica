"""Read one sweep run root: its configuration stamp and its run log.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from metaphysica.testground.runner.isolation import read_stamp
from metaphysica.testground.runner.worker import RUN_LOG_NAME

#: run_log statuses of a run that wrote its rows.
DONE_STATUSES = ("COMPLETED", "COMPLETED_WITH_FAILURES")


def read_run(root: Path) -> Optional[Tuple[Dict[str, Any], Dict[str, Any]]]:
    """``(stamp, run log)`` of a run root, or None when the run never ended."""
    stamp = read_stamp(root)
    if not stamp or not isinstance(stamp.get("selection"), dict):
        return None
    try:
        log = json.loads((root / RUN_LOG_NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return (stamp, log) if isinstance(log, dict) else None
