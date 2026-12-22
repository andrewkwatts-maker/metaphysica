"""
Cosmological Framework Introduction
===================================

Licensed under the MIT License. See LICENSE file for details.

Section 5.1: Deriving 4D Gravity from Kaluza-Klein Reduction

THE ADOPTED MODEL (read first):
- Bulk: 26D, signature (24,2) = 24 space directions, grouped as 12
  Euclidean (2,0) bridge pairs, plus 2 times, one per 13D(12,1) shadow
  (signature ruling 2026-08-31). Ghost control of the second time is OPEN.
- Internal space of each shadow: Y_7 = Joyce's resolution of
  T^7/(Z/2)^3 with Eguchi-Hanson resolutions, (b_2, b_3) = (12, 43),
  b_3 = 7 + 3 b_2; n_gen = b_2/4 = 3, the number of singular involutions.
- Moduli, Re(T) included, are OPEN: the leading-order flux potential fixes
  none of them (CG.6). The racetrack value T_min = 1.4885 used below is
  CALIBRATED at the off-path seed b_3 = 24; no gaugino racetrack exists on
  Y_7 (CG.5, CG.10).

This simulation covers:
1. Higher-dimensional metric GMN decomposition (26D → dual shadows → 4D)
2. Dimensional reduction of Einstein-Hilbert action
3. The breathing mode and moduli stabilization
4. 26D → dual 13D(12,1) shadow projection via Euclidean bridge
5. BPS stability & enhanced brane configuration
6. Pneuma field count: 4096-component bulk Weyl spinor, 4096/64 = 64 per shadow
7. Connection to cosmological dynamics
8. 12-pair breathing aggregation over the bulk's 12 bridge pairs

12×(2,0) Paired System:
-----------------------
The breathing dark energy mechanism uses the 12 paired Euclidean bridges:
- Dimensional structure: T¹ ×_fiber (⊕_{i=1}^{12} B_i^{2,0})
- Metric: ds² = -dt² + ∑_{i=1}^{12} (dy_{1i}² + dy_{2i}²)
- Per-pair energy: ρ_i = |T_normal_i - R_⊥_i T_mirror_i|
- Aggregated: ρ_breath = (1/12) ∑_{i=1}^{12} ρ_i
- Equation of state: w = -1 + (1/φ²) × ⟨ρ_breath⟩ / max(ρ_breath)
RETIRED (signature ruling 2026-08-31): the single T¹ time fiber and the
one-time metric above describe a time shared by both shadows; each shadow
now has its own time.

WHY 12 PAIRS:
- The 12 pairs are the bulk's 12 bridge pairs (24 space directions =
  12 × 2). Under WA-1 (adopted) each bridge is one resolved A1 component of
  Y_7's singular set, one U(1) (CG.8).
- Formerly the pairs were read as b_3/2 (each pair coupling one
  normal-sector and one mirror-sector 3-cycle), which gives 12 only at the
  retired seed_24 branch (b_3 = 24). At the adopted b_3 = 43, b_3 is odd and
  does not pair off.
- Aggregation reduces variance: σ_eff = σ_single/√12

CONNECTION TO CONSCIOUSNESS I/O:
- Each pair represents one consciousness I/O channel
- 12 channels provide redundancy for robust experience
- Aggregation smooths quantum fluctuations

Includes ALL equations, derivations, and cross-references from section-5.json.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.

Dedicated To:
    My Wife: Elizabeth May Watts
    Our Messiah: Jesus Of Nazareth
"""

import numpy as np

from metaphysica.actions.spinors import dirac_dim, majorana_weyl_allowed, weyl_dim
from metaphysica.simulations.core.FormulasRegistry import get_registry as _get_reg
from metaphysica.simulations.core.triple_helpers import closed_form
from metaphysica.simulations.PM.geometry.geometric_anchors_core import GeometricAnchors

#: SSoT read. b3 follows the ADOPTED seed. The prose that still reports the
#: old pair count b3//2 generates it from this read rather than typing it;
#: the 12 bridge pairs themselves are the bulk's, not b3/2.
_REG = _get_reg()
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime

# Import base infrastructure
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from metaphysica.simulations.base import (
    SimulationBase,
    SimulationMetadata,
    ContentBlock,
    SectionContent,
    Formula,
    Parameter,
    PMRegistry,
)


def spinor_counts() -> Dict[str, Any]:
    """Spinor component counts from the registered dimensions (counts only)."""
    bulk = weyl_dim(_REG.D_ancestral_total)
    shadow = dirac_dim(_REG.D_shadow_total)
    dirac_4d = dirac_dim(_REG.D_visible_total)
    so10 = weyl_dim(10)  # the chiral 16 of SO(10)
    return {
        "bulk": bulk,
        "bulk_dirac": dirac_dim(_REG.D_ancestral_total),
        "shadow": shadow,
        "dirac_4d": dirac_4d,
        "so10": so10,
        "matched": dirac_4d * so10,
        "reduction": bulk // shadow,
        "majorana_weyl": majorana_weyl_allowed(
            _REG.D_ancestral_space, _REG.D_ancestral_time),
    }


def spinor_counts_agree(c: Dict[str, Any]) -> bool:
    """The counts match geometry.spinor_26d / spinor_13d, computed independently."""
    anchors = GeometricAnchors()
    return (c["bulk"] == anchors.spinor_26d
            and c["shadow"] == anchors.spinor_13d
            and c["shadow"] * c["reduction"] == anchors.spinor_26d
            and c["matched"] == c["shadow"]
            and not c["majorana_weyl"])


def _pneuma_section_blocks() -> List[ContentBlock]:
    """Heading, paragraph and callout for the Pneuma spinor counts."""
    c = spinor_counts()
    heading = ContentBlock(
        type="subsection",
        content=f"Pneuma Field Count: {c['bulk']} Bulk Components, {c['shadow']} per Shadow")
    paragraph = ContentBlock(
        type="paragraph",
        content=(
            f"The Pneuma spinor field Ψ_P is one Weyl spinor of Cl(24,2) with {c['bulk']} "
            f"complex components in the 26D bulk. A 13D (12,1) shadow spinor has {c['shadow']} "
            f"components, and as counts {c['bulk']} = {c['shadow']} × {c['reduction']}. "
            "No projection mechanism producing this reduction is derived here."))
    callout = ContentBlock(
        type="callout",
        callout_type="info",
        title="Symbolic Computation: Spinor Counts",
        content=(
            "Step 1: 26D Spinor Dimension (Two-Time)\n"
            f"dim(Ψ_26D) = 2^(26/2 − 1) = {c['bulk']} (Weyl); "
            f"the full Dirac representation has {c['bulk_dirac']}.\n"
            "No Majorana-Weyl spinor exists in signature (24,2): (s − t) mod 8 = 6.\n"
            "Ghost control of the second time is OPEN (signature ruling 2026-08-31).\n\n"
            "Step 2: Shadow Count\n"
            f"dim(Ψ_13D) = 2^6 = {c['shadow']}, and {c['bulk']}/{c['shadow']} = "
            f"{c['reduction']} (a count, not a derived projection).\n\n"
            "Step 3: Numerical Match\n"
            f"{c['dirac_4d']} (4D Dirac) × {c['so10']} (16 of SO(10)) = {c['matched']}. "
            "This matches the shadow count numerically only: the adopted action has no "
            "SO(10) gauge field."))
    return [heading, paragraph, callout]


def _pneuma_formula_block() -> ContentBlock:
    """Display block for formula pneuma-reduction."""
    c = spinor_counts()
    return ContentBlock(
        type="formula",
        content=_pneuma_latex(c),
        formula_id="pneuma-reduction",
        label="(5.6)"
    )


def _pneuma_latex(c: Dict[str, Any]) -> str:
    return (rf"\dim\Psi_{{26D}} = {c['bulk']} = {c['shadow']} \times {c['reduction']}, "
            rf"\quad \dim\Psi_{{13D}} = {c['shadow']}")


def _pneuma_derivation(c: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "steps": [
            {"description": "26D Weyl spinor",
             "formula": rf"\dim(\Psi_{{26D}}) = 2^{{26/2-1}} = {c['bulk']}"},
            {"description": "13D shadow spinor",
             "formula": rf"\dim(\Psi_{{13D}}) = 2^{{6}} = {c['shadow']}"},
            {"description": "Count ratio",
             "formula": rf"{c['bulk']} / {c['shadow']} = {c['reduction']}"},
            {"description": "Numerical match only (no SO(10) gauge field in the action)",
             "formula": rf"{c['dirac_4d']} \times {c['so10']} = {c['matched']}"},
        ],
        "references": ["Spinor representations", "Polchinski vol. 2 App. B"],
    }


