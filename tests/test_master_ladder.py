"""The PM master action as a checked ladder (lane L2a)."""

from __future__ import annotations

import importlib
import json

import pytest

from metaphysica.simulations.PM.gauge import master_ladder as ML
from metaphysica.simulations.PM.gauge import master_ladder_declared as D
from metaphysica.simulations.PM.gauge import master_ladder_steps as S

# Ratchet: these only go down. Recorded 2026-10-27 under the recommended options.
MAX_OPEN_TERMS = 15
MAX_FAILING_CHECKS = 5  # P4b-08: was 3 while the zero modes were counted on Y_7 alone


def _dump(rep):
    return json.dumps(rep, sort_keys=True)


def _ids(rep):
    return {c["id"]: c for s in rep["ladder"]["steps"] for c in s["checks"]}


def test_report_is_deterministic_and_json_ready():
    assert _dump(ML.report()) == _dump(ML.report())
    assert _dump(ML.report({2: "dirac"})) == _dump(ML.report({2: "dirac"}))


def test_every_non_open_term_balances_dimensionally():
    ladder = ML.build_ladder(ML.resolve_options())
    for step in ladder.steps:
        a = step.action
        for t in a.terms:
            if not t.open:
                assert a.term_dim(t) == a.dim, (a.id, t.id)


def test_failing_control_wrong_planck_exponent_breaks_balance():
    rep = ML.report({4: 23})
    assert not _ids(rep)["dim:A26:R"]["holds"]
    assert _ids(ML.report())["dim:A26:R"]["holds"]


def test_every_provider_is_importable_or_term_is_open():
    ladder = ML.build_ladder(ML.resolve_options())
    seen = set()
    for step in ladder.steps:
        for t in step.action.terms:
            c = t.coefficient
            if c.source == "OPEN":
                assert c.provider is None and t.open
            else:
                importlib.import_module(c.provider)
                seen.add(c.provider)
    assert seen == {S.P_MASTER, S.P_LADDER, D.P_DECLARED}


def test_open_terms_cite_the_audit():
    rep = ML.report()
    cited = dict(rep["open_terms"])
    assert "MASTER_ACTION_2026-12-23.md s1" in cited.pop("A4:L_nu_mass")
    assert all("master_action_audit" in v for v in cited.values())
    assert {"undefined:rho_breath", "undefined:OR^i", "undefined:V_bridge",
            "undefined:V_face", "undefined:V_tor"} <= set(rep["open_terms"])
    assert "A26:L_C" not in rep["open_terms"]  # dropped by the 2026-11-01 selection


def test_weyl_and_dirac_differ_only_in_mass_quartic_and_spinor_counts():
    weyl, dirac = ML.report(), ML.report({2: "dirac"})
    assert set(dirac["open_terms"]) - set(weyl["open_terms"]) == {"A26:psi_mass",
                                                                  "A26:psi_quartic"}
    assert set(weyl["open_terms"]) <= set(dirac["open_terms"])
    w, d = _ids(weyl), _ids(dirac)
    only = set(w) ^ set(d)
    assert only == {"dim:A26:psi_mass", "source:A26:psi_mass", "open:A26:psi_mass",
                    "dim:A26:psi_quartic", "source:A26:psi_quartic", "open:A26:psi_quartic",
                    # the Weyl kinetic check has no Dirac counterpart
                    "spinor_bilinear:A26:psi_kin"}
    assert {k: v["holds"] for k, v in w.items() if k in d} == \
           {k: v["holds"] for k, v in d.items() if k in w}
    assert w["spinor_product:26D"]["measured"] == "4096"
    assert d["spinor_product:26D"]["measured"] == "8192"
    assert weyl["spinors"] == dirac["spinors"]


