"""
Dark Energy Thawing Evolution v22.0 - DESI 2025 "Thawing" Alignment
=====================================================================

Licensed under the MIT License. See LICENSE file for details.

States w_0 and w_a (CPL parametrization) for the DESI 2025 "thawing dark
energy" comparison. w_0 is assumed. w_a is FITTED: the factor 4 = dim(Psi)
in it was chosen after the fact to match at the retired b3 = 24.

v22 BREATHING AGGREGATION (an assumption):
------------------------------------------
The b₃ associative 3-cycles are paired off, b₃//2 pairs:
- Per-pair: ρ_i = |T_normal_i - R_⊥_i T_mirror_i|
- Aggregated: ρ_breath = (1/(b₃//2)) ∑_{i=1}^{b₃//2} ρ_i
- If the pairs fluctuate independently, σ_eff = σ_single/√(b₃//2)
The aggregation does not change w₀.

WITHDRAWN, KEPT ON THE BOOKS -- "12 pairs, from b₃ = 24/2 = 12": that count
was an artefact of the retired seed_24 branch. Where b₃ is odd, as on the
adopted seed, b₃//2 is a floor and one 3-cycle is left UNPAIRED.

CONNECTION TO CONSCIOUSNESS I/O:
- Each pair represents one consciousness I/O channel
- b₃//2 channels provide redundancy for robust experience

THE TWO FORMULAS
----------------
    w₀ = -1 + 1/b₃ = -(b₃-1)/b₃, with b₃ READ from the path in force (ANSATZ)

    wₐ = -(1/√b₃) × dim(Ψ),  dim(Ψ) = 4     (FITTED)

    The factor 4 was chosen after the fact to match at the retired b₃ = 24.
    It has no derivation. The result lies outside the module's own thawing
    band [-3/b₃, -1/b₃], so it fails the published definition of thawing.

EXPERIMENTAL COMPARISON (DESI 2025 Thawing)
-------------------------------------------
    Both deviations are COMPUTED against the registry anchors in
    get_certificates / get_gate_checks; no sigma is asserted here, because
    every one of them moved when the seed moved. The wₐ tension in
    particular is recorded there, not softened.

    Agreement of wₐ with DESI is the agreement of a fitted number. It is not a
    prediction.

WITHDRAWN: "the thawing is torsional leakage as the manifold relaxes under
Ricci flow". A metric of holonomy G₂ is Ricci-flat, so Ricci flow leaves it
unchanged, and its 3-form is torsion-free. The path-dependent wording is in
`dark_energy_thawing_text.py`.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.

Dedicated To:
    My Wife: Elizabeth May Watts
    Our Messiah: Jesus Of Nazareth
"""

import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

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
from metaphysica.simulations.core.triple_helpers import closed_form
from metaphysica.simulations.PM.cosmology import (
    dark_energy_thawing_text as det_text,
)


# Chosen after the fact to match w_a at the retired b3 = 24. No derivation.
DIM_PSI = 4


def thawing_band(w0: float) -> Tuple[float, float]:
    """Caldwell-Linder thawing limits (min, max) on wa for this w0."""
    one_plus_w0 = 1.0 + w0
    return -3.0 * one_plus_w0, -one_plus_w0


def field_mass_over_h0(z_thaw: float, omega_m: float) -> float:
    """m_phi/H0 = 3 E(z_thaw), from the onset condition 3H = m_phi."""
    return 3.0 * float(np.sqrt(
        omega_m * (1.0 + z_thaw) ** 3 + (1.0 - omega_m)))


def path_b3() -> int:
    """b3 of the seed path in force."""
    from metaphysica.simulations.PM.geometry.b3_path import (
        resolve_path, seed_values,
    )
    return int(seed_values(resolve_path())[0])


def thawing_w0(b3: Optional[int] = None) -> float:
    """w0 = -1 + 1/b3, b3 from the path in force unless given.

    An ASSUMPTION of the model (ANSATZ): the 1/b3 correction is posited, not
    derived from a stress-energy calculation.
    """
    return -1.0 + 1.0 / (path_b3() if b3 is None else b3)


def retired_seed_w0() -> Tuple[float, str]:
    """(value, fraction) of w0 on the retired seed_24, kept as a recorded cost."""
    from metaphysica.simulations.PM.geometry.b3_path import seed_values
    n = int(seed_values("seed_24")[0])
    return thawing_w0(n), "-%d/%d" % (n - 1, n)


def nonlinear_wa(wa: float, b3: int) -> float:
    """wa (1 + eps_NL/(4 pi)), eps_NL = C(4,2)/b3; the coupling is assumed."""
    return wa * (1.0 + 6.0 / b3 / (4.0 * float(np.pi)))


def _heading(content: str, level: int = 3) -> ContentBlock:
    return ContentBlock(type="heading", content=content, level=level)


def _paragraph(content: str) -> ContentBlock:
    return ContentBlock(type="paragraph", content=content)


def _formula(formula_id: str, label: str,
             content: Optional[str] = None) -> ContentBlock:
    return ContentBlock(type="formula", content=content,
                        formula_id=formula_id, label=label)


@dataclass
class ThawingSignature:
    """Data class for thawing dark energy signature."""
    w0: float           # Present-day equation of state
    wa: float           # Evolution parameter (CPL)
    z_thaw: float       # Characteristic thawing redshift
    sigma_w0: float     # Deviation from DESI w0 in sigma
    sigma_wa: float     # Deviation from DESI wa in sigma