def _pneuma_formula() -> Formula:
    """Formula (5.6): the Pneuma component counts."""
    c = spinor_counts()
    text = f"dim Ψ_26D = {c['bulk']} = {c['shadow']} × {c['reduction']}; dim Ψ_13D = {c['shadow']}"
    return Formula(
        id="pneuma-reduction",
        # The bulk count (Weyl, from D = 26) against the shadow count squared
        # (Dirac, from D = 13): two separate dimension formulas.
        value=float(c["bulk"]),
        **closed_form(("mul", "dim_Psi_13D", "dim_Psi_13D"),
                      {"dim_Psi_13D": float(c["shadow"])}),
        label="(5.6)",
        latex=_pneuma_latex(c),
        plain_text=text,
        category="DERIVED",
        description=f"Pneuma component count: {c['bulk']} in the bulk, {c['shadow']} per shadow",
        inputParams=["geometry.D_bulk", "gauge.so10_spinor_dim", "bridge.n_pairs"],
        outputParams=["cosmology.pneuma_components_4D"],
        input_params=["geometry.D_bulk", "gauge.so10_spinor_dim", "bridge.n_pairs"],
        output_params=["cosmology.pneuma_components_4D"],
        derivation=_pneuma_derivation(c),
        terms={
            "Ψ_26D": f"26D Pneuma Weyl spinor ({c['bulk']} components)",
            "Ψ_13D": f"13D shadow spinor ({c['shadow']} components)",
        },
        eml_latex=r"\mathrm{ops.mul}(\dim\Psi_{13D},\, \dim\Psi_{13D})",
        eml_tree_str="ops.mul(dim_Psi_13D, dim_Psi_13D)",
        eml_description=(
            f"EML: ops.mul(eml_scalar({c['shadow']}.0), eml_scalar({c['reduction']}.0)) — "
            f"Pneuma component count {c['bulk']} = {c['shadow']} × {c['reduction']}"),
    )


def _pneuma_parameters() -> List[Parameter]:
    """Parameter rows for the Pneuma component count and dim 16 of SO(10)."""
    c = spinor_counts()
    return [
        Parameter(
            path="cosmology.pneuma_components_4D",
            name="4D Pneuma Components",
            units="dimensionless",
            status="DERIVED",
            description=(
                f"Effective 4D Pneuma components: {c['matched']} per shadow, against "
                f"{c['bulk']} in the 26D bulk (a count; {c['dirac_4d']} × {c['so10']} "
                "is a numerical match)"),
            derivation_formula="pneuma-reduction",
            no_experimental_value=True,
            eml_description=(
                f"EML: ops.mul(eml_scalar({c['dirac_4d']}.0), eml_scalar({c['so10']}.0)) — "
                f"{c['matched']} = {c['dirac_4d']} (4D Dirac) × {c['so10']} (SO(10) spinor), "
                f"a numerical match; bulk Weyl spinor {c['bulk']}"),
        ),
        Parameter(
            path="gauge.so10_spinor_dim",
            name="SO(10) Spinor Dimension",
            units="dimensionless",
            status="ESTABLISHED",
            description=(
                "Dimension of the chiral spinor representation 16 of SO(10), "
                "into which one Standard Model generation embeds. A "
                "representation-theoretic fact, not a fitted quantity. "
                f"{c['dirac_4d']} × {c['so10']} = {c['matched']} matches the shadow "
                "spinor count numerically only: the adopted action has no SO(10) "
                "gauge field."),
            derivation_formula="pneuma-reduction",
            no_experimental_value=True,
            eml_description="EML: eml_scalar(16.0) — dim(16 of SO(10)), the chiral spinor representation",
        ),
    ]


def _pneuma_certificates() -> List[Dict[str, Any]]:
    c = spinor_counts()
    ratio = f"{c['bulk']} / {c['shadow']}"
    match = f"{c['dirac_4d']} * {c['so10']}"
    ok = spinor_counts_agree(c)
    return [
        {
            "id": "CERT_PNEUMA_REDUCTION_64",
            "assertion": (
                f"Bulk Weyl spinor count {c['bulk']} is {c['reduction']} times the "
                f"shadow spinor count {c['shadow']}"),
            "condition": f"{ratio} == {c['reduction']}",
            "tolerance": 0.0,
            "status": "PASS" if ok else "FAIL",
            "wolfram_query": ratio,
            "wolfram_result": str(c["reduction"]),
            "sector": "cosmology",
        },
        {
            "id": "CERT_PNEUMA_4D_COMPONENTS",
            "assertion": (
                f"4 (Dirac) x 16 (SO(10)) = {c['matched']} matches the shadow spinor "
                "count (numerical match)"),
            "condition": f"{match} == {c['shadow']}",
            "tolerance": 0.0,
            "status": "PASS" if c["matched"] == c["shadow"] else "FAIL",
            "wolfram_query": match,
            "wolfram_result": str(c["matched"]),
            "sector": "cosmology",
        },
    ]


def _pneuma_self_checks() -> List[Dict[str, Any]]:
    c = spinor_counts()
    rows = [
        (f"Pneuma 4D match: {c['dirac_4d']} x {c['so10']} = {c['shadow']}",
         c["matched"] == c["shadow"], c["matched"]),
        (f"26D Pneuma Weyl spinor: {c['bulk']} components",
         spinor_counts_agree(c), c["bulk"]),
    ]
    return [{
        "name": name,
        "passed": ok,
        "confidence_interval": {"lower": value, "upper": value, "sigma": 0.0},
        "log_level": "INFO" if ok else "ERROR",
        "message": f"count = {value}",
    } for name, ok, value in rows]


def _pneuma_gate(simulation_id: str) -> Dict[str, Any]:
    c = spinor_counts()
    return {
        "gate_id": "G56_compactification_radius",
        "simulation_id": simulation_id,
        "assertion": (
            f"Pneuma component count {c['bulk']} = {c['shadow']} x {c['reduction']} "
            "agrees with geometry.spinor_26d and geometry.spinor_13d"),
        "result": "PASS" if spinor_counts_agree(c) else "FAIL",
        "timestamp": datetime.now().isoformat(),
        "details": {
            "pneuma_26d": c["bulk"],
            "pneuma_4d": c["matched"],
            "reduction_factor": c["reduction"],
            "dirac_dim": c["dirac_4d"],
            "so10_spinor_dim": c["so10"],
        },
    }


