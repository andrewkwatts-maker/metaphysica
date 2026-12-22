"""Catalogue: the master action's open choices (owner items 1, 2, 4, 5).

Each fork mirrors one `OWNER_ITEMS` entry of `simulations.PM.gauge.master_ladder`;
the adopted option is that table's recommendation, so the default ladder is
unchanged. `master_ladder.report` reads them through `resolve`.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from typing import Dict

from ..model import DISABLED, Fork, VariantOption
from ..adopted import (
    _action_bulk_sectors_adopted,
    _action_matter_sector_adopted,
    _action_vacuum_sector_adopted,
    _action_bulk_spinor_adopted,
    _action_planck_exponent_adopted,
    _action_sign_convention_adopted,
    _residual_space_adopted,
    _second_time_adopted,
)

_SRC = "simulations.PM.gauge.master_ladder.OWNER_ITEMS"
_CONSUMER = ("metaphysica.simulations.PM.gauge.master_ladder",)
_AUDIT = "master_action_audit.md s7 item "


def _opt(oid: str, summary: str, consequence: str, adopted: bool = False):
    return VariantOption(id=oid, summary=summary, consequence=consequence,
                         adopted=adopted)


def _fork(fid: str, item: int, question: str, adopted, options, notes: str) -> Fork:
    return Fork(id=fid, question=question, source="%s[%d]" % (_SRC, item),
                status="OPEN", read_adopted=adopted, options=options,
                notes=_AUDIT + "%d. %s" % (item, notes), consumers=_CONSUMER,
                kind="physics", binding="call_time")


_KEPT = ("The bulk terms stay OPEN; only the item's 'unresolved' bookkeeping "
         "changes (no term is defined by choosing it).")

FORKS: Dict[str, Fork] = {
    "action_bulk_sectors": _fork(
        "action_bulk_sectors", 1,
        "Which sectors are in the single 26D bulk action?",
        _action_bulk_sectors_adopted,
        [
            _opt("undecided", "no ruling; every sector term stays OPEN and item 1 "
                 "is reported unresolved",
                 "The ladder as built before 2026-11-01: build_ladder ignores item 1 "
                 "and the report lists ym, kT, V, L_bridge, L_C and V_face as blocked "
                 "by it."),
            _opt("e8xe8_ym", "E8xE8 Yang-Mills is the gauge sector", _KEPT),
            _opt("flux_f4", "the flux F_4 sector", _KEPT),
            _opt("kk_tower", "a KK tower", _KEPT),
            _opt("none", "no extra sectors: drop ym, kT, V, L_bridge, L_C and V_face",
                 "Removes every term item 1 blocks; the bulk action is gravity "
                 "plus the spinor only, so the OPEN count falls and the checks "
                 "that need those terms are no longer asked. Adopted 2026-11-01.",
                 adopted=True),
        ],
        "Drop or define L_C, V_bridge, V_face, V_tor, OR^i, rho_breath."),
    "action_bulk_spinor": _fork(
        "action_bulk_spinor", 2,
        "Weyl or Dirac bulk spinor, and which form is its kinetic term?",
        _action_bulk_spinor_adopted,
        [
            _opt("weyl_holomorphic", "a Weyl bulk spinor (4096 components in 26D) "
                 "with the kinetic term (1/2) Psi^T C Gamma^M D_M Psi + h.c.",
                 "Buys a non-zero covariant kinetic term for one Weyl spinor at (24,2), "
                 "with the 2026-08-31 count of 4096. Leaves open the reality of the "
                 "action: the form is holomorphic and h.c. is added to it. m and lambda "
                 "stay absent: no coefficient source. Owner ruling R1, 2026-11-11 "
                 "(D-030).", adopted=True),
            _opt("weyl", "a Weyl bulk spinor with the hermitian Psi-bar kinetic term",
                 "With two times Psi-bar Gamma^M D_M Psi vanishes identically for one "
                 "Weyl spinor, so the ladder's kinetic check fails. Kept as a switch, "
                 "off by default."),
            _opt("dirac", "a Dirac bulk spinor (8192 components in 26D)",
                 "Doubles the 26D spinor count and adds the OPEN psi_mass and "
                 "psi_quartic terms; the 26 = 13 + 13 product rule then holds "
                 "without a Weyl halving."),
        ],
        "Weyl vs Dirac bulk spinor."),
    "action_planck_exponent": _fork(
        "action_planck_exponent", 4, "Bulk Planck exponent in M_*^n R",
        _action_planck_exponent_adopted,
        [
            _opt("exponent_24", "n = D - 2 = 24",
                 "The engine convention for D = 26: M^24 R has mass dimension 26, so "
                 "the dimension check on the R term passes.", adopted=True),
            _opt("exponent_23", "n = 23", "Mass dimension of the gravity "
                 "coefficient is 23, so the dimension check on the R term fails."),
            _opt("exponent_25", "n = 25", "Mass dimension of the gravity "
                 "coefficient is 25, so the dimension check on the R term fails."),
        ],
        "Bulk Planck exponent."),
    "action_sign_convention": _fork(
        "action_sign_convention", 5, "Metric signature and Riemann sign convention",
        _action_sign_convention_adopted,
        [
            _opt("mostly_plus_mtw", "mostly-plus metric with the MTW Riemann sign",
                 "As in the audit; the weak-field Newtonian check holds.",
                 adopted=True),
            _opt("mostly_minus", "mostly-minus metric",
                 "With the audit's Lagrangian signs unchanged, the weak-field "
                 "sign check reports FAILS (found by E1)."),
        ],
        "Sign convention."),
    "residual_space": Fork(
        id="residual_space",
        question="Which compact surface K_2 is the residual factor of the 13D vacuum?",
        source="simulations.PM.gauge.master_ladder.RULED_FORKS",
        status="RULED", read_adopted=_residual_space_adopted,
        options=[
            _opt("flat_t2", "K_2 is the flat torus T^2",
                 "Ricci-flat, as the vacuum equations of the adopted action require "
                 "(Gauss-Bonnet: genus 1). Owner ruling R2, 2026-11-11.", adopted=True),
            VariantOption(
                id="s2", summary="K_2 is the round sphere S^2", status=DISABLED,
                consequence="R = 2/r^2 is not zero and the action has no flux or "
                            "cosmological term, so the vacuum check fails."),
            _opt("undeclared", "no surface is declared for K_2",
                 "The state before 2026-11-11: the vacuum factor cannot be evaluated, "
                 "so the vacuum check does not hold."),
        ],
        notes="ACTION_SOLUTION_DESIGN.md, Vacuum; decision D-030.",
        consumers=_CONSUMER, kind="physics", binding="call_time"),
    "second_time": Fork(
        id="second_time",
        question="How does the second time enter the 26D (24,2) -> 13D (12,1) step?",
        source="simulations.PM.gauge.master_ladder.RULED_FORKS",
        status="RULED", read_adopted=_second_time_adopted,
        options=[
            VariantOption(
                id="compact_time", summary="the second time is a compact circle",
                status=DISABLED,
                consequence="Modes have m^2 = -n^2/R^2: a tachyonic tower."),
            VariantOption(
                id="noncompact_product",
                summary="the second factor is noncompact and unwarped",
                status=DISABLED,
                consequence="Vol_13 diverges, so the 13D Planck mass is infinite."),
            _opt("sp2r_invoked", "Sp(2,R) is invoked to remove the second time",
                 "An ASSUMPTION: the action has no Sp(2,R) gauge structure, so "
                 "owner_item_6 keeps failing and the model is solved from the 13D "
                 "action down.", adopted=True),
        ],
        notes="ACTION_SOLUTION_DESIGN.md, 26D -> 13D.",
        consumers=_CONSUMER, kind="physics", binding="call_time"),
    "action_matter_sector": Fork(
        id="action_matter_sector",
        question="What matter does the 4D step of the ladder carry?",
        source="simulations.PM.gauge.master_ladder.SECTOR_FORKS",
        status="RULED", read_adopted=_action_matter_sector_adopted,
        options=[
            _opt("sm_declared", "the Standard Model with massless neutrinos as declared input",
                 "Contained, not derived: gauge, Higgs and anomaly checks on 4D read "
                 "HOLDS_BY_INPUT, 19 parameters are inputs, the neutrino mass stays OPEN.",
                 adopted=True),
            _opt("none", "no declared matter: L_SM, L_portal and L_DM stay OPEN",
                 "The action before 2026-12-23: the 4D gauge checks are BLOCKED."),
        ],
        notes="MASTER_ACTION_2026-12-23.md s1, s2; rulings D-031 to D-033.",
        consumers=_CONSUMER, kind="physics", binding="call_time"),
    "action_vacuum_sector": Fork(
        id="action_vacuum_sector",
        question="Which declared scalar sector gives the 4D vacuum energy?",
        source="simulations.PM.gauge.master_ladder.SECTOR_FORKS",
        status="RULED", read_adopted=_action_vacuum_sector_adopted,
        options=[
            _opt("two_scalar_potential", "a massive scalar, and an exponential potential for a second scalar chi",
                 "Declared input: the heavy scalar's mass, V0 and lambda_chi; chi couples to no matter "
                 "(assumed).", adopted=True),
            _opt("constant_lambda", "a massive scalar and a constant -V0",
                 "Keeps the heavy scalar; the dark energy is a constant."),
            _opt("none", "no scalar term and zero potential",
                 "The action before 2026-12-23: no vacuum energy term."),
        ],
        notes="MASTER_ACTION_2026-12-23.md s2; rulings D-031 to D-033.",
        consumers=_CONSUMER, kind="physics", binding="call_time"),
}
