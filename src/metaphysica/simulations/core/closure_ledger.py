"""Can the model be closed by geometry? Which parameters, and where the wall is.

THE QUESTION
============
"Give every free parameter a geometric definition." The honest answer is that
most of them CANNOT have one, and the useful output is not a closure but a
BOUNDARY: which parameters the geometry could in principle reach, which need an
object the framework does not have, and which are not model outputs at all.

This module classifies every surviving free-set row by the KIND of object that
would have to supply it. The classification is rule-based and the rules are
stated, so it can be audited rather than believed.

THE LAYERS, in increasing distance from what is derived today
=============================================================
TOPOLOGICAL       Betti numbers, group data, intersection numbers. The
                  framework HAS these: b_2 and b_3 are fixed by n_gen = rank(Gamma)
                  on the 43 path, the flat sector is derived (R5), and the
                  12x12x43 integer tensor is computed metric-free.

METRIC_DEPENDENT  Needs the G2 metric on Y_7 -- moduli VEVs, decay constants,
                  the racetrack vacuum. K_IJ now has leading-order-in-t VALUES,
                  so this layer is PARTIALLY open, and every result in it is
                  asymptotic and must be labelled so.

FLUX_DEPENDENT    Needs flux quanta. These are independent DISCRETE inputs to an
                  M-theory compactification; no amount of geometry on Y_7
                  supplies them. A closure claim here would be a category error.

FLAVOUR           Yukawa couplings and mixing angles need overlap integrals of
                  zero modes: metric AND singular locus AND the wavefunctions.
                  The locus now exists; the metric is leading-order; the
                  wavefunctions do not exist at all.

EXPERIMENTAL      A measured constant that the model is SCORED against, not one
                  it outputs. Calling this "free" inflates the count: an anchor
                  is not a knob, which is the rule free_set already applies to
                  error bars.

DISCRETE_CHOICE   An ansatz or a selection among options. Not a continuous knob,
                  so "derive it" is the wrong request; the right one is "exhibit
                  the argument that selects it".

Two further layers hold rows that are CALIBRATED but are not continuous knobs
of the path in force. Each is its own bucket of the report, and every row in
them is named by a rule (a CALIBRATED status alone selects no layer):

OFF_PATH_CALIBRATED
                  Calibrated on a path that is not in force: the gaugino, E8
                  and ALP rows, which their own sims declare CALIBRATED at the
                  off-path seed because no gaugino racetrack exists on Y_7;
                  also the rows evaluated at the retired fit anchor b3 = 24.
                  A quantity is never borrowed from another path.

NON_GEOMETRIC_CALIBRATED
                  The Orch-OR coherence rows: an exponent fitted with no data,
                  outside the compactification. No geometric layer could
                  supply them.

WHAT THIS DOES NOT DO
=====================
It does not assert that any row IS closable, only which layer would have to
close it. Claiming alpha_inverse or H_0 follows from Betti numbers would be the
overreach this project exists to prevent: a G2 compactification does not fix a
gauge coupling from topology, it fixes it from topology PLUS flux PLUS threshold
data PLUS the metric.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

__all__ = ["LAYERS", "classify_row", "closure_ledger", "closure_report"]

#: Layer -> (what it needs, does the framework have it today).
LAYERS: Dict[str, Dict[str, Any]] = {
    "TOPOLOGICAL": {
        "needs": "Betti numbers, group data, intersection numbers",
        "available": True,
        "note": ("derived: b_2 and b_3 from n_gen = rank(Gamma), the flat "
                 "sector from R5, the 12x12x43 integer tensor metric-free"),
    },
    "METRIC_DEPENDENT": {
        "needs": "the G2 metric on Y_7 (moduli VEVs)",
        "available": "PARTIAL",
        "note": ("K_IJ has leading-order-in-t values from the glued metric; "
                 "every result here is asymptotic and must be labelled so. "
                 "Two freezing mechanisms MEASURED NULL 2026-09-22: integer "
                 "flux cannot freeze these rows at leading order because the "
                 "leading-order pairing is t-free (flux_quantization), and "
                 "no discrete ansatz reaches them either -- zero traced "
                 "edges (ansatz_dependency_graph). And the racetrack supplies "
                 "NO value on the adopted seed: a = 2*pi/43 < b = 2*pi/26 "
                 "deletes the vacuum entirely (0 stationary points, 0 SUSY "
                 "roots, measured 2026-09-22), so Re(T) is unbound-by-"
                 "racetrack until the re_t_adoption ruling"),
    },
    "FLAVOUR": {
        "needs": "zero-mode overlap integrals: metric, singular locus, wavefunctions",
        "available": False,
        "note": ("the locus exists and the metric is leading-order; the "
                 "wavefunctions do not exist at all"),
    },
    "FLUX_DEPENDENT": {
        "needs": "flux quanta",
        "available": False,
        "note": ("independent DISCRETE inputs to an M-theory compactification; "
                 "no geometry on Y_7 supplies them. MEASURED 2026-09-22: at "
                 "leading order the 43 flux integers collapse to 2 invariants "
                 "because the pairing is t-free, so flux fixes the overall "
                 "scale and nothing else (flux_quantization)"),
    },
    "EXPERIMENTAL": {
        "needs": "nothing -- it is a measured anchor, not a model output",
        "available": "NOT_APPLICABLE",
        "note": "an anchor is not a knob; counting it as free inflates the total",
    },
    "DISCRETE_CHOICE": {
        "needs": "an argument that selects among options, not a derivation",
        "available": "NOT_APPLICABLE",
        "note": "'derive it' is the wrong request for a discrete selection",
    },
    "OFF_PATH_CALIBRATED": {
        "needs": ("a construction that exists on the path in force; the one "
                  "in hand was calibrated on a path that is not"),
        "available": False,
        "note": ("declared CALIBRATED at the off-path seed by its own sim: the "
                 "gaugino rows because no gaugino racetrack exists on Y_7 (CG.5, "
                 "CG.10), the anchor rows because they are evaluated at the "
                 "retired b3 = 24. Its own "
                 "bucket, not counted among the continuous knobs of the path "
                 "in force: a quantity is never borrowed from another path"),
    },
    "NON_GEOMETRIC_CALIBRATED": {
        "needs": ("data to fit against; it is not a compactification "
                  "quantity, so no geometric object supplies it"),
        "available": "NOT_APPLICABLE",
        "note": ("an Orch-OR coherence row whose exponent is fitted with no "
                 "data to fit it to. Its own bucket, not counted among the "
                 "continuous knobs of the path in force"),
    },
}

#: The rows of the two calibrated layers, named one by one. A CALIBRATED status
#: alone selects no layer: a newly CALIBRATED row stays UNCLASSIFIED until a
#: rule names it and says why.
_OFF_PATH_GAUGINO_ROWS = frozenset({
    "algebra.gaugino_W_np_1",
    "algebra.gaugino_W_np_2",
    "algebra.gaugino_condensate_ratio",
    "algebra.gaugino_lambda_eff",
    "algebra.e8_hidden_condensate",
    "algebra.e8_heterotic_spectral_proxy",
})
_OFF_PATH_ALP_ROWS = frozenset({
    "portals.alp_mass_ev",
    "portals.alp_decay_constant_gev",
    "portals.alp_photon_coupling_gev_inv",
    "portals.alp_nucleon_coupling_gev_inv",
    "portals.alp_fifth_force_range_m",
})
_ORCH_OR_SHIELDING_ROWS = frozenset({
    "consciousness.shielding_factor",
    "consciousness.shielded_tau_ms",
})
_FIT_ANCHOR_ROWS = frozenset({
    "constants.k_gimel",
    "constants.demiurgic_coupling",
    "geometry.mu_pe",
    "geometry.G_F_matched",
    "geometry.T_CMB",
})
_RETIRED_SEED_ROWS = frozenset({"geometry.elder_kads"})
#: Numbers typed in from measurement. m_planck_4d and M_Pl_4D are one quantity.
_MEASURED_INPUT_ROWS = frozenset({
    "geometry.m_planck_4d",
    "cosmology.M_Pl_4D",
    "geometry.m_KK_bound",
    "dynamical_lambda.Lambda_obs",
    "geometry.omega_Lambda_Planck",
    "geometry.w0_error_DESI",
    "geometry.w0_observed_DESI",
    "geometry.wa_observed_DESI",
})
_TYPED_FORMULA_ROWS = frozenset({"abstract.alpha_gut_coefficient"})
_GNOSIS_CHAIN_ROWS = frozenset({
    "consciousness.tau_baseline",
    "consciousness.tau_gnosis",
    "consciousness.coherence_boost",
})


def _named(names: frozenset, status: str):
    """A rule for rows named one by one that still declare `status`."""
    def predicate(name: str, row: Dict[str, Any]) -> bool:
        return name in names and row.get("status") == status
    return predicate


def _named_calibrated(names: frozenset):
    """A rule for rows named one by one that still declare CALIBRATED."""
    return _named(names, "CALIBRATED")


#: Ordered rules. First match wins; each states WHY, so the result is auditable.
_RULES = [
    ("DISCRETE_CHOICE",
     lambda name, row: row.get("status") == "ANSATZ"
     or name.endswith("best_scaling") or "classification" in name,
     "declared ANSATZ or a named discrete selection"),

    ("EXPERIMENTAL",
     lambda name, row: row.get("status") == "MEASURED"
     and row.get("role") in ("COMPARISON_ONLY", "LOAD_BEARING_INPUT"),
     "declared MEASURED and consumed as an anchor"),

    ("EXPERIMENTAL", _named(_MEASURED_INPUT_ROWS, "MEASURED"),
     "a number typed in from measurement (the Planck mass, a KK bound, the "
     "DESI and Planck data and error bar): an input or a comparison datum, "
     "not a model output, whatever role the consumer sweep resolved"),

    ("DISCRETE_CHOICE", _named_calibrated(_TYPED_FORMULA_ROWS),
     "the coefficient 1/(10 pi), typed in: the value is arithmetic on pi and "
     "the freedom is the choice of that formula, which nothing derives"),

    ("OFF_PATH_CALIBRATED", _named_calibrated(_FIT_ANCHOR_ROWS),
     "evaluated at the retired fit anchor b3 = 24 (the live b3 is 43): "
     "k_gimel = b3/2 + 1/pi and its alias, and mu_pe (with a factor "
     "back-computed from CODATA), G_F_matched (chosen loop factor) and T_CMB "
     "(fitting formula), which are built on it"),

    ("OFF_PATH_CALIBRATED", _named_calibrated(_RETIRED_SEED_ROWS),
     "elder_kads = 24 is the retired-seed anchor itself (the live b3 is 43); "
     "its removal awaits an owner ruling"),

    # The named calibrated rules sit before the name patterns below, so that a
    # pattern cannot claim one of these rows by accident.
    ("OFF_PATH_CALIBRATED", _named_calibrated(_OFF_PATH_GAUGINO_ROWS),
     "a gaugino-condensate row that gaugino_condensation and e8x8_splitting "
     "declare CALIBRATED at the off-path seed: no gaugino racetrack exists "
     "on Y_7 (CG.5, CG.10). e8_hidden_condensate is the same row as "
     "gaugino_W_np_1 and e8_heterotic_spectral_proxy inherits its status. "
     "gaugino_lambda_eff is the value of gaugino_W_np_1 under another name "
     "(lambda_eff = W_np(N_1)): a condensate, not a zero-mode overlap. "
     "A quantity is never borrowed from another path"),

    ("OFF_PATH_CALIBRATED", _named_calibrated(_OFF_PATH_ALP_ROWS),
     "an ALP row computed from the Face 3 modulus T_3, which alp_portals "
     "declares CALIBRATED at the off-path seed: T_3 is a racetrack-type "
     "value and no gaugino racetrack exists on Y_7 (CG.5, CG.10). A "
     "quantity is never borrowed from another path"),

    ("NON_GEOMETRIC_CALIBRATED", _named_calibrated(_ORCH_OR_SHIELDING_ROWS),
     "an Orch-OR pair-shielding row: the shielding coefficient K_SHIELDING "
     "of orch_or_pair_shielding is fitted with no data to fit it to, and "
     "it is not a compactification quantity"),

    ("NON_GEOMETRIC_CALIBRATED", _named_calibrated(_GNOSIS_CHAIN_ROWS),
     "a gnosis coherence-chain row: gnosis_unlocking takes tau_0 as an "
     "input and fits K_COHERENCE to a chosen boost, with no data compared; "
     "it is not a compactification quantity"),

    # lambda_0 and lambda_eff mean the Higgs quartic rows and are anchored to
    # the higgs. prefix: unanchored, `lambda_eff` also claimed the condensate
    # algebra.gaugino_lambda_eff as a flavour row (PT-03, 2026-11-11).
    ("FLAVOUR",
     lambda name, row: bool(re.search(
         r"theta_1[23]|theta_23|delta_cp|delta_CP|wolfenstein|jarlskog|J_CKM"
         r"|V_[a-z]{2}|yukawa|mass_ratio|dm2|dm21|dm31|mass_sum"
         r"|higgs\.lambda_0|higgs\.lambda_eff|m_higgs|phi_fit", name)),
     "a mixing angle, mass ratio or Yukawa-sector quantity"),

    ("METRIC_DEPENDENT",
     lambda name, row: bool(re.search(
         r"racetrack|Re_T|moduli|alpha_T|alpha_R|vev_coefficient|theta_i"
         r"|alpha_shadow|delta_b3|eta_baryon", name)),
     "a modulus VEV or a quantity built from one (eta_baryon rests on the "
     "calibrated Re(T), labelled CALIBRATED under D-015, 2026-10-01)"),

    ("FLUX_DEPENDENT",
     lambda name, row: bool(re.search(
         r"alpha_inverse|^electromagnetic\.alpha_inv$|alpha_s|sin2_theta_W"
         r"|su2_|su3_|M_GUT|as_weight", name)),
     "a gauge coupling or unification scale: needs flux and thresholds"),

    ("METRIC_DEPENDENT",
     lambda name, row: bool(re.search(
         r"H0_|Omega_|entropy_damping|wa_thawing", name)),
     "a cosmological observable downstream of the full reduction "
     "(wa_thawing returned to the free set when its -4/sqrt(b_3) removal "
     "stopped reproducing under the adopted seed, 2026-09-22 -- the "
     "removal was 24-arithmetic; it re-fires after a rebuild registers "
     "the seed-consistent value)"),
]


def classify_row(name: str, row: Dict[str, Any]) -> Dict[str, Any]:
    """Which layer would have to supply this parameter, and why."""
    for layer, predicate, why in _RULES:
        try:
            if predicate(name, row):
                return {"name": name, "layer": layer, "why": why,
                        "status": row.get("status"), "role": row.get("role")}
        except Exception:                  # a rule must never crash the ledger
            continue
    return {"name": name, "layer": "UNCLASSIFIED",
            "why": "no rule matched; needs a reading",
            "status": row.get("status"), "role": row.get("role")}


def closure_ledger() -> List[Dict[str, Any]]:
    """Every surviving free-set row, classified."""
    from metaphysica.simulations.core.free_set import build_free_set
    from metaphysica.simulations.core.free_variable_ledger import build_ledger

    removed = set(build_free_set()["removed"])
    rows = build_ledger()["rows"]
    rows = list(rows.values()) if isinstance(rows, dict) else rows
    survivors = [r for r in rows if r.get("name") not in removed]
    return [classify_row(r["name"], r) for r in sorted(
        survivors, key=lambda r: r.get("name", ""))]


def closure_report() -> Dict[str, Any]:
    """How far geometry can close the model, and where it stops."""
    import collections

    from metaphysica.simulations.core.free_set import artifact_seed_provenance

    ledger = closure_ledger()
    counts = collections.Counter(row["layer"] for row in ledger)
    provenance = artifact_seed_provenance()

    reachable_now = counts.get("TOPOLOGICAL", 0)
    partial = counts.get("METRIC_DEPENDENT", 0)
    not_a_knob = counts.get("EXPERIMENTAL", 0) + counts.get("DISCRETE_CHOICE", 0)
    blocked = counts.get("FLAVOUR", 0) + counts.get("FLUX_DEPENDENT", 0)
    off_path = counts.get("OFF_PATH_CALIBRATED", 0)
    non_geometric = counts.get("NON_GEOMETRIC_CALIBRATED", 0)

    return {
        "n_free": len(ledger),
        "by_layer": dict(sorted(counts.items())),
        "layers": LAYERS,
        "ledger": ledger,
        "free_set_artifact_provenance": provenance,
        "closable_by_topology_today": reachable_now,
        "partially_open_via_the_glued_metric": partial,
        "not_continuous_knobs_at_all": not_a_knob,
        "blocked_on_objects_the_framework_lacks": blocked,
        "calibrated_off_the_path_in_force": off_path,
        "calibrated_outside_the_geometry": non_geometric,
        "the_answer": (
            "The model cannot be closed by geometry alone, and the reason is "
            "structural rather than incomplete work. A G2 compactification "
            "fixes TOPOLOGY; a gauge coupling additionally needs flux quanta "
            "and threshold data, a Yukawa needs zero-mode overlap integrals, "
            "and a modulus VEV needs the metric. Of %d free rows, %d are "
            "reachable from topology today, %d sit behind the glued metric "
            "(leading order only), %d are blocked on objects the framework "
            "does not have, and %d are not continuous knobs at all. A further "
            "%d are calibrated on a path that is not in force and %d are "
            "fitted outside the compactification with no data; neither group "
            "is counted among the continuous knobs of the path in force."
            % (len(ledger), reachable_now, partial, blocked, not_a_knob,
               off_path, non_geometric)
        ),
        "what_geometry_DID_close": (
            "b_2 and b_3 stop being inputs on the 43 path: n_gen = rank(Gamma) "
            "= 3 selects (12, 43) uniquely out of four enumerated candidates, "
            "and b_3 = 7 + 3 b_2 makes them one input rather than two. That is "
            "a real reduction, and it happened in the TOPOLOGICAL layer -- the "
            "only layer where a closure of this kind was ever available."
        ),
        "counts": (
            "rows of the free-variable ledger, classified by the KIND of "
            "object that would have to determine them. Not a claim that any "
            "row is closable."
        ),
    }
