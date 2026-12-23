#!/usr/bin/env python3
"""
PRINCIPIA METAPHYSICA - Predictions Aggregator
===============================================

Licensed under the MIT License. See LICENSE file for details.

Aggregates all predictions from individual simulations and generates
a comprehensive summary for Section 6.

This simulation collects results from the other simulations and
organizes them into experimental categories:
1. Collider physics (KK gravitons, SUSY partners)
2. Proton decay experiments
3. Neutrino oscillations
4. Cosmological observables (dark energy, dark matter)
5. Precision tests (g-2, alpha_EM running, etc.)

SECTION: 6 (Predictions)

OUTPUTS:
    - predictions.summary: Comprehensive summary dict
    - predictions.falsifiable_count: Number of testable predictions

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.

Dedicated To:
    My Wife: Elizabeth May Watts
    Our Messiah: Jesus Of Nazareth
"""

import sys
import os
from typing import Dict, Any, List, Optional

# Add parent directories to path for imports
_current_dir = os.path.dirname(os.path.abspath(__file__))
_simulations_dir = os.path.dirname(os.path.dirname(_current_dir))
_project_root = os.path.dirname(_simulations_dir)
sys.path.insert(0, _project_root)

from metaphysica.simulations.base import (
    SimulationBase,
    SimulationMetadata,
    ContentBlock,
    SectionContent,
    Formula,
    Parameter,
)

try:  # pragma: no cover - optional during early migration
    # Probed, not merely imported: a stub arithma imports cleanly and
    # binds Expression to None, which `except ImportError` cannot see.
    from metaphysica.simulations.core.arithma_backend import ARITHMA as _A
    if _A is None:
        raise ImportError('arithma backend is not usable')
    def _arithma_num(v):
        return _A.Expression.number(float(v))
except Exception:  # pragma: no cover
    _A = None  # type: ignore[assignment]
    def _arithma_num(v):
        return None
from metaphysica.simulations.core.eml_integration import (
    b3_leaf as _b3_leaf,
    eml_scalar as _eml_scalar,
    eml_add as _eml_add,
    eml_sub as _eml_sub,
    eml_mul as _eml_mul,
    eml_div as _eml_div,
    eml_neg as _eml_neg,
    eml_inv as _eml_inv,
    eml_exp as _eml_exp,
)
def _arithma_add(a, b):
    return None if a is None or b is None else a + b
def _arithma_sub(a, b):
    return None if a is None or b is None else a - b
def _arithma_neg(a):
    return None if a is None else -a
def _arithma_mul(a, b):
    return None if a is None or b is None else a * b
def _arithma_div(a, b):
    return None if a is None or b is None else a / b
def _arithma_inv(a):
    return None if a is None else 1.0 / a
import math as _math
from metaphysica.simulations.PM.geometry.geometry_narration import (
    render as _render,
)
from metaphysica.simulations.PM.paper import predictions_text as _t


def _r(template: str) -> str:
    """Fill `template` from the live geometry fragments, HTML register."""
    return _render(template, "html")


