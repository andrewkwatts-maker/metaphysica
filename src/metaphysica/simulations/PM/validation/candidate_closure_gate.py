#!/usr/bin/env python3
"""Evaluate proposed closed-form "parameter closures" and record honest verdicts.

WHY THIS EXISTS
---------------
A 2026-08 external review proposed a dozen closed-form expressions claimed to
eliminate the framework's remaining calibration inputs -- the VEV factor, the
GUT coupling, the Weinberg angle, PMNS angles, the cosmological constant, the
Hubble tension, the muon g-2 shift, a Majorana phase, a soft-SUSY scale, and a
baryogenesis prefactor. Each arrived with a claimed numerical result.

Checking the arithmetic BEFORE integration is the whole point of this gate:
most of the proposals fail their own numbers. The Weinberg formula evaluates
to 0.365, not the claimed 0.2312. The theta_13 formula gives 0.31 degrees, not
the claimed 8.618. The Golay cosmological-constant expression gives 1.17e-6
against a claimed 1.17e-120 -- one hundred and fourteen orders of magnitude of
difference between a formula and its own advertised output. Wiring any of
these in as "derivations" would manufacture exactly the fake-pass failure mode
this validation layer exists to eliminate.

The framework's standing rule is that falsified elegant candidates STAY ON THE
BOOKS, labelled FALSIFIED, so the same dead end is never explored twice. This
gate is that ledger for externally proposed closures: every candidate is
evaluated from SSOT inputs, compared against both its own claim and the
experimental anchor, and given a verdict that a build artifact records.

VERDICTS
--------
FALSIFIED            computed value contradicts experiment and/or the
                     proposal's own claimed output
ILL_FORMED           the expression is not mathematically evaluable as given
NEAR_MISS_NOTED      a numerical coincidence worth recording, with the
                     look-elsewhere caveat, but not adopted
PLAUSIBLE_UNTESTABLE arithmetic is self-consistent but no measurement exists
                     to test it against
ALREADY_INTEGRATED   the proposal restates something the codebase already has
OPEN_PROPOSAL        a structural idea with no numerical content to test;
                     adopting it is an author ruling, not an arithmetic check

TWO SEEDS, KEPT APART
---------------------
The proposals were written at b3 = 24, so each is checked at that seed
(``computed``, which the verdict rests on). The same expression at the seed of
the path in force is recorded beside it as ``computed_on_path``.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

__all__ = [
    "PROPOSAL_B3",
    "CandidateVerdict",
    "evaluate_all_candidates",
    "write_report",
    "main",
]

# ── Experimental anchors (inline with source attribution, per SSOT policy) ──
#: sin^2(theta_W) in the MS-bar scheme at M_Z. Source: PDG 2024.
_SIN2_THETA_W_MZ = 0.23122
#: Solar mixing angle theta_12 in degrees. Source: NuFIT 6.0 (2024), IO/NO avg.
_THETA_12_DEG = 33.44
_THETA_12_SIGMA = 0.77
#: Reactor angle theta_13 in degrees. Source: NuFIT 6.0 (2024).
_THETA_13_DEG = 8.57
#: Baryon-to-photon ratio eta_B. Source: Planck 2018 + BBN.
_ETA_B = 6.12e-10
#: Jarlskog invariant, CKM. Source: PDG 2024.
_J_CP = 3.08e-5
#: Reduced Planck mass in GeV. Source: CODATA 2022 (M_Pl / sqrt(8 pi)).
_M_PL_REDUCED_GEV = 2.435e18
#: Canonical GUT scale in GeV. Source: standard SU(5)/SO(10) running.
_M_GUT_GEV = 2.0e16
#: Fine-structure constant. Source: CODATA 2022.
_ALPHA_EM = 7.2973525693e-3
#: Historical muon g-2 tension (BNL+FNAL vs 2020 theory WP), Delta a_mu.
#: Source: Muon g-2 collab. 2023. NOTE: 2024-2025 lattice-HVP results have
#: largely dissolved this tension; the anchor is kept for the claim check.
_DELTA_A_MU_HISTORICAL = 2.49e-9
#: Planck-inferred early-universe H0, km/s/Mpc. Source: Planck 2018.
_H0_PLANCK = 67.4
#: VEV calibration factor the proposal claims to reproduce (framework value).
_VEV_FACTOR_CLAIMED = 1.5859
#: GUT calibration coefficient the proposal claims to replace: 1/(10*pi).
_ALPHA_GUT_COEFF = 1.0 / (10.0 * math.pi)
#: [[24,12,8]] code distance used by two proposals (format-exception integer).
_GOLAY_D = 8.0

# ── The proposals' seed: off the path in force, not a value the framework uses ──
#: b3 the proposals were written with.
PROPOSAL_B3 = 24
#: chi_eff the proposals were written with.
PROPOSAL_CHI_EFF = 144
#: b3_seed option under which the registry gives the H0 the proposals quoted.
_PROPOSAL_SEED = "seed_24"


@dataclass(frozen=True)
class CandidateVerdict:
    candidate_id: str
    expression: str
    computed: Optional[float]
    claimed: Optional[float]
    anchor: Optional[float]
    anchor_source: str
    verdict: str  # see module docstring
    note: str
    extras: Dict[str, Any] = field(default_factory=dict)
    #: The same expression at the seed of the path in force (reported only; the
    #: verdict rests on ``computed``). None where not evaluable.
    computed_on_path: Optional[float] = None


@dataclass(frozen=True)
class _Seed:
    """The seed-dependent inputs of the proposed expressions."""

    b3: float
    chi_eff: float
    h0_local: float

    @property
    def alpha_leak(self) -> float:
        return 1.0 / math.sqrt(self.chi_eff / self.b3)

    @property
    def k_beth(self) -> float:
        """k_beth as DEFINED BY THE PROPOSAL (b3^1.5 + 1/pi); not a registry value."""
        return self.b3 ** 1.5 + 1.0 / math.pi


def _proposal_seed() -> _Seed:
    """The seed the proposals were written with (b3 = PROPOSAL_B3)."""
    from metaphysica.simulations.core.FormulasRegistry import FormulasRegistry
    from metaphysica.simulations.core.variants import selection

    with selection.forced({"b3_seed": _PROPOSAL_SEED}):
        registry = FormulasRegistry()
        if registry.elder_kads != PROPOSAL_B3:
            raise ValueError(
                "b3_seed %r gives b3 = %r, not the proposals' b3 = %d"
                % (_PROPOSAL_SEED, registry.elder_kads, PROPOSAL_B3))
        h0_local = float(registry.calculate_h0_local())
    return _Seed(float(PROPOSAL_B3), float(PROPOSAL_CHI_EFF), h0_local)


def _path_seed() -> _Seed:
    """The seed of the path in force, for ``computed_on_path`` only."""
    from metaphysica.simulations.core.active_path import topology
    from metaphysica.simulations.core.FormulasRegistry import FormulasRegistry

    topo = topology()
    return _Seed(float(topo.b3), float(topo.chi_eff),
                 float(FormulasRegistry().calculate_h0_local()))


def _vev(seed: _Seed) -> float:
    from metaphysica.simulations.core.FormulasRegistry import get_registry

    reg = get_registry()
    d_bulk = float(reg.D_ancestral_total)  # 26 under the current ruling
    decad = float(reg.DECAD)               # 10
    return (d_bulk / decad) * (1.0 - 1.0 / seed.b3 ** 2) ** 1.5


#: The evaluable expression of each candidate, as a function of the seed.
_EXPRESSIONS: Dict[str, Callable[[_Seed], float]] = {
    "vev-factor-dimension-ratio": _vev,
    "alpha-gut-s5-volume":
        lambda s: 1.0 / (math.pi ** 3 * (s.k_beth / s.chi_eff)),
    "vol-s5-ten-pi-coincidence": lambda s: math.pi ** 3,
    "baryogenesis-golay-prefactor":
        lambda s: _J_CP / (6.0 * _GOLAY_D ** 3) * (s.b3 / s.chi_eff),
    "lambda-golay-capacity":
        lambda s: (s.b3 / s.chi_eff) * (s.k_beth / 2.0 ** s.b3),
    "hubble-shift-alpha-leak":
        lambda s: s.h0_local * (1.0 - ((s.b3 - 1.0) / s.b3) ** s.alpha_leak),
    "weinberg-d5-running":
        lambda s: (3.0 / 8.0) * (1.0 - 2.0 / (s.b3 * math.pi)),
    "soft-susy-golay-suppression":
        lambda s: _M_PL_REDUCED_GEV * math.exp(
            -2.0 * math.pi * s.chi_eff / (s.b3 * _GOLAY_D)),
    "pmns-theta13-leak":
        lambda s: math.degrees(math.asin(s.alpha_leak / (s.b3 * math.pi))),
    "pmns-theta12-golden":
        lambda s: math.degrees(math.atan(1.0 / math.sqrt(5.0))),
    "muon-g2-torsion":
        lambda s: _ALPHA_EM / (2.0 * math.pi * s.b3 * s.k_beth),
}


def evaluate_all_candidates() -> List[CandidateVerdict]:
    """Verdicts at the proposals' seed, each with the value on the path in force."""
    seed = _proposal_seed()
    value = {cid: fn(seed) for cid, fn in _EXPRESSIONS.items()}
    verdicts = (_gauge_candidates(value)
                + _majorana_candidates(seed)
                + _cosmology_candidates(value)
                + _hubble_candidates(value, seed)
                + _weinberg_and_soft_candidates(value)
                + _flavour_candidates(value)
                + _record_candidates())
    path = _path_seed()
    return [
        replace(v, computed_on_path=_EXPRESSIONS[v.candidate_id](path))
        if v.candidate_id in _EXPRESSIONS else v
        for v in verdicts
    ]


