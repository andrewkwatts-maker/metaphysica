"""Selection rules on synthetic entries, and the pre-registration pins."""
import dataclasses
import inspect
import shutil

import pytest

from metaphysica.modelspace import prereg
from metaphysica.modelspace.layout import GATES, Cause, GateResult, Status, class_of
from metaphysica.modelspace.select import Entry, SelectionError, select

OTHERS = [s for s in Status if s is not Status.PASS]


def result(status):
    cause = Cause.MISSING_CODE if status is Status.NOT_EVALUABLE else None
    return GateResult(status, cause)


def entry(layout_id, passes, declared=0, order=8, rest=Status.FAIL):
    statuses = {g: result(Status.PASS if i < passes else rest) for i, g in enumerate(GATES)}
    return Entry(layout_id, statuses, declared, order, class_of(layout_id))


def test_clear_winner():
    got = select([entry("L0", 1), entry("L1", 2), entry("L4:5", 3, declared=9, order=99)])
    assert got.chosen == "L4:5" and "sole best" in got.reason


@pytest.mark.parametrize("others", [2, 1])
def test_l0_stays_unless_beaten(others):
    got = select([entry("L0", 2, declared=5, order=99), entry("L1", others)])
    assert got.chosen == "L0" and "no layout beats" in got.reason


@pytest.mark.parametrize("a, b, winner, rule", [
    (("L4:1", 1, 9), ("L4:2", 0, 99), "L4:2", "fewest declared"),
    (("L4:1", 0, 48), ("L4:2", 0, 24), "L4:2", "smallest order"),
    (("L4:9", 0, 24), ("L4:10", 0, 24), "L4:10", "dictionary order"),
])
def test_tie_breaks(a, b, winner, rule):
    got = select([entry("L0", 0)] + [entry(i, 2, d, o) for i, d, o in (a, b)])
    assert got.chosen == winner and rule in got.reason


@pytest.mark.parametrize("ids", [("L1", "L2"), ("L3:4", "L4:4"), ("L1", "L4:4")])
def test_unresolved_tie_keeps_l0(ids):
    got = select([entry("L0", 0)] + [entry(i, 2) for i in ids])
    assert got.chosen == "L0" and got.tied == tuple(sorted(ids))


@pytest.mark.parametrize("status", [s for s in OTHERS if s is not Status.ERROR])
def test_only_pass_scores(status):
    other = entry("L1", 1, rest=status)
    assert other.score == 1
    assert select([entry("L0", 1), other]).chosen == "L0"


@pytest.mark.parametrize("bad", ["L0", "L2"])
def test_any_error_blocks_a_change(bad):
    entries = {"L0": entry("L0", 0), "L1": entry("L1", 4), "L2": entry("L2", 1)}
    entries[bad] = entry(bad, 0, rest=Status.ERROR)
    got = select(entries.values())
    assert got.chosen == "L0" and "error in %s" % bad in got.reason


def test_missing_l0_and_duplicates_refused():
    with pytest.raises(SelectionError):
        select([entry("L1", 2)])
    with pytest.raises(SelectionError):
        select([entry("L0", 0), entry("L0", 1)])


def test_missing_or_extra_gate_refused():
    good = entry("L0", 0)
    short = {g: r for g, r in good.statuses.items() if g != "G3"}
    for statuses in (short, {**good.statuses, "G6": result(Status.PASS)}):
        with pytest.raises(SelectionError):
            dataclasses.replace(good, statuses=statuses)


def test_nothing_about_agreement_can_enter():
    assert list(inspect.signature(select).parameters) == ["entries"]
    assert [f.name for f in dataclasses.fields(Entry)] == [
        "layout_id", "statuses", "declared_inputs", "gamma_order", "class_id"]


def _copy_prereg(tmp_path, monkeypatch, transform):
    for name in prereg.PINS:
        shutil.copy(prereg.SEARCH_DIR / name, tmp_path / name)
        data = (tmp_path / name).read_bytes().replace(b"\r\n", b"\n")
        (tmp_path / name).write_bytes(transform(data))
    monkeypatch.setattr(prereg, "SEARCH_DIR", tmp_path)


def test_crlf_copy_is_the_same_text(tmp_path, monkeypatch):
    _copy_prereg(tmp_path, monkeypatch, lambda d: d.replace(b"\n", b"\r\n"))
    prereg.verify()


@pytest.mark.parametrize("name", list(prereg.PINS))
def test_altered_file_refused(tmp_path, monkeypatch, name):
    _copy_prereg(tmp_path, monkeypatch, lambda d: d)
    (tmp_path / name).write_bytes((tmp_path / name).read_bytes() + b"edit\n")
    with pytest.raises(prereg.PreregError):
        select([entry("L0", 0)])
    (tmp_path / name).unlink()
    with pytest.raises(prereg.PreregError):
        prereg.verify()
