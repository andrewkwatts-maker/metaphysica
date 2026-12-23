"""The round 2 closure table: computed steps, controls, and the published document."""
from fractions import Fraction
from pathlib import Path

import pytest
import sympy as sp

from metaphysica.modelspace import closure_table as ct

DOC = Path(__file__).parents[2] / "docs/plan/programme/search/CLOSURE_SCORES_2.md"


def test_no_path_is_closed_and_each_names_a_failure():
    rows = ct.candidates()
    assert len(rows) == 8
    assert not any(ct.is_closed(c) for c in rows)
    assert [c.first_failure for c in rows] == ["K2", "K3", "K3", "K6", "K4", "K4", "K3", "K4"]


def test_a_path_that_passes_everything_would_be_closed():
    """Control: the table can say yes, and one provisional step is enough for no."""
    steps = {k: ("PASS", "control") for k in ct.STEPS}
    assert ct.is_closed(ct.Candidate("control", steps))
    steps["K5"] = ("PROVISIONAL", "control")
    assert not ct.is_closed(ct.Candidate("control", steps))


def test_bad_entries_are_refused():
    steps = {k: ("PASS", "x") for k in ct.STEPS}
    with pytest.raises(ValueError):
        ct.Candidate("bad", {**steps, "K1": ("MAYBE", "x")})
    with pytest.raises(ValueError):
        ct.Candidate("short", {"K1": ("PASS", "x")})
    with pytest.raises(ValueError):
        ct.allowed_minima("no_such_action", 0, (0,))


@pytest.mark.parametrize("f2", [Fraction(1), Fraction(7, 3)])
def test_freund_rubin_ratio_does_not_depend_on_the_flux(f2):
    assert ct.freund_rubin(f2)["size_ratio_sq"] == 4


def test_freund_rubin_agrees_with_the_volume_potential():
    """Second route: V = L^-7 (-R/2 + c L^-14), R = 42/L^2, V = -3/l_E^2, l^2 = l_E^2/L^7."""
    size, c = sp.symbols("L c", positive=True)
    v = size**-7 * (-21 * size**-2 + c * size**-14)
    c_min = sp.solve(sp.diff(v, size), c)[0]
    assert sp.simplify(sp.diff(v, size, 2).subs(c, c_min)).is_positive
    ads_sq = -3 / v.subs(c, c_min) / size**7
    assert sp.simplify(size**2 / ads_sq) == ct.freund_rubin()["size_ratio_sq"]


def test_scan_counts_cover_every_class():
    assert sum(ct.S3_COUNTS.values()) == 740


def test_document_carries_the_computed_table():
    assert ct.render() in DOC.read_text(encoding="utf-8")