def _gauge_candidates(value: Dict[str, float]) -> List[CandidateVerdict]:
    pi = math.pi
    out: List[CandidateVerdict] = []

    # 1. VEV factor = (26/10) * (1 - 1/b3^2)^(3/2), claimed ~ 1.5859
    vev = value["vev-factor-dimension-ratio"]
    out.append(CandidateVerdict(
        candidate_id="vev-factor-dimension-ratio",
        expression="(D_bulk/10) * (1 - 1/b3^2)^(3/2)",
        computed=vev, claimed=_VEV_FACTOR_CLAIMED, anchor=_VEV_FACTOR_CLAIMED,
        anchor_source="framework VEV calibration factor",
        verdict="FALSIFIED",
        note=(f"Evaluates to {vev:.4f}, not the claimed 1.5859 -- off by "
              f"{abs(vev - _VEV_FACTOR_CLAIMED) / _VEV_FACTOR_CLAIMED:.0%}. "
              "The proposal fails its own target before physics enters."),
    ))

    # 2. alpha_GUT coefficient from Vol(S^5) = pi^3 wrapping a D5 singularity
    computed_coeff = value["alpha-gut-s5-volume"]
    vol_s5_ratio = pi ** 3 / (10.0 * pi)  # = pi^2/10
    out.append(CandidateVerdict(
        candidate_id="alpha-gut-s5-volume",
        expression="1 / (Vol(S^5) * k_beth / chi_eff)",
        computed=computed_coeff, claimed=0.032177, anchor=_ALPHA_GUT_COEFF,
        anchor_source="framework GUT calibration 1/(10*pi)",
        verdict="FALSIFIED",
        note=(f"Evaluates to {computed_coeff:.5f} vs the calibration "
              f"{_ALPHA_GUT_COEFF:.5f} -- {abs(computed_coeff/_ALPHA_GUT_COEFF-1):.0%} off. "
              "Separately noted: Vol(S^5)=pi^3 differs from 10*pi by exactly "
              f"pi^2/10 = {vol_s5_ratio:.4f} (1.3%), a coincidence recorded "
              "under NEAR_MISS below."),
        extras={"vol_s5_over_10pi": vol_s5_ratio},
    ))
    out.append(CandidateVerdict(
        candidate_id="vol-s5-ten-pi-coincidence",
        expression="Vol(S^5) = pi^3 vs 10*pi",
        computed=pi ** 3, claimed=None, anchor=10.0 * pi,
        anchor_source="framework GUT calibration denominator",
        verdict="NEAR_MISS_NOTED",
        note=("pi^3 = 31.006 vs 10*pi = 31.416: 1.3% apart because "
              "pi^2/10 = 0.98696. Recorded, not adopted -- a 1.3% miss among "
              "the space of small closed forms is well inside the "
              "look-elsewhere trap this framework already documented for "
              "theta_13."),
    ))

    return out


