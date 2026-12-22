"""Pins of the round 1 pre-registration: the gates file and its two readings files.

No file is edited after the first score. A change means a new round with new
files and new pins. The hash is taken with CRLF normalised to LF.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

SEARCH_DIR = Path(__file__).resolve().parents[3] / "docs" / "plan" / "programme" / "search"

PINS = {
    "LAYOUT_GATES_1.md":
        "ea88cab0683dee25b425e7e61e8f3a6cd27e37222f524ec965499e75c8e1a330",
    "LAYOUT_GATES_1_READINGS.md":
        "b07372a95255ebdea05d4e9ddbbda1c8a3ee023c81251e2a23bd5d835551b695",
    "LAYOUT_GATES_1_READINGS_2.md":
        "3f1196f943e1df07e40cafeb10cdfac034f776ba50e67a4b0692e212e09c6cc5",
}


class PreregError(RuntimeError):
    """A pre-registered file is missing or no longer the pinned text."""


def digest(path: Path) -> str:
    """sha256 of a file with CRLF line ends read as LF."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def verify() -> None:
    """Raise `PreregError` unless every pinned file is present and unaltered."""
    for name, pin in PINS.items():
        path = SEARCH_DIR / name
        if not path.is_file():
            raise PreregError("pre-registered file missing: %s" % path)
        got = digest(path)
        if got != pin:
            raise PreregError("%s altered: sha256 %s, pinned %s" % (name, got, pin))
