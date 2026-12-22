"""The PM master action as a checked ladder: 26D -> 13D -> 4D.

Builds on `metaphysica.actions` (L1). It decides no physics: owner items stay explicit in
`OWNER_ITEMS`, the ladder runs under the recommended option of each, and any term that
depends on an unresolved item is reported OPEN. Audit: `master_action_audit.md`.
26D -> 13D is two (12,1) shadows (the `second_time` fork); 13D -> 4D is one reduction over
internal 7 + 2 (Y_7 and K_2, the `residual_space` fork).

Usage: `python -m metaphysica.simulations.PM.gauge.master_ladder OUT.json`

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from typing import Any, Dict, List, Mapping, Optional, Tuple

from metaphysica.actions.correspondence import Correspondence
from metaphysica.actions.ladder import Ladder, Step
from metaphysica.actions.model import Action
from metaphysica.actions.reduction import InternalSpace, Reduction
from metaphysica.actions.spinor_bilinears import check_spinor_bilinears
from metaphysica.actions.spinors import (
    REF as SPINOR_REF, dirac_dim, majorana_allowed, majorana_weyl_allowed,
    product_spinor_dim, weyl_dim,
)
from metaphysica.simulations.PM.gauge import master_ladder_declared as D
from metaphysica.simulations.PM.gauge import master_ladder_expansion as X
from metaphysica.simulations.PM.gauge import master_ladder_steps as S
from metaphysica.simulations.PM.gauge import master_ladder_vacuum as V
from metaphysica.simulations.PM.gauge import master_ladder_zero as Z
from metaphysica.simulations.PM.gauge import second_time as ST

ITEM6_REF = "master_action_audit.md s5.8, s7 item 6"

# audit s7 item number -> (question, options, recommended, reason)
OWNER_ITEMS: Dict[int, tuple] = {
    1: ("Which sectors are in the single bulk action; drop or define L_C, V_bridge, V_face, "
        "V_tor, OR^i, rho_breath?", ("E8xE8 YM", "flux F_4", "KK tower", "none"), "none",
        "gravity plus the Weyl spinor is the common core of the nine statements; every term "
        "is defined; a dropped term returns only with a definition, a coefficient source and "
        "a ladder check that can fail (MASTER_ACTION_SELECTION_2026-11-01)"),
    2: ("Weyl vs Dirac bulk spinor, and the form of the Weyl kinetic term",
        ("weyl_holomorphic", "weyl", "dirac"), "weyl_holomorphic",
        "4096-component Weyl field of the 2026-08-31 signature ruling with its non-vanishing "
        "holomorphic kinetic term (owner ruling R1, 2026-11-11, D-030); reality of the "
        "action is open; m and lambda stay dropped (no coefficient source)"),
    3: ("What is value 0.4082 (1/sqrt6) attached to pneuma-master-action-v23?", (), None, ""),
    4: ("Bulk Planck exponent", (23, 24, 25), 24,
        "D - 2 = 24 for D = 26; already the engine convention"),
    5: ("Sign convention", ("mostly_plus_mtw", "mostly_minus"), "mostly_plus_mtw",
        "mostly-plus metric with the MTW Riemann sign, as in the audit"),
    6: ("How the second time enters kk-ansatz-26-13", (), None, ""),
    7: ("Derive or label input: M_* ~ 1e16 GeV and Lambda ~ 1e-52 m^-2", (), None, ""),
    8: ("Map of the bulk g to g_GUT; dilaton dimension", (), None, ""),
    9: ("Should gauge_sector_complete SU(3)/SU(2) drop DERIVED while OPEN (D-011)?",
        (), None, ""),
    10: ("Audit items 15 and 17 (master-action-27d id, retired for master-action-26d; lagrangian-13d-effective)", (), None, ""),
    11: ("26 = 13 + 13: 2 x 64 shadow spinors versus the 4096 or 8192 bulk count",
         ("computed",), "computed", "decided by product_spinor_dim(13, 13), see report"),
}
# forks ruled outside the audit's owner items: fork id -> the ruled option
RULED_FORKS: Dict[str, str] = {"residual_space": "flat_t2",
                               "second_time": "sp2r_invoked"}


# owner rulings D-031 to D-033: the declared sectors of the 4D step (declared, not derived)
SECTOR_FORKS: Dict[str, str] = {"action_matter_sector": D.SM_DECLARED,
                                "action_vacuum_sector": D.TWO_SCALAR}


def sector_choices() -> Tuple[str, str]:
    """(matter, vacuum) options in force, read through `resolve`."""
    from metaphysica.simulations.core.variants import resolve

    return resolve("action_matter_sector"), resolve("action_vacuum_sector")


def ruled_choices() -> Dict[str, str]:
    """The option in force for each of `RULED_FORKS`, read through `resolve`."""
    from metaphysica.simulations.core.variants import resolve

    return {fid: resolve(fid) for fid in RULED_FORKS}


_CONVENTION = {"mostly_plus_mtw": "mostly_plus", "mostly_minus": "mostly_minus"}


# owner item -> the fork that carries its choice (items absent here are open questions)
ITEM_FORKS: Dict[int, str] = {1: "action_bulk_sectors", 2: "action_bulk_spinor",
                              4: "action_planck_exponent", 5: "action_sign_convention"}
_ITEM1_IDS = {"E8xE8 YM": "e8xe8_ym", "flux F_4": "flux_f4", "KK tower": "kk_tower",
              "none": "none", None: "undecided"}


def option_id(item: int, value: Any) -> str:
    """The fork option id for an `OWNER_ITEMS` value."""
    if item == 1:
        return _ITEM1_IDS[value]
    return "exponent_%d" % value if item == 4 else str(value)


def option_value(item: int, oid: str) -> Any:
    """The `OWNER_ITEMS` value for a fork option id (inverse of `option_id`)."""
    if item == 1:
        return {v: k for k, v in _ITEM1_IDS.items()}[oid]
    return int(oid.split("_")[1]) if item == 4 else oid


def resolve_options(overrides: Optional[Mapping[int, Any]] = None) -> Dict[int, Any]:
    """Value per item (None when unresolved): forks through `resolve`, then overrides.

    An override is a thin layer over the same path: it is the `resolve` override of the
    item's fork. Items without a fork keep their recommended value (None when open).
    """
    from metaphysica.simulations.core.variants import resolve

    overrides = overrides or {}
    for k, val in overrides.items():
        if k not in OWNER_ITEMS:
            raise KeyError("unknown owner item %r" % (k,))
        allowed = OWNER_ITEMS[k][1]
        if allowed and val not in allowed and not (k == 1 and val is None):
            raise ValueError("item %d: %r not in options %r" % (k, val, allowed))
    opts: Dict[int, Any] = {k: v[2] for k, v in OWNER_ITEMS.items()}
    for item, fid in ITEM_FORKS.items():
        over = option_id(item, overrides[item]) if item in overrides else None
        opts[item] = option_value(item, resolve(fid, over))
    for k, val in overrides.items():
        if k not in ITEM_FORKS:
            opts[k] = val
    return opts


def item_11() -> Dict[str, Any]:
    """What the product rule says about the 26 = 13 + 13 spinor count."""
    prod = product_spinor_dim(13, 13)
    return {"product_13_13": prod, "naive_64x64": dirac_dim(13) ** 2,
            "dirac_26": dirac_dim(26), "weyl_26": weyl_dim(26),
            "supports": "dirac_8192_and_its_weyl_half_4096" if prod == dirac_dim(26)
            else "neither"}


def _product_check(step: str, parent: Action, child_dim: int, internal_dim: int):
    """The parent's spinor count must equal the product rule of child x internal."""
    field = parent.field("Psi")

    def compute():
        want = product_spinor_dim(child_dim, internal_dim)
        if field.chirality == "weyl":
            want //= 2
        return field.components, field.components == want, "product rule gives %d" % want

    return Correspondence("spinor_product:%s" % step, step, SPINOR_REF, compute)