def _majorana_candidates(seed: _Seed) -> List[CandidateVerdict]:
    pi = math.pi
    out: List[CandidateVerdict] = []

    # 3. Majorana phase eta = pi*sqrt(det/chi_eff) + 2pi/b3 with det = -25
    det_ratio = -25.0 / seed.chi_eff
    out.append(CandidateVerdict(
        candidate_id="majorana-eta-picard",
        expression="pi*sqrt(-25/chi_eff) + 2*pi/b3, claimed = 5*pi/12",
        computed=None, claimed=math.degrees(5 * pi / 12), anchor=None,
        anchor_source="no measurement of eta exists",
        verdict="ILL_FORMED",
        note=(f"sqrt({det_ratio:.4f}) is imaginary, so the expression is not "
              "a real angle as written. Even taking |det|: pi*(5/12) + pi/12 "
              "= pi/2 = 90 deg, not the claimed 75 deg. Twice inconsistent. "
              "The det(N+ n N-) = -25 input is also not derived from any "
              "lattice data present in this codebase."),
    ))

    return out


def _cosmology_candidates(value: Dict[str, float]) -> List[CandidateVerdict]:
    out: List[CandidateVerdict] = []

    # 4. Baryogenesis prefactor J_CP / (Vol(G2)^2 * d^3) * (b3/chi_eff)
    baryo = value["baryogenesis-golay-prefactor"]
    out.append(CandidateVerdict(
        candidate_id="baryogenesis-golay-prefactor",
        expression="J_CP / (Vol(G2)^2 * d^3) * (b3/chi_eff)",
        computed=baryo, claimed=None, anchor=_ETA_B,
        anchor_source="Planck 2018 + BBN eta_B",
        verdict="FALSIFIED",
        note=(f"Gives {baryo:.2e} vs eta_B = {_ETA_B:.2e} -- a factor "
              f"{baryo / _ETA_B:.1f} off (and 19x off the baryon-to-entropy "
              "ratio). Order-of-magnitude proximity only; 'cleanly outputs a "
              "fixed coefficient' is not supported."),
    ))

    # 5. Lambda = (b3/chi_eff) * k_beth / 2^b3, claimed ~ 1.17e-120
    lam = value["lambda-golay-capacity"]
    out.append(CandidateVerdict(
        candidate_id="lambda-golay-capacity",
        expression="(b3/chi_eff) * k_beth / 2^b3",
        computed=lam, claimed=1.17e-120, anchor=1.1e-120,
        anchor_source="observed Lambda in Planck units (order)",
        verdict="FALSIFIED",
        note=(f"Evaluates to {lam:.3e} -- the claimed 1.17e-120 fabricates "
              "114 orders of magnitude. The mantissa happens to match, which "
              "makes the exponent error easy to miss on a skim; that is why "
              "this gate exists."),
    ))

    return out