def test_a_holomorphic_mass_on_the_weyl_bulk_fails():
    from metaphysica.actions.dimensions import check_action
    from dataclasses import replace
    a = S.action_26("weyl", 24, "mostly_plus")
    mass = S.action_26("dirac", 24, "mostly_plus").terms[2]
    holomorphic = replace(a, terms=a.terms + (replace(mass, bilinear="holomorphic"),))
    failed = [c.id for c in check_action(holomorphic) if not c.holds]
    assert failed == ["weyl_mass:A26:psi_mass"]
    # The barred mass passes this algebraic check; the ladder leaves it out because it has
    # no coefficient source.
    barred = replace(a, terms=a.terms + (mass,))
    assert "weyl_mass:A26:psi_mass" not in [c.id for c in check_action(barred) if not c.holds]


def test_item_11_product_rule():
    r = ML.item_11()
    assert r["product_13_13"] == 8192 == r["dirac_26"] and r["weyl_26"] == 4096
    assert r["naive_64x64"] == 4096 and r["supports"].startswith("dirac_8192")


def test_item_6_gate_is_the_first_failure():
    rep = ML.report()
    assert rep["ladder"]["verdict"] == "owner_item_6"
    assert rep["failing_checks"] == ["nonabelian_gauge_source", "owner_item_6",
                                      "zero_modes:Psi", "zero_modes:scalar",
                                      "zero_modes:vector"]
    assert rep["owner_items_used"] == {"2": "weyl_holomorphic", "4": 24, "5": "mostly_plus_mtw",
                                       "11": "computed"}


def test_unknown_override_fails_early():
    with pytest.raises(KeyError):
        ML.report({99: 1})
    with pytest.raises(ValueError):
        ML.report({2: "majorana"})


def test_ratchet_never_goes_up():
    c = ML.report()["counts"]
    assert c["open_terms"] <= MAX_OPEN_TERMS
    assert c["failing_checks"] <= MAX_FAILING_CHECKS


def test_g2_betti_come_from_the_adopted_seed():
    ladder = ML.build_ladder(ML.resolve_options())
    betti = ladder.steps[2].reduction.internal.betti
    assert (betti[2], betti[3]) == (12, 43) and betti[1] == 0


def test_map_covers_every_published_action_formula():
    from metaphysica.simulations.PM.gauge import master_ladder_map as M
    from tests.conftest import published_root, require_build
    root = published_root()
    require_build(root / "AutoGenerated" / "formulas.json")
    rows = M.build_rows(M.published_ids(str(root)))
    assert {r[1] for r in rows} <= set(M.KINDS)
    assert "step" in M.render(rows)


def test_map_fails_on_an_unmapped_formula():
    from metaphysica.simulations.PM.gauge import master_ladder_map as M
    with pytest.raises(KeyError):
        M.build_rows(["brand-new-action"])


def test_g2_zero_modes_and_gauge_source_are_reported_not_patched():
    steps = {s["step"]: {c["id"]: c for c in s["checks"]} for s in ML.report()["ladder"]["steps"]}
    four = steps["4D"]
    assert four["zero_modes:G"]["holds"] and not four["zero_modes:Psi"]["holds"]
    assert not four["zero_modes:scalar"]["holds"] and not four["zero_modes:vector"]["holds"]
    assert "expected 46 components, child has None" in four["zero_modes:scalar"]["detail"]
    gs = four["nonabelian_gauge_source"]
    assert not gs["holds"] and "SU(2)^12" in gs["detail"] and "A4:ym_su3" in gs["detail"]


MIN_ESTABLISHED_REPRODUCED = 21  # ratchet: only rises. P4b-07 removed the 6D action (was 29).


def test_established_ratchet_and_blockers_name_open_terms():
    rep = ML.report()
    counts = rep["established_counts"]
    assert counts["REPRODUCED"] >= MIN_ESTABLISHED_REPRODUCED
    assert counts["FAILS"] == 0  # a FAILS on PM is a finding: report it, do not retune
    for action, checks in rep["established"].items():
        for cid, v in checks.items():
            if cid == "_skipped" or v["verdict"] != "BLOCKED":
                continue
            assert v["blocked_on"], (action, cid)
            for key, _ref in v["blocked_on"]:
                assert key in S.OPEN_TERMS, (action, cid, key)