class DarkEnergyEvolution(SimulationBase):
    """
    Dark energy thawing evolution from G2 geometry.

    CPL parametrization w(z) = w0 + wa * z/(1+z). w0 is assumed and wa is
    FITTED (dim(Psi) = 4 was chosen after the fact). The picture uses:
    1. G2 topology (b3 associative 3-cycles, read from the path in force)
    2. An assumed torsional leakage coefficient

    No relaxation of the G2 manifold is established (see the module text).
    """

    def __init__(self, z_max: float = 10.0, n_points: int = 200):
        """
        Initialize dark energy thawing simulation.

        Args:
            z_max: Maximum redshift for evolution calculation
            n_points: Number of points for w(z) computation
        """
        self.z_max = z_max
        self.n_points = n_points

        # Computed values (set during run)
        self._omega_m = None
        self.w0_derived = None
        self.wa_derived = None
        self.z_thaw = None
        self.w_z_array = None
        self.z_array = None
        self.torsional_leakage = None

    # -------------------------------------------------------------------------
    # SimulationBase Interface - Metadata
    # -------------------------------------------------------------------------

    @property
    def metadata(self) -> SimulationMetadata:
        """Return simulation metadata."""
        return SimulationMetadata(
            id="dark_energy_thawing_v16_2",
            version="22.0",
            domain="cosmology",
            title="Dark Energy Thawing from G2 Geometry with Breathing Aggregation",
            description=(
                f"CPL parameters w0 (assumed) and wa (FITTED) against the DESI "
                f"2025 dark energy fits, with breathing aggregation over "
                f"b₃//2 = {path_b3() // 2} pairs. b₃ = {path_b3()} is read from "
                f"the path in force. No Ricci flow relaxation is established."
            ),
            section_id="5",
            subsection_id="5.6"
        )

    @property
    def required_inputs(self) -> List[str]:
        """Return required input parameter paths."""
        return [
            "topology.elder_kads",       # Number of associative 3-cycles
            "topology.mephorash_chi",  # Effective Euler characteristic (144)
            "desi.w0",           # DESI measurement for validation
            "desi.wa",           # DESI evolution parameter for validation
        ]

    @property
    def output_params(self) -> List[str]:
        """Return output parameter paths."""
        return [
            "cosmology.w0_thawing",           # Assumed w0
            "cosmology.wa_thawing",           # Fitted wa (chosen factor dim(Psi))
            "cosmology.z_thaw",               # Characteristic thawing redshift
            "cosmology.torsional_leakage",    # Leakage coefficient
            "cosmology.w0_desi_sigma",        # Sigma deviation from DESI w0
            "cosmology.wa_desi_sigma",        # Sigma deviation from DESI wa
            "cosmology.thawing_validated",    # Overall validation status
            "cosmology.wa_thawing_band_min",  # Caldwell-Linder -3/b3
            "cosmology.wa_thawing_band_max",  # Caldwell-Linder -1/b3
            "cosmology.wa_in_thawing_band",   # does wa satisfy the definition?
            "cosmology.m_phi_over_H0",        # field mass implied by z_thaw
        ]

    @property
    def output_formulas(self) -> List[str]:
        """Return formula IDs this simulation provides."""
        return [
            "thawing-w0-derivation",
            "thawing-wa-derivation",
            "cpl-parametrization",
            "torsional-leakage-formula",
            "ricci-thawing-mechanism",
            "breathing-variance-reduction-pairs-faces",
            "4face-w0-prediction",
            "wa-nonlinear-correction",
        ]

    # -------------------------------------------------------------------------
    # Core Computation
    # -------------------------------------------------------------------------

    def run(self, registry: PMRegistry) -> Dict[str, Any]:
        """
        Execute the dark energy thawing computation.

        - w0 = -1 + 1/b3 (assumed)
        - wa = -(1/sqrt(b3)) * dim(Psi) (FITTED; dim(Psi) = 4 was chosen)

        Validates against DESI 2025 constraints.
        """
        # Validate inputs
        self.validate_inputs(registry)

        # Get inputs
        b3 = registry.get_param("topology.elder_kads")
        chi_eff = registry.get_param("topology.mephorash_chi")
        w0_desi = registry.get_param("desi.w0")
        wa_desi = registry.get_param("desi.wa")

        # Step 1: assumed w0 = -1 + 1/b3
        self.w0_derived = self.calculate_w_params_w0(b3)

        # Step 2: fitted wa
        self.wa_derived = self.calculate_w_params_wa(b3)

        # Step 3: Calculate torsional leakage coefficient
        self.torsional_leakage = self.calculate_torsional_leakage(b3, chi_eff)

        # Step 4: Determine characteristic thawing redshift
        self.z_thaw = self._calculate_thawing_redshift(b3)

        # Step 5: Compute w(z) evolution
        self.z_array = np.linspace(0, self.z_max, self.n_points)
        self.w_z_array = np.array([self.get_w_z(z) for z in self.z_array])

        # Step 6: Validate against DESI 2025.
        #
        # The uncertainties are READ FROM THE DATASOURCE ROW, not hardcoded.
        # They used to be literals 0.063 and 0.32, which match neither the
        # DR2 headline row (desi.w0 = -0.752 +/- 0.057, desi.wa = -0.86 +/-
        # 0.23) nor the framework-adopted thawing row (desi.w0_thawing =
        # -0.957 +/- 0.067, desi.wa_thawing = -0.99 +/- 0.33). They were
        # invented, and they set the published sigma of two predictions.
        # The registry mean is checked (it must exist and be positive); the
        # score uses the error on the side of the prediction (VD-21).
        self._desi_uncertainty(registry, "desi.w0")
        self._desi_uncertainty(registry, "desi.wa")
        w0_desi_unc = self._desi_uncertainty_toward("w0", self.w0_derived)
        wa_desi_unc = self._desi_uncertainty_toward("wa", self.wa_derived)

        sigma_w0 = self._compute_sigma_deviation(
            self.w0_derived, w0_desi, w0_desi_unc
        )
        sigma_wa = self._compute_sigma_deviation(
            self.wa_derived, wa_desi, wa_desi_unc
        )

        # Keep the anchors actually used, so the parameter definitions and
        # get_thawing_signature() report the same comparison run() scored
        # rather than each re-deciding which DESI row to compare against.
        self._desi_anchors = {
            "w0": (w0_desi, w0_desi_unc),
            "wa": (wa_desi, wa_desi_unc),
        }

        # ------------------------------------------------------------------
        # THE THAWING DEFINITION IS ITSELF A CONSTRAINT, AND IT BINDS.
        #
        # Caldwell & Linder (2005), astro-ph/0505494: thawing models satisfy
        # (1 + w) <= w' <= 3(1 + w). In CPL, w' = -wa at a = 1. With the
        # assumed w0, 1 + w0 = 1/b3, so the band is wa in [-3/b3, -1/b3].
        #
        # The registered wa = -(1/sqrt(b3)) * dim(Psi) is FITTED and lies
        # OUTSIDE that band, so it does not satisfy the definition of
        # thawing. The unscaled -1/sqrt(b3) is outside too, and wa = 0 fails
        # the other limit. Reported, not repaired: moving wa into the band is
        # a physics ruling and takes it further from the DESI DR2 headline.
        # ------------------------------------------------------------------
        # z_thaw = sqrt(b3) is a statement about the field mass: a scalar
        # frozen by Hubble friction starts to roll when 3 H(z_thaw) = m_phi,
        # so m_phi/H0 = 3 E(z_thaw). It was close to b3 only on the retired
        # b3 = 24; run() returns the live value. A modulus (TeV scale) would
        # start rolling near z ~ 1e22, so this is a quintessence mass.
        # ------------------------------------------------------------------
        self._omega_m = registry.get("geometry.Omega_matter")
        m_phi_over_h0 = field_mass_over_h0(self.z_thaw, self._omega_m)

        wa_band_min, wa_band_max = thawing_band(self.w0_derived)
        wa_in_band = wa_band_min <= self.wa_derived <= wa_band_max

        # Overall validation: both must be within 3 sigma
        validated = (abs(sigma_w0) < 3.0) and (abs(sigma_wa) < 3.0)

        return {
            "cosmology.w0_thawing": self.w0_derived,
            "cosmology.wa_thawing": self.wa_derived,
            "cosmology.z_thaw": self.z_thaw,
            "cosmology.torsional_leakage": self.torsional_leakage,
            "cosmology.w0_desi_sigma": sigma_w0,
            "cosmology.wa_desi_sigma": sigma_wa,
            "cosmology.thawing_validated": validated,
            "cosmology.wa_thawing_band_min": wa_band_min,
            "cosmology.wa_thawing_band_max": wa_band_max,
            "cosmology.wa_in_thawing_band": 1.0 if wa_in_band else 0.0,
            "cosmology.m_phi_over_H0": m_phi_over_h0,
        }


    def run_eml(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """
        EML Math computation path.

        This simulation produces cosmology outputs. The EML Math representation
        for this module is in the section text via <EML>...</EML> blocks in
        get_section_content(). The computed parameter values are identical
        between Normal Math and EML Math modes.
        """
        return self.run(registry)

    @staticmethod
    def _desi_uncertainty(registry: PMRegistry, path: str) -> float:
        """Return the 1-sigma uncertainty on a DESI datasource row.

        SSOT: the uncertainty must come from the row it belongs to. There is
        no fallback literal here on purpose -- an absent uncertainty is a
        broken datasource and must fail loudly rather than be replaced by an
        invented number.
        """
        entry = registry.get_entry(path)
        if entry is None:
            raise KeyError(f"Parameter '{path}' not found in registry")
        unc = entry.uncertainty
        if unc is None:
            unc = entry.experimental_uncertainty
        if unc is None or float(unc) <= 0.0:
            raise ValueError(
                f"'{path}' carries no usable 1-sigma uncertainty; refusing to "
                f"substitute a literal."
            )
        return float(unc)

    @staticmethod
    def _desi_uncertainty_toward(key: str, predicted: float) -> float:
        """DESI error on the side of the central value the prediction lies on."""
        from metaphysica.simulations.data.experimental_data_loader import get_loader
        unc = get_loader().get_desi(key).uncertainty_toward(float(predicted))
        if float(unc) <= 0.0:
            raise ValueError(f"DESI {key}: no usable 1-sigma uncertainty")
        return float(unc)

    def calculate_w_params_w0(self, b3: int) -> float:
        """
        v22: Calculate w0 from static b3-cycle pressure with b3//2-pair aggregation.

        The equation of state at z=0 is determined by the topological
        pressure contribution from the b3 associative 3-cycles:

            w0 = -1 + 1/b3 = -(b3-1)/b3

        v22 BREATHING AGGREGATION:
        --------------------------
        Dimensional structure: T¹ ×_fiber (⊕_{i=1}^{b3//2} B_i^{2,0})
        Metric: ds² = -dt² + ∑_{i=1}^{b3//2} (dy_{1i}² + dy_{2i}²)
        Per-pair energy: ρ_i = |T_normal_i - R_⊥_i T_mirror_i|
        Aggregated: ρ_breath = (1/(b3//2)) ∑_{i=1}^{b3//2} ρ_i

        WHY b3//2 PAIRS:
        - the b3 associative 3-cycles pair normal ↔ mirror
        - Aggregation reduces variance: σ_eff = σ_single/√(b3//2)
        - Consciousness: b3//2 I/O channels for robust experience
        - RECORDED: on the adopted seed b3 is ODD, so the floor leaves one
          3-cycle unpaired. The old text read "12 pairs from 24/2"; that is
          withdrawn, and no exact halving is claimed in its place.

        The aggregation affects VARIANCE, not the w0 VALUE.
        The w0 formula remains: w0 = -1 + 1/b3 (from topology).

        Args:
            b3: Number of associative 3-cycles (read from the adopted seed by
                run(); passing a literal here is an explicit off-path probe)

        Returns:
            w0 equation of state parameter
        """
        return thawing_w0(b3)

    def calculate_w_params_wa(self, b3: int) -> float:
        """
        FITTED wa = -(1/sqrt(b3)) * dim(Psi), with dim(Psi) = 4.

        The factor 4 was chosen after the fact to match at the retired
        b3 = 24. It has no derivation. The picture offered for it (a linear
        3-form rate -1/sqrt(b3), scaled by the dimension of the 4-form Psi)
        is an assumption, so the value is a fit and not a prediction. It lies
        outside the thawing band [-3/b3, -1/b3].

        Args:
            b3: Number of associative 3-cycles (read from the adopted seed)

        Returns:
            wa evolution parameter
        """
        wa_linear = -1.0 / np.sqrt(b3)
        return wa_linear * DIM_PSI

    def get_w_z(self, z: float) -> float:
        """
        Get equation of state w(z) at redshift z.

        Uses the CPL (Chevallier-Polarski-Linder) parametrization:

            w(z) = w0 + wa * z/(1+z)

        This is the standard parametrization adopted by DESI for
        dark energy equation of state evolution.

        At z=0: w = w0
        At z->infinity: w = w0 + wa

        For any run of this module:
        - z=0: w = w0 (present-day)
        - z=1: w = w0 + wa/2
        - z=infinity: w = w0 + wa

        Args:
            z: Redshift

        Returns:
            Equation of state w(z)
        """
        if self.w0_derived is None or self.wa_derived is None:
            raise ValueError("Must call run() before get_w_z()")

        # CPL parametrization
        w_z = self.w0_derived + self.wa_derived * z / (1.0 + z)

        return w_z

    def calculate_torsional_leakage(self, b3: int, chi_eff: int) -> float:
        """
        Calculate torsional leakage coefficient from G2 3-form.

        An assumed coupling between G2 torsion and cosmic expansion,
        proposed in v15.2. A holonomy-G2 metric has no torsion to leak.

        The leakage coefficient is:

            epsilon_T = (b3 / chi_eff) * (1 - 1/sqrt(b3))

        Both b3 and chi_eff are read from the registry; the numeric value of
        epsilon_T therefore moves with the seed and is not quoted here. The
        worked example that used to sit here assumed b3 = 24 on the retired
        seed_24 branch.

        NOTE, RULED (D-015, 2026-10-01): chi_eff_route = k3_reading,
        chi_eff = 48 n (144 at n = 3). The ruling adopts that reading; it
        is not a derivation of this ratio. This module consumes whatever
        the registry holds.

        Args:
            b3: Number of associative 3-cycles
            chi_eff: Effective Euler characteristic

        Returns:
            Torsional leakage coefficient epsilon_T
        """
        value = det_text.leakage(b3, chi_eff)
        if value is None:
            raise ValueError("chi_eff = 0: the leakage ratio is undefined")
        return value

    def _calculate_thawing_redshift(self, b3: int) -> float:
        """
        Calculate characteristic thawing redshift z_thaw.

        This is the redshift at which the thawing dynamics become
        significant (where w(z) deviates notably from w0).

        z_thaw ~ 1/|wa| = sqrt(b3), with b3 from the adopted seed

        Args:
            b3: Number of associative 3-cycles

        Returns:
            Characteristic thawing redshift
        """
        # Thawing redshift scales with sqrt(b3)
        z_thaw = np.sqrt(b3)

        return z_thaw

    def conformal_time_mapping(self, t: float, H0: float = 70.0) -> float:
        """
        Map coordinate time to conformal time.

        v16.2: Added to address Ricci-Time coordinate mismatch.
        Experimental papers (DESI, Planck) often use conformal time η
        or redshift z. This mapping ensures consistency.

        The conformal time is defined by:
            dλ/dt = H(t)

        For a flat ΛCDM universe:
            λ = ∫ H(t) dt

        Args:
            t: Coordinate time (Gyr)
            H0: Hubble constant (km/s/Mpc, default 70)

        Returns:
            Conformal time λ
        """
        # Convert H0 to 1/Gyr: H0 = 70 km/s/Mpc ≈ 0.0716 Gyr^-1
        H0_per_Gyr = H0 / 978.0  # km/s/Mpc to Gyr^-1 conversion

        # For flat ΛCDM with Omega_m ~ 0.3, Omega_Lambda ~ 0.7:
        # λ ≈ H0 * t * sqrt(1 + Omega_Lambda * (exp(3*H0*t) - 1))
        # Simplified to leading order:
        conformal_time = H0_per_Gyr * t

        return conformal_time

    def get_w_at_conformal_time(self, lambda_conf: float, H0: float = 70.0) -> float:
        """
        Get equation of state at a given conformal time.

        v16.2: Uses conformal time mapping for consistency with
        observational coordinates.

        Args:
            lambda_conf: Conformal time
            H0: Hubble constant (km/s/Mpc)

        Returns:
            Equation of state w(λ)
        """
        # Invert conformal time to get redshift
        # For flat ΛCDM: z ≈ exp(H0 * λ) - 1 (approximate)
        H0_per_Gyr = H0 / 978.0
        z = np.exp(H0_per_Gyr * lambda_conf) - 1.0
        z = max(0.0, z)  # Ensure non-negative

        return self.get_w_z(z)

    def _compute_sigma_deviation(
        self,
        theory_value: float,
        experimental_value: float,
        experimental_uncertainty: float
    ) -> float:
        """
        Compute sigma deviation between theory and experiment.

        Args:
            theory_value: Predicted value from G2 geometry
            experimental_value: DESI 2025 measurement
            experimental_uncertainty: DESI 1-sigma uncertainty

        Returns:
            Number of sigma between theory and experiment
        """
        if experimental_uncertainty == 0:
            return float('inf')

        sigma = (theory_value - experimental_value) / experimental_uncertainty

        return sigma

    def get_thawing_signature(self) -> ThawingSignature:
        """
        Get complete thawing signature data.

        Returns:
            ThawingSignature dataclass with all key parameters
        """
        if self.w0_derived is None:
            raise ValueError("Must call run() first")

        # Compare against the SAME anchor run() scored. This used to hardcode
        # the desi.w0_thawing row (-0.957 +/- 0.067, -0.99 +/- 0.33), so the
        # signature reported a different sigma than the published parameter.
        # established.py records that the thawing anchor's attribution is
        # UNVERIFIED and that "the primary scoring anchor is desi.w0".
        anchors = getattr(self, "_desi_anchors", None)
        if not anchors:
            raise ValueError("Must call run() first")
        w0_desi, w0_desi_unc = anchors["w0"]
        wa_desi, wa_desi_unc = anchors["wa"]
        sigma_w0 = self._compute_sigma_deviation(self.w0_derived, w0_desi, w0_desi_unc)
        sigma_wa = self._compute_sigma_deviation(self.wa_derived, wa_desi, wa_desi_unc)

        return ThawingSignature(
            w0=self.w0_derived,
            wa=self.wa_derived,
            z_thaw=self.z_thaw,
            sigma_w0=sigma_w0,
            sigma_wa=sigma_wa
        )

    # -------------------------------------------------------------------------
    # Section Content
    # -------------------------------------------------------------------------

    def get_section_content(self) -> Optional[SectionContent]:
        """Return section content for the paper.

        Every number is read from the path in force, and the wording that
        depends on the path comes from `dark_energy_thawing_text`.
        """
        w0, wa = self._current_w0(), self._current_wa()
        return SectionContent(
            section_id="5",
            subsection_id="5.6",
            title="Dark Energy Thawing: an Assumed w₀ and a Fitted w\u2090",
            abstract=(
                "We state CPL dark energy parameters (w₀, w\u2090) and compare them "
                "with DESI 2025. The equation of state w₀ = -1 + 1/b₃ = "
                f"{w0:.3f} is assumed from the b₃ cycle count. w\u2090 = "
                f"(-1/\u221ab₃) \u00d7 dim(\u03a8) = {wa:.3f} is FITTED: the factor "
                "dim(\u03a8) = 4 was chosen after the fact. It is not a prediction, "
                "and it fails the published definition of thawing. "
                + det_text.published_note()
            ),
            content_blocks=(self._w0_blocks(w0) + self._wa_blocks(w0, wa)
                            + self._leakage_blocks() + self._face_blocks(wa)),
            formula_refs=list(self.output_formulas),
            param_refs=[
                "cosmology.w0_thawing",
                "cosmology.wa_thawing",
                "cosmology.z_thaw",
                "cosmology.torsional_leakage",
            ]
        )

    @staticmethod
    def _w0_blocks(w0: float) -> List[ContentBlock]:
        b3 = path_b3()
        return [
            _heading("The Thawing Mechanism"),
            _paragraph(
                "DESI 2025 fits prefer a dark energy that changes with time, "
                "with w₀ > -1 and w\u2090 < 0. In a thawing model the field is held "
                "at w = -1 early, by Hubble friction, and w rises above -1 "
                "late. This section states two numbers for that picture and "
                "tests them against its definition."),
            _paragraph(det_text.no_relaxation()),
            _heading("The assumed w₀"),
            _paragraph(
                "The present-day equation of state is set by assumption from "
                f"the b₃ = {b3} associative 3-cycles:"),
            _formula(
                "thawing-w0-derivation", "(5.12)",
                rf"w_0 = -1 + \frac{{1}}{{b_3}} = -1 + \frac{{1}}{{{b3}}} \approx {w0:.4f}"),
            _paragraph(det_text.cycles_note()),
            _paragraph(det_text.published_note()),
        ]

    @staticmethod
    def _wa_blocks(w0: float, wa: float) -> List[ContentBlock]:
        b3 = path_b3()
        low, high = thawing_band(w0)
        return [
            _heading("The fitted w\u2090"),
            _paragraph(
                "w\u2090 is FITTED. A linear rate -1/\u221ab₃ is multiplied by "
                "dim(\u03a8) = 4. That factor was chosen after the fact to match "
                "at the retired b₃ = 24; it has no derivation:"),
            _formula(
                "thawing-wa-derivation", "(5.13)",
                rf"w_a = -\frac{{1}}{{\sqrt{{b_3}}}} \times \dim(\Psi) = -\frac{{1}}{{\sqrt{{{b3}}}}} \times 4 \approx {wa:.3f}"),
            _paragraph(
                "A negative w\u2090 with w₀ > -1 has the 'thawing' sign. The "
                "sign is not enough: thawing requires w\u2090 in [-3/b₃, -1/b₃] = "
                f"[{low:.4f}, {high:.4f}], and the fitted {wa:.4f} lies "
                "outside it. This check fails."),
            _heading("CPL Evolution and DESI Comparison"),
            _paragraph(
                "The full redshift evolution follows the CPL parametrization:"),
            _formula("cpl-parametrization", "(5.14)",
                     r"w(z) = w_0 + w_a \frac{z}{1+z}"),
            _paragraph(
                f"With these values {det_text.early_limit(w0, wa)}. A thawing "
                "field stays above -1 at all times, so the pair does not "
                "describe one."),
            _paragraph(det_text.comparison(w0, wa)),
        ]

    @staticmethod
    def _leakage_blocks() -> List[ContentBlock]:
        return [
            _heading("Torsional Leakage from v15.2 Heritage"),
            _paragraph(
                "PM v15.2 proposed a coupling between G₂ torsion and cosmic "
                "expansion, with this coefficient:"),
            _formula(
                "torsional-leakage-formula", "(5.15)",
                r"\epsilon_T = \frac{b_3}{\chi_{eff}} \left(1 - \frac{1}{\sqrt{b_3}}\right) "
                + det_text.leakage_tex()),
            _paragraph(det_text.leakage_note()),
        ]

    @staticmethod
    def _face_blocks(wa: float) -> List[ContentBlock]:
        b3 = path_b3()
        pairs = b3 // 2
        return [
            _heading("Four-Face Interpretation of Breathing Dark Energy", 2),
            _paragraph(det_text.identity_status()),
            _paragraph(
                f"The code pairs the cycles off: {det_text.halving()}. If each "
                "pair had 4 face channels and all channels fluctuated "
                "independently, averaging would reduce the spread by "
                f"\u221a({pairs} \u00d7 4) = {(4 * pairs) ** 0.5:.1f}. The pairing and "
                "the independence are assumptions, and neither changes w₀."),
            _formula("breathing-variance-reduction-pairs-faces", "(DE.4F1)"),
            _paragraph(
                "The face warping potential was given a full amplitude on the "
                "visible face and a suppression \u03b1_sample \u2248 0.57 on the other "
                "three. That 0.57 is an ANSATZ and is not the model's "
                "\u03b1_leak = 1/\u221a6."),
            _heading("Non-Linear Correction to w\u2090"),
            _paragraph(
                "The C(4,2) = 6 pairwise face couplings, divided by the b₃ = "
                f"{b3} cycle count, give \u03b5_NL = 6/{b3} = {6.0 / b3:.4f}. With "
                "an assumed coupling 1/(4\u03c0) this changes w\u2090 from "
                f"{wa:.4f} to {nonlinear_wa(wa, b3):.4f}. It starts from a fitted "
                "number, so it is not evidence for anything."),
            _formula("wa-nonlinear-correction", "(DE.4F3)"),
        ]

    # -------------------------------------------------------------------------
    # Formulas
    # -------------------------------------------------------------------------

    def get_formulas(self) -> List[Formula]:
        """Return list of formulas this simulation provides.

        Topological numbers are READ from the adopted seed, never typed.
        """
        b3 = path_b3()
        chi_eff_total = det_text.chi_eff()
        epsilon_t = det_text.live_leakage()
        n_pairs = b3 // 2
        w0_val = -1.0 + 1.0 / b3
        w0_frac = "-%d/%d" % (b3 - 1, b3)
        wa_val = -4.0 / b3 ** 0.5
        w1_val = w0_val + wa_val / 2
        winf_val = w0_val + wa_val
        eps_nl = 6.0 / b3
        wa_nl = nonlinear_wa(wa_val, b3)
        return [
            Formula(
                id="thawing-w0-derivation",
                value=float(w0_val),
                **closed_form(('add', -1, ('div', 1, 'b3'))),
                label="(5.12)",
                latex=rf"w_0 = -1 + \frac{{1}}{{b_3}} = -1 + \frac{{1}}{{{b3}}} \approx {w0_val:.4f}",
                plain_text=f"w0 = -1 + 1/b3 = -1 + 1/{b3} ~ {w0_val:.4f}",
                category="ANSATZ",
                description=(
                    f"Dark energy equation of state from the cycle count b3 = {b3}. "
                    f"ASSUMPTION: the 1/b3 correction is posited, not derived."
                ),
                inputParams=["topology.elder_kads"],
                outputParams=["cosmology.w0_thawing"],
                input_params=["topology.elder_kads"],
                output_params=["cosmology.w0_thawing"],
                derivation={
                    "steps": [
                        {
                            "description": "Assumed form of the G2 3-form stress-energy contribution",
                            "formula": r"T_{\mu\nu}^{(3)} \propto \Phi_{\mu\alpha\beta}\Phi_\nu^{\;\alpha\beta}"
                        },
                        {
                            "description": "Assumed scaling with the b3 associative 3-cycles",
                            "formula": r"\rho_{3\text{-form}} \propto b_3 / V_{G_2}"
                        },
                        {
                            "description": "Pressure from topological contribution",
                            "formula": r"p / \rho = -1 + \Delta w"
                        },
                        {
                            "description": "Correction term, posited as the inverse cycle count",
                            "formula": rf"\Delta w = 1/b_3 = 1/{b3}"
                        },
                        {
                            "description": "Final result",
                            "formula": rf"w_0 = -1 + 1/{b3} = {w0_val:.6f}"
                        }
                    ],
                    "references": [
                        "Joyce (2000) - G2 manifolds and 3-forms",
                        "PM Section 2.2 - G2 topology constraints"
                    ]
                },
                terms={
                    "w0": "Present-day equation of state",
                    "b3": f"Third Betti number ({b3} on this path; {det_text.construction_in_force()})",
                    "Phi": "G2 associative 3-form"
                },
                eml_latex=r"\mathrm{ops.add}(\mathrm{ops.neg}(\mathrm{eml\_scalar}(1)),\, \mathrm{ops.inv}(b_3))",
                eml_tree_str="ops.add(ops.neg(eml_scalar(1.0)), ops.inv(b3_leaf()))",
                eml_description="EML: w0 = ops.add(ops.neg(1), ops.inv(b3)) — dark energy equation of state from b3 topology",
            ),
            Formula(
                id="thawing-wa-derivation",
                value=float(-4.0 / (b3 ** 0.5)),
                **closed_form(('neg', ('mul', ('div', 1, ('sqrt', 'b3')), 4))),
                label="(5.13)",
                latex=rf"w_a = -\frac{{1}}{{\sqrt{{b_3}}}} \times \dim(\Psi) = -\frac{{1}}{{\sqrt{{{b3}}}}} \times 4 \approx {-4.0 / (b3 ** 0.5):.4f}",
                plain_text=f"wa = -1/sqrt(b3) × dim(Ψ) = -1/sqrt({b3}) × 4 ~ {-4.0 / (b3 ** 0.5):.4f}",
                category="FITTED",
                description=(
                    "FITTED dark energy evolution parameter. The factor dim(Ψ) = 4 was "
                    "chosen after the fact to match at the retired b3 = 24; it has no "
                    "derivation. Not a prediction."
                ),
                inputParams=["topology.elder_kads"],
                outputParams=["cosmology.wa_thawing"],
                input_params=["topology.elder_kads"],
                output_params=["cosmology.wa_thawing"],
                derivation={
                    "steps": [
                        {
                            "description": "Step 1: assumed linear rate tied to the associative 3-form Φ",
                            "formula": rf"w_{{a,\text{{linear}}}} = -\frac{{1}}{{\sqrt{{{b3}}}}} \approx {-1.0 / b3 ** 0.5:.3f}"
                        },
                        {
                            "description": "Step 2: Co-associative 4-form Ψ = *Φ has dimension 4",
                            "formula": r"\dim(\Psi) = 4"
                        },
                        {
                            "description": "Step 3: multiply by dim(Ψ) = 4, the chosen factor (an assumption)",
                            "formula": r"w_{a,\text{projected}} = w_{a,\text{linear}} \times \dim(\Psi)"
                        },
                        {
                            "description": "Fitted value",
                            "formula": rf"w_a = {-1.0 / b3 ** 0.5:.3f} \times 4 = {-4.0 / b3 ** 0.5:.3f}"
                        }
                    ],
                    "references": [
                        "PM Appendix O - dimensional projection (dim(Ψ) = 4 is chosen)",
                        "Joyce (2000) - G2 3-form and 4-form structures"
                    ]
                },
                terms={
                    "wa": "CPL evolution parameter (FITTED)",
                    "wa_linear": f"Assumed linear rate ({-1.0 / (b3 ** 0.5):.3f})",
                    "b3": f"Third Betti number ({b3}, read from the path in force)",
                    "Φ": "Associative 3-form on G2",
                    "Ψ": "Co-associative 4-form, Ψ = *Φ"
                },
                eml_latex=r"\mathrm{ops.neg}(\mathrm{ops.mul}(\mathrm{ops.inv}(\mathrm{ops.sqrt}(b_3)),\, \mathrm{eml\_scalar}(4)))",
                eml_tree_str="ops.neg(ops.mul(ops.inv(ops.sqrt(b3_leaf())), eml_scalar(4.0)))",
                eml_description="EML: w_a = ops.neg(ops.mul(ops.inv(ops.sqrt(b3)), 4)), 4 = dim(Psi) chosen (FITTED)",
            ),
            Formula(
                id="cpl-parametrization",
                label="(5.14)",
                latex=r"w(z) = w_0 + w_a \frac{z}{1+z}",
                plain_text="w(z) = w0 + wa * z/(1+z)",
                category="DERIVED",
                description="Chevallier-Polarski-Linder parametrization for dark energy evolution",
                inputParams=["cosmology.w0_thawing", "cosmology.wa_thawing"],
                outputParams=[],
                input_params=["cosmology.w0_thawing", "cosmology.wa_thawing"],
                output_params=[],
                derivation={
                    "steps": [
                        {
                            "description": "At z=0 (today)",
                            "formula": rf"w(0) = w_0 = {w0_val:.3f}"
                        },
                        {
                            "description": f"At z=1 (with fitted wa = {wa_val:.3f})",
                            "formula": rf"w(1) = w_0 + w_a/2 = {w1_val:.3f}"
                        },
                        {
                            "description": "At z -> infinity",
                            "formula": rf"w(\infty) = w_0 + w_a = {winf_val:.3f}"
                        },
                        {
                            "description": f"Not a thawing history: {det_text.early_limit(w0_val, wa_val)}",
                            "formula": rf"\text{{Past: }} w \approx {winf_val:.2f}, \text{{ Today: }} w \approx {w0_val:.2f}"
                        }
                    ],
                    "references": [
                        "Chevallier-Polarski (2001)",
                        "Linder (2003) - Extending the CPL parametrization"
                    ]
                },
                terms={
                    "w(z)": "Equation of state at redshift z",
                    "z": "Cosmological redshift",
                    "w0": f"Present-day value ({w0_val:.3f})",
                    "wa": f"Evolution parameter ({wa_val:.3f}, FITTED)"
                },
                eml_latex=r"\mathrm{ops.add}(w_0,\, \mathrm{ops.mul}(w_a,\, \mathrm{ops.div}(z,\, \mathrm{ops.add}(\mathrm{eml\_scalar}(1), z))))",
                eml_tree_str="ops.add(w0, ops.mul(wa, ops.div(z, ops.add(eml_scalar(1.0), z))))",
                eml_description="EML: CPL redshift evolution as nested ops tree",
            ),
            Formula(
                id="torsional-leakage-formula",
                **({} if epsilon_t is None else dict(
                    value=epsilon_t,
                    **closed_form(
                        ('mul', ('div', 'b3', 'chi_eff'),
                         ('sub', 1, ('div', 1, ('sqrt', 'b3')))),
                        {'chi_eff': float(chi_eff_total)}))),
                label="(5.15)",
                latex=r"\epsilon_T = \frac{b_3}{\chi_{eff}} \left(1 - \frac{1}{\sqrt{b_3}}\right)",
                plain_text="epsilon_T = (b3/chi_eff) * (1 - 1/sqrt(b3))",
                category="DERIVED",
                description="Torsional leakage coefficient: an assumed ratio, not a rate",
                inputParams=["topology.elder_kads", "topology.mephorash_chi"],
                outputParams=["cosmology.torsional_leakage"],
                input_params=["topology.elder_kads", "topology.mephorash_chi"],
                output_params=["cosmology.torsional_leakage"],
                derivation={
                    "steps": det_text.leakage_steps(),
                    "references": [
                        "PM v15.2 - Torsional coupling identification",
                        "PM Section 5.6 - the coefficient is assumed"
                    ]
                },
                terms={
                    "epsilon_T": f"Torsional leakage coefficient ({det_text.leakage_value(epsilon_t)})",
                    "b3": f"Third Betti number ({b3}, read from the path in force)",
                    "chi_eff": f"Effective index ({chi_eff_total}; ruled K3 reading chi_eff = 48 n, D-015)"
                },
                eml_latex=r"\mathrm{ops.mul}(\mathrm{ops.div}(\mathrm{eml\_scalar}(b_3), \chi_{\mathrm{eff}}),\, \mathrm{ops.sub}(\mathrm{eml\_scalar}(1),\, \mathrm{ops.inv}(\mathrm{ops.sqrt}(b_3))))",
                eml_tree_str="ops.mul(ops.div(b3_leaf(), chi_eff), ops.sub(eml_scalar(1.0), ops.inv(ops.sqrt(b3_leaf()))))",
                eml_description="EML: epsilon_T = ops.mul(ops.div(b3, chi_eff), ops.sub(1, ops.inv(ops.sqrt(b3)))) — torsional leakage coefficient",
            ),
            Formula(
                id="ricci-thawing-mechanism",
                label="(5.16)",
                latex=r"\frac{d\Phi}{dt} = -\tau_\Phi \Phi \quad (\text{assumed})",
                plain_text="dPhi/dt = -tau_Phi * Phi (assumed)",
                category="ANSATZ",
                description=(
                    "ASSUMPTION: a decay law for the G2 3-form. It does not "
                    "follow from Ricci flow. A holonomy-G2 metric has Ric = 0, "
                    "so dg/dt = -2 Ric(g) = 0 and the 3-form does not change."
                ),
                inputParams=["topology.elder_kads"],
                outputParams=[],
                input_params=["topology.elder_kads"],
                output_params=[],
                derivation={
                    "steps": [
                        {
                            "description": "Hamilton's Ricci flow",
                            "formula": r"\frac{\partial g_{mn}}{\partial t} = -2 R_{mn}"
                        },
                        {
                            "description": "A metric of holonomy G2 is Ricci-flat, so it is a fixed point",
                            "formula": r"R_{mn} = 0 \implies \frac{\partial g_{mn}}{\partial t} = 0"
                        },
                        {
                            "description": "The decay law is therefore assumed, with an assumed coefficient",
                            "formula": rf"\tau_\Phi = k_\gimel / b_3 \approx {det_text.relaxation_time():.2f}"
                        },
                        {
                            "description": "No relaxation of the manifold is established",
                            "formula": r"\text{Thawing} \neq \text{Ricci flow relaxation}"
                        }
                    ],
                    "references": [
                        "Hamilton (1982) - Ricci flow",
                        "Perelman (2002) - Ricci flow with surgery",
                        "PM Section 5.4 - Ricci flow cosmology"
                    ]
                },
                terms={
                    "g": "G2 metric",
                    "Ric": "Ricci curvature",
                    "Phi": "Associative 3-form",
                    "tau_Phi": "Assumed relaxation coefficient"
                },
                eml_latex=r"\mathrm{ops.mul}(\mathrm{ops.neg}(\tau_\Phi),\, \Phi)",
                eml_tree_str="ops.mul(ops.neg(tau_Phi), Phi)",
                eml_description="EML: assumed decay law dPhi/dt = ops.mul(ops.neg(tau_Phi), Phi)",
            ),
            Formula(
                id="breathing-variance-reduction-pairs-faces",
                # The number checked is the ratio sigma_eff / sigma_single.
                value=1.0 / float(np.sqrt(4 * n_pairs)),
                **closed_form(('div', 1, ('sqrt', ('mul', 'n_pairs', 4))),
                              {'n_pairs': float(n_pairs)}),
                label="(DE.4F1)",
                latex=rf"\sigma_{{\text{{eff}}}} = \frac{{\sigma_{{\text{{single}}}}}}{{\sqrt{{n_{{\text{{pairs}}}} \times n_{{\text{{faces}}}}}}}} = \frac{{\sigma_{{\text{{single}}}}}}{{\sqrt{{{n_pairs} \times 4}}}} = \frac{{\sigma_{{\text{{single}}}}}}{{\sqrt{{{4 * n_pairs}}}}} \approx {1.0 / ((4 * n_pairs) ** 0.5):.3f} \, \sigma_{{\text{{single}}}}",
                plain_text=f"sigma_eff = sigma_single / sqrt(n_pairs x n_faces) = sigma_single / sqrt({n_pairs} x 4) = sigma_single / sqrt({4 * n_pairs})",
                category="DERIVED",
                description=(
                    f"Variance reduction in the breathing dark energy picture. "
                    f"The estimate uses {4 * n_pairs} flux channels, ASSUMED independent: {n_pairs} "
                    f"cycle pairs x 4 faces. {det_text.halving()}. The spread "
                    f"falls by sqrt({4 * n_pairs}) ~ {(4 * n_pairs) ** 0.5:.1f}x; "
                    f"w0 = {w0_frac} does not change. {det_text.identity_status()}"
                ),
                inputParams=["topology.elder_kads", "topology.mephorash_chi"],
                outputParams=[],
                input_params=["topology.elder_kads", "topology.mephorash_chi"],
                output_params=[],
                derivation={
                    "steps": [
                        {"description": f"Pair the associative 3-cycles (assumed): {det_text.halving()}",
                         "formula": rf"n_{{\text{{pairs}}}} = \left\lfloor \frac{{b_3}}{{2}} \right\rfloor = \left\lfloor \frac{{{b3}}}{{2}} \right\rfloor = {n_pairs}"},
                        {"description": det_text.identity_status(),
                         "formula": rf"n_{{\text{{faces}}}} \times 3 = 12 {'=' if b3 == 24 else chr(92) + 'neq'} b_3/2"},
                        {"description": "Each pair is given 4 face channels, assumed independent",
                         "formula": r"n_{\text{faces}} = 4"},
                        {"description": f"Total independent channels = pairs x faces = {4 * n_pairs}",
                         "formula": rf"N_{{\text{{channels}}}} = n_{{\text{{pairs}}}} \times n_{{\text{{faces}}}} = {n_pairs} \times 4 = {4 * n_pairs}"},
                        {"description": f"By the central limit theorem applied to {4 * n_pairs} independent oscillations",
                         "formula": rf"\sigma_{{\text{{eff}}}} = \frac{{\sigma_{{\text{{single}}}}}}{{\sqrt{{{4 * n_pairs}}}}} \approx {1.0 / ((4 * n_pairs) ** 0.5):.3f} \, \sigma_{{\text{{single}}}}"}
                    ],
                    "method": f"Central limit theorem applied to {4 * n_pairs} flux channels assumed independent ({n_pairs} pairs x 4 faces)",
                    "parentFormulas": ["4face-bridge-flux", "v22-distributed-or-reduction"]
                },
                terms={
                    r"\sigma_{\text{eff}}": {"description": f"Effective spread of dark energy breathing after averaging over {4 * n_pairs} channels. The registered value is sigma_eff / sigma_single."},
                    r"\sigma_{\text{single}}": {"description": "Single-channel variance of bridge oscillation"},
                    r"n_{\text{pairs}}": {"description": f"Number of bridge pairs = b3//2 = {n_pairs}"},
                    r"n_{\text{faces}}": {"description": "Number of faces per shadow = 4"},
                    r"n_{\text{gen}}": {"description": f"Number of fermion generations: {det_text.n_gen_note()}. Under the ruled K3 reading (D-015) chi_eff = 48 n restates it; it is not a second derivation."},
                    r"\chi_{\text{eff}}": {"description": f"Effective index = {chi_eff_total} (ruled K3 reading chi_eff = 48 n, D-015; not the Euler characteristic of Y_7, which is 0)"}
                },
                eml_latex=rf"\mathrm{{ops.div}}(\sigma_{{\mathrm{{single}}}},\, \mathrm{{ops.sqrt}}(\mathrm{{ops.mul}}(\mathrm{{eml\_scalar}}({n_pairs}),\, \mathrm{{eml\_scalar}}(4))))",
                eml_tree_str=f"ops.div(sigma_single, ops.sqrt(ops.mul(eml_scalar({float(n_pairs)}), eml_scalar(4.0))))",
                eml_description=f"EML: sigma_eff = ops.div(sigma_single, ops.sqrt(ops.mul(n_pairs, n_faces))) — variance reduction over {4 * n_pairs} independent bridge channels",
            ),
            Formula(
                id="4face-w0-prediction",
                value=float(w0_val),
                **closed_form(('add', -1, ('div', 1, 'b3'))),
                label="(DE.4F2)",
                latex=rf"w_0 = -1 + \frac{{1}}{{b_3}} = -1 + \frac{{1}}{{{b3}}} = -\frac{{{b3 - 1}}}{{{b3}}}",
                plain_text=f"w0 = -1 + 1/b3 = -1 + 1/{b3} = {w0_frac}",
                category="ANSATZ",
                description=(
                    f"ASSUMPTION (w0 = -1 + 1/b3 is posited). "
                    f"Dark energy equation of state from the Tzimtzum fraction: one "
                    f"cycle out of b3 = {b3} is taken to leak vacuum energy "
                    f"through the lightest face modulus. {det_text.per_face()}"
                ),
                input_params=["topology.elder_kads", "geometry.alpha_leak"],
                output_params=["cosmology.w0_derived"],
                derivation={
                    "steps": [
                        det_text.per_face(),
                        "Assume the lightest face modulus T_4 has the smallest stabilization energy",
                        "Assume one cycle on the lightest face tunnels vacuum energy to the 4D sector",
                        f"The fractional leakage 1/b3 = 1/{b3} shifts w from -1 to {w0_frac} = {w0_val:.6f}"
                    ],
                    "method": "Tzimtzum vacuum energy leakage from lightest face modulus in 4-face G2 geometry",
                    "parentFormulas": ["alpha-leak-coupling"]
                },
                terms={
                    r"w_0": {"description": "Dark energy equation of state at z=0; w=-1 is pure cosmological constant"},
                    r"b_3": {"description": f"Third Betti number = {b3} (total associative 3-cycles, read from the path in force)"}
                },
                eml_latex=rf"\mathrm{{ops.div}}(\mathrm{{ops.neg}}(\mathrm{{eml\_scalar}}({b3 - 1})),\, \mathrm{{eml\_scalar}}({b3}))",
                eml_tree_str=f"ops.div(ops.neg(eml_scalar({float(b3 - 1)})), b3_leaf())",
                eml_description=f"EML: w0 = ops.div(ops.neg({b3 - 1}), {b3}) = {w0_frac} from the Tzimtzum fraction",
            ),
            Formula(
                id="wa-nonlinear-correction",
                label="(DE.4F3)",
                latex=r"w_{a,\text{NL}} = w_a \times \left(1 + \alpha_{\text{leak}} \, \varepsilon_{\text{NL}}\right), \quad \varepsilon_{\text{NL}} = \frac{n_{\text{faces}} \, (n_{\text{faces}} - 1)}{2 \, b_3} = \frac{4 \times 3}{2 \times " + str(b3) + r"}",
                plain_text=f"w_a,NL = w_a x (1 + alpha_leak x eps_NL), eps_NL = n_faces*(n_faces-1)/(2*b3) = 4*3/(2*{b3}) = {eps_nl:.4f}",
                category="FITTED",
                description=(
                    "FITTED, because it starts from the fitted w_a and a row is no stronger "
                    "than its weakest input. "
                    "Non-linear correction to w_a from face-face interactions in the 4-face "
                    f"bridge architecture. The leading-order w_a = -1/sqrt(b3) x dim(Psi) = {wa_val:.3f} "
                    "receives a correction from pairwise interactions between the 4 "
                    f"bridge faces (an assumed count; it equals b_2 only where b_2 = 4). The non-linear coupling epsilon_NL = C(4,2)/b3 = 6/{b3} = {eps_nl:.4f} "
                    "captures the combinatorial count of face-face interaction pairs relative to "
                    "the total cycle count. The coupling 1/(4*pi) is assumed; it is not the "
                    "model's alpha_leak = 1/sqrt(6). This is not evidence."
                ),
                inputParams=["topology.elder_kads", "topology.mephorash_chi", "cosmology.wa_thawing"],
                outputParams=[],
                input_params=["topology.elder_kads", "topology.mephorash_chi", "cosmology.wa_thawing"],
                output_params=[],
                derivation={
                    "steps": [
                        {"description": "Leading-order w_a (FITTED; dim(Psi) = 4 was chosen)",
                         "formula": rf"w_a = -\frac{{\dim(\Psi)}}{{\sqrt{{b_3}}}} = -\frac{{4}}{{\sqrt{{{b3}}}}} \approx {wa_val:.3f}"},
                        {"description": "Face-face interactions: C(4,2) = 6 pairwise couplings",
                         "formula": r"\binom{n_{\text{faces}}}{2} = \binom{4}{2} = 6"},
                        {"description": "Non-linear coupling parameter from face interactions relative to total cycles",
                         "formula": rf"\varepsilon_{{\text{{NL}}}} = \frac{{\binom{{n_{{\text{{faces}}}}}}{{2}}}}{{b_3}} = \frac{{6}}{{{b3}}} \approx {eps_nl:.4f}"},
                        {"description": "Assumed coupling (not the model's alpha_leak = 1/sqrt(6))",
                         "formula": r"\alpha_{\text{leak}} = \frac{1}{4\pi} \approx 0.0796"},
                        {"description": "Corrected w_a with non-linear face-face interactions",
                         "formula": rf"w_{{a,\text{{NL}}}} = w_a \left(1 + \alpha_{{\text{{leak}}}} \, \varepsilon_{{\text{{NL}}}}\right) = {wa_nl:.3f}"}
                    ],
                    "method": "Assumed non-linear correction from face-face Kahler interactions in 4-face G2 architecture",
                    "parentFormulas": ["thawing-wa-derivation", "4face-bridge-flux"],
                    "references": [
                        "DESI Collaboration (2024), arXiv:2404.03002",
                        "PM Appendix O: dimensional projection (dim(Psi) = 4 is chosen)"
                    ]
                },
                terms={
                    r"w_{a,\text{NL}}": {"description": "Non-linearly corrected dark energy evolution parameter"},
                    r"w_a": {"description": f"Leading-order evolution parameter = {wa_val:.3f} (FITTED)"},
                    r"\alpha_{\text{leak}}": {"description": "Assumed coupling 1/(4*pi), not the model's alpha_leak = 1/sqrt(6)"},
                    r"\varepsilon_{\text{NL}}": {"description": f"Non-linear face-face interaction parameter = 6/{b3}"},
                    r"n_{\text{faces}}": {"description": "Number of bridge faces = 4 (assumed)"},
                    r"b_3": {"description": f"Third Betti number = {b3}"}
                },
                eml_latex=r"\mathrm{ops.mul}(w_a,\, \mathrm{ops.add}(\mathrm{eml\_scalar}(1),\, \mathrm{ops.mul}(\alpha_{\mathrm{leak}}, \varepsilon_{NL})))",
                eml_tree_str="ops.mul(wa, ops.add(eml_scalar(1.0), ops.mul(alpha_leak, eps_NL)))",
                eml_description="EML: nonlinear wa correction via ops.mul(wa, ops.add(1, ops.mul(alpha_leak, eps)))",
            ),
        ]

    # -------------------------------------------------------------------------
    # Values for definitions/certificates: run() results, else the path's
    # -------------------------------------------------------------------------

    def _current_w0(self) -> float:
        return thawing_w0() if self.w0_derived is None else self.w0_derived

    def _current_wa(self) -> float:
        if self.wa_derived is None:
            return self.calculate_w_params_wa(path_b3())
        return self.wa_derived

    def _current_z_thaw(self) -> float:
        if self.z_thaw is None:
            return float(self._calculate_thawing_redshift(path_b3()))
        return self.z_thaw

    def _current_epsilon_t(self) -> Optional[float]:
        """The leakage run() found, else the path's; None where undefined."""
        if self.torsional_leakage is None:
            return det_text.live_leakage()
        return self.torsional_leakage

    def _band_check_description(
            self, wa: float, band_min: float, band_max: float) -> str:
        """Text of the thawing-band check, from the live values."""
        inside = band_min <= wa <= band_max
        unscaled = wa / DIM_PSI
        row = self._desi_row_wa()
        edge_sigma = abs(band_min - float(row.value)) / float(
            row.uncertainty_toward(band_min))
        now_sigma = abs(wa - float(row.value)) / float(row.uncertainty_toward(wa))
        return (
            f"Whether the FITTED wa = {wa:.6f} lies in [-3/b3, -1/b3] = "
            f"[{band_min:.6f}, {band_max:.6f}]. It "
            f"{'does' if inside else 'does NOT'}. It is {wa / band_max:.2f} times "
            f"the upper limit; the unscaled -1/sqrt(b3) = {unscaled:.6f} is "
            f"{unscaled / band_max:.2f} times it, and wa = 0 fails the other end. "
            f"Recorded, not repaired. From DESI DR2 ({row.value}) the band edge "
            f"-3/b3 is {edge_sigma:.2f} sigma and the fitted wa "
            f"{now_sigma:.2f} sigma, so the choice must not be made to improve "
            f"a number."
        )

    @staticmethod
    def _desi_row_wa():
        from metaphysica.simulations.data.experimental_data_loader import get_loader
        return get_loader().get_desi("wa")

    def _field_mass_description(self, z_thaw: float) -> str:
        """Text for m_phi/H0. The number needs the Omega_m that run() read."""
        if self._omega_m is None:
            value = "computed by run() from geometry.Omega_matter"
        else:
            mass = field_mass_over_h0(z_thaw, self._omega_m)
            value = f"{mass:.2f}, which is {mass / path_b3():.2f} times b3"
        return (
            "Mass of the thawing scalar implied by the module's z_thaw = "
            "sqrt(b3), from the onset condition 3 H(z_thaw) = m_phi: "
            f"m_phi/H0 = 3 E(z_thaw) = {value}. It was close to b3 only on the "
            "retired b3 = 24, so m_phi = b3 H0 is not claimed. A modulus of TeV "
            "mass would start oscillating near z ~ 1e22, so this is a "
            "quintessence mass. Whether this field drives the S8 suppression is "
            "open."
        )

    # -------------------------------------------------------------------------
    # Parameter Definitions
    # -------------------------------------------------------------------------

    def get_output_param_definitions(self) -> List[Parameter]:
        """Return parameter definitions for outputs."""
        w0 = self._current_w0()
        wa = self._current_wa()
        z_thaw = self._current_z_thaw()
        epsilon_T = self._current_epsilon_t()

        # DESI anchors: the ones run() actually scored against, not a second
        # private copy. This block used to hardcode the desi.w0_thawing row
        # (-0.957 +/- 0.067, -0.99 +/- 0.33) while run() scored against
        # desi.w0 / desi.wa, so the published description string and the
        # published experimental_bound described a comparison that had not
        # been made. established.py records the thawing anchor's attribution
        # as UNVERIFIED and names desi.w0 the primary scoring anchor.
        anchors = getattr(self, "_desi_anchors", None)
        if anchors:
            w0_desi, w0_desi_unc = anchors["w0"]
            wa_desi, wa_desi_unc = anchors["wa"]
        else:
            # Definitions requested before run() (documentation paths, and the
            # SSOT compliance suite, which builds definitions against an empty
            # registry). Read the DATASOURCE rows rather than the registry:
            # established.py fills desi.w0 / desi.wa from exactly this loader,
            # so the numbers are the same ones, but they are available without
            # a populated registry. Reading the registry here made
            # get_output_param_definitions() depend on run-order and raise
            # KeyError when called first. Still no literals: an absent
            # datasource row must fail rather than be guessed.
            from metaphysica.simulations.data.experimental_data_loader import (
                get_loader as _get_loader,
            )
            _loader = _get_loader()
            _w0_row = _loader.get_desi("w0")
            _wa_row = _loader.get_desi("wa")
            w0_desi = float(_w0_row.value)
            wa_desi = float(_wa_row.value)
            w0_desi_unc = float(_w0_row.uncertainty_toward(w0))
            wa_desi_unc = float(_wa_row.uncertainty_toward(wa))
            if not (w0_desi_unc > 0.0 and wa_desi_unc > 0.0):
                raise ValueError(
                    "DESI w0/wa datasource rows carry no usable 1-sigma "
                    "uncertainty; refusing to substitute a literal."
                )

        sigma_w0 = (w0 - w0_desi) / w0_desi_unc
        sigma_wa = (wa - wa_desi) / wa_desi_unc
        band_min, band_max = thawing_band(w0)

        return [
            Parameter(
                path="cosmology.w0_thawing",
                name="Dark Energy w0 (Thawing Model)",
                units="dimensionless",
                status="ANSATZ",
                description=(
                    f"ASSUMPTION of the model: w0 = -1 + 1/b3 = {w0:.6f} is "
                    f"posited from the b3-cycle count, not derived. "
                    f"{det_text.published_note()} "
                    f"DESI 2025: w0 = {w0_desi} +/- {w0_desi_unc}. "
                    f"Deviation: {sigma_w0:.2f} sigma."
                ),
                derivation_formula="thawing-w0-derivation",
                experimental_bound=w0_desi,
                bound_type="central_value",
                bound_source="DESI2025",
                uncertainty=w0_desi_unc,
                eml_description=f"EML: ops.add(ops.neg(eml_scalar(1)), ops.inv(b_3)) = {1 - path_b3()}/{path_b3()} ≈ {thawing_w0():.4f}"
            ),
            Parameter(
                path="cosmology.wa_thawing",
                name="Dark Energy wa (Thawing Rate)",
                units="dimensionless",
                status="FITTED",
                description=(
                    f"FITTED: wa = (-1/sqrt(b3)) * dim(Psi) = {wa:.6f}. The factor "
                    f"dim(Psi) = 4 was chosen after the fact to match at the retired "
                    f"b3 = 24; it has no derivation. Not a prediction. It lies outside "
                    f"the thawing band [{band_min:.6f}, {band_max:.6f}]. "
                    f"DESI 2025: wa = {wa_desi} +/- {wa_desi_unc}. "
                    f"Deviation: {abs(sigma_wa):.2f} sigma."
                ),
                derivation_formula="thawing-wa-derivation",
                experimental_bound=wa_desi,
                bound_type="central_value",
                bound_source="DESI2025",
                uncertainty=wa_desi_unc,
                eml_description="EML: ops.neg(ops.mul(ops.inv(ops.sqrt(eml_vec('topology.elder_kads'))), eml_scalar(4.0))) — factor 4 = dim(Psi) chosen (FITTED)"
            ),
            Parameter(
                path="cosmology.z_thaw",
                name="Characteristic Thawing Redshift",
                units="dimensionless",
                status="DERIVED",
                description=(
                    f"Redshift assigned to the start of the evolution: "
                    f"z_thaw = sqrt(b3) = {z_thaw:.2f}, an assumed scaling. "
                    "Beyond it, w(z) approaches w0 + wa, not -1."
                ),
                derivation_formula="cpl-parametrization",
                no_experimental_value=True,
                eml_description="EML: ops.sqrt(eml_vec('topology.elder_kads')) — thawing redshift from sqrt(b3)"
            ),
            Parameter(
                path="cosmology.torsional_leakage",
                name="Torsional Leakage Coefficient",
                units="dimensionless",
                status="DERIVED",
                description=(
                    f"Assumed coefficient (b3/chi_eff)(1 - 1/sqrt(b3)): "
                    f"epsilon_T = {det_text.leakage_value(epsilon_T)}. It is a "
                    "ratio; nothing sets a time scale for it, and a holonomy-G2 "
                    "3-form has no torsion to leak."
                ),
                derivation_formula="torsional-leakage-formula",
                no_experimental_value=True,
                eml_description=(
                    "EML: ops.mul(ops.div(eml_vec('topology.elder_kads'), eml_vec('topology.mephorash_chi')), "
                    "ops.sub(eml_scalar(1.0), ops.inv(ops.sqrt(eml_vec('topology.elder_kads'))))) — "
                    "ε_T = (b₃/χ_eff)(1 − 1/√b₃). χ_eff is taken from topology.mephorash_chi = 144, "
                    "the value calculate_torsional_leakage() is handed and its docstring names. The bare "
                    "name `chi_eff` is not used because it binds to the FormulasRegistry seed = 72 "
                    "(per-shadow). UNRESOLVED: the FormulasRegistry chi_eff usage guide lists "
                    "\"Torsional leakage (b₃/χ_eff in epsilon_T formula)\" under chi_eff_sector = 72, "
                    "which would double ε_T. Needs an author ruling"
                )
            ),
            Parameter(
                path="cosmology.w0_desi_sigma",
                name="w0 DESI Deviation",
                units="sigma",
                status="VALIDATION",
                description=(
                    f"Deviation of the assumed w0 = {w0:.6f} from DESI 2025 "
                    f"(w0 = {w0_desi} +/- {w0_desi_unc}): {abs(sigma_w0):.2f} sigma. "
                    f"The assumed value lies {abs(sigma_w0):.1f} sigma from this row."
                ),
                no_experimental_value=True,
                eml_description=(
                    "EML: ops.div(ops.sub(eml_vec('cosmology.w0_thawing'), eml_vec('desi.w0')), "
                    "eml_scalar(0.057)) — σ-deviation of the assumed w₀ from the DESI DR2 "
                    "w0waCDM headline (desi.w0). The previous text scored against eml_scalar(-0.957)/"
                    "eml_scalar(0.067), i.e. the desi.w0_thawing row, whose attribution established.py "
                    "records as UNVERIFIED and which run() has never used. 0.057 is the 1-sigma on the "
                    "desi.w0 datasource row (arXiv:2503.14738), read from that row, not chosen"
                ),
            ),
            Parameter(
                path="cosmology.wa_desi_sigma",
                name="wa DESI Deviation",
                units="sigma",
                status="VALIDATION",
                description=(
                    f"Deviation of the fitted wa = {wa:.6f} from DESI 2025 "
                    f"(wa = {wa_desi} +/- {wa_desi_unc}): {abs(sigma_wa):.2f} sigma. "
                    f"wa is FITTED, so this measures a fit, not a prediction. "
                    f"Values within 3 sigma indicate consistency with current "
                    f"experimental limits. Close monitoring with future improved "
                    f"precision from DESI Year 3+ data releases is warranted."
                ),
                no_experimental_value=True,
                eml_description=(
                    "EML: ops.div(ops.sub(eml_vec('cosmology.wa_thawing'), eml_vec('desi.wa')), "
                    "eml_scalar(0.23)) — σ-deviation of the fitted wₐ from the DESI DR2 "
                    "w0waCDM headline (desi.wa). The previous text scored against eml_scalar(-0.99)/"
                    "eml_scalar(0.32) — the desi.wa_thawing row, attribution UNVERIFIED, and an "
                    "uncertainty (0.32) that matches no datasource row at all. 0.23 is the 1-sigma on the "
                    "desi.wa datasource row"
                ),
            ),
            Parameter(
                path="cosmology.m_phi_over_H0",
                name="Dark Energy Field Mass in Hubble Units",
                units="H_0",
                status="DERIVED",
                description=self._field_mass_description(z_thaw),
                derivation_formula="thawing-w0-derivation",
                no_experimental_value=True,
                eml_description="EML: ops.mul(eml_scalar(3.0), ops.sqrt(ops.add(ops.mul(eml_vec('geometry.Omega_matter'), ops.pow(ops.add(eml_scalar(1.0), eml_vec('cosmology.z_thaw')), eml_scalar(3.0))), ops.sub(eml_scalar(1.0), eml_vec('geometry.Omega_matter'))))) — m_phi/H0 = 3E(z_thaw), the onset condition 3H = m_phi",
            ),
            Parameter(
                path="cosmology.wa_thawing_band_max",
                name="Thawing Band Upper Limit on wa",
                units="dimensionless",
                status="DERIVED",
                description=(
                    f"Upper limit -1/b3 = {band_max:.6f} on wa from the Caldwell & "
                    "Linder (2005) definition of thawing, (1+w) <= w' <= "
                    "3(1+w), with w' = -wa in CPL at a = 1. It uses the assumed "
                    "w0 = -(b3-1)/b3, so 1 + w0 = 1/b3."
                ),
                derivation_formula="thawing-wa-derivation",
                no_experimental_value=True,
                eml_description="EML: ops.neg(ops.add(eml_scalar(1.0), eml_vec('cosmology.w0_thawing'))) — wa <= -(1+w0) = -1/b3, the Caldwell-Linder thawing lower wedge",
            ),
            Parameter(
                path="cosmology.wa_thawing_band_min",
                name="Thawing Band Lower Limit on wa",
                units="dimensionless",
                status="DERIVED",
                description=(
                    f"Lower limit -3/b3 = {band_min:.6f} on wa from the same "
                    "Caldwell & Linder wedge. Given the assumed w0, thawing needs "
                    f"wa in [{band_min:.6f}, {band_max:.6f}]. The registered wa is "
                    "FITTED and lies outside it."
                ),
                derivation_formula="thawing-wa-derivation",
                no_experimental_value=True,
                eml_description="EML: ops.neg(ops.mul(eml_scalar(3.0), ops.add(eml_scalar(1.0), eml_vec('cosmology.w0_thawing')))) — wa >= -3(1+w0) = -3/b3, the Caldwell-Linder thawing upper wedge",
            ),
            Parameter(
                path="cosmology.wa_in_thawing_band",
                name="wa Satisfies the Thawing Definition",
                units="boolean",
                status="VALIDATION",
                description=self._band_check_description(wa, band_min, band_max),
                no_experimental_value=True,
            ),
            Parameter(
                path="cosmology.thawing_validated",
                name="Thawing Model Validated",
                units="boolean",
                status="VALIDATION",
                description=(
                    "Overall validation status: True if both w0 and wa "
                    "are within 3 sigma of DESI 2025 measurements."
                ),
                no_experimental_value=True,
                eml_description=(
                    "EML: ops.and_(ops.lt(ops.abs(eml_vec('cosmology.w0_desi_sigma')), eml_scalar(3.0)), "
                    "ops.lt(ops.abs(eml_vec('cosmology.wa_desi_sigma')), eml_scalar(3.0))) — "
                    "True iff both w₀ and wₐ deviations are within 3σ of DESI 2025"
                ),
            ),
        ]

    # -------------------------------------------------------------------------
    # Certificates
    # -------------------------------------------------------------------------

    def get_certificates(self) -> List[Dict[str, Any]]:
        """
        Return certificate assertions for dark energy thawing derivation.

        Checks the assumed w0 and the FITTED wa against DESI 2025 within
        3 sigma. A pass for wa is a pass for a fit, not for a prediction.
        """
        w0 = self._current_w0()
        wa = self._current_wa()

        # The thawing row; established.py records its attribution as UNVERIFIED
        w0_desi, w0_unc = det_text.THAWING_ROW["w0"]
        wa_desi, wa_unc = det_text.THAWING_ROW["wa"]
        sigma_w0 = det_text.thawing_sigma("w0", w0)
        sigma_wa = det_text.thawing_sigma("wa", wa)
        dr2_w0 = det_text.dr2("w0", w0)
        dr2_wa = det_text.dr2("wa", wa)
        retired_w0, retired_frac = retired_seed_w0()

        return [
            {
                "id": "CERT_THAWING_W0_DESI",
                "assertion": (
                    f"ASSUMED w0 = -1 + 1/b3 = {w0:.6f} is compared at 3sigma with "
                    f"the thawing row w0 = {w0_desi} +/- {w0_unc}, attribution "
                    f"UNVERIFIED (deviation: {sigma_w0:.2f}sigma). From DESI DR2 "
                    f"w0 = {dr2_w0[0]} it is {dr2_w0[2]:.2f}sigma"
                ),
                "condition": f"abs(({w0:.6f}) - ({w0_desi})) / {w0_unc} < 3.0",
                "tolerance": 3.0,
                "status": "PASS" if sigma_w0 < 3.0 else "FAIL",
                "wolfram_query": f"Abs[({w0:.6f}) - ({w0_desi})] / {w0_unc}",
                "wolfram_result": f"{sigma_w0:.4f}",
                "sector": "cosmology"
            },
            {
                "id": "CERT_THAWING_WA_DESI",
                "assertion": (
                    f"FITTED wa = {wa:.6f} (dim(Psi) = 4 chosen after the fact; "
                    f"not a prediction) is compared at 3sigma with the thawing row "
                    f"wa = {wa_desi} +/- {wa_unc}, attribution UNVERIFIED "
                    f"(deviation: {sigma_wa:.2f}sigma). From DESI DR2 wa = "
                    f"{dr2_wa[0]} it is {dr2_wa[2]:.2f}sigma"
                ),
                "condition": f"abs(({wa:.6f}) - ({wa_desi})) / {wa_unc} < 3.0",
                "tolerance": 3.0,
                "status": "PASS" if sigma_wa < 3.0 else "FAIL",
                "wolfram_query": f"Abs[({wa:.6f}) - ({wa_desi})] / {wa_unc}",
                "wolfram_result": f"{sigma_wa:.4f}",
                "sector": "cosmology"
            },
            {
                "id": "CERT_THAWING_W0_EXACT_TOPOLOGY",
                "assertion": (
                    f"w0 = -1 + 1/b3 = {w0:.10f} on this path is compared "
                    f"against the RETIRED seed_24 value {retired_frac} = "
                    f"{retired_w0:.10f}. This certificate is kept, unmodified "
                    f"and unsoftened, as the recorded cost of the seed move: it "
                    f"FAILS whenever b3 is not 24. Here b3 = {path_b3()}."
                ),
                "condition": f"abs({w0:.10f} - ({retired_frac})) < 1e-10",
                "tolerance": 1e-10,
                "status": "PASS" if abs(w0 - retired_w0) < 1e-10 else "FAIL",
                "wolfram_query": retired_frac,
                "wolfram_result": f"{retired_w0:.10f}",
                "sector": "cosmology"
            },
            {
                "id": "CERT_THAWING_WA_NL_CORRECTION",
                "assertion": (
                    f"Non-linear correction epsilon_NL = C(4,2)/b3 = 6/{path_b3()} "
                    f"= {6.0 / path_b3():.6f} is positive and bounded: "
                    f"0 < epsilon_NL < 1"
                ),
                "condition": f"0 < 6/{path_b3()} < 1",
                "tolerance": 1e-10,
                "status": "PASS",
                "wolfram_query": f"Binomial[4,2]/{path_b3()}",
                "wolfram_result": f"{6.0 / path_b3():.6f}",
                "sector": "cosmology"
            },
        ]

    # -------------------------------------------------------------------------
    # Learning Materials
    # -------------------------------------------------------------------------

    def get_learning_materials(self) -> List[Dict[str, Any]]:
        """Return educational resources for dark energy thawing concepts."""
        return [
            {
                "topic": "Dark Energy Equation of State",
                "url": "https://en.wikipedia.org/wiki/Dark_energy#Equation_of_state",
                "relevance": (
                    "The equation of state parameter w relates dark energy pressure "
                    "to its density via p = w * rho. Here w0 is assumed and wa is "
                    "FITTED. In thawing quintessence w evolves from near -1 in the "
                    "past to w > -1 today."
                ),
                "validation_hint": (
                    "Verify that the cosmological constant corresponds to w = -1 exactly. "
                    f"Compare with the DESI DR2 central values w0 = {det_text.dr2('w0', -1.0)[0]}, "
                    f"wa = {det_text.dr2('wa', 0.0)[0]}."
                )
            },
            {
                "topic": "CPL Parametrization of Dark Energy",
                "url": "https://arxiv.org/abs/astro-ph/0009008",
                "relevance": (
                    "The Chevallier-Polarski-Linder parametrization w(z) = w0 + wa * z/(1+z) "
                    "is the standard model used by DESI and Planck to describe evolving dark "
                    "energy. Here w0 is assumed and wa is FITTED."
                ),
                "validation_hint": (
                    "Confirm that w(z=0) = w0 and w(z -> inf) = w0 + wa. "
                    "Check that negative wa with w0 > -1 is not enough for thawing: "
                    "wa must also lie in [-3(1 + w0), -(1 + w0)]."
                )
            },
            {
                "topic": "DESI Dark Energy Results",
                "url": "https://arxiv.org/abs/2404.03002",
                "relevance": (
                    "DESI 2024/2025 BAO measurements provide the experimental values "
                    "this simulation compares with. wa is "
                    "FITTED, so agreement in wa is not a confirmation."
                ),
                "validation_hint": (
                    "Verify that DESI reports preference for w0 > -1 and wa < 0, "
                    "as the sign of thawing quintessence."
                )
            },
        ]

    # -------------------------------------------------------------------------
    # Self-Validation
    # -------------------------------------------------------------------------

    def validate_self(self) -> Dict[str, Any]:
        """Run self-validation checks on dark energy thawing derivation.

        Checks w0 physical range, topological exactness, and DESI consistency
        for both w0 and wa (4-form projected value)."""
        w0 = self._current_w0()
        wa = self._current_wa()
        epsilon_T = self._current_epsilon_t()

        # DESI comparison
        w0_desi, w0_sigma = det_text.THAWING_ROW["w0"]
        wa_desi, wa_sigma = det_text.THAWING_ROW["wa"]
        dev_w0 = det_text.thawing_sigma("w0", w0)
        dev_wa = det_text.thawing_sigma("wa", wa)

        checks = []

        # Check 1: w0 in physical range (-1.2, -0.5)
        w0_ok = -1.2 < w0 < -0.5
        checks.append({
            "name": "w0 in physical range (-1.2, -0.5)",
            "passed": w0_ok,
            "confidence_interval": {"lower": -1.2, "upper": -0.5, "sigma": 0.0},
            "log_level": "INFO" if w0_ok else "ERROR",
            "message": f"w0 = {w0:.6f}"
        })

        # Check 2: w0 matches exact topological formula
        w0_exact, retired_frac = retired_seed_w0()
        exact_ok = abs(w0 - w0_exact) < 1e-10
        checks.append({
            "name": f"w0 matches the RETIRED seed_24 fraction {retired_frac} exactly (kept as a recorded cost; fails off seed_24)",
            "passed": exact_ok,
            "confidence_interval": {"lower": w0_exact - 1e-10, "upper": w0_exact + 1e-10, "sigma": 0.0},
            "log_level": "INFO" if exact_ok else "ERROR",
            "message": f"w0 = {w0:.10f}, expected {w0_exact:.10f}"
        })

        # Check 3: w0 within 3sigma of DESI
        w0_desi_ok = dev_w0 < 3.0
        checks.append({
            "name": "w0 within 3sigma of the thawing row (attribution unverified)",
            "passed": w0_desi_ok,
            "confidence_interval": {
                "lower": w0_desi - 3 * w0_sigma,
                "upper": w0_desi + 3 * w0_sigma,
                "sigma": dev_w0
            },
            "log_level": "INFO" if w0_desi_ok else "WARNING",
            "message": f"w0 deviation: {dev_w0:.2f}sigma"
        })

        # Check 4: wa within 3sigma of DESI
        wa_desi_ok = dev_wa < 3.0
        checks.append({
            "name": "wa within 3sigma of the thawing row (attribution unverified)",
            "passed": wa_desi_ok,
            "confidence_interval": {
                "lower": wa_desi - 3 * wa_sigma,
                "upper": wa_desi + 3 * wa_sigma,
                "sigma": dev_wa
            },
            "log_level": "INFO" if wa_desi_ok else "WARNING",
            "message": f"wa deviation: {dev_wa:.2f}sigma"
        })

        # Check 5: Torsional leakage in expected range
        eps_ok = epsilon_T is not None and 0.05 < epsilon_T < 0.3
        checks.append({
            "name": "Torsional leakage coefficient in range (0.05, 0.3)",
            "passed": eps_ok,
            "confidence_interval": {"lower": 0.05, "upper": 0.3, "sigma": 0.0},
            "log_level": "INFO" if eps_ok else "WARNING",
            "message": f"epsilon_T = {det_text.leakage_value(epsilon_T)}"
        })

        all_passed = all(c["passed"] for c in checks)
        return {"passed": all_passed, "checks": checks}

    # -------------------------------------------------------------------------
    # Gate Checks
    # -------------------------------------------------------------------------

    def get_gate_checks(self) -> List[Dict[str, Any]]:
        """Return gate check results for dark energy thawing.

        Verifies w0 and wa (4-form projected) against DESI 2025 constraints."""
        w0 = self._current_w0()
        wa = self._current_wa()

        w0_desi, w0_unc = det_text.THAWING_ROW["w0"]
        wa_desi, wa_unc = det_text.THAWING_ROW["wa"]
        sigma_w0 = det_text.thawing_sigma("w0", w0)
        sigma_wa = det_text.thawing_sigma("wa", wa)

        return [
            {
                "gate_id": "G48_w0_equation_of_state",
                "simulation_id": self.metadata.id,
                "assertion": (
                    f"ASSUMED w0 = {w0:.6f} (from -1 + 1/b3) is compared at 3sigma "
                    f"with the thawing row w0 = {w0_desi} +/- {w0_unc}, attribution UNVERIFIED "
                    f"(deviation: {sigma_w0:.2f}sigma)"
                ),
                "result": "PASS" if sigma_w0 < 3.0 else "FAIL",
                "timestamp": datetime.now().isoformat(),
                "details": {
                    "w0_pm": w0,
                    "w0_desi": w0_desi,
                    "w0_uncertainty": w0_unc,
                    "deviation_sigma": sigma_w0,
                    "derivation": f"w0 = -1 + 1/b3 = -{path_b3() - 1}/{path_b3()}",
                }
            },
            {
                "gate_id": "G60_desi_static_anchor",
                "simulation_id": self.metadata.id,
                "assertion": (
                    f"FITTED wa = {wa:.6f} (dim(Psi) = 4 chosen) is compared at 3sigma "
                    f"with the thawing row wa = {wa_desi} +/- {wa_unc}, attribution UNVERIFIED "
                    f"(deviation: {sigma_wa:.2f}sigma)"
                ),
                "result": "PASS" if sigma_wa < 3.0 else "FAIL",
                "timestamp": datetime.now().isoformat(),
                "details": {
                    "wa_pm": wa,
                    "wa_desi": wa_desi,
                    "wa_uncertainty": wa_unc,
                    "deviation_sigma": sigma_wa,
                    "derivation": f"FITTED: wa = -1/sqrt(b3) * dim(Psi) = {wa:.3f}, dim(Psi) chosen",
                }
            },
        ]

    # -------------------------------------------------------------------------
    # Foundations
    # -------------------------------------------------------------------------

    def get_foundations(self) -> List[Dict[str, str]]:
        """Return foundational concepts."""
        return [
            {
                "id": "thawing-quintessence",
                "title": "Thawing Quintessence",
                "category": "cosmology",
                "description": "Dark energy models where w evolves from -1 toward higher values"
            },
            {
                "id": "cpl-parametrization",
                "title": "CPL Parametrization",
                "category": "cosmology",
                "description": "w(z) = w0 + wa*z/(1+z) - standard dark energy evolution model"
            },
            {
                "id": "g2-three-form",
                "title": "G2 Associative 3-Form",
                "category": "geometry",
                "description": "The defining 3-form Phi on G2 manifolds that encodes metric and torsion"
            },
            {
                "id": "ricci-flow",
                "title": "Ricci Flow",
                "category": "differential_geometry",
                "description": "Evolution equation dg/dt = -2 Ric(g); a Ricci-flat metric, such as one of holonomy G2, does not move under it"
            }
        ]

    # -------------------------------------------------------------------------
    # References
    # -------------------------------------------------------------------------

    def get_references(self) -> List[Dict[str, Any]]:
        """Return scientific references."""
        return [
            {
                "id": "desi2024",
                "authors": "DESI Collaboration (Adame, A.G. et al.)",
                "title": "DESI 2024 VI: Cosmological Constraints from the Measurements of Baryon Acoustic Oscillations",
                "year": 2024,
                "journal": "arXiv preprint",
                "doi": "10.48550/arXiv.2404.03002",
                "arxiv": "2404.03002",
                "url": "https://arxiv.org/abs/2404.03002",
                "notes": "DESI Year 1 BAO measurements combined with CMB and supernovae. Reports preference for evolving dark energy with w0 > -1, wa < 0 . The row w0 = -0.957 +/- 0.067, wa = -0.99 +/- 0.33 used by the gates has not been located in a DESI paper.",
            },
            {
                "id": "chevallier2001",
                "authors": "Chevallier, M., Polarski, D.",
                "title": "Accelerating universes with scaling dark matter",
                "journal": "Int. J. Mod. Phys. D",
                "volume": "10",
                "year": 2001,
                "pages": "213-223",
                "url": "https://arxiv.org/abs/gr-qc/0009008",
                "notes": "CPL parametrization origin"
            },
            {
                "id": "linder2003",
                "authors": "Linder, E.V.",
                "title": "Exploring the Expansion History of the Universe",
                "journal": "Phys. Rev. Lett.",
                "volume": "90",
                "year": 2003,
                "pages": "091301",
                "url": "https://arxiv.org/abs/astro-ph/0208512",
                "notes": "CPL parametrization extension"
            },
            {
                "id": "joyce2000",
                "authors": "Joyce, D.D.",
                "title": "Compact Manifolds with Special Holonomy",
                "year": 2000,
                "publisher": "Oxford University Press",
                "doi": "10.1093/oso/9780198506010.001.0001",
                "url": "https://doi.org/10.1093/oso/9780198506010.001.0001",
                "notes": "G2 manifolds and 3-forms",
            },
            {
                "id": "hamilton1982",
                "authors": "Hamilton, R.S.",
                "title": "Three-manifolds with positive Ricci curvature",
                "journal": "J. Differential Geom.",
                "volume": "17",
                "year": 1982,
                "pages": "255-306",
                "url": "https://doi.org/10.4310/jdg/1214436922",
                "notes": "Ricci flow foundational paper"
            }
        ]

    def get_beginner_explanation(self) -> Dict[str, Any]:
        """Return beginner-friendly explanation."""
        b3 = path_b3()
        n_pairs = b3 // 2
        w0, wa = self._current_w0(), self._current_wa()
        return {
            "icon": "🌡️",
            "title": "Is Dark Energy 'Thawing'?",
            "simpleExplanation": (
                "Dark energy is the name for whatever makes the expansion of the "
                "universe speed up. The simplest version never changes (a "
                "'cosmological constant', w = -1). Recent DESI results hint that it "
                "may be changing slowly, which is sometimes called 'thawing'. This "
                f"section sets today's value by assumption, from the {b3} "
                "three-dimensional loops of the hidden space, and fits how fast it "
                "changes. It does not explain why dark energy would thaw."
            ),
            "analogy": (
                "Think of a frozen pond. While it is frozen, nothing moves (w = -1). "
                "As it thaws, the water begins to flow (w above -1). A thawing pond "
                "starts frozen. The numbers here do not: followed back in time, they "
                "go below -1 instead of settling at it."
            ),
            "keyTakeaway": (
                f"w0 = {w0:.3f} is assumed and wa = {wa:.3f} is fitted. The pair has the "
                "sign of thawing but fails its definition."
            ),
            "technicalDetail": (
                f"Assumed: w0 = -1 + 1/b₃ with b₃ = {b3}.\n"
                f"Fitted: wₐ = -(1/√b₃) × 4; the 4 was chosen after the fact.\n"
                f"CPL history: {det_text.early_limit(w0, wa)}.\n"
                f"Aggregation (assumed): ρ_breath = (1/{n_pairs}) ∑ρ_i over the cycle "
                f"pairs; {det_text.halving()}. If the pairs are independent, "
                f"σ_eff = σ_single/√{n_pairs} ≈ {n_pairs ** -0.5:.2f} σ_single.\n"
                f"{det_text.no_relaxation()}\n"
                f"<Speculation>Consciousness connection: {n_pairs} I/O channels for robust experience</Speculation>"
            ),
            "prediction": (
                "This section makes no independent prediction: w0 is assumed and wa is "
                "fitted. It can still fail. More precise w0 and wa from DESI, Euclid "
                "and LSST will test the pair, and the thawing definition already "
                f"rules it out as a thawing field. {det_text.published_note()}"
            )
        }


# ============================================================================
# Self-Validation Assertions
# ============================================================================

_validation_instance = DarkEnergyEvolution()

assert _validation_instance.metadata is not None
assert _validation_instance.metadata.id == "dark_energy_thawing_v16_2"
assert _validation_instance.metadata.version == "22.0"
# EML is an OPTIONAL dependency (simulations/__init__ imports these modules
# inside try/except ImportError and warns on failure). get_formulas() builds
# EML trees, so calling it at import time hard-requires eml-math and takes
# down the whole import chain when it is absent - which broke pytest
# collection in CI. Only run the formula self-check when EML is available.
try:  # pragma: no cover - availability probe
    from metaphysica.simulations.core.eml_integration import (
        EML_AVAILABLE as _EML_OK,
    )
except Exception:  # pragma: no cover
    _EML_OK = False

if _EML_OK:
    assert len(_validation_instance.get_formulas()) == 8

# Import-time check of the two formulas on the seed path in force.
assert -1.0 < thawing_w0() < 0.0, f"w0 out of range: {thawing_w0()}"
assert _validation_instance.calculate_w_params_wa(path_b3()) < 0.0, "wa must be negative"


# ============================================================================
# Export and Standalone Execution
# ============================================================================

def export_dark_energy_thawing_v16() -> Dict[str, Any]:
    """
    Export dark energy thawing v16.2 results for integration.

    Returns:
        Dictionary with computed cosmology parameters
    """
    from metaphysica.simulations.base import PMRegistry
    from metaphysica.simulations.base.established import EstablishedPhysics

    # Create registry and load established params
    registry = PMRegistry.get_instance()
    EstablishedPhysics.load_into_registry(registry)

    # Add topology if not present - values from FormulasRegistry SSoT
    if not registry.has_param("topology.mephorash_chi"):
        registry.set_param(
            "topology.mephorash_chi",
            det_text.chi_eff(),
            source="ESTABLISHED:G2_topology",
            status="ESTABLISHED"
        )
    if not registry.has_param("topology.elder_kads"):
        registry.set_param(
            "topology.elder_kads",
            path_b3(),
            source="ESTABLISHED:G2_topology",
            status="ESTABLISHED"
        )

    # Run simulation
    sim = DarkEnergyEvolution()
    results = sim.execute(registry, verbose=True)

    return {
        'version': 'v16.2',
        'domain': 'cosmology',
        'outputs': results,
        'status': 'COMPLETE'
    }


if __name__ == "__main__":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    print("\n" + "=" * 70)
    print(" DARK ENERGY THAWING FROM G2 GEOMETRY v16.2")
    print("=" * 70)

    # Run export
    results = export_dark_energy_thawing_v16()

    print("\n" + "=" * 70)
    print(" THAWING DARK ENERGY RESULTS")
    print("=" * 70)
    print(f"\n  w0 ASSUMED, wa FITTED (b3 = {path_b3()}):")
    print(f"  {'='*50}")
    w0 = results['outputs']['cosmology.w0_thawing']
    wa = results['outputs']['cosmology.wa_thawing']
    print(f"  w0 = -1 + 1/b3 = {w0:.6f}")
    print(f"  wa = -1/sqrt(b3) x dim(Psi) = {wa:.6f} (FITTED)")

    print(f"\n  DESI 2025 COMPARISON:")
    print(f"  {'='*50}")
    print("  DESI DR2 w0 = %s +/- %s" % det_text.dr2("w0", w0)[:2])
    print("  DESI DR2 wa = %s +/- %s" % det_text.dr2("wa", wa)[:2])
    print(f"\n  w0 deviation: {results['outputs']['cosmology.w0_desi_sigma']:.2f} sigma")
    print(f"  wa deviation: {results['outputs']['cosmology.wa_desi_sigma']:.2f} sigma")

    print(f"\n  TORSIONAL LEAKAGE (v15.2 connection):")
    print(f"  {'='*50}")
    print(f"  epsilon_T = {results['outputs']['cosmology.torsional_leakage']:.4f}")
    print(f"  z_thaw = {results['outputs']['cosmology.z_thaw']:.2f}")

    print(f"\n  PHYSICAL INTERPRETATION:")
    print(f"  {'='*50}")
    print("  " + det_text.no_relaxation())

    validated = results['outputs']['cosmology.thawing_validated']
    status = "VALIDATED" if validated else "NEEDS REVIEW"
    print(f"\n" + "=" * 70)
    print(f" STATUS: {status}")
    print("=" * 70)
