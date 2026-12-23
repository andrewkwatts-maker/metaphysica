"""PM manifest entries (P9 section 4): no-go labels, repairs, combinations."""
import pytest

from metaphysica.simulations.core import variants
from metaphysica.testground.constraints import Excludes
from metaphysica.testground.results import index, path_ids
from metaphysica.testground.results.path_ids import departures_of
from metaphysica.theories.pm import results


def _non_default(want_disabled):
    for fid, fork in sorted(variants.FORKS.items()):
        for opt in fork.options:
            refuted = opt.status == variants.DISABLED
            if opt.id != fork.default() and refuted == want_disabled \
                    and not opt.requires and not opt.excludes:
                return fid, opt
    pytest.fail("the catalogue has no such option")


def _rec(departures, path, fork=None, option=None, repair=None):
    return {"path": path, "fork": fork, "option": option,
            "departures": departures, "repair": repair or {}}


def test_a_disabled_departure_is_no_go_with_its_reason():
    fid, opt = _non_default(True)
    entry = results.path_entry(_rec({fid: opt.id}, "%s--%s" % (fid, opt.id),
                                    fid, opt.id))
    assert entry["nogo"]["is"] and entry["nogo"]["kind"] == "disabled"
    assert (opt.kill_condition or opt.consequence) in entry["nogo"]["reasons"]
    assert entry["nogo"]["certainty"] in ("certain", "reassessable")
    assert set(opt.decision_refs) <= set(entry["decision_refs"])


def test_a_broken_constraint_is_no_go(monkeypatch):
    fid, opt = _non_default(False)
    broken = Excludes(fid, opt.id, fid, opt.id, "why", "test")
    monkeypatch.setattr(results, "constraints_from_options", lambda f: [broken])
    nogo = results.nogo_of({fid: opt.id})[0]
    assert nogo["is"] and nogo["kind"] == "constraint"
    assert "why" in nogo["reasons"][0] and nogo["certainty"] is None


def test_main_is_not_no_go():
    assert results.main_entry()["nogo"]["is"] is False


def test_combo_and_repair_entries():
    fid, opt = _non_default(False)
    combo = results.path_entry(_rec({fid: opt.id}, "x_abc"))
    assert combo["deviation"] is None and combo["summary"] == opt.summary
    assert combo["label"] == "%s = %s" % (fid, opt.id)
    assert combo["selection"][fid] == opt.id
    named = results.path_entry(_rec({fid: opt.id}, "c_two_words"))
    assert named["label"] == "two words"
    single = results.path_entry(_rec({fid: opt.id}, "%s--%s" % (fid, opt.id),
                                     fid, opt.id, {"g": "o"}))
    assert single["label"].endswith("(repaired with g = o)")
    assert single["deviation"]["fork"] == fid


def test_real_inactive_options_name_their_gate():
    forks = path_ids.pm_context().forks
    rows = {r["id"]: r for r in index.inactive_rows(forks)}
    row = rows["joyce_contribution_table--supplied"]
    assert {"fork": "b3_origin", "option": "joyce_twisted_sector"} \
        in row["requires"]
    assert departures_of({"joyce_contribution_table": "supplied"}, forks) == {}