def _hubble_candidates(value: Dict[str, float], seed: _Seed) -> List[CandidateVerdict]:
    out: List[CandidateVerdict] = []

    # 6. Hubble shift = H0 * (1 - (w0/-1)^alpha_leak), claimed 4.15
    h0_local = seed.h0_local  # FITTED composite, at the proposals' seed
    shift = value["hubble-shift-alpha-leak"]
    out.append(CandidateVerdict(
        candidate_id="hubble-shift-alpha-leak",
        expression="H0_local * (1 - (23/24)^(1/sqrt(6)))",
        computed=shift, claimed=4.15, anchor=h0_local - _H0_PLANCK,
        anchor_source="SH0ES-vs-Planck gap using framework H0_local",
        verdict="FALSIFIED",
        note=(f"Gives {shift:.2f} km/s/Mpc, not the claimed 4.15; "
              f"{h0_local:.2f} - {shift:.2f} = {h0_local - shift:.2f}, which "
              f"does not land on Planck's {_H0_PLANCK}. The reconciliation "
              "claim rests on wrong arithmetic."),
    ))

    return out


def _weinberg_and_soft_candidates(value: Dict[str, float]) -> List[CandidateVerdict]:
    pi = math.pi
    out: List[CandidateVerdict] = []

    # 7. Weinberg angle = (3/8) * (1 - 2/(b3*pi)), claimed ~ 0.2312
    weinberg = value["weinberg-d5-running"]
    out.append(CandidateVerdict(
        candidate_id="weinberg-d5-running",
        expression="(3/8) * (1 - 2/(b3*pi))",
        computed=weinberg, claimed=0.2312, anchor=_SIN2_THETA_W_MZ,
        anchor_source="PDG 2024 sin^2(theta_W)(M_Z)",
        verdict="FALSIFIED",
        note=(f"Evaluates to {weinberg:.5f}, {weinberg / _SIN2_THETA_W_MZ:.2f}x "
              "the measured value. The claimed 'sub-sigma precision' is a "
              "58% miss. (3/8 at the GUT scale is standard group theory; the "
              "proposed one-step correction is not a running calculation.)"),
    ))

    # 8. m_soft = M_Pl * exp(-2*pi*chi_eff/(b3*d)), the one that self-checks
    m_soft = value["soft-susy-golay-suppression"]
    out.append(CandidateVerdict(
        candidate_id="soft-susy-golay-suppression",
        expression="M_Pl_reduced * exp(-2*pi*chi_eff/(b3*d))",
        computed=m_soft, claimed=2.18e16, anchor=_M_GUT_GEV,
        anchor_source="canonical GUT scale (no measured m_soft exists)",
        verdict="PLAUSIBLE_UNTESTABLE",
        note=(f"The only proposal whose arithmetic survives: exponent "
              f"-2pi*144/192 = -1.5*pi exactly, giving {m_soft:.2e} GeV, "
              f"{m_soft / _M_GUT_GEV:.2f}x the canonical GUT scale. But "
              "m_soft is unmeasured (SUSY unobserved), so this is a "
              "candidate, not a prediction that can currently be tested."),
    ))

    return out


