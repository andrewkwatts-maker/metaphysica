"""The issues index reads a split register and never overwrites with nothing."""
from __future__ import annotations

import json

import pytest

from metaphysica.generators.generate_issues_index import main


def _write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _run(tmp_path, register):
    out = tmp_path / "out.json"
    code = main(["--register", str(register), "--out", str(out)])
    return code, out


def test_split_layout_reads_every_file_and_records_sources(tmp_path):
    reg = _write(tmp_path, "OUTSTANDING_ISSUES.md",
                 "See archive/closed.md\n- issues/01.md\n")
    _write(tmp_path, "issues/01.md", "## Tier 1\n\n### 1.1 A thing\n")
    _write(tmp_path, "issues/02_unnamed.md",
           "## Tier 3\n### 3.1 Unlisted\n\n## 2026-02-01 later\nsee 1.1\n")
    _write(tmp_path, "archive/closed.md",
           "## Tier 2\n### 2.1 Done CLOSED\n\n## 2026-01-01 earlier  "
           "(subsection moved from X.md)\nsee 1.1\n")

    code, out = _run(tmp_path, reg)
    index = json.loads(out.read_text(encoding="utf-8"))

    assert code == 0
    assert {r["id"]: (r["source"], r["line"]) for r in index["entries"]} == {
        "1.1": ("issues/01.md", 3), "2.1": ("archive/closed.md", 2),
        "3.1": ("issues/02_unnamed.md", 2)}
    assert [(p["date"], p["title"]) for p in index["passes"]] == [
        ("2026-01-01", "earlier"), ("2026-02-01", "later")]


def test_an_entry_does_not_read_the_next_section(tmp_path):
    reg = _write(tmp_path, "OUTSTANDING_ISSUES.md",
                 "## Tier 2\n### 2.7 Needs a decision\n\n## Sequencing\n"
                 "2.1 CLOSED\n")

    code, out = _run(tmp_path, reg)

    assert code == 0
    assert json.loads(out.read_text(encoding="utf-8"))["entries"][0][
        "status"] == "AUTHOR_RULING"


def test_single_file_layout_still_works(tmp_path):
    reg = _write(tmp_path, "OUTSTANDING_ISSUES.md",
                 "## Tier 1\n### 1.1 A thing\n\n## 2026-01-01 pass\n"
                 "### 1.1 a section, not an entry\n")

    code, out = _run(tmp_path, reg)
    index = json.loads(out.read_text(encoding="utf-8"))

    assert code == 0
    assert (index["n_entries"], index["n_passes"]) == (1, 1)
    assert index["passes"][0]["line"] == 4


@pytest.mark.parametrize("files", [
    {"OUTSTANDING_ISSUES.md": "# index only\n"},
    {"OUTSTANDING_ISSUES.md": "- issues/gone.md\n"},
    {"OUTSTANDING_ISSUES.md": "- issues/01.md\n- issues/02.md\n",
     "issues/01.md": "## Tier 1\n### 1.1 A thing\n",
     "issues/02.md": "## Tier 1\n### 1.1 A thing\n"},
], ids=["zero-entries", "missing-file", "duplicate-entry"])
def test_refusal_leaves_the_old_index_unchanged(tmp_path, capsys, files):
    for name, text in files.items():
        _write(tmp_path, name, text)
    old = _write(tmp_path, "out.json", "old\n")

    code, out = _run(tmp_path, tmp_path / "OUTSTANDING_ISSUES.md")

    assert code == 1
    assert out == old and old.read_text(encoding="utf-8") == "old\n"
    assert "REFUSED" in capsys.readouterr().out