class PredictionsAggregatorV16(SimulationBase):
    """
    Predictions aggregator.

    Collects and organizes all predictions from the PM framework
    for experimental testing.
    """

    @property
    def metadata(self) -> SimulationMetadata:
        """Return metadata about this simulation."""
        return SimulationMetadata(
            id="predictions_aggregator_v24_2",
            version="24.2",
            domain="predictions",
            title="Falsifiable Predictions Summary",
            description=(
                "Aggregates all testable predictions from the PM framework across gauge, "
                "fermion, cosmology, and proton-decay sectors into a unified falsifiable summary"
            ),
            section_id="6",
            subsection_id=None
        )

    @property
    def required_inputs(self) -> List[str]:
        """Input parameters from all other simulations."""
        return ["geometry.alpha_inverse"]

    @property
    def output_params(self) -> List[str]:
        """Output parameters."""
        return [
            "predictions.summary",
            "predictions.falsifiable_count",
            "predictions.cross_shadow_phase_shift",
            "predictions.vacuum_noise_fraction",
            "predictions.gw_torsion_anomaly",
        ]

    @property
    def output_formulas(self) -> List[str]:
        """Aggregator summary formula IDs."""
        return [
            "predictions-summary-count",
            "cross-shadow-phase-shift",
            "vacuum-noise-excess",
            "gw-polarization-anomaly",
            "admx-falsification-criterion-v23",
            "cmb-s4-sterile-test-v23",
            "desi-w0-validation-v23",
        ]

    #: Set by `run`; the certificates and gates report on these.
    _summary: Optional[Dict[str, Any]] = None
    _registry: Optional['PMRegistry'] = None

    def _orderings(self) -> List[Any]:
        """Each module's mass ordering, read late: one is written after `run`."""
        reg = self._registry
        return [] if reg is None else [
            reg.get_param(path) if reg.has_param(path) else None
            for path in ("spectral.hierarchy", "neutrino.ordering")]

    def run(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """
        Execute the predictions aggregation.

        Args:
            registry: PMRegistry instance with all computed results

        Returns:
            Dictionary with predictions summary
        """
        summary = {
            "gauge_unification": {
                "M_GUT": registry.get_param("gauge.M_GUT") if registry.has_param("gauge.M_GUT") else None,
                "alpha_GUT_inv": registry.get_param("gauge.ALPHA_GUT_INV") if registry.has_param("gauge.ALPHA_GUT_INV") else None,
            },
            "proton_decay": {
                "tau_p_years": registry.get_param("proton_decay.tau_p_years") if registry.has_param("proton_decay.tau_p_years") else None,
            },
            "neutrino_mixing": {
                "theta_12": registry.get_param("neutrino.theta_12_pred") if registry.has_param("neutrino.theta_12_pred") else None,
                "theta_13": registry.get_param("neutrino.theta_13_pred") if registry.has_param("neutrino.theta_13_pred") else None,
                "theta_23": registry.get_param("neutrino.theta_23_pred") if registry.has_param("neutrino.theta_23_pred") else None,
                "delta_CP": registry.get_param("neutrino.delta_CP_pred") if registry.has_param("neutrino.delta_CP_pred") else None,
            },
            "cosmology": {
                "w_eff": registry.get_param("cosmology.w_eff") if registry.has_param("cosmology.w_eff") else None,
                "Omega_DM_over_b": registry.get_param("cosmology.Omega_DM_over_b") if registry.has_param("cosmology.Omega_DM_over_b") else None,
            },
            "topology": {
                "n_gen": registry.get_param("topology.n_gen") if registry.has_param("topology.n_gen") else None,
            },
        }

        # Count falsifiable predictions
        falsifiable_count = sum(
            1 for category in summary.values()
            for value in category.values()
            if value is not None
        )

        # ── TwoLayerOR Experimental Signatures (Topic 11) ──────────────
        import math
        # alpha_leak = 1/sqrt(6) ~ 0.408: cross-shadow coupling strength
        alpha_leak = 1.0 / math.sqrt(6)
        # P_leak = (1/144) * e^{-12} ~ 4.27e-8: bridge leakage probability
        vacuum_noise_fraction = (1.0 / _t.NORMALISATION) * math.exp(-12)
        # T_omega^2 = 1/6 ~ 0.167: torsion polarization anomaly
        gw_torsion_anomaly = 1.0 / 6.0

        self._summary = summary
        self._registry = registry

        return {
            "predictions.summary": summary,
            "predictions.falsifiable_count": falsifiable_count,
            "predictions.cross_shadow_phase_shift": alpha_leak,
            "predictions.vacuum_noise_fraction": vacuum_noise_fraction,
            "predictions.gw_torsion_anomaly": gw_torsion_anomaly,
        }


    def run_eml(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """
        EML Math computation path.

        This simulation produces paper outputs. The EML Math representation
        for this module is in the section text via <EML>...</EML> blocks in
        get_section_content(). The computed parameter values are identical
        between Normal Math and EML Math modes.
        """
        return self.run(registry)

    def get_section_content(self) -> Optional[SectionContent]:
        """
        Return section content for Section 6: Predictions.

        Returns:
            SectionContent instance with comprehensive predictions from section-6.json
        """
        content_blocks = [
            ContentBlock(
                type="paragraph",
                content=_t.opening()
            ),

            # ===== RESOLUTION STATUS TABLE =====
            ContentBlock(
                type="heading",
                content="Status of Earlier Claims",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "Earlier versions listed the following challenges as resolved. Their status on "
                    "the adopted path, with the evidence for each:"
                )
            ),
            ContentBlock(
                type="table",
                headers=["Issue", "Status", "Resolution"],
                rows=[
                    ["Two-time bulk", "POSTULATE", "(24,2) = (12,1) + (12,1), one time per 13D shadow; visible + mirror sectors; ghost control of the second time is OPEN"],
                    ["w₀ & wₐ derivation", "OPEN", _t.w0_note() + " " + _t.wa_note() + " (CG.11)."],
                    ["CY4 construction", "OFF-PATH", "No CY4 is part of the construction, and χ<sub>eff</sub> is not a &lsquo;flux-dressed Euler characteristic&rsquo;. " + _t.index_reading()],
                    ["Hodge numbers", "OFF-PATH", "h<sup>1,1</sup> = 4, h<sup>2,1</sup> = 0, h<sup>3,1</sup> = 0, h<sup>2,2</sup> = 60 belonged to the CY4/TCS reading; the internal space has " + _r("{betti_pair}") + ", and " + _t.betti_origin()],
                    ["G₂ × S¹ embedding", "CORRECTED", "G₂ × S¹ sits in Spin(7), not SU(4); the CY4 route it served is off-path"],
                    ["V₀ circularity", "OPEN", "The earlier species-scale argument does not fix V₀; dark energy and the cosmological constant are open (CG.11)"],
                    ["MEP w₀ derivation", "RETIRED", "w₀ = −1 + 1/b₃ has no derivation; the live seed has b₃ = " + _r("{b3}") + ". " + _t.w0_basis()],
                    ["Planck tension", "UNVERIFIED", "The 6σ → 1.3σ reduction rests on a w₀ that has no derivation and has not been re-derived"],
                    ["M<sub>GUT</sub> & 1/α<sub>GUT</sub>", "STANDARD + QUOTED", _t.gut_note()],
                    ["Proton decay channels", "MODEL ESTIMATE", _t.tau_p() + ". " + _t.channel_note() + "; the flavour inputs are model constructs"],
                    ["PMNS mixing angles", "FITTED", _t.pmns_short()],
                    ["KK graviton tower", "UNTESTED", "Tower: m₁ = 5.0 TeV, m₂ = 7.1±2.1 TeV, with T² degeneracies; σ(m₁) = 0.10±0.03 fb; " + _t.moduli_clause()],
                    ["n<sub>gen</sub> = 3", _t.generation_status(), _t.generation_note()],
                    ["α<sub>T</sub> value", "POSTULATE", "α<sub>T</sub> = 2.6 = 26/10, the model&rsquo;s identification (earlier quoted as ≈ 2.7 from Z₂-corrected Γ/H scaling)"],
                    ["Neutrino hierarchy", "REGISTERED PREDICTION", _t.ordering_note()],
                    ["Mirror sector", "TENSION", _t.neff_note()],
                    ["Pneuma-Vielbein Bridge", "POSTULATE", "Metric signature (-,+,+,+) proposed to emerge from OR reduction; G₂ norm √(7/3); the earlier claim that vacuum stability fixes the Betti number is retired (" + _t.betti_origin() + ")"],
                ]
            ),

            # ===== PARTICLE SPECTRUM & KK TOWERS =====
            ContentBlock(
                type="heading",
                content="6.1 The Particle Spectrum and Kaluza-Klein Towers",
                level=2
            ),
            ContentBlock(
                type="heading",
                content="Massless Sector",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The dimensional reduction of each 13D(12,1) shadow on the internal space produces "
                    "a massless sector at leading order: the graviton, any gauge fields of the internal "
                    "space and its moduli. It does not by itself produce the Standard Model gauge group: "
                    + _t.massless_sector() + "."
                )
            ),
            ContentBlock(
                type="list",
                items=[
                    "<strong>Graviton (g<sub>μν</sub>):</strong> Zero mode of the 13D metric tensor",
                    "<strong>Gauge bosons:</strong> abelian fields from the harmonic 2-forms of the internal space (b₂ of them); a compact manifold whose holonomy is all of G₂ has no Killing vectors",
                    "<strong>Scalar moduli:</strong> the b₃ metric moduli of the internal space, Re(T) included: " + _t.volume_open(),
                ]
            ),
            ContentBlock(
                type="heading",
                content="GUT Scale Physics",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The model places the SO(10) unification scale near the inverse compactification "
                    "radius, M<sub>GUT</sub> ~ 1/R<sub>compact</sub> ~ 10¹⁶ GeV. The radius is a modulus of the "
                    "internal space and " + _t.volume_open() + ", so this is an estimate, not a "
                    "derivation. " + _t.gut_note() + "."
                )
            ),
            ContentBlock(
                type="heading",
                content="Generation Number",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The generation count is " + _t.generation_note() + ". " + _t.index_reading()
                    + _r(
                        " It is not a &lsquo;flux-dressed Euler characteristic&rsquo; &mdash; {chi_y7} "
                        "&mdash; and not an index theorem for chirality, which is open. Earlier "
                        "formulations (&chi;/24 = 72/24 = 3 from F-theory) needed an 8-manifold the "
                        "construction does not have and are retired."
                    )
                )
            ),

            # ===== KK GRAVITON SPECTRUM =====
            ContentBlock(
                type="heading",
                content="6.1b Kaluza-Klein Graviton Spectrum (5.0 TeV Benchmark)",
                level=2
            ),
            ContentBlock(
                type="heading",
                content="Lightest KK Mode: First Graviton Excitation",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "m₁ = 5.0 TeV is the model&rsquo;s benchmark, read as m<sub>KK</sub> = R<sub>c</sub>⁻¹ with "
                    "R<sub>c</sub> ≈ (5.0 TeV)⁻¹. It is not a derivation from topology: "
                    + _t.moduli_clause() + ". The earlier route through k<sub>eff</sub> = b₃/(2+ε) used "
                    + _r("{off_path_seed}") + " and the racetrack ε, both calibrations."
                )
            ),
            ContentBlock(
                type="heading",
                content="Production Cross-Section and Decay Channels",
                level=3
            ),
            ContentBlock(
                type="table",
                headers=["Property", "Value", "Notes"],
                rows=[
                    ["Production", "σ × BR(γγ) = 0.10 ± 0.03 fb", "pp → G<sub>KK</sub> → γγ at √s = 14 TeV"],
                    ["Golden channel", "γγ (diphoton)", "Clean signature, low background"],
                    ["Additional channels", "jj, ℓ⁺ℓ⁻, WW, ZZ", "Universal gravitational coupling"],
                    ["Current bound", "m<sub>KK</sub> > 3.5 TeV", "ATLAS/CMS 2024 (95% CL, diphoton)"],
                ]
            ),
            ContentBlock(
                type="heading",
                content="KK Tower Structure",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The Kaluza-Klein tower follows the spacing pattern of two shared dimensions: "
                    "m<sub>KK,n,m</sub> = √(n² + m²) × M<sub>KK</sub>. The value M<sub>KK</sub> ≈ 4.5 TeV quoted "
                    "earlier came from k<sub>eff</sub> = b₃/(2+ε) ≈ 10.80 and M<sub>KK</sub> = M<sub>Pl</sub> × "
                    "exp(−k<sub>eff</sub> π), with b₃ taken at " + _r("{off_path_seed}") + " and ε ≈ 0.2257, the "
                    "racetrack variant of the Cabibbo angle. Both inputs are calibrations and "
                    + _t.racetrack_clause() + ", so the scale is not derived."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Mode (n₁, n₂)", "Mass", "Enhancement Factor", "Accessibility"],
                rows=[
                    ["(1,0), (0,1)", "5.0 TeV", "1", "HL-LHC target"],
                    ["(1,1)", "7.1 TeV", "√2 ≈ 1.41", "HL-LHC reach"],
                    ["(2,0), (0,2)", "10.0 TeV", "2", "FCC-hh"],
                    ["(2,1), (1,2)", "11.2 TeV", "√5 ≈ 2.24", "FCC-hh"],
                    ["(3,0), (0,3)", "15 TeV", "3", "FCC-hh"],
                    ["Higher modes", "n × 5.0 TeV", "n = √(n₁² + n₂²)", "Future colliders"],
                ]
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "Note: (1,0) and (0,1) modes are degenerate in mass due to the symmetric compactification "
                    "of the two shared dimensions. The √2 enhancement for (1,1) is characteristic of toroidal "
                    "compactification."
                )
            ),

            # ===== PROTON DECAY =====
            ContentBlock(
                type="heading",
                content="6.2 Proton Decay",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "SO(10) grand unification predicts proton decay, mediated by superheavy gauge bosons "
                    "(X, Y) with masses at the GUT scale. In the two-time framework, these predictions "
                    "apply to the visible 13D(12,1) shadow. The channel p → e⁺ + π⁰ arises from the "
                    "dimension-6 operators of X and Y exchange, with rate Γ(p → e⁺π⁰) ~ α<sub>GUT</sub>² "
                    "m<sub>p</sub>⁵ / M<sub>X</sub>⁴. The model estimate is " + _t.tau_p() + ". "
                    + _t.channel_note() + "."
                )
            ),
            ContentBlock(
                type="heading",
                content="Experimental Timeline",
                level=3
            ),
            ContentBlock(
                type="table",
                headers=["Experiment", "Channel", "PM Prediction", "Sensitivity (years)", "Timeline"],
                rows=[
                    ["Hyper-Kamiokande", "p → e⁺π⁰", _t.tau_p() + ", BR = " + _t.span("spectral.BR_e_pi0"), "~ 10³⁵", "2027–2035"],
                    ["DUNE", "p → K⁺ν̄", _t.tau_p() + ", BR = " + _t.span("spectral.BR_nu_K"), "~ 3 × 10³⁴", "2030–2035"],
                    ["Super-K (current)", "p → e⁺π⁰", "-", "τ > 2.4 × 10³⁴", "Established bound"],
                ]
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The channel predictions test the model&rsquo;s Yukawa construction (7D Monte Carlo "
                    "integration with topological FN charges). That construction is a model input, not a "
                    "derivation: flavour is open until a chiral sector exists (D-011), so a discovery would "
                    "test the construction rather than confirm a geometric derivation."
                )
            ),

            # ===== DARK ENERGY =====
            ContentBlock(
                type="heading",
                content="6.2b Dark Energy: Two-Time Dynamics (OPEN)",
                level=2
            ),
            ContentBlock(
                type="heading",
                content="Dark Energy Equation of State",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The model proposes a redshift-dependent equation of state from thermal-time scaling: "
                    "w(z) = w₀ [1 + (α<sub>T</sub>/3) ln(1+z)], with α<sub>T</sub> the model&rsquo;s value (2.6 = "
                    "26/10; earlier quoted as ≈ 2.7 from Z₂-corrected Γ/H scaling). Dark energy is OPEN: the "
                    "leading-order flux potential on the internal space cannot accelerate the universe "
                    "(CG.11), and w₀ has no derivation. The logarithmic form would distinguish the proposal "
                    "from the CPL parameterization at high z."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Parameter", "Value", "Status", "Comparison with DESI"],
                rows=[
                    ["w₀", _t.w0_value(), _t.w0_row_status(), _t.w0_note()],
                    ["w<sub>a</sub>", _t.span("cosmology.wa_derived"), "OPEN", _t.wa_note()],
                    ["α<sub>T</sub>", "= 2.6 = 26/10 (two-time)", "POSTULATE", "The model&rsquo;s identification; enters the w(z) logarithmic form"],
                    ["Planck tension", "Reduced 6σ → 1.3σ", "UNVERIFIED", "Rests on a w₀ with no derivation and on the logarithmic w(z) evolution; not re-derived"],
                ]
            ),

            # ===== MIRROR SECTOR =====
            ContentBlock(
                type="heading",
                content="6.2b-ii Mirror Sector Predictions - FUTURE TESTS",
                level=2
            ),
            ContentBlock(
                type="heading",
                content="Dark Matter from the Hidden Sector (Multi-Sector Framework)",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The mirror shadow is proposed as a dark-matter sector: mirror baryons would stay "
                    "invisible to electromagnetic probes while clustering gravitationally. The ratio "
                    "Ω<sub>DM</sub>/Ω<sub>b</sub> ≈ 5.4 quoted in this paper rests on a mirror temperature ratio "
                    "T′/T = 0.57 calibrated to the Planck abundance (the tree-level formula gives 0.25), so it "
                    "is a calibration, not a prediction; a volume-ratio estimate Ω<sub>DM</sub>/Ω<sub>b</sub> ≈ "
                    "Vol<sub>shadow</sub>/Vol<sub>observable</sub> ≈ f(b₂, b₃) ≈ 5 is a heuristic, since the volumes are "
                    "unfixed moduli. Observed: Ω<sub>DM</sub>/Ω<sub>b</sub> ≈ 5.3."
                )
            ),
            ContentBlock(
                type="list",
                items=[
                    "<strong>Mirror baryons:</strong> Contribute to Ω<sub>DM</sub> with gravity-only coupling (no direct detection signals)",
                    "<strong>Mirror photons:</strong> Completely decoupled from visible sector (confined to hidden cycles)",
                    "<strong>Mirror neutrinos:</strong> Additional dark radiation component (ΔN<sub>eff</sub>) testable via CMB-S4",
                    "<strong>Multi-sector sampling:</strong> a geometric width σ ≈ 0.25 gives a DM/baryon ratio ≈ 5.8 (7.9% from Planck 5.4); a model estimate",
                ]
            ),
            ContentBlock(
                type="heading",
                content="Z₂ Coupling Strength",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The coupling between visible and mirror sectors is parameterized by λ<sub>Z₂</sub> < 10⁻², "
                    "where the upper bound comes from Big Bang Nucleosynthesis constraints. Suppressed but "
                    "non-zero coupling enables dark energy dynamics."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Observable", "Prediction", "Test", "Timeline"],
                rows=[
                    ["ΔN<sub>eff</sub>", _t.neff_note(), "CMB-S4, Simons Observatory", "2027–2030"],
                    ["Dark matter substructure", "Mirror-baryon acoustic oscillations", "Euclid weak lensing", "2026+"],
                    ["w(z) high-z behavior", "Deviation from CPL at z > 2", "Nancy Grace Roman Space Telescope", "2027+"],
                    ["Gravitational lensing anomalies", "Mirror-baryon density fluctuations", "Euclid, Roman", "2026–2030"],
                ]
            ),

            # ===== NEUTRINO MASS HIERARCHY =====
            ContentBlock(
                type="heading",
                content="6.2c Neutrino Mass Hierarchy (a Falsifiable Model Estimate)",
                level=2
            ),
            ContentBlock(
                type="heading",
                content="Mass Spectrum (Normal Hierarchy Prediction)",
                level=3
            ),
            ContentBlock(
                type="table",
                headers=["Parameter", "Value", "Status", "Current Constraint"],
                rows=_t.mass_rows()
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The model&rsquo;s estimate uses the Type-I seesaw, m<sub>ν</sub> ~ −m<sub>D</sub> M<sub>R</sub>⁻¹ "
                    "m<sub>D</sub><sup>T</sup>. The earlier statement that an Atiyah-Singer index on 24 associative "
                    "3-cycles fixes the hierarchy belonged to b₃ = 24 and is withdrawn; flavour, neutrino masses included, "
                    "is open until a chiral sector exists (D-011)."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Parameter", "This build", "Status", "NuFIT (normal)", "NuFIT (inverted)"],
                rows=_t.pmns_rows()
            ),
            ContentBlock(type="paragraph", content=_t.ordering_note() + "."),

            # ===== LORENTZ VIOLATION =====
            ContentBlock(
                type="heading",
                content="6.3 Lorentz Violation from Compactification",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The reduction from the full SO(12,1) symmetry of the 13D bulk to the observed SO(3,1) "
                    "Lorentz symmetry in 4D generically introduces small residual Lorentz-violating effects. "
                    "Symmetry breaking chain: SO(12,1) → SO(3,1) × SO(9). The natural scale "
                    "of Lorentz violation is δ<sub>LV</sub> ~ (E/M<sub>Pl</sub>)<sup>n</sup> ~ 10⁻¹⁷ to 10⁻⁴³."
                )
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The compactification introduces preferred directions in the internal space through moduli "
                    "vacuum expectation values, warp factors, and flux threading. These tiny effects accumulate "
                    "over cosmological distances, making astrophysical observations particularly sensitive probes."
                )
            ),

            # ===== SME FRAMEWORK =====
            ContentBlock(
                type="heading",
                content="6.4 The SME Framework",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The Standard-Model Extension (SME) provides a comprehensive parameterization of all possible "
                    "Lorentz- and CPT-violating effects in particle physics and gravity. The SME Lagrangian extends "
                    "the Standard Model: L<sub>SME</sub> = L<sub>SM</sub> + L<sub>gravity</sub> + Σ<sub>d</sub> k<sup>(d)</sup> O<sup>(d)</sup>, where k<sup>(d)</sup> are SME coefficients "
                    "of mass dimension (4−d) controlling each operator."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Coefficient", "Sector", "Observable Effect", "Current Bound"],
                rows=[
                    ["c<sub>μν</sub>", "Fermion", "Modified dispersion relations", "|c| < 10⁻¹⁵"],
                    ["a<sub>μ</sub>", "Fermion (CPT-odd)", "Sidereal variations in atomic clocks", "|a| < 10⁻²⁷ GeV"],
                    ["k<sub>F</sub>", "Photon", "Birefringence in vacuum", "|k<sub>F</sub>| < 10⁻³²"],
                    ["s<sub>μν</sub>", "Gravity", "Gravitational wave dispersion", "|s| < 10⁻¹⁴"],
                    ["q<sub>μνρσ</sub>", "Gravity (CPT-even)", "Short-range gravity tests", "|q| < 10⁻⁹"],
                    ["k<sub>AF</sub>", "Photon (CPT-odd)", "Photon polarization rotation", "|k<sub>AF</sub>| < 10⁻⁴³ GeV"],
                ]
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The Principia Metaphysica compactification predicts specific relationships between SME "
                    "coefficients: CPT-even coefficients dominate over CPT-odd (from parity-even compactification), "
                    "gravitational sector effects largest (direct coupling to extra dimensions), and correlated "
                    "signatures across multiple SME sectors."
                )
            ),

            # ===== GW DISPERSION =====
            ContentBlock(
                type="heading",
                content="6.5 Modified Gravitational Wave Dispersion (LISA 2037+)",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "Gravitational waves provide a clean probe of Lorentz invariance in the "
                    "gravitational sector. The framework proposes a modified dispersion relation "
                    "with a coupling from torsion flux: "
                    "ω² = k²(1 + ξ²(k/M<sub>Pl</sub>)² + η k Δt<sub>ortho</sub>/c), where "
                    + _t.dispersion_note() + ". "
                    "The observable dispersion effect is Planck-suppressed: the dominant term "
                    "ξ²(k/M<sub>Pl</sub>)² is O(10⁻³⁸) at LIGO frequencies (~100 Hz), far below current "
                    "sensitivity (|A<sub>α</sub>| < 10⁻²⁰). This prediction targets next-generation "
                    "space-based detectors (LISA 2037+) observing massive BH mergers where "
                    "the accumulated phase shift over cosmological distances may become detectable."
                )
            ),
            ContentBlock(
                type="heading",
                content="Observable Consequences - Time Delay Between Frequencies",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "For a source at luminosity distance D: Δt ~ ξ · (D/c) · (k/M<sub>Pl</sub>)<sup>n</sup>. For binary black hole "
                    "mergers at z ~ 1, the accumulated phase shift can reach observable levels in the frequency "
                    "evolution of the gravitational wave signal."
                )
            ),

            # ===== GWTC-3 CONSTRAINTS =====
            ContentBlock(
                type="heading",
                content="6.6 Constraints from GWTC-3 and Future Prospects",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The LIGO-Virgo-KAGRA Gravitational Wave Transient Catalog 3 (GWTC-3) contains 90 confident "
                    "detections that constrain Lorentz-violating effects."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Parameter", "Constraint", "Significance"],
                rows=[
                    ["GW speed (c<sub>GW</sub>/c − 1)", "< 10⁻¹⁵", "From GW170817 + GRB 170817A"],
                    ["Dispersion (A₀)", "< 10⁻²⁰ eV", "Frequency-independent mass bound"],
                    ["Lorentz violation (A<sub>α</sub>, α = 0.5)", "< 10⁻²⁰ eV<sup>1−α</sup>", "Generic parameterization"],
                    ["Lorentz violation (A<sub>α</sub>, α = 1)", "< 10⁻²¹", "Linear dispersion"],
                    ["Parity violation", "|κ| < 0.1", "Circular polarization amplitude"],
                ]
            ),
            ContentBlock(
                type="table",
                headers=["Experiment/Observatory", "Timeline", "Expected Improvement"],
                rows=[
                    ["LIGO A+ Upgrade", "2025-2027", "2-3x sensitivity improvement"],
                    ["Einstein Telescope", "2035+", "10x sensitivity, lower frequencies"],
                    ["Cosmic Explorer", "2035+", "10x sensitivity, extended baseline"],
                    ["LISA (Space-based)", "2037+", "mHz band, massive BH mergers"],
                    ["Pulsar Timing Arrays", "Ongoing", "nHz band, complementary constraints"],
                ]
            ),

            # ===== CHSH VIOLATIONS =====
            ContentBlock(
                type="heading",
                content="6.6b CHSH Inequality Violations from Orthogonal Time (Speculative)",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The two-time framework predicts subtle violations of the CHSH (Clauser-Horne-Shimony-Holt) "
                    "inequality—the canonical test of quantum nonlocality—through retrocausal effects mediated "
                    "by t_ortho. While standard quantum mechanics predicts CHSH = 2√2 ≈ 2.828, the orthogonal "
                    "time allows for advanced-wave correlations that slightly exceed this Tsirelson bound. "
                    "Modified CHSH Prediction: CHSH = 2√2 × (1 + δ<sub>ortho</sub>), where δ<sub>ortho</sub> ~ ε<sub>Z₂</sub> × (Δt<sub>ortho</sub> / τ<sub>coh</sub>) ~ 10⁻⁵. "
                    "This predicts CHSH ≈ 2.828427 × (1 + 10⁻⁵) ≈ 2.828455, a violation of the Tsirelson bound at "
                    "the ~10⁻⁵ level. While tiny, this is testable in delayed-choice quantum eraser experiments "
                    "with sufficient statistics."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Experiment Type", "Predicted δ<sub>ortho</sub>", "Required Statistics", "Status"],
                rows=[
                    ["Delayed-choice eraser", "~10⁻⁵", "~10¹¹ photon pairs", "FEASIBLE (achievable in 2025+)"],
                    ["Loophole-free Bell test", "~10⁻⁵", "~10¹⁰ trials", "CHALLENGING (requires space-like separation)"],
                    ["Ion trap CHSH", "~10⁻⁶", "~10⁹ measurements", "Accessible with current tech (NIST, Vienna)"],
                    ["Cosmic Bell test", "~10⁻⁷", "~10⁸ quasar pairs", "MARGINAL (statistical challenge)"],
                ]
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "Current CHSH measurements: the loophole-free test of Hensen et al. (2015) measured "
                    "S = 2.42 ± 0.20 with electron spins; Giustina et al. (2015) closed the same loopholes with "
                    "photons using the CH–Eberhard inequality, so it gives no S to compare. To test "
                    "δ<sub>ortho</sub> ~ 10⁻⁵ requires a much smaller error on S, and the error falls only as "
                    "the square root of the "
                    "statistics—challenging but feasible with dedicated high-rate sources. Timeline: Achievable by "
                    "2027-2030 with existing quantum optics labs using frequency-multiplexed sources."
                )
            ),

            # ===== CMB BUBBLE COLLISIONS =====
            ContentBlock(
                type="heading",
                content="6.7 CMB Bubble Collision Signatures - TESTABLE",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The two-time framework with vacuum decay dynamics predicts observable signatures in the CMB "
                    "from bubble nucleation events during the early universe. Vacuum decay bubbles from tunneling "
                    "between the 13D(12,1) sectors create characteristic cold spots: ΔT/T ~ −(r<sub>b</sub> H)<sup>1/2</sup>."
                )
            ),
            ContentBlock(
                type="list",
                items=[
                    "<strong>Disk-like anomalies:</strong> Angular size θ ~ 1–10° depending on bubble nucleation time",
                    "<strong>Non-Gaussian statistics:</strong> excess kurtosis from bubble wall interactions; the model computes no value",
                    "<strong>Multiple cold spots:</strong> Potential evidence for multiple nucleation events",
                    "<strong>Asymmetric temperature profile:</strong> Due to relativistic bubble wall motion",
                ]
            ),
            ContentBlock(
                type="table",
                headers=["Experiment", "Timeline", "Capability", "Status"],
                rows=[
                    ["Planck data analysis", "Current", "Re-analysis of existing cold spot anomalies", "Testable now"],
                    ["CMB-S4", "2027+", "Higher resolution, better non-Gaussian statistics", "Primary test"],
                    ["LiteBIRD", "2028+ launch", "Polarization signatures from bubble walls", "Complementary"],
                    ["Simons Observatory", "Ongoing", "Intermediate sensitivity before CMB-S4", "Early constraints"],
                ]
            ),

            # ===== MULTIVERSE TUNNELING =====
            ContentBlock(
                type="heading",
                content="6.8 Multiverse Tunneling Rate - LANDSCAPE",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The two-time framework provides a concrete mechanism for vacuum tunneling via Coleman-De Luccia "
                    "(CDL) instantons, with predictions testable through CMB anomaly searches. The bubble nucleation "
                    "rate per unit four-volume: Γ ~ exp(−27π²σ⁴ / (2ΔV³)), where σ is the surface tension of the domain wall "
                    "and ΔV is the vacuum energy difference."
                )
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "This formula links the framework to the string landscape with ~10⁵⁰⁰ vacua: our universe occupies "
                    "one local minimum, tunneling connects to neighboring vacua, observable universe requires Γ < H⁴ "
                    "for stability, eternal inflation + CDL tunneling creates pocket universes, and Z₂ symmetry breaking "
                    "sets σ ~ M<sub>Pl</sub>³."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Observable", "Current Status", "Future Sensitivity"],
                rows=[
                    ["CMB cold spot", "~3σ anomaly (debated)", "CMB-S4: critical test (2027+)"],
                    ["Non-Gaussianity (f<sub>NL</sub>)", "f<sub>NL</sub> = 0.8 ± 5.0 (Planck 2018)", "CMB-S4: σ(f<sub>NL</sub>) < 1"],
                    ["Hemispherical asymmetry", "~2σ detection (Planck)", "LiteBIRD polarization analysis"],
                    ["Bubble collision disk", "Not detected", "Higher resolution searches with CMB-S4"],
                ]
            ),

            # ===== HONESTY NOTE =====
            ContentBlock(
                type="heading",
                content="Honesty Note: Assessment Summary",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "In the interest of scientific integrity, we provide a transparent assessment of what this "
                    "theory actually predicts versus what has been fitted or derived from existing data."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Parameter", "Value", "Status", "Explanation"],
                rows=[
                    ["w₀", _t.w0_value(), _t.w0_row_status(), _t.w0_note()],
                    ["w<sub>a</sub>", _t.span("cosmology.wa_derived"), "OPEN", _t.wa_note() + " (CG.11)"],
                    ["Σm<sub>ν</sub>", "0.060 eV", "NOT UNIQUE", "From oscillation data + m₁ → 0; standard result"],
                    ["n<sub>gen</sub> = 3", _r("{n_gen_route}"), _t.generation_status(), _t.generation_note()],
                    ["Normal Hierarchy", "m₁ < m₂ < m₃", "REGISTERED PREDICTION", _t.ordering_note()],
                    ["CKM parameters", "ε = " + _t.span("ckm.V_us"), "ANSATZ / FITTED", _t.ckm_note()],
                ]
            ),
            ContentBlock(
                type="list",
                items=[
                    "<strong>CKM:</strong> " + _t.ckm_note() + ". Flavour is open.",
                    "<strong>DESI:</strong> " + _t.w0_note() + " " + _t.wa_note() + ". Dark energy is open (CG.11).",
                    "<strong>Neutrino Mass Sum is NOT Unique:</strong> Any model predicting NH + minimal m₁ gives Σm<sub>ν</sub> ≈ 0.06 eV. This value has no discriminatory power.",
                    "<strong>Mirror Sector Predictions:</strong> The two-time framework introduces qualitative predictions for the mirror sector, testable via precision cosmology (Euclid, Roman).",
                    "<strong>Primary Falsifiable Prediction:</strong> The normal neutrino mass hierarchy remains the cleanest test. If IH is confirmed at >3σ, the theory is falsified. " + _t.ordering_note() + ".",
                ]
            ),

            # ===== PARAMETER CLASSIFICATION =====
            ContentBlock(
                type="heading",
                content="Parameter Classification (Two-Time Framework)",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The status of key parameters, stated plainly: derived, calibrated, postulated or "
                    "open."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Parameter", "Value", "Status", "Derivation Source"],
                rows=[
                    ["α<sub>T</sub>", "= 2.6 = 26/10 (two-time)", "POSTULATE", "Two-time Γ/H scaling (the model&rsquo;s identification)"],
                    ["w<sub>a</sub>/w₀ ratio", "α<sub>T</sub>/3 = %.3f" % (_t.ALPHA_T / 3.0), "OPEN", "Slope of the logarithmic form today (dark-energy sector)"],
                    ["sign(w<sub>a</sub>)", "< 0", "OPEN", "Thermal friction mechanism (dark-energy sector)"],
                    ["n<sub>gen</sub>", _r("{n_gen}"), _t.generation_status(), _r("{n_gen_route}")],
                    ["Neutrino hierarchy", "Normal", "MODEL ESTIMATE", "Sequential dominance in SO(10)"],
                    ["w<sub>a</sub>", _t.span("cosmology.wa_derived"), "OPEN", "Published value; the logarithmic form gives %.2f instead" % _t.log_form_wa()],
                    ["w₀", _t.w0_value(), _t.w0_row_status(), _t.w0_basis()],
                    ["V₀", "~ (2.3 meV)⁴", "OPEN", "Cosmological constant problem remains open"],
                ]
            ),

            # ===== EXPERIMENTAL TIMELINE =====
            ContentBlock(
                type="heading",
                content="Pre-Registered Experimental Timeline (2027-2035)",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The Principia Metaphysica framework makes a series of time-stamped, quantitative predictions "
                    "that will be tested by experiments over the next decade. This timeline establishes clear "
                    "falsification criteria and expected discovery signatures. To establish scientific credibility, "
                    "the w₀ entry below was registered before DESI DR2. Entries are kept as registered; where a "
                    "later ruling retired the derivation behind an entry, the row says so."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Prediction", "Experimental Setup", "Observable Signature", "Falsification Criterion"],
                rows=[
                    ["Normal hierarchy", "JUNO: 20 kton liquid scintillator, 53 km baseline from Yangjiang/Taishan reactors", "Oscillation pattern in reactor antineutrino spectrum (2–8 MeV) distinguishes NH vs IH at 3–4σ after 6 years", "IH confirmed at >3σ falsifies PM"],
                    ["KK graviton 5.0 TeV", "HL-LHC: pp collisions at √s = 14 TeV, 3000 fb⁻¹ integrated luminosity", "Diphoton resonance at 5.0 TeV with spin-2 angular distribution; cross-section σ × BR(γγ) ~ 0.10 fb", "No excess at the 5.0 TeV benchmark (HL-LHC reach ~7 TeV) falsifies the benchmark"],
                    ["Proton decay p → e⁺π⁰", "Hyper-K: 260 kton water Cherenkov detector, 10 yr exposure", "Back-to-back e⁺ and π⁰ (each ~459 MeV); Cherenkov ring topology distinguishes from atmospheric ν background", "τ<sub>p</sub> > 10³⁶ yr falsifies; τ<sub>p</sub> < 10³³ yr challenges SO(10) scale"],
                    ["w₀ = −23/24", "DESI: 5000 fibre spectroscopic survey, 14000 deg², BAO measurements at z = 0.1–3.5", "BAO peak positions + RSD amplitude vs redshift constrain w₀ to ±0.02 (DR3)", "As registered: w₀ outside [−0.99, −0.92] at 3σ falsifies the MEP value. That reading is now retired. " + _t.w0_note()],
                    ["GW dispersion n = 2", "LISA: 2.5 Gm arm-length space interferometer, 4 yr mission", "Planck-suppressed: Δt ~ 10⁻⁴² s at LISA frequencies, requiring post-LISA sensitivity", "n ≠ 2 or ξ₂ off by >10× challenges the dispersion proposal (its CY4 framing is off-path)"],
                ]
            ),

            # ===== SUMMARY TABLE =====
            ContentBlock(
                type="heading",
                content="Summary of Experimental Status",
                level=2
            ),
            ContentBlock(
                type="table",
                headers=["Prediction", "Status", "Notes"],
                rows=[
                    ["Dark energy w₀, w<sub>a</sub>", _t.w0_status(), _t.w0_note() + " " + _t.wa_note() + ". Dark energy is OPEN"],
                    ["Neutrino mixing", "FITTED", _t.pmns_short()],
                    ["Fermion generations", _t.generation_status(), _t.generation_note()],
                    ["Dark matter ratio", "CALIBRATED", "Planck 2018: Ω<sub>DM</sub>/Ω<sub>b</sub> = 5.38 ± 0.15 vs 5.4 (T′/T calibrated to this abundance)"],
                    ["CKM parameters", "ANSATZ / FITTED", _t.ckm_note()],
                    ["Proton decay", "MODEL ESTIMATE", _t.tau_p() + "; Super-K bound > 2.4 × 10³⁴ yr"],
                    ["Neutrino hierarchy", "REGISTERED PREDICTION", "Normal ordering — JUNO/DUNE 2027–2030. " + _t.ordering_note()],
                    ["KK gravitons", "○ UNTESTED", "m<sub>KK</sub> = 5.0 TeV — HL-LHC searches 2029–2030"],
                    ["GUT scale", "○ UNTESTED", _t.gut_note()],
                    ["GW dispersion", "○ UNTESTED", "Planck-suppressed dispersion (geometric) — far-future"],
                    ["CHSH violations", "○ UNTESTED", "δ<sub>ortho</sub> ~ 10⁻⁵ — feasible 2027–2030"],
                    ["CMB bubbles", "○ UNTESTED", "Cold spot signatures — CMB-S4 2027+"],
                    ["Cross-shadow phase shift", "NOT YET TESTABLE", "δφ = α<sub>leak</sub> × L/λ<sub>dB</sub>, α<sub>leak</sub> = 1/√6. " + _t.phase_note()],
                    ["Vacuum noise excess", "○ UNTESTED", "P<sub>noise</sub>/P<sub>thermal</sub> = (1/144)e⁻¹² ≈ 4.27 × 10⁻⁸ — SQUID/cavity QED"],
                    ["GW polarization anomaly", "○ UNTESTED", "bare δh/h ~ T<sub>ω</sub>² = 1/6, suppressed to ~10⁻³⁰ by the compactification volume (formula 8.5) — far-future"],
                ]
            ),

            # ===== DARK FORCE LEAKAGE (Two-Layer OR) =====
            ContentBlock(
                type="heading",
                content="Dark Force Leakage Predictions (Two-Layer OR)",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "**Dark Force Leakage Predictions (Two-Layer OR)**\n\n"
                    "The dual-shadow bridge structure predicts dark force leakage across shadows:\n\n"
                    "| Force | Bridge factor e⁻⁶ | Probability P<sub>leak</sub> | Status |\n"
                    "|-------|------------------------|-------------------|--------|\n"
                    "| Strong (SU(3)<sub>C</sub>) | ~10⁻³⁷ | ~10⁻⁷⁵ | Zero |\n"
                    "| Weak (SU(2)<sub>L</sub>) | ~0 | ~0 | Zero |\n"
                    "| Electromagnetic (U(1)) | ~0.00248 | ~" + _t.leak_value() + " | Testable |\n"
                    "| Gravity (gravitons) | ~0.00248 | ~" + _t.leak_value() + " | Testable |\n\n"
                    "The bridge factor is an amplitude, and P<sub>leak</sub> = (e⁻⁶)²/144; it is not the "
                    "coupling α<sub>leak</sub> = 1/√6 used below. " + _t.normalisation_note() + ". "
                    "Strong force leakage is impossible (confinement + instanton cost S<sub>inst</sub> ≈ 80). "
                    "Weak force leakage is impossible (mass barrier m<sub>W</sub> r<sub>bridge</sub> ~ 10⁵). "
                    "The bridge factor is ~230× smaller than the dark matter portal (α_sample ~ 0.57, ANSATZ)."
                )
            ),
            # ===== TOPIC 12: EXPERIMENTAL DETECTION & FALSIFIABILITY =====
            ContentBlock(
                type="heading",
                content="6.9 Experimental Detection & Falsifiability (Topic 12)",
                level=2
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The Principia Metaphysica framework submits itself to rigorous experimental "
                    "falsification across seven independent channels. Each prediction specifies a "
                    "quantitative observable, a detection experiment, a timeline, and an explicit "
                    "falsification criterion. This section consolidates all falsification windows "
                    "into a single reference table and identifies the critical tests that will "
                    "confirm or rule out the framework by 2035."
                )
            ),
            # ── Comprehensive Falsifiability Table ────────────────────────
            ContentBlock(
                type="heading",
                content="Comprehensive Falsifiability Table",
                level=3
            ),
            ContentBlock(
                type="table",
                headers=[
                    "Channel",
                    "PM Prediction",
                    "Experiment",
                    "Sensitivity",
                    "Timeline",
                    "Falsification Criterion",
                    "Status",
                ],
                rows=[
                    [
                        "Dark matter (axion)",
                        _t.axion_values() + ", g<sub>aγγ</sub> ~ α/(2πf<sub>a</sub>)",
                        "ADMX Phase III/IV",
                        "g < 10⁻¹² GeV⁻¹ at 5–7 μeV",
                        "2026–2030",
                        "Tests the model only if its axion mass falls in the 5–7 μeV window",
                        "TESTING",
                    ],
                    [
                        "Sterile neutrinos",
                        "ΔN<sub>eff</sub> = %.2f (mirror neutrinos at T′/T = 0.57)" % _t.delta_neff(),
                        "CMB-S4",
                        "σ(N<sub>eff</sub>) ~ 0.03",
                        "2027–2030",
                        "ΔN<sub>eff</sub> < 0.06 at >2σ constrains mirror sector",
                        "TENSION with Planck 2018",
                    ],
                    [
                        "Dark energy (w₀)",
                        "w₀ = " + _t.w0_value(),
                        "DESI DR2/DR3 BAO",
                        "σ(w₀) ~ 0.02",
                        "2025–2028",
                        "w₀ outside [−0.99, −0.92] at 3σ falsifies the registered value −23/24",
                        _t.w0_status() + ": " + _t.w0_against_desi(),
                    ],
                    [
                        "Direct detection",
                        "σ<sub>SI</sub> ~ 10⁻⁴⁷ cm²  (mirror baryon portal)",
                        "XENONnT / LZ / PandaX-4T",
                        "~ 10⁻⁴⁸ cm² at 40 GeV",
                        "2025–2028",
                        "Null result below 10⁻⁴⁸ cm² excludes portal mediator",
                        "TESTING",
                    ],
                    [
                        "Collider (monojet)",
                        "TeV-scale portal mediator (m ~ 1–5 TeV)",
                        "LHC Run 3 / HL-LHC monojet",
                        "m > 3.5 TeV (current ATLAS/CMS)",
                        "2025–2035",
                        "No excess at the 5.0 TeV benchmark falsifies the benchmark compactification scale",
                        "TESTING",
                    ],
                    [
                        "GW torsion",
                        "η = %.3f bare; observable effect suppressed to ~10⁻³⁰ (formula 8.5)" % _t.dispersion_coupling(),
                        "LIGO O5 / Virgo / KAGRA",
                        "δh/h ~ 10⁻²",
                        "2027–2030",
                        "No anomaly at 10⁻² level constrains G₂ torsion coupling",
                        "PENDING",
                    ],
                    [
                        "Fifth forces",
                        "Yukawa coupling α₅ ~ 10⁻³ at r < 100 μm",
                        "Eot-Wash torsion balance (sub-mm)",
                        "α < 10⁻³ at 50 μm",
                        "2025–2028",
                        "Null result below 50 μm constrains extra-dim. radius",
                        "TESTING",
                    ],
                    [
                        "Proton decay",
                        _t.tau_p() + " (p → e⁺π⁰)",
                        "Hyper-Kamiokande",
                        "~ 10³⁵ yr sensitivity",
                        "2027–2035",
                        "τ<sub>p</sub> > 10³⁶ yr falsifies; τ<sub>p</sub> < 10³³ yr challenges SO(10)",
                        "PENDING",
                    ],
                    [
                        "Neutrino hierarchy",
                        "Normal ordering",
                        "JUNO / DUNE",
                        "3–4σ NH/IH discrimination",
                        "2027–2030",
                        "Inverted hierarchy at >3σ falsifies PM",
                        "PENDING",
                    ],
                ]
            ),
            # ── ADMX Falsification Window Callout ─────────────────────────
            ContentBlock(
                type="heading",
                content="ADMX Axion Exclusion Window",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "ADMX Phase III/IV will probe the QCD axion parameter space at m<sub>a</sub> ~ 5–7 μeV "
                    "with coupling sensitivity g<sub>aγγ</sub> < 10⁻¹² GeV⁻¹. " + _t.axion_note() + ". If the "
                    "axion channel were excluded, the framework would have to rely on mirror-baryon dark "
                    "matter alone."
                )
            ),
            # ── CMB-S4 Sterile Sector Callout ─────────────────────────────
            ContentBlock(
                type="heading",
                content="CMB-S4 Sterile Neutrino Test",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "CMB-S4 is designed to measure the effective number of neutrino species N<sub>eff</sub> to "
                    "σ ~ 0.03. The mirror temperature ratio T′/T = 0.57 is calibrated to the Planck dark-matter "
                    "abundance. " + _t.neff_note() + ". Either the mirror neutrinos are not thermalised at that "
                    "ratio, or the ratio is excluded; the model does not yet say which."
                )
            ),
            # ── DESI Breathing Dark Energy Callout ────────────────────────
            ContentBlock(
                type="heading",
                content="DESI and the Dark-Energy Value",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "STATUS: " + _t.w0_status() + ". w₀ = −1 + 1/b₃ has no derivation. " + _t.w0_note()
                    + _r(
                        " The DESI DR2 value is the w0waCDM headline (BAO+CMB+DESY5, arXiv:2503.14738). The "
                        "breathing mechanism is a proposal: the leading-order flux potential on {manifold} "
                        "cannot accelerate the universe (CG.11). DESI DR3 (expected 2027–2028) will tighten "
                        "the constraint to σ(w₀) ~ 0.02. The logarithmic evolution w(z) = w₀[1 + "
                        "(α<sub>T</sub>/3) ln(1+z)] would still distinguish the proposal from the standard CPL "
                        "parameterization at z > 2, testable by Euclid and the Nancy Grace Roman Space "
                        "Telescope."
                    )
                )
            ),
            # ── Direct Detection & Fifth Force Callout ────────────────────
            ContentBlock(
                type="heading",
                content="Direct Detection and Fifth Force Tests",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "MULTI-CHANNEL TEST: Three independent experimental programs probe "
                    "the PM framework at different scales: (1) XENONnT, LZ, and PandaX-4T "
                    "direct detection experiments target spin-independent cross-sections "
                    "σ<sub>SI</sub> ~ 10⁻⁴⁷ cm² for mirror baryon portal mediators, with "
                    "sensitivity reaching 10⁻⁴⁸ cm² by 2028; (2) LHC monojet searches "
                    "constrain TeV-scale portal mediators connecting visible and mirror "
                    "sectors, with current bounds at m > 3.5 TeV; (3) Eot-Wash torsion "
                    "balance experiments test sub-millimeter fifth forces with Yukawa "
                    "coupling sensitivity α < 10⁻³ at 50 μm, directly "
                    "probing the extra-dimensional compactification radius. A null result "
                    "in all three channels below their respective thresholds would strongly "
                    "constrain the PM portal mediator sector."
                )
            ),
            # ── GW Torsion Anomaly Callout ────────────────────────────────
            ContentBlock(
                type="heading",
                content="Gravitational Wave Torsion Signature",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "FAR-FUTURE TEST: LIGO O5 and Virgo will search for anomalous "
                    "cross-polarization in gravitational wave signals. The PM framework's "
                    "torsion coupling to GW polarization has a bare size η = %.3f " % _t.dispersion_coupling() +
                    "(T<sub>ω</sub>² = 1/6 ≈ 0.167 at the fundamental level), but its own formula "
                    "(8.5) suppresses the observable effect by the compactification volume to "
                    "δh/h ~ 10⁻³⁰, far below the 10⁻²–10⁻³ reach of O5, the Einstein Telescope and "
                    "LISA. A detection at those levels would therefore not be this effect."
                )
            ),

            # ===== TwoLayerOR Experimental Observables (Topic 11) =====
            ContentBlock(
                type="heading",
                content="Experimental Observables from Two-Layer OR",
                level=3
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The two-layer OR bridge structure yields three primary experimental signatures, "
                    "each built from base leakage parameters: coupling strength "
                    "α<sub>leak</sub> = 1/√6 ≈ 0.408, bridge probability P<sub>leak</sub> = (1/144) · e⁻¹² ≈ "
                    + _t.leak_value() + ", and torsion parameter T<sub>ω</sub> = 1/√6 ≈ 0.408. These parameters are "
                    "model inputs, not derivations from the internal space: their earlier derivations rested on "
                    + _r("{off_path_seed}") + " or carried no topological content (D-007). The observables would "
                    "still test the dual-shadow bridge proposal."
                )
            ),
            ContentBlock(
                type="heading",
                content="Observable 1: Cross-Shadow Phase Shift",
                level=4
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The proposed cross-shadow interference shifts the phase by "
                    "δφ = α<sub>leak</sub> × L/λ<sub>dB</sub>, where α<sub>leak</sub> = 1/√6 ≈ 0.408 is the "
                    "leakage coupling, L is the propagation path length, and λ<sub>dB</sub> is the "
                    "de Broglie wavelength of the probe particle. " + _t.phase_note() + "."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Platform", "Path Length L", "λ<sub>dB</sub>", "Formula δφ (rad)", "Current Sensitivity"],
                rows=_t.phase_rows()
            ),
            ContentBlock(
                type="heading",
                content="Observable 2: Vacuum Noise Excess from Bridge Leakage",
                level=4
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "The bridge leaks vacuum fluctuations from the dark sector, producing an excess "
                    "noise power P<sub>noise</sub> = (1/144) × e⁻¹² × P<sub>thermal</sub> ≈ " + _t.leak_value() + " × P<sub>thermal</sub>. "
                    "This fractional noise excess above the thermal background is detectable in "
                    "millikelvin cavity QED experiments and superconducting qubit readout circuits, "
                    "where thermal noise is minimized to reveal the bridge leakage floor."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Detector", "Temperature", "P<sub>noise</sub>/P<sub>thermal</sub>", "Sensitivity Threshold", "Status"],
                rows=[
                    ["SQUID amplifier", "10 mK", "~" + _t.leak_value(), "~10\u207b\u2079", "REACHABLE"],
                    ["Superconducting qubit", "15 mK", "~" + _t.leak_value(), "~10\u207b\u2077", "ACCESSIBLE"],
                    ["Microwave cavity QED", "20 mK", "~" + _t.leak_value(), "~10\u207b\u2076", "ACCESSIBLE"],
                ]
            ),
            ContentBlock(
                type="heading",
                content="Observable 3: Gravitational Wave Polarization Anomaly",
                level=4
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "G₂ torsion couples to gravitational wave polarization through the torsion "
                    "parameter T<sub>ω</sub> = 1/√6 ≈ 0.408, with a bare fractional anomaly "
                    "δh/h ~ T<sub>ω</sub>² = 1/6 ≈ 0.167 in the plus-cross polarization ratio. The "
                    "observable effect is suppressed by the compactification volume, "
                    "δh/h ~ T<sub>ω</sub>² (l<sub>Pl</sub>/R<sub>compact</sub>)² ~ 10⁻³⁰ (formula 8.5), far below "
                    "the sensitivities listed below, so this is a far-future target."
                )
            ),
            ContentBlock(
                type="table",
                headers=["Observatory", "Band", "Sensitivity to δh/h", "Timeline", "Status"],
                rows=[
                    ["LIGO O5", "10\u2013300 Hz", "~10\u207b\u00b2", "2027+", "BELOW REACH (suppressed)"],
                    ["Einstein Telescope", "1\u2013300 Hz", "~10\u207b\u00b3", "2035+", "BELOW REACH (suppressed)"],
                    ["LISA", "0.1\u20131 mHz", "~10\u207b\u00b2", "2037+", "BELOW REACH (suppressed)"],
                    ["Pulsar Timing Arrays", "1\u201310 nHz", "~10\u207b\u00b9", "Ongoing", "BELOW REACH (suppressed)"],
                ]
            ),
            ContentBlock(
                type="paragraph",
                content=(
                    "Additional observables from the two-layer OR bridge include: "
                    "CMB polarization excess ΔP ~ P<sub>leak</sub> · ℏω<sub>CMB</sub>/(kT<sub>CMB</sub>) ≈ 10⁻⁷ (CMB-S4), "
                    "QED vacuum correction δ<sub>QED</sub> ~ P<sub>leak</sub> · α ≈ " + _t.sci(_t.leak_probability() / _t.ALPHA_INV_CODATA, 1) + " (next-gen g-2), "
                    "and chirality reversal probability P<sub>reverse</sub> ≈ 3×10⁻⁶ (cross-shadow chirality flip). "
                    "All predictions trace to base probability P<sub>leak</sub> = (1/144) · e⁻¹² ≈ " + _t.leak_value() + "."
                )
            ),
        ]

        return SectionContent(
            section_id="6",
            subsection_id=None,
            title="Falsifiable Predictions via the Standard-Model Extension (SME)",
            abstract=_t.abstract(),
            content_blocks=content_blocks,
            formula_refs=[
                "cross-shadow-phase-shift",
                "vacuum-noise-excess",
                "gw-polarization-anomaly",
                "admx-falsification-criterion-v23",
                "cmb-s4-sterile-test-v23",
                "desi-w0-validation-v23",
            ],
            param_refs=[
                "desi.w0",
                "desi.wa",
                "cosmology.w0_derived",
                "cosmology.wa_derived",
                "cosmology.T_mirror_ratio",
                "dimensions.D_bulk",
                "dimensions.D_observable",
                "geometry.D_shadow_total",
                "geometry.m_KK_central",
                "axion.m_a",
                "axion.f_a",
                "neutrino.theta_12_pred",
                "neutrino.theta_13_pred",
                "neutrino.theta_23_pred",
                "neutrino.delta_CP_pred",
                "neutrino.ordering",
                "neutrino.mass_sum",
                "spectral.hierarchy",
                "spectral.sum_m_nu",
                "spectral.BR_e_pi0",
                "spectral.BR_nu_K",
                "nufit.theta_12",
                "nufit.theta_13",
                "nufit.theta_23",
                "nufit.delta_CP",
                "nufit.theta_23_IO",
                "nufit.delta_CP_IO",
                "ckm.V_us",
                "ckm.delta_cp",
                "ckm.jarlskog_invariant",
                "gauge.M_GUT",
                "gauge.M_GUT_GEOMETRIC",
                "gauge.ALPHA_GUT_INV",
                "proton_decay.tau_p_years",
                "predictions.cross_shadow_phase_shift",
                "predictions.gw_torsion_anomaly",
                "predictions.vacuum_noise_fraction",
                "topology.elder_kads",
                "topology.mephorash_chi",
                "topology.n_gen",
            ]
        )

    def get_formulas(self) -> List[Formula]:
        """Return aggregator summary formula."""
        return [
            Formula(
                id="predictions-summary-count",
                label="(8.1)",
                latex=r"N_{\text{entries}} = \sum_{i} \mathbb{1}[\text{entry } i \text{ has a value}]",
                plain_text="N_entries = number of summary entries that have a value in this build",
                category="DERIVED",
                references=['pdg2024', 'planck2018'],
                description=(
                    "Number of entries in the predictions summary (gauge, proton-decay, neutrino, "
                    "cosmology, topology) that have a value in this build. It does not test any of "
                    "them against data."
                ),
                inputParams=["topology.elder_kads", "predictions.falsifiable_count"],
                outputParams=["predictions.falsifiable_count"],
                input_params=["topology.elder_kads", "predictions.falsifiable_count"],
                output_params=["predictions.falsifiable_count"],
                derivation={
                    "steps": [
                        "List the summary entries by sector (gauge, proton decay, neutrino, cosmology, topology)",
                        "Count the entries whose source simulation has produced a value",
                        "No entry is compared with an experiment here, so the count says nothing about agreement",
                        "Several counted values are calibrations or fits (D-007), so the count is a bookkeeping statistic, not evidence"
                    ],
                    "method": "statistical_aggregation",
                    "parentFormulas": ["abstract-framework-overview"]
                },
                eml_tree_str=(
                    "ops.add(eml_vec('N_entries'), eml_scalar(0.0))"
                ),
                eml_description=(
                    "Entry count: number of summary entries that have a value in this build."
                ),
                terms={
                    r"N_{\text{entries}}": "Number of summary entries with a value",
                    r"\mathbb{1}": "Indicator function (1 if condition met, 0 otherwise)"
                }, 
            arithma=_arithma_num(8.0), eml=_eml_scalar(8.0), value=8.0),
            Formula(
                id="dark-force-leakage-prediction",
                label="(8.2)",
                latex=r"P_{\text{leak}} = \frac{1}{144} e^{-12} \approx 4.27 \times 10^{-8}",
                plain_text="P_leak = (1/144) × exp(-12) ≈ 4.27 × 10⁻⁸",
                category="PREDICTED",
                references=['joyce2000'],
                description=(
                    "Dark force leakage probability — testable prediction from two-layer OR structure. "
                    "EM and gravity leak at this rate; strong/weak forces are zero."
                ),
                inputParams=["topology.mephorash_chi", "topology.elder_kads"],
                outputParams=[],
                input_params=["topology.mephorash_chi", "topology.elder_kads"],
                output_params=[],
                derivation={
                    "steps": [
                        "Bridge OR creates dual shadows separated by 12 Möbius double-cover operators",
                        "Each operator contributes suppression factor e^{-1}, total suppression e^{-12}",
                        _t.normalisation_note(),
                        "P_leak = (1/144) × e^{-12} ≈ 4.27 × 10⁻⁸ for EM and gravity",
                        "Strong force: additional confinement + instanton barrier S_inst ≈ 80 → P ≈ 0",
                        "Weak force: mass barrier m_W * r_bridge ~ 10^5 → P ≈ 0"
                    ],
                    "method": "two_layer_or_bridge_suppression",
                    "parentFormulas": ["abstract-framework-overview"]
                },
                eml_tree_str=(
                    "ops.mul(ops.div(eml_scalar(1.0), eml_scalar(144.0)), ops.exp(ops.neg(eml_scalar(12.0))))"
                ),
                eml_description=(
                    "Dark force leakage: (1/144) * exp(-12) ~ 4.27e-8."
                ),
                terms={
                    r"P_{\text{leak}}": "Dark force leakage probability across shadows",
                    "144": "Normalisation chosen in the model; not the Euler characteristic of Y_7, which is 0",
                    "e^{-12}": "Suppression from 12 Möbius double-cover bridge operators",
                }, 
            arithma=_arithma_mul(_arithma_div(_arithma_num(1.0), _arithma_num(144.0)), _arithma_num(_math.exp(-12.0))), eml=_eml_mul(_eml_inv(_eml_scalar(144.0)), _eml_exp(_eml_neg(_eml_scalar(12.0)))), value=(1.0 / 144.0) * _math.exp(-12.0), triple_rel=1e-9),
            # ── TwoLayerOR Experimental Signatures (Topic 11) ──────────────
            Formula(
                id="cross-shadow-phase-shift",
                label="(8.3)",
                latex=r"\delta\varphi = \alpha_{\text{leak}} \times \frac{L}{\lambda_{\text{dB}}}",
                plain_text="δφ = α_leak × L / λ_dB",
                category="PREDICTED",
                references=['joyce2000'],
                description=(
                    "Cross-shadow phase shift from two-layer OR bridge interference. "
                    "The leakage coupling α_leak = 1/√6 ≈ 0.408 shifts the phase in "
                    "proportion to path length L divided by de Broglie wavelength λ_dB. "
                    + _t.phase_note() + "."
                ),
                inputParams=["topology.elder_kads", "predictions.cross_shadow_phase_shift"],
                outputParams=["predictions.cross_shadow_phase_shift"],
                input_params=["topology.elder_kads", "predictions.cross_shadow_phase_shift"],
                output_params=["predictions.cross_shadow_phase_shift"],
                derivation={
                    "steps": [
                        "Two-layer OR bridge creates cross-shadow coupling with strength α_leak = 1/√6",
                        "The √6 normalisation: 6 = 12 bridge ops / 2 (per-pair Möbius double-cover). The 12 counts bridge pairs, the bulk's 24 space directions halved, not b3/2; the earlier tie to b3 = 24 is withdrawn",
                        "Phase accumulation over path length L: δφ = α_leak × (L / λ_dB)",
                        "For atom interferometry: L ≈ 1 m, λ_dB ≈ 10⁻⁹ m (cold atoms)",
                        "δφ ≈ 0.408 × 10⁹ = %s rad, many full turns" % _t.sci(_t.phase(1.0, 1e-9), 1),
                        "Only a difference between the interferometer arms is measurable, and the model does not give one"
                    ],
                    "method": "cross_shadow_interference",
                    "parentFormulas": ["dark-force-leakage-prediction", "abstract-framework-overview"]
                },
                eml_tree_str=(
                    "ops.mul(eml_vec('alpha_leak'), ops.div(eml_vec('L'), eml_vec('lambda_dB')))"
                ),
                eml_description=(
                    "Cross-shadow phase shift: alpha_leak times L divided by de Broglie wavelength."
                ),
                terms={
                    r"\delta\varphi": "Cross-shadow phase shift (radians)",
                    r"\alpha_{\text{leak}}": "Leakage coupling strength = 1/√6 ≈ 0.408",
                    "L": "Propagation path length",
                    r"\lambda_{\text{dB}}": "de Broglie wavelength of probe particle",
                }, 
            arithma=_arithma_div(_arithma_num(1.0), _arithma_num(_math.sqrt(6.0))), eml=_eml_scalar(1.0 / _math.sqrt(6.0)), value=1.0 / _math.sqrt(6.0), triple_rel=1e-9),
            Formula(
                id="vacuum-noise-excess",
                label="(8.4)",
                latex=r"P_{\text{noise}} = \frac{1}{144} e^{-12} \, P_{\text{thermal}}",
                plain_text="P_noise = (1/144) × exp(-12) × P_thermal ≈ 4.27 × 10⁻⁸ × P_thermal",
                category="PREDICTED",
                references=['joyce2000'],
                description=(
                    "Dark sector vacuum noise excess from two-layer OR bridge leakage. "
                    "The bridge probability P_leak = (1/144) × e⁻¹² ≈ 4.27 × 10⁻⁸ sets the "
                    "fractional noise power above thermal background. Detectable in "
                    "next-generation cavity QED experiments and superconducting qubit systems "
                    "operating at millikelvin temperatures where thermal noise is minimized."
                ),
                inputParams=["topology.elder_kads", "predictions.vacuum_noise_fraction"],
                outputParams=["predictions.vacuum_noise_fraction"],
                input_params=["topology.elder_kads", "predictions.vacuum_noise_fraction"],
                output_params=["predictions.vacuum_noise_fraction"],
                derivation={
                    "steps": [
                        "Two-layer OR bridge leaks vacuum fluctuations across shadows",
                        "Leakage probability: P_leak = (1/144) × e⁻¹² ≈ 4.27 × 10⁻⁸",
                        _t.normalisation_note() + "; the factor 12 counts the bridge pairs, not b3/2",
                        "Noise power excess: P_noise = P_leak * P_thermal",
                        "At T ≈ 10 mK: P_thermal ≈ kT × bandwidth, P_noise/P_thermal ≈ 4.27 × 10⁻⁸",
                        "Sensitivity threshold: SQUID amplifiers reach ~10^{-9} noise fraction"
                    ],
                    "method": "bridge_vacuum_noise_leakage",
                    "parentFormulas": ["dark-force-leakage-prediction", "abstract-framework-overview"]
                },
                eml_tree_str=(
                    "ops.mul(ops.mul(ops.div(eml_scalar(1.0), eml_scalar(144.0)), ops.exp(ops.neg(eml_scalar(12.0)))), eml_vec('P_thermal'))"
                ),
                eml_description=(
                    "Vacuum noise excess: (1/144)*exp(-12)*P_thermal, bridge leakage times thermal noise power."
                ),
                terms={
                    r"P_{\text{noise}}": "Excess vacuum noise power from dark sector leakage",
                    r"P_{\text{thermal}}": "Thermal noise power at detector temperature",
                    "1/144": "Normalisation chosen in the model",
                    "e^{-12}": "Bridge suppression from 12 Möbius operators",
                }, 
            arithma=_arithma_mul(_arithma_div(_arithma_num(1.0), _arithma_num(144.0)), _arithma_num(_math.exp(-12.0))), eml=_eml_mul(_eml_inv(_eml_scalar(144.0)), _eml_exp(_eml_neg(_eml_scalar(12.0)))), value=(1.0 / 144.0) * _math.exp(-12.0), triple_rel=1e-9),
            Formula(
                id="gw-polarization-anomaly",
                label="(8.5)",
                latex=r"\frac{\delta h}{h} \sim T_\omega^2 = \frac{1}{6}",
                plain_text="δh / h ≈ T_ω² = 1/6 ≈ 0.167",
                category="PREDICTED",
                references=['joyce2000'],
                description=(
                    "Gravitational wave polarization anomaly from G2 torsion coupling. "
                    "The bare torsion parameter T_omega = 1/sqrt(6) gives T_omega^2 = 1/6, "
                    "but the observable polarization anomaly is suppressed by the compactification "
                    "volume factor: delta_h/h ~ T_omega^2 * (l_Pl/R_compact)^2 ~ 10^{-30}, "
                    "far below current LIGO sensitivity (|kappa| < 0.1). This becomes a "
                    "far-future prediction for post-LISA gravitational wave astronomy."
                ),
                inputParams=["topology.elder_kads", "predictions.gw_torsion_anomaly"],
                outputParams=["predictions.gw_torsion_anomaly"],
                input_params=["topology.elder_kads", "predictions.gw_torsion_anomaly"],
                output_params=["predictions.gw_torsion_anomaly"],
                derivation={
                    "steps": [
                        "G2 torsion class introduces torsion parameter T_omega = 1/sqrt(6)",
                        "The √6 normalisation: 6 = 12 / 2 with 12 the bridge-pair count (the bulk's space directions halved), not b3/2; the earlier tie to b3 = 24 is withdrawn",
                        "Torsion couples to gravitational wave polarization tensor",
                        "Leading correction to polarization amplitude: delta_h/h ~ T_omega^2",
                        "T_omega^2 = 1/6, but observable effect suppressed by (l_Pl/R_compact)^2 ~ 10^{-30}",
                        "Observable as anomalous plus-cross polarization ratio in GW detectors",
                        "LISA sensitivity: insufficient; requires far-future detectors beyond current plans"
                    ],
                    "method": "torsion_gw_polarization_coupling",
                    "parentFormulas": ["dark-force-leakage-prediction", "abstract-framework-overview"]
                },
                eml_tree_str=(
                    "ops.pow(eml_vec('T_omega'), eml_scalar(2.0))"
                ),
                eml_description=(
                    "GW polarization anomaly: T_omega^2 = 1/6 torsion quadratic correction."
                ),
                terms={
                    r"\delta h": "Anomalous polarization amplitude shift",
                    "h": "Gravitational wave strain amplitude",
                    r"T_\omega": "G₂ torsion parameter = 1/√6 ≈ 0.408",
                    "1/6": "Quadratic torsion correction to polarization",
                }, 
            arithma=_arithma_div(_arithma_num(1.0), _arithma_num(6.0)), eml=_eml_div(_eml_scalar(1.0), _eml_scalar(6.0)), value=1.0 / 6.0),
            # ── Topic 12: Experimental Detection & Falsifiability ─────────
            Formula(
                id="admx-falsification-criterion-v23",
                label="(8.6)",
                latex=(
                    r"g_{a\gamma\gamma} = \frac{|C|\,\alpha}{2\pi f_a} < 10^{-12}\,\text{GeV}^{-1}"
                    r" \Rightarrow f_a > |C| \times 1.2 \times 10^{9}\,\text{GeV}"
                ),
                plain_text=(
                    "If g_{a gamma gamma} = |C| alpha/(2 pi f_a) < 10⁻¹² GeV⁻¹ "
                    "then f_a > |C| × 1.2 × 10⁹ GeV"
                ),
                category="PREDICTED",
                references=['pdg2024'],
                description=(
                    "ADMX Phase III/IV exclusion window for the QCD axion at 5-7 microeV. An upper "
                    "limit of 10^{-12} GeV^{-1} on the axion-photon coupling bounds the decay constant "
                    "by f_a > |C| * 1.2e9 GeV, with C an order-one model factor. The mass window itself "
                    "corresponds to f_a ~ 10^{12} GeV for a QCD axion. This build's axion mass "
                    "(axion.m_a) is not in the window, so the search does not yet test it."
                ),
                inputParams=["topology.elder_kads", "constants.k_gimel"],
                outputParams=[],
                input_params=["topology.elder_kads", "constants.k_gimel"],
                output_params=[],
                derivation={
                    "steps": [
                        "Axion-photon coupling: g_{a gamma gamma} = |C| alpha/(2 pi f_a), C an order-one model factor",
                        "ADMX Phase III/IV targets 5-7 microeV with sensitivity g < 10^{-12} GeV^{-1}",
                        "Solving for f_a at that coupling: f_a > |C| * %.1e GeV" % _t.axion_fa_floor(),
                        "QCD axion mass relation: m_a = 5.7 microeV * (10^{12} GeV / f_a), so the window is f_a ~ 10^{12} GeV",
                        "The model's f_a is an estimate set by the G2 volume: " + _t.volume_open()
                    ],
                    "method": "axion_exclusion_criterion",
                    "parentFormulas": []
                },
                eml_tree_str=(
                    "ops.div(eml_vec('alpha'), ops.mul(ops.mul(eml_scalar(2.0), eml_pi()), eml_vec('f_a')))"
                ),
                eml_description=(
                    "ADMX axion-photon coupling: alpha/(2*pi*f_a); exclusion below 1e-12 GeV^-1 constrains f_a."
                ),
                terms={
                    r"g_{a\gamma\gamma}": "Axion-photon coupling constant (GeV^{-1})",
                    r"m_a": "Axion mass (5-7 microeV is the ADMX window, not a value of this model)",
                    r"f_a": "Axion decay constant (GeV)",
                    r"10^{-12}": "ADMX Phase III/IV sensitivity threshold",
                }, 
            arithma=_arithma_num(1.0e-12), eml=_eml_scalar(1.0e-12), value=1.0e-12),
            Formula(
                id="cmb-s4-sterile-test-v23",
                label="(8.7)",
                latex=(
                    r"\Delta N_{\text{eff}} < 0.06"
                    r" \Rightarrow \text{sterile sector constrained}"
                ),
                plain_text=(
                    "ΔN_eff < 0.06 implies sterile neutrino sector constrained"
                ),
                category="PREDICTED",
                references=['planck2018'],
                description=(
                    "CMB-S4 sensitivity to the sterile neutrino sector, sigma(N_eff) ~ 0.03. "
                    + _t.neff_note() + "."
                ),
                inputParams=["geometry.alpha_leak", "topology.mephorash_chi"],
                outputParams=[],
                input_params=["geometry.alpha_leak", "topology.mephorash_chi"],
                output_params=[],
                derivation={
                    "steps": [
                        "Mirror neutrinos at T'/T = 0.57 (calibrated to the Planck dark-matter abundance)",
                        "Mirror neutrino contribution: Delta N_eff = 3 * (T'/T)^4 = %.2f" % _t.delta_neff(),
                        "CMB-S4 target sensitivity: sigma(N_eff) ~ 0.03",
                        "If Delta N_eff < 0.06 at >2 sigma, mirror sector is constrained",
                        "That bound requires T'/T < %.2f, or mirror neutrinos that are not thermalised" % _t.ratio_for(0.06)
                    ],
                    "method": "cmb_s4_neff_exclusion",
                    "parentFormulas": []
                },
                eml_tree_str=(
                    "ops.mul(eml_scalar(3.0), ops.pow(eml_vec('T_prime_over_T'), eml_scalar(4.0)))"
                ),
                eml_description=(
                    "CMB-S4 sterile test: Delta_N_eff = 3*(T'/T)^4 from mirror neutrino dark radiation."
                ),
                terms={
                    r"\Delta N_{\text{eff}}": "Effective number of extra neutrino species beyond SM",
                    "0.06": "Critical threshold below which mirror sector is constrained",
                    r"\text{sterile sector}": "PM mirror neutrino contribution to dark radiation",
                }, 
            arithma=_arithma_num(0.06), eml=_eml_scalar(0.06), value=0.06, triple_rel=1e-9),
            Formula(
                id="desi-w0-validation-v23",
                label="(8.8)",
                latex=(
                    r"w_0 = -\frac{23}{24} \approx -0.958"
                    r" \text{ (registered value, fixed at } b_3 = 24)"
                ),
                plain_text=(
                    "w₀ = -23/24 ≈ -0.958 (registered value, fixed at "
                    + _t.seed_note() + ")"
                ),
                category="PREDICTED",
                references=['desi-2024', 'planck2018'],
                description=(
                    "Registered dark-energy value, fixed at " + _t.seed_note() + ". The formula "
                    "w_0 = -1 + 1/b_3 was proposed via the Maximum Entropy Principle and has no "
                    "derivation. " + _t.w0_note() + " Dark energy is OPEN (CG.11). Exclusion of w_0 in "
                    "[-0.99, -0.92] at 3 sigma was registered as falsifying the value."
                ),
                inputParams=["topology.elder_kads"],
                outputParams=["cosmology.w0_derived"],
                input_params=["topology.elder_kads"],
                output_params=["cosmology.w0_derived"],
                derivation={
                    "steps": _t.registered_w0_steps(),
                    "method": "desi_bao_w0_validation",
                    "parentFormulas": ["predictions-summary-count"]
                },
                eml_tree_str=(
                    "ops.add(ops.neg(eml_scalar(1.0)), ops.div(eml_scalar(1.0), b3_leaf()))"
                ),
                eml_description=(
                    "Registered DESI w0 value: -1 + 1/24 = -23/24; the formula has no derivation."
                ),
                terms={
                    r"w_0": "Dark energy equation of state parameter at z=0",
                    r"-\frac{23}{24}": "Value fixed at " + _t.seed_note(),
                    r"b_3": "Third Betti number (%d on the live seed; the value here is fixed at 24)" % _t.live_b3(),
                }, 
            arithma=_arithma_add(_arithma_num(-1.0), _arithma_div(_arithma_num(1.0), _arithma_num(24.0))), eml=_eml_add(_eml_neg(_eml_scalar(1.0)), _eml_inv(_b3_leaf())), value=-23.0 / 24.0),
        ]

    def get_output_param_definitions(self) -> List:
        """Return parameter definitions for predictions aggregator outputs."""
        return [
            Parameter(
                path="predictions.summary",
                name="Predictions Summary",
                units="dict",
                status="DERIVED",
                description=(
                    "Aggregated summary dictionary of all falsifiable predictions across "
                    "simulation sectors (gauge unification, proton decay, neutrino mixing, "
                    "cosmology, topology). Each entry maps to its registry value or None if "
                    "the source simulation has not yet been executed."
                ),
                no_experimental_value=True,
                eml_description="EML: eml_scalar(0.0) — structured dict aggregate; numeric EML representation not applicable (returns full predictions summary dict)",
            ),
            Parameter(
                path="predictions.falsifiable_count",
                name="Falsifiable Prediction Count",
                units="count",
                status="DERIVED",
                description=(
                    "Total number of falsifiable predictions with non-None values aggregated "
                    "from all sectors. Computed as the count of registry-resolved predictions."
                ),
                no_experimental_value=True,
                # EML WITHHELD: a count of sector predictions that resolved to a non-None
                # value. A tally over a collection has no scalar tension form; the former
                # string named a bare N that is in no registry.
            ),
            # ── TwoLayerOR Experimental Signatures (Topic 11) ──────────────
            Parameter(
                path="predictions.cross_shadow_phase_shift",
                name="Cross-Shadow Phase Shift Coupling",
                units="dimensionless",
                status="PREDICTED",
                description=(
                    "Leakage coupling strength α_leak = 1/√6 ≈ 0.408 of the two-layer OR bridge, a "
                    "model input. The phase shift is δφ = α_leak × L / λ_dB; the model gives no "
                    "difference between interferometer arms, so it is not yet testable."
                ),
                derivation_formula="cross-shadow-phase-shift",
                no_experimental_value=True,
                eml_description="EML: ops.inv(ops.sqrt(eml_scalar(6.0))) — cross-shadow leakage coupling alpha_leak = 1/sqrt(6) ≈ 0.408 (two-layer OR bridge coupling strength)",
            ),
            Parameter(
                path="predictions.vacuum_noise_fraction",
                name="Vacuum Noise Excess Fraction",
                units="dimensionless",
                status="PREDICTED",
                description=(
                    "Fractional vacuum noise excess from dark sector bridge leakage: "
                    "P_noise/P_thermal = (1/144) × e⁻¹² ≈ 4.27 × 10⁻⁸. Detectable in "
                    "millikelvin cavity QED experiments and SQUID amplifier systems "
                    "where thermal noise is minimized."
                ),
                derivation_formula="vacuum-noise-excess",
                no_experimental_value=True,
                eml_description="EML: ops.mul(ops.div(eml_scalar(1.0), eml_scalar(144.0)), ops.exp(ops.neg(eml_scalar(12.0)))) — vacuum noise fraction = (1/144)*exp(-12) ≈ 4.27e-8",
            ),
            Parameter(
                path="predictions.gw_torsion_anomaly",
                name="GW Polarization Torsion Anomaly",
                units="dimensionless",
                status="PREDICTED",
                description=(
                    "Gravitational wave polarization anomaly from G2 torsion coupling: "
                    "bare value T_omega^2 = 1/6, but observable effect suppressed by "
                    "compactification volume to delta_h/h ~ 10^{-30}. Far below current "
                    "LIGO sensitivity; far-future prediction."
                ),
                derivation_formula="gw-polarization-anomaly",
                no_experimental_value=True,
                eml_description="EML: ops.pow(ops.inv(ops.sqrt(eml_scalar(6.0))), eml_scalar(2.0)) — GW torsion anomaly = T_omega^2 = (1/sqrt(6))^2 = 1/6 ≈ 0.167",
            ),
        ]

    # ── SSOT Protocol Methods ──────────────────────────────────────────

    def get_certificates(self) -> list:
        """Certificates computed from the last run; FAIL where not evaluated."""
        values = [v for sector in (self._summary or {}).values()
                  for v in sector.values()]
        by_2030 = _t.tests_by(2030)
        rows = [
            ("cert-predictions-falsifiable",
             "Every entry names a quantity an experiment can measure. Missing: "
             + "; ".join(_t.NOT_YET_TESTABLE),
             "len(NOT_YET_TESTABLE) == 0", not _t.NOT_YET_TESTABLE),
            ("cert-predictions-self-consistent",
             "The modules give one neutrino mass ordering (found: %s)"
             % (", ".join(map(str, self._orderings())) or "not evaluated"),
             "orderings_agree", _t.orderings_agree(self._orderings())),
            ("cert-predictions-sourced",
             "Every summary entry was read from its source simulation "
             "(%d of %d)" % (sum(v is not None for v in values), len(values)),
             "all(v is not None)", bool(values) and None not in values),
            ("CERT_PREDICTIONS_FALSIFIABLE",
             "At least 5 predictions are testable by 2030: "
             + ", ".join(by_2030),
             "testable_by_2030_count >= 5", len(by_2030) >= 5),
        ]
        return [{"id": id_, "assertion": text, "condition": condition,
                 "tolerance": 0, "status": "PASS" if passed else "FAIL",
                 "wolfram_query": "N/A", "wolfram_result": "N/A"}
                for id_, text, condition, passed in rows]

    def get_references(self) -> list:
        """Return bibliographic references for the predictions aggregation."""
        return [
            {
                "id": "pdg2024",
                "authors": "Particle Data Group (Navas, S. et al.)",
                "title": "Review of Particle Physics",
                "year": 2024,
                "journal": "Phys. Rev. D",
                "volume": "110",
                "pages": "030001",
                "doi": "10.1103/PhysRevD.110.030001",
                "url": "https://pdg.lbl.gov/",
                "type": "review",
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
                "type": "journal",
            },
            {
                "id": "superk2020",
                "authors": "Super-Kamiokande Collaboration (Takenaka, A. et al.)",
                "title": "Search for proton decay via p -> e+ pi0 and p -> mu+ pi0 with an enlarged fiducial volume in Super-Kamiokande I-IV",
                "year": 2020,
                "journal": "Phys. Rev. D",
                "volume": "102",
                "pages": "112011",
                "doi": "10.1103/PhysRevD.102.112011",
                "arxiv": "2010.16098",
                "url": "https://doi.org/10.1103/PhysRevD.102.112011",
                "type": "journal",
            },
            {
                "id": "desi-2024",
                "authors": "DESI Collaboration",
                "title": "DESI 2024 VI: Cosmological constraints from BAO measurements",
                "year": "2024",
                "doi": "10.48550/arXiv.2404.03002",
                "type": "journal",
            },
            {
                "id": "joyce2000",
                "authors": "Joyce, D.D.",
                "title": "Compact Manifolds with Special Holonomy",
                "year": 2000,
                "publisher": "Oxford University Press",
                "doi": "10.1093/oso/9780198506010.001.0001",
                "url": "https://doi.org/10.1093/oso/9780198506010.001.0001",
                "type": "monograph",
            },
        ]

    def get_learning_materials(self) -> list:
        """Return educational resources for understanding the prediction framework."""
        return [
            {
                "topic": "Falsifiable Predictions in Physics",
                "url": "https://en.wikipedia.org/wiki/Falsifiability",
                "relevance": "All PM predictions must be experimentally testable",
                "validation_hint": "Each prediction must specify a measurable quantity and tolerance",
            },
            {
                "topic": "Proton Decay Experiments",
                "url": "https://en.wikipedia.org/wiki/Proton_decay",
                "relevance": "The proton lifetime is a model estimate (proton_decay.tau_p_years), testable at Hyper-K",
                "validation_hint": "Current bound: τ_p > 2.4 × 10³⁴ years (Super-Kamiokande)",
            },
            {
                "topic": "Dark Energy Equation of State",
                "url": "https://en.wikipedia.org/wiki/Equation_of_state_(cosmology)",
                "relevance": "The dark-energy value has no derivation. " + _t.w0_note() + " Dark energy is OPEN",
                "validation_hint": "DESI BAO measurements constrain w_0 and w_a",
            },
            {
                "topic": "Neutrino Mixing Angles",
                "url": "https://en.wikipedia.org/wiki/Neutrino_oscillation",
                "relevance": "The mixing angles are fitted; flavour is OPEN until a chiral sector exists",
                "validation_hint": "Compare theta_12 prediction against solar neutrino data",
            },
        ]

    def validate_self(self) -> dict:
        """Run internal consistency checks on predictions aggregator."""
        checks = []

        # Checks 1-2: the typed leakage normalisation and phase, recomputed
        for name, passed, message in (
            ("leakage_probability",
             _math.isclose(_t.leak_probability(), 4.27e-8, rel_tol=1e-2),
             "P_leak = exp(-12)/144 = %.3e" % _t.leak_probability()),
            ("generation_count", _t.generation_route()["n_gen"] == 3,
             "n_gen = %s on this path; observed 3"
             % _t.generation_route()["n_gen"]),
        ):
            checks.append({
                "name": name,
                "passed": passed,
                "confidence_interval": {"lower": 1.0, "upper": 1.0, "sigma": 0.0},
                "log_level": "INFO" if passed else "WARNING",
                "message": message,
            })

        # Check 3: Aggregator has summary formula
        formulas = self.get_formulas()
        checks.append({
            "name": "has_summary_formula",
            "passed": len(formulas) >= 1,
            "confidence_interval": {"lower": 1, "upper": 1, "sigma": 0.0},
            "log_level": "INFO",
            "message": f"Aggregator defines {len(formulas)} summary formula(s)",
        })

        # Check 4: Aggregator defines 5 parameters (summary + count + 3 TwoLayerOR predictions)
        params = self.get_output_param_definitions()
        checks.append({
            "name": "aggregator_summary_params",
            "passed": len(params) == 5,
            "confidence_interval": {"lower": 5, "upper": 5, "sigma": 0.0},
            "log_level": "INFO",
            "message": f"Aggregator defines {len(params)} parameter(s) (expected 5: summary + count + 3 TwoLayerOR predictions)",
        })

        all_passed = all(c["passed"] for c in checks)
        return {"passed": all_passed, "checks": checks}

    def get_gate_checks(self) -> list:
        """Gate results computed from the live path and the last run."""
        import datetime
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
        tau = (self._summary or {}).get("proton_decay", {}).get("tau_p_years")
        found = "not evaluated" if tau is None else "%.2e yr" % tau
        rows = (
            ("G23", "Proton stability floor: tau_p (%s) above the Super-K "
             "bound %.1e yr" % (found, _t.SUPER_K_BOUND),
             tau is not None and tau > _t.SUPER_K_BOUND),
            ("G48", "w0 equation of state: comparison with DESI recorded. "
             + _t.w0_against_desi(), bool(_t.w0_against_desi())),
            ("G17", "Generation count: " + _render("{n_gen_route}", "plain")
             + "; observed 3", _t.generation_route()["n_gen"] == 3),
        )
        return [{"gate_id": gate, "simulation_id": self.metadata.id,
                 "assertion": text, "result": result, "timestamp": ts}
                for gate, text, result in rows]


