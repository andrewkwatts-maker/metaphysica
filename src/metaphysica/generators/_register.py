"""Read the whole issues register: the index and every file it is split into.

The register in PrincipiaMetaphysica was split on 2026-11-04 into a short index
(``docs/OUTSTANDING_ISSUES.md``), ``issues/*.md`` and an archive of closed
items. A reader of the index alone sees no entries. An unsplit single-file
register is the one-file case of the same reading.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, NamedTuple

__all__ = ["Segment", "register_files", "register_segments", "register_text"]

_POINTER_RE = re.compile(r"\b(?:issues|archive)/[\w.\-]+\.md\b")
_DATED_RE = re.compile(r"^#{1,2}\s+20\d\d-\d\d-\d\d", re.M)
_TIER_RE = re.compile(r"^##\s+Tier\s+\d", re.M)


class Segment(NamedTuple):
    """A run of one register file: its tier list or its pass log."""

    source: str
    first_line: int
    text: str


def register_files(index: Path) -> List[Path]:
    """The index, each file it names, then any ``issues/*.md`` it omits.

    A named file that does not exist raises: skipping it would look like
    entries vanishing, or worse, like nothing to check.
    """
    text = index.read_text(encoding="utf-8")
    names = dict.fromkeys(_POINTER_RE.findall(text))
    files = [index] + [index.parent / name for name in names]
    missing = [str(f) for f in files if not f.is_file()]
    if missing:
        raise FileNotFoundError("register index names missing files: %s" % missing)
    unnamed = sorted((index.parent / "issues").glob("*.md"))
    return files + [f for f in unnamed if f not in files]


def _split_tiered(source: str, text: str) -> "tuple[Segment, Segment]":
    """(numbered tier list, pass log) parts of one register file."""
    dated = _DATED_RE.search(text)
    cut = dated.start() if dated else len(text)
    if not _TIER_RE.search(text[:cut]):
        cut = 0
    return (Segment(source, 1, text[:cut]),
            Segment(source, text.count("\n", 0, cut) + 1, text[cut:]))


def register_segments(index: Path) -> List[Segment]:
    """Every tier list, then every pass log, each tagged with its file.

    The register parser stops reading numbered entries at the first dated
    heading, so closed entries archived apart must still precede all passes.
    """
    parts = [
        _split_tiered(f.relative_to(index.parent).as_posix(),
                      f.read_text(encoding="utf-8"))
        for f in register_files(index)
    ]
    ordered = [head for head, _ in parts] + [log for _, log in parts]
    return [s for s in ordered if s.text]


def register_text(index: Path) -> str:
    """The register as one document."""
    return "\n\n".join(s.text for s in register_segments(index))
