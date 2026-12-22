"""No text under src/ may call chi_eff unruled: D-015 (2026-10-01) ruled it.

The fork option id (quoted or backticked ``unruled``) is not a claim and is
allowed; prose saying the question is open is not.
"""
from __future__ import annotations

import pathlib
import re

SRC = pathlib.Path(__file__).resolve().parents[1] / "src" / "metaphysica"
CHI = re.compile(r"chi_?\{?\\?(?:text\{)?eff|χ_?(?:<sub>)?eff|CHI_EFF", re.I)
#: The fork option id as a whole quoted token, which is a name, not a claim.
OPTION_ID = re.compile(r"([`'\"])unruled\1", re.I)
OPEN_CLAIM = re.compile(
    r"\bunruled\b|\bopen ruling\b|\bruling is open\b"
    r"|\bnot (?:yet )?(?:been )?ruled\b|\bno ruling\b"
    r"|\bawait\w* (?:a |the |an )?(?:author )?ruling\b",
    re.I)


def stale_lines(text: str):
    """1-based numbers of lines calling chi_eff open (same or adjacent line)."""
    lines = text.splitlines()
    return [i + 1 for i, line in enumerate(lines)
            if OPEN_CLAIM.search(OPTION_ID.sub("", line))
            and CHI.search(" ".join(lines[max(0, i - 1):i + 2]))]


def test_detector_fires_on_controls():
    assert stale_lines("chi_eff = 144 is an UNRULED quantity") == [1]
    assert stale_lines("the chi_eff route\nis an open ruling.") == [2]
    assert stale_lines("χ_eff: three derivations, no ruling") == [1]
    assert stale_lines('"UNRULED: chi_eff has three routes"') == [1]
    assert stale_lines('chi_eff_route option "unruled"') == []


def test_no_source_file_calls_chi_eff_unruled():
    hits = ["%s:%d" % (p.relative_to(SRC).as_posix(), n)
            for p in sorted(SRC.rglob("*.py"))
            for n in stale_lines(p.read_text(encoding="utf-8"))]
    assert not hits, "D-015 ruled chi_eff = 48 n; stale text at %s" % hits
