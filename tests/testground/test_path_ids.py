"""T9, T11: one id function; named, retired and changed selections."""
import json
import re

import pytest

from metaphysica.testground import cli
from metaphysica.testground.results import path_ids
from metaphysica.testground.results.path_ids import (PATH_ID, SweepContext,
                                                     check_named_unchanged,
                                                     digest_of, load_named,
                                                     path_id, requested_singles,
                                                     retired)
from metaphysica.testground.switches.model import Fork
from metaphysica.testground.sweep.selections import (constrained_singles, label,
                                                     single_selections)
from tests.testground import test_2c_support as tiny


def _forks(extra=None):
    out = dict(tiny.forks())
    if extra:
        out[extra.id] = extra
    return out


def test_every_pm_id_matches_and_repairs_take_the_requested_single():
    context = path_ids.pm_context()
    singles = single_selections(context.forks)
    for single in singles:
        ((fork, option),) = single.items()
        assert context.id_of(single) == "%s--%s" % (fork, option)
    for repaired, single in context.requested.items():
        pair = dict(p.split("=") for p in repaired.split(","))
        ((fork, option),) = single.items()
        assert context.id_of(pair) == "%s--%s" % (fork, option)
        assert len(pair) == 2
    assert context.id_of({}) == "main"
    ids = [context.id_of(s) for s in singles]
    assert all(PATH_ID.match(i) for i in ids) and len(set(ids)) == len(ids)


def test_a_new_fork_at_its_legacy_default_changes_no_id():
    stub = Fork("zz_new", "new?", "test",
                [tiny._option("legacy", True), tiny._option("other")],
                status="open", binding="call_time")
    before, after = _forks(), _forks(stub)
    for sel in ({}, {"mode": "b"}, {"mode": "b", "seed": "high"}):
        with_new = {**sel, "zz_new": "legacy"}
        assert path_id(with_new, {}, forks=after) == path_id(sel, {}, forks=before)
        assert digest_of(with_new, after) == digest_of(sel, before)


def test_kinds_of_id():
    forks = _forks()
    pair = {"mode": "b", "seed": "high"}
    assert re.match(r"^x_[0-9a-f]{12}$", path_id(pair, {}, forks=forks))
    assert path_id(pair, {"mine": pair}, forks=forks) == "c_mine"
    assert path_id(pair, {"mine": pair}, {"mode": "b"}, forks) == "mode--b"
    with pytest.raises(ValueError):
        path_id(pair, {}, {"mode": "c"}, forks)
    with pytest.raises(ValueError, match="unknown fork"):
        path_id({"nope": "a"}, {}, forks=forks)


def _named_file(tmp_path, data):
    path = tmp_path / "named_paths.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_a_good_named_entry_loads(tmp_path):
    entry = {"mode": "b", "seed": "high"}
    assert load_named(_named_file(tmp_path, {"ok": entry}), _forks(), {}) \
        == {"ok": entry}


@pytest.mark.parametrize("entry", [
    {"mode": "zzz"}, {"nofork": "a"}, {"mode": "b"}, {}, ["mode"]])
def test_a_bad_named_entry_fails_with_its_slug(tmp_path, entry):
    with pytest.raises(ValueError, match="bad_one"):
        load_named(_named_file(tmp_path, {"bad_one": entry}), _forks(), {})


def test_duplicate_or_repaired_selections_cannot_be_named(tmp_path):
    pair = {"mode": "b", "seed": "high"}
    with pytest.raises(ValueError, match="'two'"):
        load_named(_named_file(tmp_path, {"one": pair, "two": pair}), _forks(), {})
    with pytest.raises(ValueError, match="one"):
        load_named(_named_file(tmp_path, {"one": pair}), _forks(),
                   {label(pair): {"mode": "b"}})
    with pytest.raises(ValueError, match="bad slug"):
        load_named(_named_file(tmp_path, {"bad slug": pair}), _forks(), {})


def test_the_shipped_named_file_is_valid():
    assert (path_ids.THEORIES / "pm" / path_ids.NAMED_FILE).is_file()
    path_ids.pm_context()


def test_a_changed_c_selection_is_refused():
    pair = {"mode": "b", "seed": "high"}
    context = SweepContext(_forks(), {"mine": pair})
    same = [{"id": "c_mine", "selection_id": digest_of(pair, context.forks)}]
    check_named_unchanged(same, context)
    with pytest.raises(ValueError, match="c_mine"):
        check_named_unchanged([{"id": "c_mine", "selection_id": "0" * 12}], context)


def test_a_single_whose_option_became_the_default_is_retired():
    previous = [{"id": "main"}, {"id": "mode--a"}, {"id": "mode--b"},
                {"id": "c_x"}]
    assert retired(previous, _forks()) == ["mode--a"]


def test_two_singles_with_one_repair_fail():
    from metaphysica.testground.constraints import Excludes
    why = dict(rationale="t", source="t")
    cons = [Excludes("mode", "b", "seed", "low", **why),
            Excludes("seed", "high", "mode", "a", **why)]
    forks = {k: v for k, v in _forks().items()}
    forks["mode"] = Fork("mode", "m", "t",
                         [tiny._option("a", True), tiny._option("b")],
                         status="open", binding="call_time")
    assert constrained_singles(forks, single_selections(forks), cons).repaired
    with pytest.raises(ValueError, match="repairs both"):
        requested_singles(forks, cons)


def test_dry_run_runs_refused_singles_and_counts_from_the_catalogue(tmp_path, capsys):
    context = path_ids.pm_context()
    from metaphysica.theories.pm import PmSwitches
    singles = single_selections(context.forks)
    plan = constrained_singles(context.forks, singles,
                               list(PmSwitches().constraints()))
    args = ["sweep", "--theory", "pm", "--singles", "--include-refused", "--named",
            "--dry-run", "--runs-dir", str(tmp_path / "runs"),
            "--fingerprint-root", str(tmp_path)]
    assert cli.main(args) == 0
    lines = [ln for ln in capsys.readouterr().out.splitlines()
             if not ln.startswith(("repaired:", "refused:", "named:"))
             and "nothing run" not in ln]
    assert lines[0] == "main"
    assert len(lines) == 1 + len(plan.selections) + len(plan.refused) \
        + len(context.named)
    assert sum("[repair of " in ln for ln in lines) == len(plan.repaired)
    assert sum("[refused single" in ln for ln in lines) == len(plan.refused)
    assert not (tmp_path / "runs").exists()


def test_include_refused_needs_singles(tmp_path):
    assert cli.main(["sweep", "--theory", "pm", "--named", "--include-refused",
                     "--dry-run", "--runs-dir", str(tmp_path),
                     "--fingerprint-root", str(tmp_path)]) != 0