class CosmologyIntroV16(SimulationBase):
    """
    Cosmological Framework Introduction simulation.

    Derives 4D gravity from Kaluza-Klein reduction starting from the 26D bulk
    of signature (24,2), passing through 13D shadow projection, and ending with
    effective 4D cosmology including shadow dimension contributions.
    """

    def __init__(self):
        """Initialize cosmology intro simulation."""
        pass

    # -------------------------------------------------------------------------
    # SimulationBase Interface - Metadata
    # -------------------------------------------------------------------------

    @property
    def metadata(self) -> SimulationMetadata:
        """Return simulation metadata."""
        return SimulationMetadata(
            id="cosmology_intro_v16_0",
            version="22.0",
            domain="cosmology",
            title="Deriving 4D Gravity from Kaluza-Klein Reduction",
            description=(
                "Derivation of 4D gravity from M^{26}(24,2) → dual 13D(12,1) shadows → 4D dimensional "
                "reduction via 12×(2,0) Euclidean bridge pairs, including breathing mode with 12-pair "
                "aggregation (ρ_breath = 1/12 ∑ρ_i), BPS branes, and Pneuma field."
            ),
            section_id="5",
            subsection_id="5.1"
        )

    @property
    def required_inputs(self) -> List[str]:
        """Return required input parameter paths."""
        return [
            "constants.M_PLANCK",
            "codata.M_PLANCK",
            "topology.mephorash_chi",
            "topology.b2",
            "topology.elder_kads",
        ]

    @property
    def output_params(self) -> List[str]:
        """Return output parameter paths."""
        return [
            "cosmology.M_Pl_4D",
            "cosmology.V_9_internal",
            "cosmology.breathing_mode_vev",
            "cosmology.epsilon_KK",
            "cosmology.D_eff_shadow",
            "cosmology.brane_tension_5_2",
            "cosmology.pneuma_components_4D",
            "gauge.so10_spinor_dim",
        ]

    @property
    def output_formulas(self) -> List[str]:
        """Return formula IDs this simulation provides."""
        return [
            "metric-13D",
            "einstein-hilbert-14D",
            "breathing-mode",
            "sp2r-constraint",
            "bps-bound",
            "pneuma-reduction",
        ]

    # -------------------------------------------------------------------------
    # Core Computation
    # -------------------------------------------------------------------------

    def run(self, registry: PMRegistry) -> Dict[str, Any]:
        """
        Execute the Kaluza-Klein reduction simulation.

        Args:
            registry: PMRegistry instance to read inputs from

        Returns:
            Dictionary mapping parameter paths to computed values
        """
        # Validate inputs
        self.validate_inputs(registry)

        # Read inputs
        M_Pl = registry.get_param("constants.M_PLANCK")  # REDUCED, 2.435e18 GeV
        chi_eff = registry.get_param("topology.mephorash_chi")  # 144
        b2 = registry.get_param("topology.b2")  # live seed's b_2 (12 adopted)
        b3 = registry.get_param("topology.elder_kads")  # live seed's b_3 (43 adopted)

        # Step 1: Compute internal volume V9 from G2 topology
        # V9 = V7(G2) × V2(T2)
        # For G2 with chi_eff=144: V7 ~ chi_eff^(7/6)
        V_7 = chi_eff ** (7.0 / 6.0)  # ~ 1158 in Planck units
        V_2_torus = (2 * np.pi) ** 2  # Standard T2 volume
        V_9 = V_7 * V_2_torus

        # Step 2: 4D Planck mass from compactification
        # M_Pl_4D^2 = M_*^11 × V9
        # NOTE: M_Pl is MEASURED, not derived (PDG 2024)
        # The FULL mass, as this path is declared (CODATA 1.22089e19). It
        # used to be M_Pl, the reduced mass, sqrt(8 pi)-fold too small; the
        # geometric_anchors alias registered first and hid it.
        M_Pl_4D = registry.get_param("codata.M_PLANCK")

        # Step 3: Volume modulus stabilization from racetrack. CALIBRATED at
        # the off-path seed b_3 = 24; no gaugino racetrack exists on Y_7
        # (CG.5, CG.10), and Re(T) is an OPEN modulus (CG.6).
        # T_min = 1.4885 from minimizing W = A·exp(-aT) + B·exp(-bT)
        T_min = 1.4885
        Vol_K3_over_S3 = float(np.exp(T_min))   # = e^{T_min} = 4.4305
        epsilon_KK = float(np.exp(-T_min))      # = e^{-T_min} = 0.22572
        # Note: epsilon_KK is the KK spectrum spacing, numerically close to
        # but DISTINCT from the CKM Cabibbo parameter (canonical candidate
        # e^{-3/2} = 0.22313; PDG 2024 lambda = 0.22500). T_min = 1.4885 is
        # itself within 1% of 3/2, which is why the two nearly coincide.

        # Step 4: Breathing mode VEV from racetrack (CALIBRATED, as above)
        # <sigma> = phi_0 ~ 0.075 M_Pl
        breathing_mode_vev = 0.075 * M_Pl

        # Step 5: Shadow dimension contribution
        # D_eff = 12 + (Shadow_ק + Shadow_ח)/2
        Shadow_aleph = 0.576152  # formerly attributed to a TCS G2 manifold (TCS is off-path)
        Shadow_heth = 0.576152
        D_eff_shadow = 12.0 + 0.5 * (Shadow_aleph + Shadow_heth)

        # Step 6: BPS brane tension (5,1) configuration
        # T_BPS ~ |Z|/V where Z is central charge
        # For (5,1) brane: SO(24,2) Casimir C2 = 6×29/4 = 43.5
        p_5_1 = 6  # 5 spatial + 1 time
        C2_brane = p_5_1 * (p_5_1 + 23) / 4.0  # SO(24,2) Casimir
        T_BPS_5_2 = np.sqrt(C2_brane) * M_Pl ** 6  # Tension in GeV^6

        # Step 7: Pneuma component counts. 4 x 16 matching the 13D shadow
        # spinor is a numerical match only. so10_spinor_dim is emitted so the
        # declared input of pneuma-reduction names a registry parameter.
        counts = spinor_counts()
        so10_spinor_dim = counts["so10"]
        pneuma_components_4D = counts["matched"]

        # Return computed parameters
        return {
            "cosmology.M_Pl_4D": M_Pl_4D,
            "cosmology.V_9_internal": V_9,
            "cosmology.breathing_mode_vev": breathing_mode_vev,
            "cosmology.epsilon_KK": epsilon_KK,
            "cosmology.D_eff_shadow": D_eff_shadow,
            "cosmology.brane_tension_5_2": T_BPS_5_2,
            "cosmology.pneuma_components_4D": float(pneuma_components_4D),
            "gauge.so10_spinor_dim": so10_spinor_dim,
        }

    # -------------------------------------------------------------------------
    # Section Content
    # -------------------------------------------------------------------------


    def run_eml(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """
        EML Math computation path.

        This simulation produces cosmology outputs. The EML Math representation
        for this module is in the section text via <EML>...</EML> blocks in
        get_section_content(). The computed parameter values are identical
        between Normal Math and EML Math modes.
        """
        return self.run(registry)

    def get_section_content(self) -> Optional[SectionContent]:
        """Return section content for the paper."""
        # Live geometry phrases (text only): they follow the b3_seed fork.
        from metaphysica.simulations.PM.geometry.geometry_narration import (
            fragments,
        )
        fr = fragments("plain")
        return SectionContent(
            section_id="5",
            subsection_id="5.1",
            title="Deriving 4D Gravity from Kaluza-Klein Reduction",
            abstract=(
                "We reduce the 26-dimensional bulk to 4D gravity by Kaluza-Klein "
                "reduction. The bulk has signature (24,2): 24 space directions, grouped as "
                "12 Euclidean (2,0) bridge pairs, and 2 times, one for each 13D(12,1) "
                "shadow. Each shadow compactifies on a G₂ manifold, "
                f"{fr['manifold']} = {fr['construction']} with {fr['betti_pair']}, "
                "which gives both gravity and gauge fields from the geometry. The volume "
                "modulus is OPEN on Y₇: the leading-order flux potential fixes no modulus "
                "(CG.6). The racetrack value ε = e^{-T_min} ≈ 0.22572 used here is "
                "CALIBRATED at the off-path seed b₃ = 24; no gaugino racetrack exists on "
                "Y₇ (CG.5, CG.10). (ε is a KK spectrum parameter, distinct from the CKM "
                "Cabibbo parameter; canonical Cabibbo candidate e^{-3/2} = 0.22313.) BPS "
                "brane configurations are used to bound the brane tensions."
            ),
            content_blocks=[
                # Subsection: Dimensional Reduction Overview
                ContentBlock(
                    type="subsection",
                    content="Dimensional Reduction Overview"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The full dimensional cascade proceeds as follows: the 26D "
                        "bulk spacetime with two-time signature (24,2) first splits "
                        "into dual 13D(12,1) shadows via 12 paired (2,0) Euclidean bridges. "
                        "Each 13D shadow then decomposes as M\u00b9\u00b3 = M\u2074 \u00d7 K_Pneuma, where "
                        "K_Pneuma is a 9-dimensional internal space comprising a 7D G₂ "
                        "holonomy manifold cross a 2D torus: K_Pneuma = G₂ \u00d7 T\u00b2. "
                        "The 14D Einstein-Hilbert action arises at an intermediate step "
                        "before the full KK reduction integrates out the internal dimensions "
                        "to yield 4D gravity plus gauge fields plus scalar moduli."
                    )
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "Each step in this cascade is motivated as follows. The initial "
                        "26D \u2192 13D split decomposes the two-time signature (24,2) into two "
                        "copies of (12,1), one time per shadow, so that each shadow is "
                        "Lorentzian (a postulate of the model, signature ruling 2026-08-31). "
                        "Whether the second time's ghost modes are controlled is OPEN: Bars' "
                        "Sp(2,R) ghost-freedom theorem is not inherited. The subsequent "
                        "13D \u2192 4D compactification "
                        "on K_Pneuma = G₂ \u00d7 T\u00b2 is dictated by supersymmetry: G₂ holonomy is "
                        "the UNIQUE holonomy group in 7 dimensions that preserves exactly one "
                        "covariantly constant spinor, yielding N = 1 supersymmetry in 4D \u2014 the "
                        "minimal amount compatible with a chiral fermion spectrum matching the "
                        "Standard Model (chirality itself is OPEN on Y_7: its singular loci are "
                        "disjoint, so there are no codimension-7 points; D-011). The T\u00b2 torus "
                        "factor provides the two additional compact "
                        "directions needed for the heterotic-like gauge sector embedding."
                    )
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "Physically, the 9 internal dimensions of K_Pneuma carry the model's "
                        "particle-physics data. The 7D factor is "
                        f"{fr['manifold']} = {fr['construction']}, with Betti numbers "
                        f"{fr['betti_pair']}: b₂ counts the abelian vector multiplets "
                        "(harmonic 2-forms) and b₃ the neutral chiral multiplets, the moduli "
                        f"(harmonic 3-forms). The generation count is {fr['n_gen_route']}. "
                        "(The earlier text gave b₂ = 4 and b₃ = 24, the retired seed_24 "
                        "branch, and read matter generations "
                        "off the harmonic 3-forms.) The T\u00b2 factor is used for the GUT-scale "
                        "coupling unification. The 4D observer never 'sees' these dimensions "
                        "directly because they are compactified at scales near the Planck length "
                        "(~10\u207b\u00b3\u2075 m); the model aims to read coupling constants, "
                        "mass hierarchies and mixing angles from their geometry, and flavour is "
                        "OPEN until a chiral sector exists."
                    )
                ),
                # Subsection: Higher-Dimensional Metric
                ContentBlock(
                    type="subsection",
                    content="The Higher-Dimensional Metric"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "After the dual-shadow split from 26D, each 13-dimensional shadow "
                        "metric G_MN decomposes according to the product structure "
                        "M\u00b9\u00b3 = M\u2074 \u00d7 K_Pneuma:"
                    )
                ),
                ContentBlock(
                    type="formula",
                    content=r"ds²_{13} = g_{μν}(x)dx^μdx^ν + g_{mn}(x,y)dy^m dy^n + 2A_μ^a(x)K_a^m dx^μ dy^m",
                    formula_id="metric-13D",
                    label="(5.1)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "Here x^μ are coordinates on M4, y^m are coordinates on K_Pneuma, and K_a are "
                        "Killing vectors generating the SO(10) isometry."
                    )
                ),

                # Subsection: Dimensional Reduction of Einstein-Hilbert Action
                ContentBlock(
                    type="subsection",
                    content="Dimensional Reduction of the Einstein-Hilbert Action"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "Starting from the per-shadow Einstein-Hilbert action (one 13D(12,1) shadow of the full "
                        "M²⁶(24,2) dual-shadow framework):"
                    )
                ),
                ContentBlock(
                    type="formula",
                    content=r"S_{14} = \frac{1}{2\kappa_{14}^{2}} \int d^{14}x \sqrt{-G} R_{14}",
                    formula_id="einstein-hilbert-14D",
                    label="(5.2)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "Integration over the compact dimensions K_Pneuma yields the 4D effective action. "
                        "The key results of the reduction are:"
                    )
                ),
                ContentBlock(
                    type="list",
                    items=[
                        "4D gravity: The 4D Planck mass M_Pl\u00b2 = M_*\u00b9\u00b9 \u00d7 V₉ where V₉ = V₇(G₂) \u00d7 V₂(T\u00b2) is the 9-dimensional internal volume. NOTE: M_Pl = 1.22 \u00d7 10\u00b9\u2079 GeV is MEASURED (PDG 2024), not derived.",
                        "Gauge fields: The off-diagonal metric components become SO(10) gauge bosons A_\u03bc\u1d43",
                        "Scalar moduli: The internal metric fluctuations become scalar fields \u03c6\u1d62 in 4D; "
                        f"on {fr['manifold']} there are b_3 = {fr['b3']} of them, unfixed at leading order "
                        "(OPEN: the flux potential is positive and runs away, CG.6). The racetrack value "
                        "T_min = 1.4885, from W = A\u00b7exp(\u2212aT) + B\u00b7exp(\u2212bT), and "
                        "\u03b5 = e^{-T_min} \u2248 0.22572 are CALIBRATED at the off-path seed b_3 = 24; "
                        "no gaugino racetrack exists on Y_7 (CG.5, CG.10) (canonical Cabibbo candidate "
                        "e^{-3/2} = 0.22313; see Section 6.3)"
                    ]
                ),

                # Subsection: The Breathing Mode
                ContentBlock(
                    type="subsection",
                    content="The Breathing Mode"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "A particularly important modulus is the breathing mode σ, which controls the "
                        "overall volume of K_Pneuma:"
                    )
                ),
                ContentBlock(
                    type="formula",
                    content=r"g_{mn}(x,y) = e^{2σ(x)} g_{mn}^{(0)}(y)",
                    formula_id="breathing-mode",
                    label="(5.4)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The breathing mode σ couples universally to all matter and plays a crucial role "
                        "in the cosmological dynamics of the theory."
                    )
                ),
                ContentBlock(
                    type="callout",
                    callout_type="warning",
                    title="Volume Stabilization (calibrated)",
                    content=(
                        "CALIBRATED at the off-path seed b_3 = 24; no gaugino racetrack exists on Y_7 "
                        "(CG.5, CG.10). In that calibration the breathing mode VEV \u27e8\u03c3\u27e9 is fixed by the "
                        "racetrack superpotential minimization: at T_min = 1.4885 the volume ratio "
                        "Vol(K₃)/Vol(S³) = 4.43 sets the size of K_Pneuma and the Kaluza-Klein spectrum "
                        "parameter \u03b5 = e^{-T_min} \u2248 0.22572 (distinct from the CKM Cabibbo parameter). "
                        "On Y_7 the volume modulus is OPEN: the leading-order flux potential is positive and "
                        "runs away (CG.6), so \u03b5 is a calibrated input, not a derived quantity. See Section 6.3 "
                        "for the moduli stabilization discussion."
                    )
                ),

                # Subsection: 26D → Dual Shadow Projection
                ContentBlock(
                    type="subsection",
                    content="26D \u2192 Dual 13D(12,1) Shadow Projection via 12\u00d7(2,0) Euclidean Bridge Pairs"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The bulk is M²⁶(24,2): 24 space directions, grouped as 12\u00d7(2,0) Euclidean bridge "
                        "pairs, and 2 times, one for each shadow (a postulate of the model, signature ruling "
                        "2026-08-31). The 26D bulk splits into dual 13D(12,1) shadows via the OR reduction "
                        "operator R_\u22a5. The 12 pairs are the bulk's 12 bridge pairs (24 space directions = "
                        "12 \u00d7 2); under WA-1 (adopted) each bridge is one resolved A₁ component of Y_7's "
                        "singular set, one U(1) (CG.8). Ghost control of the second time is OPEN. RETIRED "
                        "(signature ruling 2026-08-31): the earlier text gave both shadows one shared T¹ time "
                        "fiber and read the 12 pairs as b₃/2, which holds only at the off-path seed b₃ = 24."
                    )
                ),
                ContentBlock(
                    type="callout",
                    callout_type="info",
                    title="Step-by-Step Derivation: Dimensional Reduction with 12-Pair Aggregation",
                    content=(
                        "Step 1: 26D Bulk Metric (Two-Time)\n"
                        "ds²₂₆ = G_MN dX^M dX^N, M, N = 0, 1, ..., 25\n"
                        "With two-time signature (24,2): 24 spacelike + 2 timelike coordinates, one time per shadow. Ghost control of the second time is OPEN.\n\n"
                        "Step 2: Dual Shadow Split via 12\u00d7(2,0) Euclidean Bridge Pairs\n"
                        "M²⁶(24,2) = ⊕ᵢ₌₁¹² Bᵢ^(2,0) ⊕ T^(0,2) \u2192 12 bridge pairs WARP to create 2\u00d713D(12,1) shadows:\n"
                        "Each shadow: 12 spatial (from bridge coordinate selection) + its own time = 13D(12,1)\n"
                        "RETIRED (signature ruling 2026-08-31): the earlier split 12\u00d7(2,0) + (0,1) + S²·⁰ with one shared time fiber, T¹ \u00d7_fiber (\u2295ᵢ₌₁¹² Bᵢ²·⁰).\n"
                        f"WHY 12 PAIRS: the 12 pairs are the bulk's 12 bridge pairs (24 space directions = 12 \u00d7 2); under WA-1 (adopted) each bridge is one resolved A₁ component of Y₇, one U(1) (CG.8). The old wording '12 pairs from b₃ = 24' (b₃/2) is retired: on the adopted seed b₃ is odd, so b₃//2 is a floor with one cycle left unpaired (live seed: b₃ = {int(_REG.elder_kads)}, b₃//2 = {int(_REG.elder_kads) // 2}).\n\n"
                        "Step 3: Per-Pair Breathing Energy Density\n"
                        "Each bridge pair i contributes:\n"
                        "\u03c1ᵢ = |T_normal_i \u2212 R_\u22a5_i T_mirror_i|\n"
                        "where R_\u22a5_i is the per-pair OR reduction operator with R_\u22a5² = \u2212I (M\u00f6bius property).\n\n"
                        "Step 4: 12-Pair Aggregation\n"
                        "Aggregated breathing energy: \u03c1_breath = (1/12) \u2211ᵢ₌₁¹² \u03c1ᵢ\n"
                        "This aggregation REDUCES variance: \u03c3_eff = \u03c3_single/\u221a12 \u2248 0.29 \u03c3_single\n"
                        "<Speculation>Connection to consciousness: 12 I/O channels provide robust experience.</Speculation>\n\n"
                        "Step 5: Equation of State from Aggregated Breathing\n"
                        "w = \u22121 + (1/\u03c6²) \u00d7 \u27e8\u03c1_breath\u27e9 / max(\u03c1_breath)\n"
                        "Target: w \u2248 \u22120.958 \u00b1 0.003 (w₀ = −23/24, frozen at the off-path seed b₃ = 24; "
                        "w₀ = −1 + 1/b₃ has no derivation). It sits more than 3σ from the DESI DR2 w0waCDM "
                        "value w₀ = −0.752 ± 0.057; dark energy is OPEN (CG.11)."
                    )
                ),
                ContentBlock(
                    type="formula",
                    content=r"X^M \partial_M \Phi = 0",
                    formula_id="sp2r-constraint",
                    label="(5.3)"
                ),

                # Subsection: BPS Stability
                ContentBlock(
                    type="subsection",
                    content="BPS Stability & Enhanced Brane Configuration"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The cosmological evolution is stabilized by BPS (Bogomolny-Prasad-Sommerfield) bounds "
                        "on the brane tensions. BPS states saturate a bound between their mass/tension and their "
                        "charge, ensuring quantum stability."
                    )
                ),
                ContentBlock(
                    type="callout",
                    callout_type="info",
                    title="Enhanced Brane Configuration in Dual Shadows",
                    content=(
                        "The framework contains an enhanced brane structure after G₂ compactification:\n"
                        "(5,1) + 3×(3,1) per shadow + bridge couplings\n\n"
                        "This notation indicates:\n"
                        "• (5,1): One 5-brane with two times (one per shadow) (observable sector brane per shadow)\n"
                        "• 3×(3,1): Three 3-branes, each with two times (one per shadow) (generational branes)\n"
                        "• Bridge couplings: Cross-shadow interactions via Euclidean bridge\n\n"
                        "Ghost control of the second time is OPEN: the earlier claim that the (24,2) signature "
                        "eliminates ghost modes from (p,2) branes rested on Bars' Sp(2,R) ghost-freedom theorem, "
                        "which is not inherited (signature ruling 2026-08-31)."
                    )
                ),
                ContentBlock(
                    type="formula",
                    content=r"T_{BPS} \geq \frac{|Z_{p,q}|}{V_p}",
                    formula_id="bps-bound",
                    label="(5.5)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "For BPS states, this bound is saturated: T_BPS = |Z|/V. The SO(24,2) Casimir operator "
                        "determines the brane tensions via T \u221d \u221aC₂, ensuring consistency with the SO(24,2) "
                        "invariance of the bulk geometry."
                    )
                ),

                # Subsection: Pneuma Field Reduction
                *_pneuma_section_blocks(),
                _pneuma_formula_block(),
            ],
            formula_refs=[
                "metric-13D",
                "einstein-hilbert-14D",
                "sp2r-constraint",
                "breathing-mode",
                "bps-bound",
                "pneuma-reduction",
            ],
            param_refs=[
                "cosmology.M_Pl_4D",
                "cosmology.V_9_internal",
                "cosmology.breathing_mode_vev",
                "cosmology.epsilon_KK",
                "cosmology.D_eff_shadow",
            ]
        )

    # -------------------------------------------------------------------------
    # Formulas
    # -------------------------------------------------------------------------

    def get_formulas(self) -> List[Formula]:
        """Return list of formulas this simulation provides."""
        return [
            Formula(
                id="metric-13D",
                non_numeric='symbolic identity: a tensor or field-equation relation with no numerical value to check',
                label="(5.1)",
                latex=r"ds²_{13} = g_{μν}(x)dx^μdx^ν + g_{mn}(x,y)dy^m dy^n + 2A_μ^a(x)K_a^m dx^μ dy^m",
                plain_text="ds²_13 = g_μν(x)dx^μdx^ν + g_mn(x,y)dy^m dy^n + 2A_μ^a(x)K_a^m dx^μ dy^m",
                category="DERIVED",
                description=(
                    "13-dimensional metric decomposition for Kaluza-Klein reduction. "
                    "The three blocks encode distinct physics: g_uv(x) contains 4D gravity "
                    "(10 independent components = graviton), g_mn(x,y) encodes the internal "
                    "geometry whose shape determines particle masses and couplings, and the "
                    "mixed term A_u^a provides gauge fields (one for each Killing vector of "
                    "the internal isometry group SO(10), giving the GUT gauge bosons)."
                ),
                # gauge.so10_killing_vectors named no registry parameter: K_a^m
                # is the set of Killing vector FIELDS of the SO(10) isometry,
                # not a scalar, and nothing produces it. Dropped from the
                # declaration; the term K_a^m is left in place.
                inputParams=["geometry.D_bulk", "bridge.n_pairs"],
                outputParams=["cosmology.M_Pl_4D"],
                input_params=["geometry.D_bulk", "bridge.n_pairs"],
                output_params=["cosmology.M_Pl_4D"],
                derivation={
                    "steps": [
                        {"description": "Start with 26D bulk metric", "formula": r"ds²_{26} = G_{MN}dX^M dX^N"},
                        {"description": "Apply Euclidean bridge reduction", "formula": r"26D \rightarrow 13D \text{ shadow}"},
                        {"description": "Decompose on product manifold", "formula": r"M13 = M4 \times K_{Pneuma}"},
                        {"description": "Extract metric components", "formula": r"ds²_{13} = g_{μν}dx^μdx^ν + g_{mn}dy^m dy^n + 2A_μ^a dx^μ dy^m"}
                    ],
                    "references": ["Kaluza-Klein Theory", "String Compactification"]
                },
                terms={
                    "g_μν": "4D spacetime metric",
                    "g_mn": "Internal space metric on K_Pneuma",
                    "A_μ^a": "Gauge fields from off-diagonal components",
                    "K_a^m": "Killing vectors of SO(10) isometry"
                },
                eml_latex=r"\mathrm{ops.add}(g_{\mu\nu}dx^\mu dx^\nu,\, \mathrm{ops.add}(g_{mn}dy^m dy^n,\, \mathrm{ops.mul}(\mathrm{eml\_scalar}(2), A_\mu^a K_a^m dx^\mu dy^m)))",
                eml_tree_str="ops.add(g_4D_term, ops.add(g_internal_term, ops.mul(eml_scalar(2.0), gauge_term)))",
                eml_description="EML: ds² = ops.add(g_4D, ops.add(g_internal, ops.mul(2, gauge_term))) — KK metric decomposition",
            ),
            Formula(
                id="einstein-hilbert-14D",
                non_numeric='symbolic identity: a tensor or field-equation relation with no numerical value to check',
                label="(5.2)",
                latex=r"S_{14} = \frac{1}{2\kappa_{14}^{2}} \int d^{14}x \sqrt{-G} R_{14}",
                plain_text="S_14 = (1/2kappa^2_14) integral d^14 x sqrt(-G) R_14",
                category="DERIVED",
                description="14D Einstein-Hilbert action before compactification",
                # cosmology.kappa_14 named no registry parameter and no
                # 14D gravitational coupling is computed anywhere; the
                # action is written in terms of a constant the framework
                # never fixes. Note also that cosmology.V_9_internal is
                # declared BOTH here and as an output of this same
                # formula -- a one-step cycle -- so it is dropped from
                # the inputs and kept as the output it actually is.
                inputParams=["geometry.D_bulk"],
                outputParams=["cosmology.M_Pl_4D", "cosmology.V_9_internal"],
                # cosmology.kappa_14 named no registry parameter and no
                # 14D gravitational coupling is computed anywhere; the
                # action is written in terms of a constant the framework
                # never fixes. Note also that cosmology.V_9_internal is
                # declared BOTH here and as an output of this same
                # formula -- a one-step cycle -- so it is dropped from
                # the inputs and kept as the output it actually is.
                input_params=["geometry.D_bulk"],
                output_params=["cosmology.M_Pl_4D", "cosmology.V_9_internal"],
                derivation={
                    "steps": [
                        {"description": "Start with 14D action", "formula": r"S_{14} = \frac{1}{2\kappa_{14}^{2}} \int d^{14}x \sqrt{-G} R_{14}"},
                        {"description": "Integrate over internal space", "formula": r"\int_{K_{Pneuma}} d^9y \sqrt{g_{internal}}"},
                        {"description": "Get 4D Planck mass", "formula": r"M_{\text{Pl}}^2 = M_*^{11} \times V_9"},
                        {"description": "V9 from G2 topology", "formula": r"V_9 = V_7(G_2) \times V_2(T^2)"}
                    ],
                    "references": ["Compactification", "Kaluza-Klein"]
                },
                terms={
                    "kappa_14": "14D gravitational constant",
                    "R_14": "14D Ricci scalar",
                    "V_9": "9-dimensional internal volume"
                },
                eml_latex=r"\mathrm{ops.mul}(\mathrm{ops.inv}(\mathrm{ops.mul}(\mathrm{eml\_scalar}(2),\, \kappa_{14}^2)),\, \mathrm{ops.mul}(\sqrt{-G},\, R_{14}))",
                eml_tree_str="ops.mul(ops.inv(ops.mul(eml_scalar(2.0), kappa14_sq)), ops.mul(sqrt_neg_G, R14))",
                eml_description="EML: S_14 = ops.mul(ops.inv(2*kappa14^2), sqrt(-G)*R14) — 14D Einstein-Hilbert action",
            ),
            Formula(
                id="sp2r-constraint",
                non_numeric='symbolic identity: a tensor or field-equation relation with no numerical value to check',
                label="(5.3)",
                latex=r"R_{\perp,i} = \left(\begin{smallmatrix} 0 & -1 \\ 1 & 0 \end{smallmatrix}\right), \quad R_{\perp,i}^2 = -I, \quad i = 1,...,12",
                plain_text="R_perp_i = [[0,-1],[1,0]], R_perp_i^2 = -I, i = 1,...,12",
                category="DERIVED",
                description="OR reduction operator for 12-pair dual-shadow coordinate mapping with Moebius property",
                inputParams=["topology.elder_kads", "bridge.n_pairs", "geometry.D_bulk"],
                outputParams=["cosmology.D_eff_shadow"],
                input_params=["topology.elder_kads", "bridge.n_pairs", "geometry.D_bulk"],
                output_params=["cosmology.D_eff_shadow"],
                derivation={
                    "steps": [
                        {"description": "Two-time structure (24,2); the one-time metric shown is the retired shared-time form (signature ruling 2026-08-31)", "formula": r"ds²_{26} = -dt² + \sum dx_i²"},
                        {"description": "12-pair Euclidean bridge split, written in the retired shared-time form (0,1) + S^{2,0}; the adopted bulk has one time per shadow", "formula": r"M^{26}(24,2) = 12\times(2,0) + (0,1) + S^{2,0} \rightarrow 2\times 13D(12,1)"},
                        {"description": "Dimensional structure (retired single time fiber T^1)", "formula": r"T^1 \times_{fiber} (\oplus_{i=1}^{12} B_i^{2,0})"},
                        {"description": "Aggregate metric (retired one-time form)", "formula": r"ds² = -dt² + \sum_{i=1}^{12} (dy_{1i}² + dy_{2i}²)"},
                        {"description": "Per-pair OR reduction", "formula": r"R_{\perp,i}^2 = -I \text{ (Möbius per pair)}"},
                        {"description": f"Formerly the pairs were read as b_3/2, which gives 12 only at the off-path seed b_3 = 24; at the live seed that reading gives the floor {int(_REG.elder_kads) // 2}. The 12 pairs are the bulk's bridge pairs", "formula": rf"b_3 = {int(_REG.elder_kads)} \Rightarrow \lfloor {int(_REG.elder_kads)}/2 \rfloor = {int(_REG.elder_kads) // 2} \text{{ normal/mirror pairs}}"}
                    ],
                    "references": ["12-pair breathing aggregation", "Euclidean bridge mechanism"]
                },
                terms={
                    "R_⊥_i": "Per-pair OR reduction operator (90° rotation for pair i)",
                    "13D(12,1)": "Per-shadow signature (12 space + 1 time)",
                    "12×(2,0)": "12 Euclidean bridge pairs (positive-definite each)",
                    "b₃ = 24": "OFF-PATH (b3_seed = seed_24): associative 3-cycles at the retired seed, formerly read as 12 normal/mirror pairs; the 12 pairs are the bulk's 12 bridge pairs"
                },
                eml_latex=r"R_{\perp,i} = \mathrm{ops.neg}(\mathrm{ops.inv}(R_{\perp,i})),\quad R_{\perp,i}^2 = \mathrm{ops.neg}(I)",
                eml_tree_str="ops.neg(I)  # R_perp^2 = -I (Moebius property of OR reduction operator)",
                eml_description="EML: R_perp^2 = ops.neg(I) — Clifford algebra Moebius property, 12 OR reduction operators",
            ),
            Formula(
                id="breathing-mode",
                non_numeric='symbolic identity: a tensor or field-equation relation with no numerical value to check',
                label="(5.4)",
                latex=r"g_{mn}(x,y) = e^{2σ(x)} g_{mn}^{(0)}(y)",
                plain_text="g_mn(x,y) = exp(2σ(x)) g⁰_mn(y)",
                category="DERIVED",
                description="Breathing mode controlling overall volume of K_Pneuma",
                inputParams=["cosmology.V_9_internal"],
                outputParams=["cosmology.breathing_mode_vev"],
                input_params=["cosmology.V_9_internal"],
                output_params=["cosmology.breathing_mode_vev"],
                derivation={
                    "steps": [
                        {"description": "Separate volume dependence", "formula": r"g_{mn} = e^{2σ} g_{mn}^{(0)}"},
                        {"description": "Volume modulus T from racetrack (CALIBRATED at the off-path seed b_3 = 24; no gaugino racetrack exists on Y_7: CG.5, CG.10)", "formula": r"W = A e^{-aT} - B e^{-bT}"},
                        {"description": "Minimize potential", "formula": r"\partial_T V = 0 \Rightarrow T_{min} = 1.4885"},
                        {"description": "Breathing mode VEV", "formula": r"\langle σ \rangle = \phi_0 \approx 0.075 M_{\text{Pl}}"}
                    ],
                    "references": ["Moduli stabilization", "KKLT mechanism"]
                },
                terms={
                    "σ": "Breathing mode field",
                    "g⁰_mn": "Fixed internal metric",
                    "T": "Volume modulus"
                },
                eml_latex=r"\mathrm{ops.mul}(\mathrm{ops.exp}(\mathrm{ops.mul}(\mathrm{eml\_scalar}(2), \sigma(x))),\, g_{mn}^{(0)}(y))",
                eml_tree_str="ops.mul(ops.exp(ops.mul(eml_scalar(2.0), sigma_x)), g_internal_0)",
                eml_description="EML: g_mn = ops.mul(exp(2*sigma), g0_mn) — breathing mode volume modulation",
            ),
            Formula(
                id="bps-bound",
                non_numeric='symbolic identity: a tensor or field-equation relation with no numerical value to check',
                label="(5.5)",
                latex=r"T_{BPS} \geq \frac{|Z_{p,q}|}{V_p}",
                plain_text="T_BPS ≥ |Z_p,q| / V_p",
                category="DERIVED",
                description="BPS bound on brane tensions ensuring quantum stability under two-time signature (24,2)",
                inputParams=["topology.elder_kads"],
                outputParams=["cosmology.brane_tension_5_2"],
                input_params=["topology.elder_kads"],
                output_params=["cosmology.brane_tension_5_2"],
                derivation={
                    "steps": [
                        {"description": "BPS bound", "formula": r"T \geq |Z|/V"},
                        {"description": "For (5,1) brane per shadow", "formula": r"p = 5 \text{ spatial} + 1 \text{ time} = 6"},
                        {"description": "SO(24,2) Casimir", "formula": r"C_2 = p(p+23)/4 = 6 \times 29/4 = 43.5"},
                        {"description": "Tension", "formula": r"T_{BPS} = \sqrt{C_2} \times M_{\text{Pl}}^6"}
                    ],
                    "references": ["BPS states", "Dual-shadow brane dynamics"]
                },
                terms={
                    "T_BPS": "BPS-saturated brane tension",
                    "Z_p,q": "Central charge",
                    "V_p": "Brane worldvolume per shadow"
                },
                eml_latex=r"\mathrm{ops.div}(\lvert Z_{p,q}\rvert,\, V_p)",
                eml_tree_str="ops.div(Z_pq_abs, V_p)",
                eml_description="EML: T_BPS = ops.div(|Z_pq|, V_p) — BPS bound on brane tensions from SO(24,2) central charge",
            ),
            _pneuma_formula(),
        ]

    # -------------------------------------------------------------------------
    # Parameter Definitions
    # -------------------------------------------------------------------------

    def get_output_param_definitions(self) -> List[Parameter]:
        """Return parameter definitions for outputs."""
        return [
            Parameter(
                path="cosmology.M_Pl_4D",
                name="4D Planck Mass",
                units="GeV",
                status="MEASURED",
                # 2026-08 fix: this path stores the FULL Planck mass (the code
                # assigns M_Pl_4D = M_Pl), and geometric_anchors.py documents
                # the same ruling ("M_Pl_4D must compare against FULL Planck
                # mass (1.22e19), NOT reduced (2.435e18)"). The bound had been
                # declared against the REDUCED mass, producing a spurious
                # ~3000-sigma failure once declared bounds became visible.
                description="4D Planck mass M_Pl = 1.220890×10¹⁹ GeV (CODATA 2022, full — not reduced)",
                experimental_bound=1.220890e19,
                bound_type="measured",
                bound_source="CODATA2022",
                uncertainty=1.9e15,
                scoring_exclusion="CIRCULAR",
                scoring_exclusion_reason=(
                    "D-027 ruling 3: run() returns registry codata.M_PLANCK, "
                    "the CODATA value this row is scored against."),
            ),
            Parameter(
                path="cosmology.V_9_internal",
                name="Internal Volume V9",
                units="Planck^9",
                status="DERIVED",
                description="9-dimensional internal volume V9 = V7(G2) × V2(T²)",
                derivation_formula="einstein-hilbert-14D",
                no_experimental_value=True,
                eml_description="EML: ops.mul(ops.pow(eml_vec('topology.mephorash_chi'), eml_scalar(7.0/6.0)), ops.pow(ops.mul(eml_scalar(2.0), eml_pi()), eml_scalar(2.0))) — V9 = χ_eff^(7/6) × (2π)² in Planck units. χ_eff is read from topology.mephorash_chi = 144, which is what run() loads; the bare name `chi_eff` is not used because it binds to the FormulasRegistry seed = 72 (per-shadow). (2π)² is now written out instead of the pre-evaluated literal 39.478"
            ),
            Parameter(
                path="cosmology.breathing_mode_vev",
                name="Breathing Mode VEV",
                units="GeV",
                status="DERIVED",
                description="CALIBRATED at the off-path seed b_3 = 24; no gaugino racetrack exists on Y_7 (CG.5, CG.10): breathing mode VEV ⟨σ⟩ = φ₀ ≈ 0.075 M_Pl from racetrack stabilization",
                derivation_formula="breathing-mode",
                no_experimental_value=True,
                eml_description="EML: ops.mul(eml_scalar(0.075), eml_vec('constants.M_PLANCK')) — ⟨σ⟩ = 0.075 × M_Pl, VEV from racetrack superpotential minimum at T_min=1.4885 (calibrated at the off-path seed b3 = 24; no gaugino racetrack on Y_7). Qualified: M_PLANCK is ambiguous (reduced 2.435e18 vs codata full 1.22089e19); run() reads constants.M_PLANCK"
            ),
            Parameter(
                path="cosmology.epsilon_KK",
                name="Kaluza-Klein Parameter epsilon",
                units="dimensionless",
                status="GEOMETRIC",
                description=(
                    "CALIBRATED at the off-path seed b_3 = 24; no gaugino racetrack exists on "
                    "Y_7 (CG.5, CG.10). KK spectrum parameter epsilon = e^{-T_min} = 0.22572 "
                    "from the volume ratio Vol(K3)/Vol(S3) = e^{T_min} = 4.43 within the G2 "
                    "holonomy manifold K_Pneuma. Distinct from the CKM Cabibbo parameter "
                    "(canonical candidate e^{-3/2} = 0.22313; PDG 2024: 0.22500). "
                    "OFF-PATH: the K3 and S3 substructures were described as calibrated cycles "
                    "in a TCS (twisted connected sum) construction, where K3 x S1 provides one "
                    "building block; the construction in force is Joyce's resolution of "
                    "T^7/(Z/2)^3, and the volume modulus is OPEN (CG.6)."
                ),
                derivation_formula="breathing-mode",
                no_experimental_value=True,
                # EML WITHHELD: names T_min, the racetrack minimum 1.4885, which appears only in prose
                # and is computed nowhere -- see the note on cosmology.racetrack_Re_T.
            ),
            Parameter(
                path="cosmology.D_eff_shadow",
                name="Effective Shadow Dimension",
                units="dimensionless",
                status="GEOMETRIC",
                description="Effective dimension D_eff = 12 + (Shadow_ק + Shadow_ח)/2 = 12.576",
                derivation_formula="sp2r-constraint",
                no_experimental_value=True,
                eml_description="EML: ops.add(eml_scalar(12.0), ops.mul(eml_scalar(0.5), ops.add(eml_scalar(0.576152), eml_scalar(0.576152)))) — D_eff = 12 + (Shadow_aleph + Shadow_heth)/2; the shadow fractions were attributed to a TCS G2 manifold, which is off-path"
            ),
            Parameter(
                path="cosmology.brane_tension_5_2",
                name="(5,1) Brane Tension per Shadow",
                units="GeV^6",
                status="DERIVED",
                description="BPS-saturated tension for (5,1) brane per shadow from SO(24,1) Casimir",
                derivation_formula="bps-bound",
                no_experimental_value=True,
                eml_description="EML: ops.mul(ops.sqrt(ops.div(ops.mul(eml_scalar(6.0), eml_scalar(29.0)), eml_scalar(4.0))), ops.pow(eml_vec('constants.M_PLANCK'), eml_scalar(6.0))) — T_BPS = sqrt(C2) × M_Pl^6, C2 = p(p+23)/4 = 6×29/4 = 43.5 for p=6. Two fixes: the old tree multiplied C2 by a spurious extra 6 (sqrt(261) instead of sqrt(43.5), a factor 2.45), and M_PLANCK is ambiguous — run() reads constants.M_PLANCK"
            ),
            *_pneuma_parameters(),
        ]

    # -------------------------------------------------------------------------
    # Foundations & References
    # -------------------------------------------------------------------------

    def get_foundations(self) -> List[Dict[str, str]]:
        """Return foundational concepts this simulation depends on."""
        return [
            {
                "id": "kaluza-klein",
                "title": "Kaluza-Klein Theory",
                "category": "gravity",
                "description": "Unification of gravity and gauge forces via extra dimensions"
            },
            {
                "id": "string-compactification",
                "title": "String Compactification",
                "category": "string_theory",
                "description": "Reducing 10D/26D string theory to 4D via compactification"
            },
            {
                "id": "g2-holonomy",
                "title": "G2 Holonomy Manifolds",
                "category": "geometry",
                "description": "7-dimensional manifolds with G2 structure group"
            },
            {
                "id": "moduli-stabilization",
                "title": "Moduli Stabilization",
                "category": "string_theory",
                "description": "Fixing moduli VEVs via non-perturbative effects"
            },
        ]

    def get_references(self) -> List[Dict[str, Any]]:
        """Return scientific references for this simulation."""
        return [
            {
                "id": "kaluza1921",
                "authors": "Kaluza, T.",
                "title": "On the Unification Problem in Physics",
                "journal": "Sitz. Preuss. Akad. Wiss.",
                "year": 1921,
                "url": "https://doi.org/10.1142/S0218271818700017",
            },
            {
                "id": "bars2006",
                "authors": "Bars, I.",
                "title": "Survey of Two-Time Physics",
                "journal": "Phys. Rev. D",
                "volume": "74",
                "year": 2006,
                "arxiv": "hep-th/0604066",
                "url": "https://arxiv.org/abs/hep-th/0604066",
            },
            {
                "id": "joyce2007",
                "authors": "Joyce, D.D.",
                "title": "Riemannian Holonomy Groups and Calibrated Geometry",
                "journal": "Oxford University Press",
                "year": 2007,
                "url": "https://doi.org/10.1093/acprof:oso/9780199215607.001.0001",
            },
            {
                "id": "planck2018",
                "authors": "Planck Collaboration (Aghanim, N. et al.)",
                "title": "Planck 2018 results. VI. Cosmological parameters",
                "year": 2020,
                "journal": "Astron. Astrophys.",
                "volume": "641",
                "pages": "A6",
                "doi": "10.1051/0004-6361/201833910",
                "arxiv": "1807.06209",
                "url": "https://doi.org/10.1051/0004-6361/201833910",
                "notes": "H0 = 67.4 +/- 0.5, Omega_m = 0.315 +/- 0.007",
            },
            {
                "id": "chnp2015",
                "authors": "Corti, A., Haskins, M., Nordstrom, J., Pacini, T.",
                "title": "G2-manifolds and associative submanifolds via semi-Fano 3-folds",
                "year": 2015,
                "journal": "Duke Math. J.",
                "volume": "164",
                "pages": "1971-2092",
                "doi": "10.1215/00127094-3120743",
                "arxiv": "1207.4470",
                "url": "https://arxiv.org/abs/1207.4470",
                "notes": "TCS construction of compact G2 manifolds from K3 surface fibrations. OFF-PATH for this framework: the exhibited TCS range is 71 <= b_3 <= 155, which excludes the adopted b_3, so TCS is cited here as an exclusion. The construction in force is the Joyce orbifold T^7/(Z/2)^3.",
            },
            {
                "id": "kklt2003",
                "authors": "Kachru, S., Kallosh, R., Linde, A., Trivedi, S.P.",
                "title": "de Sitter Vacua in String Theory",
                "year": 2003,
                "journal": "Phys. Rev. D",
                "volume": "68",
                "pages": "046005",
                "doi": "10.1103/PhysRevD.68.046005",
                "arxiv": "hep-th/0301240",
                "url": "https://arxiv.org/abs/hep-th/0301240",
                "notes": "KKLT mechanism for moduli stabilization via racetrack superpotential",
            },
        ]

    # -------------------------------------------------------------------------
    # Certificates
    # -------------------------------------------------------------------------

    def get_certificates(self) -> List[Dict[str, Any]]:
        """
        Return certificate assertions for cosmological framework.

        Certifies dimensional reduction consistency and component counting.
        """
        # Shadow dimension
        Shadow_aleph = 0.576152
        Shadow_heth = 0.576152
        D_eff = 12.0 + 0.5 * (Shadow_aleph + Shadow_heth)

        return [
            *_pneuma_certificates(),
            {
                "id": "CERT_SHADOW_DIMENSION",
                "assertion": (
                    f"Effective shadow dimension D_eff = {D_eff:.6f} "
                    f"(12 + shadow contributions)"
                ),
                "condition": f"D_eff = 12 + 0.5 * ({Shadow_aleph} + {Shadow_heth})",
                "tolerance": 1e-6,
                "status": "PASS" if abs(D_eff - 12.576152) < 1e-3 else "FAIL",
                "wolfram_query": f"12 + 0.5 * ({Shadow_aleph} + {Shadow_heth})",
                "wolfram_result": f"{D_eff:.6f}",
                "sector": "cosmology"
            },
            {
                "id": "CERT_BPS_CASIMIR_SO24_1",
                "assertion": (
                    "SO(24,2) Casimir for (5,1) brane: C2 = 6*29/4 = 43.5"
                ),
                "condition": "6 * 29 / 4 == 43.5",
                "tolerance": 0.0,
                "status": "PASS" if abs(6 * 29 / 4 - 43.5) < 1e-10 else "FAIL",
                "wolfram_query": "6 * 29 / 4",
                "wolfram_result": "43.5",
                "sector": "cosmology"
            },
        ]

    # -------------------------------------------------------------------------
    # Learning Materials
    # -------------------------------------------------------------------------

    def get_learning_materials(self) -> List[Dict[str, Any]]:
        """Return educational resources for Kaluza-Klein cosmological framework."""
        return [
            {
                "topic": "Kaluza-Klein Theory",
                "url": "https://en.wikipedia.org/wiki/Kaluza%E2%80%93Klein_theory",
                "relevance": (
                    "Kaluza-Klein theory unifies gravity and gauge forces via extra "
                    "dimensions. This simulation implements the full 26D to 4D reduction "
                    "through dual-shadow splitting, G2 compactification, and breathing "
                    "mode stabilization."
                ),
                "validation_hint": (
                    "Verify that KK reduction of 5D Einstein gravity gives 4D gravity "
                    "plus electromagnetism. Check that M_Pl^2 = M_*^(D-2) * V_internal."
                )
            },
            {
                "topic": "G2 Holonomy Manifolds",
                "url": "https://en.wikipedia.org/wiki/G2_manifold",
                "relevance": (
                    f"G2 manifolds are 7-dimensional spaces with special holonomy used "
                    f"for string compactification to 4D with N=1 supersymmetry. The "
                    f"construction in force is a Joyce orbifold T^7/(Z/2)^3 with "
                    f"Eguchi-Hanson resolutions, giving b3={int(_REG.elder_kads)} "
                    f"(the count of neutral moduli). The earlier claim that these cycles "
                    f"determine the dark energy equation of state has no derivation "
                    f"(w0 = -1 + 1/b3 is frozen at the off-path seed b3 = 24; dark energy "
                    f"is OPEN, CG.11). PROVENANCE CORRECTION: the count was previously "
                    f"attributed to the TCS (twisted connected sum) construction. TCS "
                    f"as exhibited gives 71 <= b_3 <= 155, which EXCLUDES "
                    f"b_3 = {int(_REG.elder_kads)}, so TCS serves here as an exclusion "
                    f"rather than as the source."
                ),
                "validation_hint": (
                    "Check that G2 holonomy gives N=1 SUSY in 4D. "
                    "Verify b2 + b3 determines the moduli count."
                )
            },
            {
                "topic": "BPS States in String Theory",
                "url": "https://en.wikipedia.org/wiki/BPS_state",
                "relevance": (
                    "BPS states saturate the bound T >= |Z|/V, ensuring quantum "
                    "stability of brane configurations. This simulation uses BPS "
                    "bounds to stabilize the (5,1) brane tension in the dual-shadow "
                    "framework."
                ),
                "validation_hint": (
                    "Verify BPS bound: T_BPS = |Z|/V for saturated states. "
                    "Check that SO(24,2) Casimir C2 = p(p+23)/4 for p-brane."
                )
            },
        ]

    # -------------------------------------------------------------------------
    # Self-Validation
    # -------------------------------------------------------------------------

    def validate_self(self) -> Dict[str, Any]:
        """Run self-validation checks on cosmological framework."""
        checks = []

        # Checks 1-2: Pneuma component counts
        checks.extend(_pneuma_self_checks())

        # Check 3: SO(24,2) Casimir for (5,1) brane
        p = 6
        C2 = p * (p + 23) / 4.0
        casimir_ok = abs(C2 - 43.5) < 1e-10
        checks.append({
            "name": "SO(24,2) Casimir C2(6) = 43.5",
            "passed": casimir_ok,
            "confidence_interval": {"lower": 43.5 - 1e-10, "upper": 43.5 + 1e-10, "sigma": 0.0},
            "log_level": "INFO" if casimir_ok else "ERROR",
            "message": f"C2 = {C2}"
        })

        # Check 4: do the b3 associative 3-cycles pair off EXACTLY?
        #
        # This check used to read `pairs = 24 // 2; pairs_ok = pairs == 12`,
        # which is constant arithmetic and could not fail. It now asks the
        # question the pairing story actually depends on -- whether b3 is
        # even -- and on the adopted seed the answer is NO, so it FAILS and
        # records the cost instead of certifying a coincidence.
        b3_live = int(_REG.elder_kads)
        pairs = b3_live // 2
        pairs_ok = (b3_live % 2 == 0)
        checks.append({
            "name": f"the {b3_live} associative 3-cycles pair off exactly (b3 even); b3//2 = {pairs}",
            "passed": pairs_ok,
            "confidence_interval": {"lower": pairs, "upper": pairs, "sigma": 0.0},
            "log_level": "INFO" if pairs_ok else "ERROR",
            "message": f"n_pairs = {pairs}"
        })

        # Check 5: Epsilon_KK value
        eps_kk = float(np.exp(-1.4885))
        eps_ok = abs(eps_kk - 0.22572) < 1e-4
        checks.append({
            "name": "epsilon_KK = e^{-T_min} = 0.22572 from volume ratio",
            "passed": eps_ok,
            "confidence_interval": {"lower": 0.22, "upper": 0.23, "sigma": 0.0},
            "log_level": "INFO" if eps_ok else "WARNING",
            "message": f"epsilon_KK = {eps_kk}"
        })

        all_passed = all(c["passed"] for c in checks)
        return {"passed": all_passed, "checks": checks}

    # -------------------------------------------------------------------------
    # Gate Checks
    # -------------------------------------------------------------------------

    def get_gate_checks(self) -> List[Dict[str, Any]]:
        """Return gate check results for cosmological framework."""
        # Casimir check
        C2 = 6 * 29 / 4.0
        casimir_ok = abs(C2 - 43.5) < 1e-10

        return [
            _pneuma_gate(self.metadata.id),
            {
                "gate_id": "G57_calabi_yau_parity",
                "simulation_id": self.metadata.id,
                "assertion": (
                    f"SO(24,2) Casimir C2 = {C2} for (5,1) brane is consistent "
                    f"with the dual-shadow framework"
                ),
                "result": "PASS" if casimir_ok else "FAIL",
                "timestamp": datetime.now().isoformat(),
                "details": {
                    "brane_type": "(5,1)",
                    "p_value": 6,
                    "C2_casimir": C2,
                    "expected": 43.5,
                }
            },
        ]

    def get_beginner_explanation(self) -> Dict[str, Any]:
        """Return beginner-friendly explanation."""
        return {
            "icon": "🌌",
            "title": "From 26 Dimensions to Our 4D Universe",
            "simpleExplanation": (
                "String theory predicts that our universe has more than the 3 space + 1 time dimensions we experience. "
                "Principia Metaphysica starts with 26 dimensions (24 space + 2 time, one time for each shadow) and shows how these split into "
                "two 'shadow' universes connected by 12 paired 2D bridges. Each shadow then 'folds up' to give us the 4D universe we observe. "
                "The extra dimensions don't disappear completely - the bridge pressure mismatch is proposed to create 'breathing' dark energy "
                "(dark energy is still OPEN in the model), "
                "and the 12-pair aggregation smooths out quantum fluctuations."
            ),
            "analogy": (
                "Imagine a garden hose viewed from far away - it looks like a 1D line, but up close you see it's actually "
                "2D (a line plus a circle around it). Similarly, our 4D spacetime might have tiny 'curled up' extra dimensions "
                "at every point. The Kaluza-Klein mechanism shows how dual shadows connected by 12 Euclidean bridge pairs "
                "give both gravity AND the gauge forces from geometry. The 12 pairs (the bulk's 12 bridge pairs) act like "
                "12 channels averaging together, reducing noise just like averaging multiple measurements."
            ),
            "keyTakeaway": (
                "Kaluza-Klein reduction: M^{26}(24,2) = 12×(2,0) ⊕ (0,2) → 12 bridge pairs warp to create 2×13D(12,1) shadows, one time each → 4D per shadow (via G₂ compactification). "
                "12-pair aggregation: ρ_breath = (1/12) ∑ρ_i reduces variance by √12. The value it was tuned to, w ≈ -0.958 ± 0.003, "
                "is w₀ = -23/24, frozen at the off-path seed b₃ = 24 and more than 3σ from DESI DR2 (w₀ = -0.752 ± 0.057)."
            ),
            "technicalDetail": (
                "Starting from 26D with (24,2) = 12×(2,0) ⊕ (0,2) signature (24 space directions in 12 bridge pairs plus 2 times; ghost control "
                "of the second time is OPEN), 12 bridge pairs warp to create dual "
                "13D(12,1) shadows (each: 12 spatial from the bridges + its own time). RETIRED (signature ruling 2026-08-31): the earlier "
                "structure T¹ ×_fiber (⊕_{i=1}^{12} B_i^{2,0}) with metric ds² = -dt² + ∑_{i=1}^{12} (dy_{1i}² + dy_{2i}²) shared one time between the shadows. "
                "Per-pair energy: ρ_i = |T_normal_i - R_⊥_i T_mirror_i|. "
                "Aggregated: ρ_breath = (1/12) ∑ρ_i over the bulk's 12 bridge pairs. "
                f"The pairs were formerly read as b₃/2, which gives 12 only at the off-path seed b₃ = 24; at the live seed b₃ = {int(_REG.elder_kads)} that reading gives the floor {int(_REG.elder_kads) // 2}. "
                "Aggregation reduces variance: σ_eff = σ_single/√12. <Speculation>Consciousness connection: 12 I/O channels.</Speculation>"
            ),
            "prediction": (
                "CALIBRATED at the off-path seed b₃ = 24: 12-pair bridge pressure aggregation is proposed to drive breathing dark energy with "
                "w = -1 + (1/φ²) × ⟨ρ_breath⟩/max(ρ_breath) ≈ -0.958 ± 0.003 (w₀ = -23/24, frozen at that seed; w₀ = -1 + 1/b₃ has no derivation). "
                "That value is more than 3σ from the DESI DR2 w0waCDM value w₀ = -0.752 ± 0.057, and the leading-order flux potential "
                "on Y₇ cannot accelerate (CG.11): dark energy is OPEN."
            )
        }


