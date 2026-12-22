"""A conclusion drawn from a frozen value is a bug report, not a result.

Four seed-blind writers were found one at a time by four different
accidents. This pins the detector that searches for the CLASS, and the
re-assessment it forced: each headline cost of the b3_seed adoption was
put through it, and one did not survive (the axion ceiling breach is a
prediction about a pending fix, not a published reading).

The run is expensive -- two full pipeline executions in fresh subprocesses,
because the registry is a per-process singleton and in-process flipping
would make every row look frozen. Marked slow; the cheap structural tests
run always.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import pytest

from metaphysica.simulations.core.seed_blindness import (
    classify_rows,
    rows_under_both_seeds,
    seed_blindness_report,
)

#: MEASURED 2026-09-22: 786 rows compared, 135 FROZEN_CLAIM. A ceiling, not
#: a target -- many FROZEN_CLAIMs are correct (geometry.D_bulk and the other
#: disentangled bulk-24s are SUPPOSED to stay put). It may fall, never rise.
#:
#: MOVED 2026-10-26 to 137, every change read. In: ckm.delta_cp,
#: algebra.gaugino_cabibbo_refined, cosmology.breathing_mode_vev,
#: cosmology.epsilon_KK -- constants whose descriptions now SAY they were
#: calibrated at the off-path seed b_3 = 24 or that TCS excludes the adopted
#: b_3 (C4 labelling, 0b429d4 and later). Naming the seed is what the token
#: match counts; the values are rightly frozen. Out: topology.modular_weight,
#: yukawa.n_generations.
_FROZEN_CEILING = 137


@pytest.fixture(scope="module")
def seed_rows():
    """One harvest per seed, shared by the slow checks: the pipeline is
    deterministic, and each check used to repeat both runs."""
    return rows_under_both_seeds()


def test_the_classifier_separates_the_three_cases():
    """Cheap and structural: it must not put everything in one bucket."""
    at_24 = {
        "moves": {"value": 24, "claims_b3": True},
        "frozen_but_claims": {"value": 7.0, "claims_b3": True},
        "static_and_silent": {"value": 1.0, "claims_b3": False},
    }
    at_43 = {
        "moves": {"value": 43, "claims_b3": True},
        "frozen_but_claims": {"value": 7.0, "claims_b3": True},
        "static_and_silent": {"value": 1.0, "claims_b3": False},
    }
    out = classify_rows(at_24, at_43)
    assert out["MOVED"] == ["moves"]
    assert out["FROZEN_CLAIM"] == ["frozen_but_claims"]
    assert out["STATIC"] == ["static_and_silent"]


def test_a_row_that_moves_is_never_called_frozen():
    """The detector's one-way guarantee."""
    out = classify_rows(
        {"x": {"value": 1.0, "claims_b3": True}},
        {"x": {"value": 2.0, "claims_b3": True}},
    )
    assert out["FROZEN_CLAIM"] == []
    assert out["MOVED"] == ["x"]


@pytest.mark.slow
def test_the_frozen_claim_count_does_not_rise(seed_rows):
    report = seed_blindness_report(seed_rows)
    if not report.get("available"):
        pytest.skip("harvest unavailable: %s" % str(report.get("reason"))[:120])
    assert report["n_frozen_claim"] <= _FROZEN_CEILING, (
        "rows claiming b_3 but not moving rose to %d, above the measured "
        "ceiling of %d. A new frozen claim is a seed-blind writer until "
        "someone reads it and says otherwise: %s"
        % (report["n_frozen_claim"], _FROZEN_CEILING,
           report["frozen_claims"][-8:])
    )


@pytest.mark.slow
def test_the_seed_actually_reaches_a_large_part_of_the_pipeline(seed_rows):
    """A detector over a pipeline that ignores the seed would be vacuous.

    MEASURED 2026-09-22: 182 of 786 rows move. If this collapses, the fork
    stopped propagating and every 'cost of the adoption' on the register
    needs re-deriving before it can be believed.
    """
    report = seed_blindness_report(seed_rows)
    if not report.get("available"):
        pytest.skip("harvest unavailable: %s" % str(report.get("reason"))[:120])
    assert report["n_moved"] >= 150, (
        "only %d rows move with the seed (was 182); the fork's reach "
        "shrank and the adoption's recorded costs must be re-measured"
        % report["n_moved"]
    )