def _leaf_check(action: Action) -> Correspondence:
    comps = action.field("Psi").components
    return Correspondence("spinor_dirac:%s" % action.id, action.id, SPINOR_REF,
                          lambda: (comps, comps == dirac_dim(action.dim), "Dirac count"))


def second_time_result(bulk: Action) -> Dict[str, Any]:
    """The check of the `second_time` option in force, run on the bulk action."""
    from metaphysica.simulations.core.variants import resolve

    return ST.evaluate(resolve("second_time"), bulk)


def _item6_gate(bulk: Action, shadow: Action, k2: str) -> Correspondence:
    """Holds only if the `second_time` option PASSes and the 13D vacuum checks hold.

    An ASSUMPTION does not pass, so a Ricci-flat vacuum alone never closes the item.
    """
    def compute():
        out = second_time_result(bulk)
        vacuum_ok = all(c.holds for c in V.results(shadow, k2))
        detail = ("26 -> 13 drops a time (audit s5.8, s7 item 6); %s %s: %s. %s; this does "
                  "not close the item") % (out["option"], out["verdict"], out["detail"],
                                           V.summary(shadow, k2))
        return "unresolved", out["verdict"] == "PASS" and vacuum_ok, detail

    return Correspondence("owner_item_6", "A13", ITEM6_REF, compute)