def _flavour_candidates(value: Dict[str, float]) -> List[CandidateVerdict]:
    out: List[CandidateVerdict] = []

    # 9. theta_13 = arcsin(alpha_leak/(b3*pi)), claimed 8.618 deg
    t13 = value["pmns-theta13-leak"]
    out.append(CandidateVerdict(
        candidate_id="pmns-theta13-leak",
        expression="arcsin((1/sqrt(6)) / (b3*pi))",
        computed=t13, claimed=8.618, anchor=_THETA_13_DEG,
        anchor_source="NuFIT 6.0 theta_13",
        verdict="FALSIFIED",
        note=(f"Evaluates to {t13:.3f} deg -- the claim of 8.618 deg is a "
              f"{8.618 / t13:.0f}x arithmetic error in the proposal itself. "
              "The formula as written misses experiment by 27x."),
    ))

    # 10. theta_12 = arctan(1/sqrt(5)), claimed a victory at 24.09 deg
    t12 = value["pmns-theta12-golden"]
    t12_sigmas = abs(t12 - _THETA_12_DEG) / _THETA_12_SIGMA
    out.append(CandidateVerdict(
        candidate_id="pmns-theta12-golden",
        expression="arctan(1/sqrt(5))",
        computed=t12, claimed=24.094, anchor=_THETA_12_DEG,
        anchor_source="NuFIT 6.0 theta_12 (33.44 +/- 0.77 deg)",
        verdict="FALSIFIED",
        note=(f"Arithmetic is fine ({t12:.2f} deg) but experiment says "
              f"{_THETA_12_DEG} deg -- a {t12_sigmas:.0f}-sigma miss "
              "presented as a within-tolerance result."),
    ))

    # 11. Muon g-2: Delta a_mu = alpha_EM / (2*pi*b3*k_beth), claimed 24.9e-10
    damu = value["muon-g2-torsion"]
    out.append(CandidateVerdict(
        candidate_id="muon-g2-torsion",
        expression="alpha_EM / (2*pi*b3*k_beth)",
        computed=damu, claimed=2.49e-9, anchor=_DELTA_A_MU_HISTORICAL,
        anchor_source="historical BNL+FNAL vs 2020 WP tension",
        verdict="FALSIFIED",
        note=(f"Evaluates to {damu:.2e}, {damu / 2.49e-9:.0f}x the claimed "
              "value. Also stale as a target: 2024-2025 lattice-HVP results "
              "have largely dissolved the g-2 tension, so 'resolving' it is "
              "no longer the win the proposal assumes."),
    ))

    return out