@pytest.mark.slow
def test_the_confirmed_costs_really_move(seed_rows):
    """The re-assessment, pinned: eta_B and m_higgs_local are PHYSICS.

    Both were in doubt for the same reason the axion claim failed -- a
    value can look like a cost while being frozen. These two move; the
    axion status string does not, and that asymmetry is the finding.
    """
    at_24, at_43 = seed_rows
    if "error" in at_24 or "error" in at_43:
        pytest.skip("harvest unavailable")

    for name in ("cosmology.eta_B", "higgs.m_higgs_local"):
        if name not in at_24 or name not in at_43:
            continue
        assert at_24[name]["value"] != at_43[name]["value"], (
            "%s no longer moves with the seed, so the cost recorded for it "
            "on the register is a frozen value wearing a result" % name
        )

    # DEBT (a) CLOSED 2026-09-22, and this assertion is flipped rather than
    # deleted. It used to require the axion status string to be IDENTICAL
    # under both seeds, which is what a frozen literal does and is why the
    # 2.69e-11 ceiling breach was correctly refused as a published cost:
    # the pipeline was not reporting it.
    #
    # The module now resolves b_3 through resolve_flavour_b3() and computes
    # the verdict, so the row MOVES -- and the breach is published. The
    # register's correction ("it stays on the books as the expected
    # consequence of debt (a), and becomes a published cost only when that
    # debt closes") is satisfied by exactly this change.
    status_row = "particle.axion_photon_coupling_status"
    if status_row in at_24 and status_row in at_43:
        assert at_24[status_row]["value"] != at_43[status_row]["value"], (
            "the axion status string is frozen again -- it reads the same "
            "under both seeds, so debt (a) has regressed and the ceiling "
            "breach has stopped being a published cost"
        )
        assert "lies within" in str(at_24[status_row]["value"]), \
            at_24[status_row]["value"]
        assert "ABOVE the BabyIAXO" in str(at_43[status_row]["value"]), (
            "the adopted branch no longer reports the BabyIAXO ceiling "
            "breach: %r" % at_43[status_row]["value"]
        )


def test_the_harvest_does_not_write_into_the_callers_cwd(monkeypatch):
    """The harvest run writes AutoGenerated/ into its cwd. Run in the
    caller's cwd, it left partial artifacts that later tests read as the
    build, so test_superseded_geometry_prose failed only in the full suite."""
    import os
    import subprocess
    from metaphysica.simulations.core import seed_blindness as sb

    seen = {}

    def fake_run(cmd, cwd=None, env=None, **kw):
        seen["cwd"], seen["pythonpath"] = cwd, env["PYTHONPATH"]
        seen["out"] = env.get("METAPHYSICA_OUT")
        seen["encoding"] = kw.get("encoding")
        return subprocess.CompletedProcess(cmd, 1, "", "stub")

    monkeypatch.setattr(sb.subprocess, "run", fake_run)
    monkeypatch.setenv("METAPHYSICA_OUT", os.getcwd())
    sb.rows_under_seed("24")
    assert seen["cwd"] and os.path.abspath(seen["cwd"]) != os.getcwd()
    # The inherited METAPHYSICA_OUT outranks cwd; it must point at scratch too.
    assert seen["out"] == seen["cwd"]
    # Windows' default cp1252 cannot decode the run's UTF-8 output.
    assert seen["encoding"] == "utf-8"
    assert not os.path.exists(seen["cwd"]), "scratch dir not cleaned up"
    for entry in seen["pythonpath"].split(os.pathsep):
        assert os.path.isabs(entry), entry


def test_the_two_harvests_overlap_and_keep_their_order(monkeypatch):
    """Side by side, each seed's rows still land in its own slot."""
    import threading
    from metaphysica.simulations.core import seed_blindness as sb

    both_running = threading.Barrier(2, timeout=10)

    def fake(seed):
        both_running.wait()  # raises unless the two harvests overlap
        return {"seed": seed}

    monkeypatch.setattr(sb, "rows_under_seed", fake)
    assert sb.rows_under_both_seeds() == (
        {"seed": "seed_24"}, {"seed": "seed_43_joyce"})
