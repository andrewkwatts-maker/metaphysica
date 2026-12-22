"""P4b-03 (D-030): the bulk Weyl spinor's kinetic term is the non-vanishing holomorphic one."""

from __future__ import annotations

import pytest

from metaphysica.actions.field_equations import field_equations
from metaphysica.simulations.core import variants
from metaphysica.simulations.PM.gauge import master_ladder as ML
from metaphysica.simulations.PM.gauge import master_ladder_steps as S
from metaphysica.simulations.PM.validation import consistency_beacons as CB

FORK = "action_bulk_spinor"
CHECK = "spinor_bilinear:A26:psi_kin"


def _under(option):
    with variants.forced({FORK: option}):
        return ML.report()


def _kinetic(report):
    return [c for s in report["ladder"]["steps"] for c in s["checks"] if c["id"] == CHECK]


def test_resolve_returns_the_holomorphic_option_and_no_option_is_removed():
    assert variants.resolve(FORK) == "weyl_holomorphic"
    fork = variants.FORKS[FORK]
    assert set(fork.option_ids()) == {"weyl_holomorphic", "weyl", "dirac"}
    assert [o.id for o in fork.options if o.adopted] == ["weyl_holomorphic"]


def test_default_kinetic_term_is_holomorphic_and_passes():
    report = ML.report()
    assert [c["holds"] for c in _kinetic(report)] == [True]
    assert CHECK not in report["failing_checks"]
    assert report["ladder"]["verdict"] == "owner_item_6"


def test_forcing_weyl_gives_the_failing_kinetic_check():
    report = _under("weyl")
    assert [c["holds"] for c in _kinetic(report)] == [False]
    assert CHECK in report["failing_checks"]
    assert report["ladder"]["verdict"] == CHECK


def test_dirac_passes():
    report = _under("dirac")
    assert CHECK not in report["failing_checks"]
    assert report["ladder"]["verdict"] == "owner_item_6"


def test_holomorphic_bulk_has_a_field_equation_and_4096_components():
    bulk = S.action_26("weyl_holomorphic", 24, "mostly_plus")
    assert bulk.field("Psi").components == 4096
    assert not {"psi_mass", "psi_quartic"} & {t.id for t in bulk.terms}
    assert "Psi" in field_equations(_free(bulk))
    with variants.forced({FORK: "weyl_holomorphic"}):
        assert CB._bulk_spinor_components(26) == ("weyl_holomorphic", 4096)


def _free(bulk):
    """Gravity and the spinor only: `field_equations` covers free actions."""
    from dataclasses import replace

    fields = tuple(f for f in bulk.fields if f.name in ("G", "Psi"))
    return replace(bulk, fields=fields,
                   terms=tuple(t for t in bulk.terms if t.id in ("R", "psi_kin")))


def test_unknown_spinor_option_raises():
    with pytest.raises(ValueError):
        S.action_26("majorana", 24, "mostly_plus")


def test_option_text_states_what_it_buys_and_leaves_open():
    option = next(o for o in variants.FORKS[FORK].options if o.id == "weyl_holomorphic")
    assert "non-zero" in option.consequence and "reality of the action" in option.consequence
