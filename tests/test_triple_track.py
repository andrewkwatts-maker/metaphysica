"""Triple-track CI gate (Phase E.7).

Walks every formula registered by every ``simulations.PM`` simulation and
runs :func:`triple_assert` on it. Fully-migrated formulas (those carrying
``arithma`` + ``eml`` + ``value``, or one symbolic leg + value) are
exercised unconditionally. Formulas still in the legacy float-only / no-
value state are individually skipped with a clear reason, so the suite
stays green while the migration is in progress.

Any disagreement between Arithma, EML, and the canonical float fails
loudly with the full :class:`FormulaConsistencyError` message — which is
the whole point of the gate.
"""
from __future__ import annotations

import importlib
import pkgutil
import sys
import warnings
from typing import Any, List, Tuple

import pytest


# ── Discovery ────────────────────────────────────────────────────────────────


def _iter_pm_modules():
    import metaphysica.simulations.PM as pm_pkg
    for info in pkgutil.walk_packages(pm_pkg.__path__, prefix="metaphysica.simulations.PM."):
        yield info.name


def _collect_formulas() -> List[Tuple[str, str, Any]]:
    """Return ``(module, formula_id, Formula)`` triples for every simulation
    that defines :meth:`get_formulas`."""
    from metaphysica.simulations.base import SimulationBase

    triples: List[Tuple[str, str, Any]] = []
    seen = set()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for mod_name in _iter_pm_modules():
            try:
                mod = importlib.import_module(mod_name)
            except Exception:
                continue
            for attr in dir(mod):
                try:
                    obj = getattr(mod, attr)
                except Exception:
                    continue
                if not isinstance(obj, type):
                    continue
                if obj is SimulationBase or not issubclass(obj, SimulationBase):
                    continue
                try:
                    sim = obj()
                except Exception:
                    continue
                getter = getattr(sim, "get_formulas", None)
                if not callable(getter):
                    continue
                try:
                    fs = getter() or []
                except Exception:
                    continue
                for f in fs:
                    if f is None or not hasattr(f, "id"):
                        continue
                    if f.id in seen:
                        continue
                    seen.add(f.id)
                    triples.append((mod_name, f.id, f))
    return triples


_FORMULAS = _collect_formulas()


# ── Pytest collection helpers ────────────────────────────────────────────────


def _can_triple_check(formula) -> bool:
    """Return True when the formula has enough data to run triple_assert.

    ``triple_assert`` needs at least one symbolic view AND a canonical
    float value. Anything less is a migration TODO, not a test failure.

    A symbolic view only counts if its BACKING PACKAGE is installed --
    mirroring triple_assert's own availability logic. Checking `is not None`
    alone was not enough: it let a formula through whose only view was an EML
    tree, on a machine where EML is not installed, and triple_assert then
    raised "no symbolic view available". That is a missing optional extra,
    not a broken derivation, so it must skip rather than fail.
    """
    from metaphysica.simulations.core.triple_validator import (
        _ARITHMA_OK,
        _EML_OK,
    )

    has_a = getattr(formula, "arithma", None) is not None and _ARITHMA_OK
    has_e = getattr(formula, "eml", None) is not None and _EML_OK
    has_v = getattr(formula, "value", None) is not None
    return has_v and (has_a or has_e)


def _ids() -> List[str]:
    return [fid for _, fid, _ in _FORMULAS]


# ── The actual test ──────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "module_name, formula_id, formula",
    _FORMULAS,
    ids=_ids() or ["no-formulas-collected"],
)
def test_triple_track(module_name: str, formula_id: str, formula: Any) -> None:
    """For every formula that has finished triple-track migration,
    Arithma + EML + float must agree at registration tolerances.

    Formulas still missing one or more legs are skipped with a reason so
    the migration progress is auditable from the test report.

    RULED DIVERGENCES (2026-09-22): the b3_seed adoption moved every
    b_3-consuming expression while chi_eff stays unruled, so a MEASURED
    subset of formulas legitimately disagrees across tracks -- the recorded,
    published cost of the ruling. Those formulas live in
    core/ruled_divergences with a reason each, and the gate here is
    TWO-DIRECTIONAL: a formula outside the ledger must agree at 1e-12, and a
    formula inside it must ACTUALLY diverge -- a healed row left in the
    ledger fails, because keeping it there would mask the next real
    regression behind a stale excuse."""
    if not _can_triple_check(formula):
        pytest.skip(f"not yet triple-tracked ({formula_id})")
    from metaphysica.simulations.core.ruled_divergences import (
        divergence_reason,
    )
    from metaphysica.simulations.core.triple_validator import triple_assert

    reason = divergence_reason(formula_id)
    if reason is None:
        triple_assert(
            formula.arithma,
            formula.eml,
            float(formula.value),
            env=getattr(formula, "triple_env", None) or {},
            rel=getattr(formula, "triple_rel", 1e-12),
            abs_=getattr(formula, "triple_abs", 0.0),
            name=formula_id,
        )
        return

    # In the ledger: the divergence must be REAL, or the entry is stale.
    try:
        triple_assert(
            formula.arithma,
            formula.eml,
            float(formula.value),
            env=getattr(formula, "triple_env", None) or {},
            rel=getattr(formula, "triple_rel", 1e-12),
            abs_=getattr(formula, "triple_abs", 0.0),
            name=formula_id,
        )
    except AssertionError:
        return  # diverges as recorded -- the honest state until retired
    pytest.fail(
        "%s is listed in RULED_DIVERGENCES but its three tracks now AGREE. "
        "The row healed; remove it from the ledger (and record the healing "
        "on the register) so the gate can protect it again. Reason on file: "
        "%s" % (formula_id, reason)
    )


def test_at_least_one_formula_was_collected() -> None:
    """Sanity check the discovery pipeline didn't silently collect zero
    formulas (which would make the parametrized test vacuously pass)."""
    assert len(_FORMULAS) > 0, (
        "No formulas collected from simulations.PM.*; "
        "the discovery loop is broken."
    )


@pytest.mark.parametrize(
    "formula_id",
    ["alpha-leak-coupling", "racetrack-moduli-vev", "torsional-leakage"],
)
def test_healed_row_tracks_follow_the_seed(formula_id: str) -> None:
    """A retired b_3 row agrees at the path seed, not by a return to 24."""
    from metaphysica.simulations.core.triple_validator import (
        _ARITHMA_OK,
        FormulaConsistencyError,
        triple_assert,
    )

    if not _ARITHMA_OK:
        pytest.skip("arithma not installed")
    formula = next(f for _, fid, f in _FORMULAS if fid == formula_id)
    value = float(formula.value)
    triple_assert(formula.arithma, formula.eml, value, name=formula_id)
    with pytest.raises(FormulaConsistencyError):
        triple_assert(formula.arithma, None, value, env={"b3": 24.0},
                      name=formula_id)
