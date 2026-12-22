"""Read the whole issues register: the index and every file it points to.

The register in PrincipiaMetaphysica was split on 2026-11-04 into a short index
(``docs/OUTSTANDING_ISSUES.md``), ``issues/*.md`` and an archive of closed
items. A reader of the index alone sees no entries.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple

__all__ = ["register_files", "register_text"]

_POINTER_RE = re.compile(r"\b(?:issues|archive)/[\w.\-]+\.md\b")
_DATED_RE = re.compile(r"^#{1,2}\s+20\d\d-\d\d-\d\d", re.M)
_TIER_RE = re.compile(r"^##\s+Tier\s+\d", re.M)


def register_files(index: Path) -> List[Path]:
    """The index, then each file it names, in order of first mention.

    A named file that does not exist raises: skipping it would look like
    entries vanishing, or worse, like nothing to check.
    """
    text = index.read_text(encoding="utf-8")
    names = dict.fromkeys(_POINTER_RE.findall(text))
    files = [index] + [index.parent / name for name in names]
    missing = [str(f) for f in files if not f.is_file()]
    if missing:
        raise FileNotFoundError("register index names missing files: %s" % missing)
    return files


def _split_tiered(text: str) -> Tuple[str, str]:
    """(numbered tier list, pass log) parts of one register file."""
    dated = _DATED_RE.search(text)
    cut = dated.start() if dated else len(text)
    if not _TIER_RE.search(text[:cut]):
        return "", text
    return text[:cut], text[cut:]


def register_text(index: Path) -> str:
    """The register as one document: every tier list, then every pass log.

    The register parser stops reading numbered entries at the first dated
    heading, so closed entries archived apart must still precede all passes.
    """
    parts = [_split_tiered(f.read_text(encoding="utf-8"))
             for f in register_files(index)]
    return "\n\n".join(p for p in
                       [head for head, _ in parts] + [log for _, log in parts]
                       if p)
