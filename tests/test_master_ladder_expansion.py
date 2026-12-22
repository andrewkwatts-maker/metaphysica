"""The consistency and expansion entries of the ladder report: present, honest, uncounted."""

from __future__ import annotations

import copy
import json

import pytest

from metaphysica.simulations.core import variants
from metaphysica.simulations.PM.gauge import master_ladder as ML
from metaphysica.simulations.PM.gauge import master_ladder_consistency as C
from metaphysica.simulations.PM.gauge import master_ladder_declared as D
from metaphysica.simulations.PM.gauge import master_ladder_expansion as X
from metaphysica.theories.pm import ranking

OFF = {"action_matter_sector": "none", "action_vacuum_sector": "none"}
NEW = ("consistency", "expansion")


@pytest.fixture(scope="module")
def on():
    return ML.report()


def test_both_none_leaves_the_report_without_the_new_keys(monkeypatch):
    def refuse(*args):
        raise AssertionError("blocks() called under (none, none)")

    monkeypatch.setattr(X, "blocks", refuse)
    with variants.forced(OFF):
        off = ML.report()
    assert not set(NEW) & set(off) and "declared_sector" not in off


def test_consistency_and_controls_are_reported(on):
    block = on["consistency"]
    assert list(block["checks"]) == list(C.CHECK_IDS)
    assert set(block["controls"]) == set(C.CHECK_IDS)
    assert [c for c, r in block["controls"].items() if r["holds"] is not False] == []


def test_inputs_come_from_the_engine_sources_with_statuses(on):
    rows = on["expansion"]["inputs"]
    assert rows["w0"]["value"] == pytest.approx(-23 / 24)
    assert "dark_energy_betti = b3_24" in rows["w0"]["source"]
    assert (rows["omega_m"]["value"], rows["omega_r"]["value"]) == (0.315, 8.5e-05)
    assert {k: v["status"] for k, v in rows.items()} == {
        "w0": "input", "omega_m": "input", "omega_r": "input",
        "V0": "FITTED", "lambda_chi": "FITTED"}


def test_computed_w_a_is_compared_with_the_published_one(on):
    block = on["expansion"]
    computed, published = block["outputs"]["w_a"], block["published_w_a"]["value"]
    assert published == pytest.approx(-1 / 24 ** 0.5)
    assert computed == pytest.approx(-0.0587, abs=1e-3)
    assert block["difference"] == pytest.approx(computed - published)
    assert block["tolerance"] == 0.005 and block["agrees_with_published"] is False
    assert any("does not agree" in n for n in block["notes"])
    assert block["outputs"]["z_equality"] > block["outputs"]["z_acceleration"] > 0


def test_agreement_is_judged_at_the_tolerance():
    near = X._comparison("exp", -0.200, -0.204, -0.958)
    assert near["agrees_with_published"] is True and near["notes"] == []
    assert X._comparison("exp", -0.198, -0.204, -0.958)["agrees_with_published"] is False


def test_another_betti_option_moves_w0_and_w_a(on):
    with variants.forced({"dark_energy_betti": "b3_live"}):
        live = ML.report()["expansion"]
    assert live["inputs"]["w0"]["value"] == pytest.approx(-42 / 43)
    assert "b3_live" in live["inputs"]["w0"]["source"]
    assert live["outputs"]["w_a"] > on["expansion"]["outputs"]["w_a"] + 0.01
    assert live["published_w_a"] == on["expansion"]["published_w_a"]


def test_constant_lambda_says_w0_is_minus_one():
    with variants.forced({"action_vacuum_sector": D.CONSTANT_LAMBDA}):
        block = ML.report()["expansion"]
    assert block["outputs"]["w0"] == pytest.approx(-1.0)
    assert any("w0 = -1" in n and "-0.958333" in n for n in block["notes"])
    assert "lambda_chi" not in block["inputs"]


def test_no_vacuum_term_has_no_w_a_to_compare():
    with variants.forced({"action_vacuum_sector": D.NONE}):
        block = ML.report()["expansion"]
    assert block["outputs"]["w_a"] is None and block["agrees_with_published"] is None
    assert list(block["inputs"]) == ["w0", "omega_m", "omega_r"]


def test_new_entries_change_no_count_and_no_ranking(on, monkeypatch):
    monkeypatch.setattr(X, "blocks", lambda *args: {})
    without = ML.report()
    assert not set(NEW) & set(without)
    for key in ("established_counts", "failing_checks", "counts"):
        assert on[key] == without[key]
    stripped = {k: v for k, v in on.items() if k not in NEW}
    assert ranking.ladder_of(copy.deepcopy(on)) == ranking.ladder_of(stripped)


def test_the_report_is_json_ready(on):
    part = {k: on[k] for k in NEW}
    assert json.loads(json.dumps(part, allow_nan=False)) == part


def test_the_exponential_fit_is_run_once(monkeypatch):
    calls = []
    real = C.fit_scalar_background
    monkeypatch.setattr(C, "fit_scalar_background",
                        lambda *a: calls.append(a) or real(*a))
    C._fitted.cache_clear()
    ML.report()
    ML.report()
    assert len(calls) == 1