def main():
    """Run the simulation standalone for testing."""
    import io
    import sys

    # Ensure UTF-8 output encoding
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    from metaphysica.simulations.base import PMRegistry

    # Create registry with sample data
    registry = PMRegistry()

    # Add sample predictions
    registry.set_param("gauge.M_GUT", 2.12e16, "gauge_unification_v24_2", "DERIVED")
    registry.set_param("gauge.ALPHA_GUT_INV", 42.7, "gauge_unification_v24_2", "DERIVED")
    registry.set_param("proton_decay.tau_p_years", 3.9e34, "proton_decay_v24_2", "PREDICTED")
    registry.set_param("neutrino.theta_12_pred", 33.34, "neutrino_mixing_v24_2", "PREDICTED")
    registry.set_param("cosmology.w_eff", _t.w0_published(), "multi_sector_v24_2", "PREDICTED")
    registry.set_param("topology.n_gen", 3, "g2_geometry_v24_2", "GEOMETRIC")

    # Create and run simulation
    sim = PredictionsAggregatorV16()

    print("=" * 70)
    print(f" {sim.metadata.title}")
    print("=" * 70)
    print()

    results = sim.execute(registry, verbose=True)

    print("\n" + "=" * 70)
    print(" PREDICTIONS SUMMARY")
    print("=" * 70)
    print(f"Falsifiable predictions: {results['predictions.falsifiable_count']}")
    print()


if __name__ == "__main__":
    main()