def _spinor_bilinear_checks(bulk: Action) -> tuple:
    """`check_spinor_bilinears` on the bulk, as step checks (none for a Dirac field)."""
    return tuple(
        Correspondence(c.id, bulk.id, c.source,
                       lambda c=c: (c.measured, c.holds, c.detail))
        for c in check_spinor_bilinears(bulk))


# the factors of the one 13D -> 4D internal space: Y_7 (G2) and K_2
INTERNAL_FACTORS: Tuple[int, int] = (7, 2)


def _internals(k2: str) -> List[InternalSpace]:
    """The 26D -> 13D bridge and the internal product Y_7 x K_2 under the K_2 option.

    The product is one `InternalSpace`, with one volume symbol standing for Vol_7 Vol_2.
    Its `betti` are those of Y_7; `master_ladder_zero` adds the flat-torus step on K_2.
    """
    from metaphysica.simulations.PM.geometry.b3_path import resolve_path, seed_values

    b3, b2 = seed_values(resolve_path())
    betti = {0: 1, 1: 0, 2: b2, 3: b3}
    return [InternalSpace("bridge", 13, True, None, "Vol_13"),
            InternalSpace("G2_Y7_x_K2[%s]" % k2, sum(INTERNAL_FACTORS), k2 == "flat_t2",
                          betti, "Vol_7_Vol_2")]


def _item1_terms() -> Dict[str, set]:
    """Action id -> ids of the terms only item 1 blocks."""
    out: Dict[str, set] = {}
    for key, (_ref, items) in S.OPEN_TERMS.items():
        if 1 in items:
            out.setdefault(key.split(":")[0], set()).add(key.split(":")[1])
    return out


def _apply_sectors(action: Action, sectors: Any) -> Action:
    """Under item 1 = 'none' the sector terms, and a dilaton left unused, are absent."""
    drop = _item1_terms().get(action.id, set()) if sectors == "none" else set()
    if not drop:
        return action
    terms = tuple(t for t in action.terms if t.id not in drop)
    used = {f for t in terms for f in t.factors}
    fields = tuple(f for f in action.fields if f.name != "phi" or f.name in used)
    return replace(action, fields=fields, terms=terms)


def build_ladder(opts: Mapping[int, Any]) -> Ladder:
    conv = _CONVENTION[opts[5]]
    a26 = _apply_sectors(S.action_26(opts[2], int(opts[4]), conv), opts[1])
    a13 = _apply_sectors(S.action_13(conv), opts[1])
    a4 = S.action_4(conv, *sector_choices())
    k2 = ruled_choices()["residual_space"]
    bridge, internal = _internals(k2)
    r13 = Reduction(a26, a13, bridge, {"M13_11": "M_star_24*Vol_13"}, signature_change=True)
    r4 = Reduction(a13, a4, internal, {"M_Pl_2": "M13_11*Vol_7_Vol_2"},
                   zero_mode_rule=Z.zero_mode_rule_for(a13, a4, k2))
    return Ladder((
        Step("26D", a26, None, _spinor_bilinear_checks(a26)),
        Step("13D", a13, r13, (_product_check("26D", a26, 13, 13),
                               _item6_gate(a26, a13, k2)) + V.correspondences(a13, k2)),
        Step("4D", a4, r4, (_product_check("13D", a13, 4, sum(INTERNAL_FACTORS)),
                            Z.nonabelian_gauge_source(a4, a13, internal.betti),
                            _leaf_check(a4)) + Z.not_evaluated(k2)),
    ))


def _open_terms(ladder: Ladder) -> Dict[str, str]:
    out = {}
    for step in ladder.steps:
        for t in step.action.terms:
            if t.open:
                key = "%s:%s" % (step.action.id, t.id)
                out[key] = S.OPEN_TERMS[key][0]
    out.update({"undefined:" + k: v for k, v in S.UNDEFINED_SYMBOLS.items()})
    return out


def _unresolved(opts: Mapping[int, Any], open_terms: Mapping[str, str]) -> Dict[str, list]:
    out: Dict[str, list] = {}
    for key in open_terms:
        for item in S.OPEN_TERMS.get(key, ("", ()))[1]:
            if opts[item] is None:
                out.setdefault(str(item), []).append(key)
    out.setdefault("6", []).append("reduction:26D->13D")
    return {k: sorted(v) for k, v in sorted(out.items())}


def _assumptions() -> Dict[str, str]:
    """The relations between rungs, stated as what they are."""
    return {sym: "Assumed, not derived: %s. The ladder checks only that the mass "
                 "dimensions match." % rel for sym, rel in S.RUNG_RELATIONS.items()}


