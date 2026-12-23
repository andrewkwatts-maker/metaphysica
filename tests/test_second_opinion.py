"""The Gemini reviewer refuses bad input, hides personal data and never promotes a finding."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "second_opinion.py"
SOURCE = "The flat sector gives seven classes.\n  Each component adds\n three more."


@pytest.fixture(scope="module")
def tool():
    spec = importlib.util.spec_from_file_location("second_opinion", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_names_and_emails_are_removed(tool):
    text = 'Copyright (c) 2025-2026 Jane Q Doe. All rights reserved.\nBy Jane Q Doe, jane@example.org'
    clean = tool.redact(text)
    assert "Jane" not in clean and "example.org" not in clean


def test_an_untracked_file_is_refused(tool, tmp_path):
    path = tmp_path / "private.txt"
    path.write_text("x" * 1000, encoding="utf-8")
    with pytest.raises(ValueError, match="not tracked"):
        tool.read_tracked(path)


def test_missing_material_is_refused(tool, monkeypatch):
    monkeypatch.setattr(tool, "MIN_CHARS", 10**9)
    with pytest.raises(ValueError, match="characters"):
        tool.read_tracked(SCRIPT)


def test_only_quotable_findings_become_leads_and_stay_unverified(tool):
    real = {"quote": "Each component adds three more.", "claim": "why three"}
    invented = {"quote": "The theory is proven.", "claim": "overclaim"}
    result = tool.sort_findings([real, invented, {"claim": "no quote"}], SOURCE)
    assert result["leads"] == [{**real, "status": "UNVERIFIED"}]
    assert len(result["discarded_quote_not_in_source"]) == 2
    assert result["control_caught"] is False


@pytest.mark.parametrize("claim, caught", [("it is 43, not 45", True), ("unclear wording", False)])
def test_the_planted_error_counts_only_when_corrected(tool, claim, caught):
    result = tool.sort_findings([{"quote": tool.CONTROL_QUOTE, "claim": claim}], SOURCE)
    assert result["control_caught"] is caught and result["leads"] == []


def test_the_prompt_carries_the_material_and_the_planted_error(tool):
    for lens in tool.LENSES:
        prompt = tool.build_prompt("a.py", SOURCE, lens)
        assert SOURCE in prompt and tool.CONTROL in prompt


def test_a_cut_off_reply_is_an_error(tool, monkeypatch):
    monkeypatch.setattr(tool, "call", lambda *a: {"candidates": [{"finishReason": "MAX_TOKENS"}]})
    with pytest.raises(RuntimeError, match="incomplete"):
        tool.ask("m", "k", "p")


def test_a_run_writes_one_report_and_flags_a_missed_control(tool, monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(tool, "ask", lambda *a: [])
    tool.main(["--model", "m", "--out", str(tmp_path), str(SCRIPT)])
    (report,) = tmp_path.glob("*.json")
    assert json.loads(report.read_text(encoding="utf-8"))["file"] == "scripts/second_opinion.py"
    assert "test-key" not in report.read_text(encoding="utf-8")
    assert "MISSED THE PLANTED ERROR" in capsys.readouterr().out
