"""The register reader follows the 2026-11-04 split into index plus files."""
from __future__ import annotations

import pytest

from metaphysica.generators.generate_issues_index import build_index
from tests._register import register_text


def _write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_entries_in_every_named_file_are_read(tmp_path):
    index = _write(tmp_path, "OUTSTANDING_ISSUES.md",
                   "Closed: archive/closed.md\n- issues/01.md\n- issues/02.md\n")
    _write(tmp_path, "issues/01.md",
           "## Tier 1\n### 1.1 A thing FALSIFIED\n")
    _write(tmp_path, "issues/02.md",
           "## Tier 3\n\n## 2026-01-01 update\n### 1.1 pass section\n")
    _write(tmp_path, "archive/closed.md",
           "## Tier 2\n### 2.1 Done \u2705 CLOSED\n\n## 2026-01-02 moved\nx\n")

    parsed = build_index(register_text(index))

    assert {r["id"]: r["status"] for r in parsed["entries"]} == {
        "1.1": "FALSIFIED", "2.1": "CLOSED"}
    assert parsed["n_passes"] == 2


def test_an_unsplit_register_reads_as_itself(tmp_path):
    index = _write(tmp_path, "OUTSTANDING_ISSUES.md",
                   "## Tier 1\n### 1.1 A thing\n")
    assert register_text(index) == index.read_text(encoding="utf-8")


def test_a_named_file_that_is_absent_fails(tmp_path):
    index = _write(tmp_path, "OUTSTANDING_ISSUES.md", "- issues/01.md\n")
    with pytest.raises(FileNotFoundError):
        register_text(index)