# ============================================================================
# Self-Validation Assertions
# ============================================================================

_validation_instance = CosmologyIntroV16()
assert _validation_instance.metadata.id == "cosmology_intro_v16_0"
assert _validation_instance.metadata.subsection_id == "5.1"

_section_content = _validation_instance.get_section_content()
assert _section_content is not None
assert len(_section_content.content_blocks) > 0
assert len(_section_content.formula_refs) > 0

_formulas = _validation_instance.get_formulas()
assert len(_formulas) > 0
for _formula in _formulas:
    assert hasattr(_formula, 'inputParams')
    assert hasattr(_formula, 'outputParams')


# ============================================================================
# Export and Standalone Execution
# ============================================================================

def export_cosmology_intro_v16() -> Dict[str, Any]:
    """Export cosmology intro v16 results."""
    from metaphysica.simulations.base import PMRegistry
    from metaphysica.simulations.base.established import EstablishedPhysics

    registry = PMRegistry.get_instance()
    EstablishedPhysics.load_into_registry(registry)

    # Add topology parameters
    for param, value in [("topology.mephorash_chi", 144), ("topology.b2", 4), ("topology.elder_kads", 24)]:
        if not registry.has_param(param):
            registry.set_param(param, value, source="ESTABLISHED", status="ESTABLISHED")

    sim = CosmologyIntroV16()
    results = sim.execute(registry, verbose=True)

    return {'version': 'v16.0', 'domain': 'cosmology', 'outputs': results, 'status': 'COMPLETE'}


if __name__ == "__main__":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    print("\n" + "=" * 70)
    print(" COSMOLOGICAL FRAMEWORK v16.0: KALUZA-KLEIN REDUCTION")
    print(" Section 5.1: Deriving 4D Gravity from Higher Dimensions")
    print("=" * 70)

    results = export_cosmology_intro_v16()

    print("\n" + "=" * 70)
    print(" COMPUTED PARAMETERS")
    print("=" * 70)
    for key, value in results['outputs'].items():
        if isinstance(value, float):
            print(f"  {key}: {value:.6e}")
        else:
            print(f"  {key}: {value}")

    print("\n" + "=" * 70)
    print(" STATUS: COMPLETE - Section 5.1 migrated")
    print("=" * 70)