def _spinor_counts() -> Dict[str, Any]:
    sigs = {"26D": (24, 2), "13D": (12, 1), "4D": (3, 1)}
    return {k: {"dirac": dirac_dim(sum(s)),
                "weyl": weyl_dim(sum(s)) if sum(s) % 2 == 0 else None,
                "majorana_allowed": majorana_allowed(*s),
                "majorana_weyl_allowed": majorana_weyl_allowed(*s)}
            for k, s in sigs.items()}


# gauge and Higgs physics enters the PM ladder only through this OPEN term (D-011)
ROLE_OPEN = {"vector_kinetic": "A4:L_SM", "gauge_sm": "A4:L_SM", "scalar_potential": "A4:L_SM"}


def role_open_for(a4: Action) -> Dict[str, str]:
    """`ROLE_OPEN`; once the 4D step declares the SM, the open item is the gauge source."""
    if any(t.id == "L_SM" for t in a4.terms):
        return dict(ROLE_OPEN)
    return {role: "A4:gauge_source" for role in ROLE_OPEN}


_ACTION_CACHE: Dict[Any, Any] = {}


def _action_verdicts(action: Action, refs: Mapping[str, str],
                     role_open: Mapping[str, str]) -> list:
    """Verdicts of the per-action catalogue; cached because the sympy work is heavy."""
    from metaphysica.actions import established as E
    from metaphysica.actions import established_catalogue as C

    key = (action, tuple(sorted(role_open.items())))
    if key not in _ACTION_CACHE:
        _ACTION_CACHE[key] = E.run(action, C.action_checks(), refs, role_open)
    return _ACTION_CACHE[key]


def established(ladder: Ladder) -> Dict[str, Any]:
    """Per action and check: REPRODUCED, HOLDS_BY_INPUT, FAILS or BLOCKED."""
    from metaphysica.actions import established as E
    from metaphysica.actions import established_catalogue as C
    from metaphysica.actions.established_matter import reduction_checks

    refs = {k: v[0] for k, v in S.OPEN_TERMS.items()}
    out: Dict[str, Any] = {}
    role_open = role_open_for(ladder.steps[-1].action)
    for step in ladder.steps:
        verdicts = list(_action_verdicts(step.action, refs, role_open))
        if step.reduction is not None:
            verdicts += E.run(step.action, reduction_checks(step.reduction), refs, role_open)
        out[step.action.id] = {v.id: v.as_dict() for v in verdicts}
        out[step.action.id]["_skipped"] = sorted(
            c.id for c in C.action_checks()
            if c.max_dim is not None and step.action.dim > c.max_dim)
    return out


def established_counts(est: Mapping[str, Any]) -> Dict[str, int]:
    """Count per verdict. HOLDS_BY_INPUT is its own key, present only when it occurs, and
    is never added to REPRODUCED."""
    counts = {"REPRODUCED": 0, "FAILS": 0, "BLOCKED": 0}
    for checks in est.values():
        for k, v in checks.items():
            if k != "_skipped":
                counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    return counts


def report(option_overrides: Optional[Mapping[int, Any]] = None) -> Dict[str, Any]:
    """Ladder report plus owner items used, OPEN terms and spinor counts (JSON-ready)."""
    opts = resolve_options(option_overrides)
    ladder = build_ladder(opts)
    rep = ladder.report()
    open_terms = _open_terms(ladder)
    est = established(ladder)
    failing = sorted(c["id"] for s in rep["steps"] for c in s["checks"] if not c["holds"])
    out = {"ladder": rep,
            "owner_items_used": {str(k): opts[k] for k in (2, 4, 5, 11)},
            "owner_items_unresolved": _unresolved(opts, open_terms),
            "open_terms": open_terms, "failing_checks": failing,
            "counts": {"open_terms": len(open_terms), "failing_checks": len(failing)},
            "assumptions": _assumptions(),
            "established": est, "established_counts": established_counts(est),
            "spinors": _spinor_counts(), "item_11": item_11(),
            "ruled_choices": ruled_choices(),
            "second_time": second_time_result(ladder.steps[0].action)}
    sectors = sector_choices()
    if sectors != (D.NONE, D.NONE):
        out["declared_sector"] = D.summary(*sectors)
        out.update(X.blocks(ladder.steps[-1].action, *sectors))
    return out


def main(argv: List[str]) -> int:
    if len(argv) != 2:
        print("usage: master_ladder OUT.json", file=sys.stderr)
        return 2
    with open(argv[1], "w", encoding="utf-8") as fh:
        json.dump(report(), fh, indent=1, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