def _record_candidates() -> List[CandidateVerdict]:
    out: List[CandidateVerdict] = []

    # 12. Axion-mass b3 link / BabyIAXO window: already in the codebase
    out.append(CandidateVerdict(
        candidate_id="axion-babyiaxo-link",
        expression="m_a ~ 3.51 meV in the BabyIAXO window",
        computed=None, claimed=3.51e-3, anchor=None,
        anchor_source="BabyIAXO 2028 sensitivity window",
        verdict="ALREADY_INTEGRATED",
        note=("The b3-to-axion-mass link and its falsification window are "
              "already implemented and tested "
              "(tests/test_axion_photon_coupling.py asserts the BabyIAXO "
              "window). The proposal restates existing work."),
    ))

    # 13. Kahler-Ricci running Re(T) + instanton-corrected W(T)
    out.append(CandidateVerdict(
        candidate_id="running-ret-kahler-ricci",
        expression="dg/dln(mu) = -2*R + grad(Phi)^2/(b3*pi) + ... ; "
                   "W(T) += sum C_i exp(-2*pi*chi_i/(b3*T))",
        computed=None, claimed=None, anchor=None,
        anchor_source="Re(T) tension: 9.865 (Higgs) vs 7.086 (BBN)",
        verdict="OPEN_PROPOSAL",
        note=("Structural idea with no evaluable numbers: the C_i and chi_i "
              "per-cycle inputs do not exist in this codebase and would have "
              "to be invented to implement it. AUTHOR RULING 2026-08-23: "
              "keep FROZEN with zero active code execution -- do not invent "
              "the cycles. An arbitrary running scale on Re(T) would break "
              "the zero-parameter commitment. Revisit only when the TCS "
              "sub-manifold invariants (the actual chi_i) are computed."),
        extras={"author_ruling": "FROZEN_2026_08_23",
                "unfreeze_condition": "computed TCS sub-manifold invariants"},
    ))

    return out


def write_report(
    verdicts: Optional[List[CandidateVerdict]] = None,
    out_path: Optional[Path] = None,
) -> Path:
    if verdicts is None:
        verdicts = evaluate_all_candidates()
    if out_path is None:
        raw = os.environ.get("METAPHYSICA_OUT")
        base = Path(raw).resolve() if raw else Path(__file__).resolve().parents[5]
        out_path = base / "AutoGenerated" / "candidate_closures.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    counts: Dict[str, int] = {}
    for v in verdicts:
        counts[v.verdict] = counts.get(v.verdict, 0) + 1

    payload: Dict[str, Any] = {
        "schema_version": 1,
        "count": len(verdicts),
        "n_pass": 0,
        "proposal_b3": PROPOSAL_B3,
        "n_fail": counts.get("FALSIFIED", 0) + counts.get("ILL_FORMED", 0),
        "verdict_counts": counts,
        "candidates": [asdict(v) for v in verdicts],
        "note": (
            "Externally proposed closed-form parameter closures, evaluated "
            "at the seed they were written with (computed) and, for "
            "comparison, on the path in force (computed_on_path), before "
            "any integration. Most fail their own "
            "claimed numbers; per the framework's standing rule, falsified "
            "candidates stay on the books labelled FALSIFIED so the same "
            "dead end is never explored twice. n_pass is 0 by construction: "
            "this gate records verdicts on proposals, it does not certify "
            "framework predictions."
        ),
    }
    out_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return out_path


def main() -> int:
    verdicts = evaluate_all_candidates()
    print("=" * 74)
    print(" CANDIDATE CLOSURE GATE -- externally proposed parameter closures")
    print("=" * 74)
    for v in verdicts:
        comp = f"{v.computed:.4g}" if v.computed is not None else "--"
        onp = (f"{v.computed_on_path:.4g}"
               if v.computed_on_path is not None else "--")
        clm = f"{v.claimed:.4g}" if v.claimed is not None else "--"
        print(f"  [{v.verdict:20}] {v.candidate_id}")
        print(f"      {v.expression}")
        print(f"      computed={comp}  on_path={onp}  claimed={clm}  ({v.anchor_source})")
    out = write_report(verdicts)
    counts: Dict[str, int] = {}
    for v in verdicts:
        counts[v.verdict] = counts.get(v.verdict, 0) + 1
    print()
    print("  " + "  ".join(f"{k}={n}" for k, n in sorted(counts.items())))
    print(f"  Report written to: {out}")
    # Report-only: FALSIFIED verdicts are the honest OUTPUT of this gate,
    # not a build failure.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
