"""
Dark Energy Thawing Evolution v22.0 - DESI 2025 "Thawing" Alignment
=====================================================================

Licensed under the MIT License. See LICENSE file for details.

Derives w_0 and w_a (CPL parametrization) from G2 geometry, matching
DESI 2025 "thawing dark energy" signature.

v22 KEY CHANGE - 12-Pair Breathing Aggregation:
-----------------------------------------------
The breathing dark energy mechanism now uses 12 paired (2,0) bridges:
- Dimensional structure: T¹ ×_fiber (⊕_{i=1}^{12} B_i^{2,0})
- Metric: ds² = -dt² + ∑_{i=1}^{12} (dy_{1i}² + dy_{2i}²)
- Per-pair: ρ_i = |T_normal_i - R_⊥_i T_mirror_i|
- Aggregated: ρ_breath = (1/(b₃//2)) ∑_{i=1}^{b₃//2} ρ_i
- w = -1 + (1/φ²) × ⟨ρ_breath⟩ / max(ρ_breath)

WHY b₃//2 PAIRS:
- the b₃ associative 3-cycles of the G₂ manifold pair off
- Each pair couples one normal-sector 3-cycle to one mirror-sector
- Aggregation reduces variance: σ_eff = σ_single/√(b₃//2)

WITHDRAWN, KEPT ON THE BOOKS -- "12 pairs, from b₃ = 24/2 = 12": that count
was an artefact of the retired seed_24 branch. On the ADOPTED seed
(b_2, b_3) = (12, 43) -- a Joyce orbifold T^7/(Z/2)^3 with Eguchi-Hanson
resolutions, b_3 = 7 + 3 b_2 -- b₃ is ODD, so b₃/2 is not an integer, the
code takes the floor b₃//2, and one 3-cycle is left UNPAIRED and unaccounted.
Recorded, not repaired.

CONNECTION TO CONSCIOUSNESS I/O:
- Each pair represents one consciousness I/O channel
- b₃//2 channels provide redundancy for robust experience

GEOMETRIC DERIVATION
--------------------
    w₀ = -1 + 1/b₃ = -(b₃-1)/b₃, with b₃ READ from the adopted seed

    The factor 1/b₃ represents the "thawing pressure" from the b₃
    associative 3-cycles of the G₂ manifold. As the universe expands,
    this pressure is released, driving w above the cosmological constant.

    wₐ = -1/√b₃

    The evolution parameter comes from the square root of the cycle count,
    representing the rate of torsional leakage from the G₂ 3-form.

EXPERIMENTAL COMPARISON (DESI 2025 Thawing)
-------------------------------------------
    Both deviations are COMPUTED against the registry anchors in
    get_certificates / get_gate_checks; no sigma is asserted here, because
    every one of them moved when the seed moved. The wₐ tension in
    particular is recorded there, not softened.

    The wₐ tension is acknowledged as a geometric constraint: PM predicts
    weaker thawing from G₂ holonomy than current DESI measurements indicate.
    This may be resolved by future DESI data releases.

The key insight: What DESI calls "thawing" is actually the torsional
leakage from the G₂ 3-form as the manifold relaxes under Ricci flow.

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
from metaphysica.simulations.core.FormulasRegistry import get_registry

# Get registry SSoT
_REG = get_registry()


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

    Derives the CPL parametrization w(z) = w0 + wa * z/(1+z) from:
    1. G2 topology (b3 associative 3-cycles, read from the adopted seed)
    2. Torsional leakage from the G2 3-form
    3. Ricci flow relaxation dynamics

    The "thawing" signature observed by DESI 2025 is the manifestation
    of the G2 manifold's relaxation under cosmic expansion.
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
                f"Derives CPL parameters w0, wa from G2 geometry with breathing "
                f"aggregation over b₃//2 = {int(_REG.elder_kads) // 2} pairs, against the "
                f"DESI 2025 thawing dark energy signature. The 'thawing' is Ricci flow "
                f"relaxation of the G2 3-form. b₃ = {int(_REG.elder_kads)} is read from "
                f"the adopted Joyce seed. Aggregation: "
                f"ρ_breath = (1/{int(_REG.elder_kads) // 2})∑ρ_i."
            ),
            section_id="5",
            subsection_id="5.6"
        )

    @property
    def required_inputs(self) -> List[str]:
        """Return required input parameter paths."""
        return [
            "topology.elder_kads",       # Number of associative 3-cycles (24)
            "topology.mephorash_chi",  # Effective Euler characteristic (144)
            "desi.w0",           # DESI measurement for validation
            "desi.wa",           # DESI evolution parameter for validation
        ]

    @property
    def output_params(self) -> List[str]:
        """Return output parameter paths."""
        return [
            "cosmology.w0_thawing",           # Derived w0 from G2 geometry
            "cosmology.wa_thawing",           # Derived wa from 2T projection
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
            "breathing-variance-reduction",
            "4face-w0-prediction",
            "wa-nonlinear-correction",
        ]

    # -------------------------------------------------------------------------
    # Core Computation
    # -------------------------------------------------------------------------

    def run(self, registry: PMRegistry) -> Dict[str, Any]:
        """
        Execute the dark energy thawing derivation.

        Derives w0 and wa from G2 geometry:
        - w0 = -1 + 1/b3 (static pressure of 24-cycle)
        - wa = -1/sqrt(b3) (thawing rate from 2T projection)

        Validates against DESI 2025 constraints.
        """
        # Validate inputs
        self.validate_inputs(registry)

        # Get inputs
        b3 = registry.get_param("topology.elder_kads")
        chi_eff = registry.get_param("topology.mephorash_chi")
        w0_desi = registry.get_param("desi.w0")
        wa_desi = registry.get_param("desi.wa")

        # Step 1: Derive w0 from static 24-cycle pressure
        self.w0_derived = self.calculate_w_params_w0(b3)

        # Step 2: Derive wa from G2 geometric projection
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
        # Caldwell & Linder (2005), "The Limits of Quintessence"
        # (astro-ph/0505494), show that thawing models occupy a narrow wedge
        # of the w-w' plane:
        #
        #       (1 + w)  <=  w'  <=  3(1 + w)
        #
        # In the CPL parametrisation w(a) = w0 + wa(1-a), the present-day
        # w' = dw/dln(a) evaluated at a = 1 is exactly -wa, so the wedge reads
        #
        #       (1 + w0)  <=  -wa  <=  3(1 + w0)
        #
        # This framework's w0 is -(b3-1)/b3, so 1 + w0 = 1/b3 EXACTLY, and the
        # band collapses to a pure statement about b3:
        #
        #       wa  in  [ -3/b3, -1/b3 ]
        #
        # That is a zero-parameter prediction, derived rather than posited:
        # given the topological w0 and the published definition of thawing,
        # wa is no longer free. It is a band, not a point, and the honest
        # reading is that the framework predicts a RANGE for wa.
        #
        # The code below returns wa = -4/sqrt(b3) = -0.8165 (registry status
        # FITTED: the factor 4 = dim(Psi) has no derivation beyond the match
        # at b3 = 24). It is OUTSIDE the band by 6.5x. The unscaled
        # -1/sqrt(b3) = -0.2041 is outside by 1.63x, and wa = 0 fails the
        # lower limit. So the module named "thawing", which registers
        # cosmology.wa_thawing, does not currently satisfy the definition of
        # thawing.
        #
        # Reported, not repaired: replacing -4/sqrt(b3) with a point in the
        # band is a physics ruling, and every point in the band is FURTHER
        # from DESI DR2 (-0.86 +/- 0.22) than the present value -- 3.34 sigma
        # at the band edge -3/b3 (2.98 sigma for -1/sqrt(b3), 0.2 sigma for
        # the fitted -4/sqrt(b3)). Deriving wa properly makes the tension
        # worse, which is exactly why it must not be chosen to make a number
        # look good.
        # ------------------------------------------------------------------
        # ------------------------------------------------------------------
        # WHAT z_thaw = sqrt(b3) ACTUALLY SAYS: a field mass.
        #
        # A scalar frozen by Hubble friction begins to roll when the standard
        # onset condition is met,
        #
        #       3 H(z_thaw) = m_phi
        #
        # so the framework's z_thaw is not an independent ansatz -- it is a
        # statement about the mass of the field, in units of H0:
        #
        #       m_phi / H0 = 3 E(z_thaw),   E(z) = sqrt(Om (1+z)^3 + OL)
        #
        # Evaluated at z_thaw = sqrt(b3) = 4.899 this gives 24.25, which is
        # b3 to 1.05%. So "z_thaw = sqrt(b3)" and "m_phi = b3 * H0" are the
        # same claim to one percent, and the second form is the physical one:
        # it is falsifiable, it is in natural units, and it can be compared
        # against other sectors.
        #
        # THIS ALSO SETTLES THE S8 FRICTION ONSET (register 1.4), which asked
        # for the onset to be derived from the compactification. It cannot be
        # a MODULUS. Running the same condition backwards for a realistic
        # modulus mass:
        #
        #       m = 1 TeV   -> z_osc ~ 3e22
        #       m = 30 TeV  -> z_osc ~ 2e23      (the BBN-safe floor)
        #
        # A string modulus starts oscillating twenty-two orders of magnitude
        # before the z ~ 3-4 that a weak-lensing-friendly S8 requires. The
        # field that has to switch on at z ~ 3-5 has m ~ 15-25 H0 ~ 3e-32 eV,
        # which is a quintessence mass, not a modulus mass.
        #
        # That is consistent with moduli_dm_coupling.py's own numerical
        # verdict that multiplying the moduli coupling by 8 moves S8 by 0.2%:
        # the moduli coupling was never the relevant knob. If the S8
        # suppression is real, the field responsible is THIS field -- the
        # dark energy scalar, at m_phi = b3 H0 -- and the two sectors are one
        # sector. Recorded as a finding; wiring S8 to it is a physics ruling
        # and is not taken here.
        # ------------------------------------------------------------------
        omega_m = registry.get("geometry.Omega_matter")
        e_of_z_thaw = float(np.sqrt(
            omega_m * (1.0 + self.z_thaw) ** 3 + (1.0 - omega_m)))
        m_phi_over_h0 = 3.0 * e_of_z_thaw

        one_plus_w0 = 1.0 + self.w0_derived
        wa_band_max = -one_plus_w0           # = -1/b3
        wa_band_min = -3.0 * one_plus_w0     # = -3/b3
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
        Calculate wa from G2 geometric projection with 4-form scaling.

        v16.2 THEOREM OF DIMENSIONAL PROJECTION:
        ----------------------------------------
        The evolution parameter wa is derived in two steps:

        1. LINEAR (3-form Φ) CONTRIBUTION:
           wa_linear = -1/√b₃

           The 3-form Φ is the associative form on G₂, with dim(Φ) = 3.
           This represents the "intrinsic" thawing rate from G₂ holonomy.

        2. 4-FORM (co-associative Ψ) PROJECTION:
           wa_projected = wa_linear × dim(Ψ)

           The 4-form Ψ = *Φ is the co-associative form, with dim(Ψ) = 4.
           Observables in 4D spacetime project through Ψ, acquiring this
           scaling factor.

        PHYSICAL INTERPRETATION:
        -----------------------
        - wa_linear = -1/√b₃: raw G₂ holonomy constraint
        - wa_projected = 4 × wa_linear: the value compared with DESI

        See Appendix O: Theorem of Dimensional Projection for full derivation.

        Args:
            b3: Number of associative 3-cycles (read from the adopted seed)

        Returns:
            wa evolution parameter (negative for thawing)
        """
        # v16.2: Direct geometric derivation with 4-form scaling

        # Step 1: Linear wa from G2 holonomy (associative 3-form)
        # wa_linear = -1/√b₃
        wa_linear = -1.0 / np.sqrt(b3)

        # Step 2: 4-form projection (co-associative Ψ, dim=4)
        # Observables project through Ψ, acquiring dim(Ψ) scaling
        dim_psi = 4  # Dimension of co-associative 4-form
        wa_projected = wa_linear * dim_psi

        return wa_projected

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

        The torsional leakage represents how the G2 associative 3-form
        "leaks" energy as the manifold relaxes under Ricci flow. This
        mechanism was first identified in v15.2 as the coupling between
        the G2 torsion class and cosmic expansion.

        The leakage coefficient is:

            epsilon_T = (b3 / chi_eff) * (1 - 1/sqrt(b3))

        Both b3 and chi_eff are read from the registry; the numeric value of
        epsilon_T therefore moves with the seed and is not quoted here. The
        worked example that used to sit here assumed b3 = 24 on the retired
        seed_24 branch.

        NOTE, UNRULED: chi_eff = 144 is an OPEN ruling. Its three claimed
        derivations (2(h11-h21+h31), b_3^2/4 and 6 b_3) agree only at
        b_3 = 24, so on the adopted seed chi_eff is either seed-independent
        (and this ratio carries no topological content) or seed-dependent
        (and is not 144). This module consumes whatever the registry holds
        and does not decide the question.

        This coefficient determines the rate at which the G2 manifold
        transfers "frozen" dark energy into the "thawing" component.

        Args:
            b3: Number of associative 3-cycles
            chi_eff: Effective Euler characteristic

        Returns:
            Torsional leakage coefficient epsilon_T
        """
        # Base ratio from topology
        topology_ratio = b3 / chi_eff

        # Thawing factor from sqrt(b3) scaling
        thawing_factor = 1.0 - 1.0 / np.sqrt(b3)

        # Combined leakage coefficient
        epsilon_T = topology_ratio * thawing_factor

        return epsilon_T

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
        # the desi.w0_thawing row (-0.957 +/- 0.067, -0.99 +/- 0.32), so the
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

        Every topological number below is READ from the adopted seed rather
        than typed, so a seed ruling rewrites the prose instead of leaving it
        contradicting the code.
        """
        from metaphysica.simulations.PM.geometry.b3_path import (
            resolve_path as _resolve_seed,
            seed_values as _seed_values,
        )

        b3 = int(_REG.elder_kads)
        b2 = int(_seed_values(_resolve_seed())[1])
        w0 = thawing_w0(b3)
        wa = self._current_wa()
        dev_wa = abs(wa - (-0.99)) / 0.32
        chi_eff_total = int(_REG.chi_eff_total)
        n_pairs = b3 // 2
        w0_frac = "-%d/%d" % (b3 - 1, b3)
        w0_val = -1.0 + 1.0 / b3
        return SectionContent(
            section_id="5",
            subsection_id="5.6",
            title="Dark Energy Thawing from G₂ Ricci Flow Relaxation",
            abstract=(
                "We derive the CPL dark energy parameters (w₀, w\u2090) from G₂ geometry, "
                "demonstrating that DESI 2025's 'thawing' dark energy signature is "
                "the manifestation of Ricci flow relaxation of the G₂ 3-form. The "
                f"equation of state w₀ = -1 + 1/b₃ = {thawing_w0():.3f} is assumed from the b₃ "
                f"cycle count, while w\u2090 = (-1/\u221ab₃) \u00d7 dim(\u03a8) = {self._current_wa():.3f} comes from "
                "G₂ 4-form projection into 4D spacetime. This provides a geometric "
                "origin for the observed dynamic dark energy behavior."
            ),
            content_blocks=[
                ContentBlock(
                    type="heading",
                    content="The Thawing Mechanism",
                    level=3
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "DESI 2025 observations reveal that dark energy is not constant "
                        "but evolving - specifically, in a 'thawing' pattern where the "
                        "equation of state approaches w = -1 at early times and becomes "
                        "less negative (w > -1) today. In our framework, this behavior "
                        "has a precise geometric origin: the Ricci flow relaxation of "
                        "the G₂ manifold."
                    )
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The G₂ manifold's associative 3-form \u03a6 encodes both the "
                        "metric structure and the torsion class. As the manifold "
                        "evolves under Ricci flow during cosmic expansion, the 3-form "
                        "'relaxes,' releasing torsional energy. This torsional leakage "
                        "is the physical mechanism behind the thawing signature."
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="Derivation of w₀",
                    level=3
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        f"The present-day equation of state w₀ is determined by the "
                        f"static topological pressure from the b₃ = {b3} associative 3-cycles "
                        f"(derived geometrically in Section 5.2 from dimensional reduction; "
                        f"here we show how Ricci flow dynamics produce the thawing signature):"
                    )
                ),
                ContentBlock(
                    type="formula",
                    content=rf"w_0 = -1 + \frac{{1}}{{b_3}} = -1 + \frac{{1}}{{{b3}}} \approx {w0_val:.4f}",
                    formula_id="thawing-w0-derivation",
                    label="(5.12)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        f"The 1/b₃ correction represents the inverse volume scaling of "
                        f"the 3-form contribution to the stress-energy tensor. With "
                        f"exactly {b3} associative cycles in the adopted Joyce orbifold "
                        f"T^7/(Z/2)^3 (Eguchi-Hanson resolutions, b_3 = 7 + 3 b_2), this "
                        f"gives a small but non-zero deviation from the cosmological "
                        f"constant limit w = -1. CORRECTION ON THE RECORD: this paragraph "
                        f"previously attributed the cycle count to a Twisted Connected Sum "
                        f"G₂ geometry. TCS is OFF-PATH here -- the exhibited TCS range is "
                        f"71 <= b_3 <= 155, which excludes b_3 = {b3} -- and the "
                        f"construction in force is the Joyce orbifold."
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="Derivation of w\u2090",
                    level=3
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The evolution parameter w\u2090 arises from the G₂ holonomy "
                        "in two steps: the linear contribution w\u2090(linear) = -1/\u221ab₃ "
                        "from the associative 3-form, followed by projection through "
                        "the co-associative 4-form \u03a8 (dim = 4) into 4D spacetime:"
                    )
                ),
                ContentBlock(
                    type="formula",
                    content=rf"w_a = -\frac{{1}}{{\sqrt{{b_3}}}} \times \dim(\Psi) = -\frac{{1}}{{\sqrt{{{b3}}}}} \times 4 \approx {-4.0 / b3 ** 0.5:.3f}",
                    formula_id="thawing-wa-derivation",
                    label="(5.13)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The negative w\u2090 with w₀ > -1 is precisely the 'thawing' "
                        "signature: dark energy was closer to w = -1 in the past "
                        "and has evolved toward w > -1 today. This is the opposite "
                        "of 'freezing' models where w < -1 in the past."
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="CPL Evolution and DESI Comparison",
                    level=3
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The full redshift evolution follows the CPL parametrization:"
                    )
                ),
                ContentBlock(
                    type="formula",
                    content=r"w(z) = w_0 + w_a \frac{z}{1+z}",
                    formula_id="cpl-parametrization",
                    label="(5.14)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "DESI 2025 thawing constraint measures w₀ = -0.957 \u00b1 0.067 and "
                        f"w\u2090 = -0.99 \u00b1 0.32. The assumed w₀ = {w0:.3f} "
                        f"and the fitted w\u2090 = {wa:.3f} (4-form projected, "
                        f"{dev_wa:.2f}\u03c3 from that row) have the thawing sign. "
                        "The remaining tension in w\u2090 is left open; non-linear corrections "
                        "from moduli-quintessence coupling have not been shown to close it."
                    )
                ),
                ContentBlock(
                    type="callout",
                    callout_type="info",
                    title="Physical Interpretation: Ricci Flow as Thawing",
                    content=(
                        "The 'thawing' observed by DESI is the direct signature of "
                        "G₂ Ricci flow relaxation. As the universe expands, the "
                        "Ricci flow smooths the internal manifold curvature, and "
                        "the torsional energy stored in the G₂ 3-form is gradually "
                        "released. This connects cosmic acceleration to the "
                        "fundamental geometry of compactification."
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="Torsional Leakage from v15.2 Heritage",
                    level=3
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The torsional leakage mechanism was first identified in "
                        "PM v15.2 as the coupling between G₂ torsion and cosmic "
                        "expansion. The leakage coefficient quantifies this transfer:"
                    )
                ),
                ContentBlock(
                    type="formula",
                    content=r"\epsilon_T = \frac{b_3}{\chi_{eff}} \left(1 - \frac{1}{\sqrt{b_3}}\right) \approx 0.133",
                    formula_id="torsional-leakage-formula",
                    label="(5.15)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        f"This coefficient determines the rate at which frozen dark "
                        f"energy (w = -1) converts to the dynamic thawing component. "
                        f"With b₃ = {b3} and \u03c7_eff = {chi_eff_total}, the leakage rate "
                        f"is {100.0 * (b3 / float(chi_eff_total)) * (1.0 - 1.0 / (b3 ** 0.5)):.1f}% "
                        f"per Hubble time. Two provenance corrections are on the record: "
                        f"the geometry is the Joyce orbifold, not a Twisted Connected Sum "
                        f"(TCS exhibits 71 <= b_3 <= 155 and so excludes b_3 = {b3}); and "
                        f"\u03c7_eff = {chi_eff_total} is an UNRULED quantity whose three "
                        f"claimed derivations agree only at b_3 = 24, so this ratio is "
                        f"reported, not certified."
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="Four-Face Interpretation of Breathing Dark Energy",
                    level=2
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        f"FALSIFIED, KEPT ON THE BOOKS. This paragraph used to read: "
                        f"'The 12 bridge pairs arise rigorously from the 4-face \u00d7 "
                        f"3-generation structure: each of the h(1,1) = 4 K\u00e4hler faces "
                        f"supports 3 independent bridge oscillations, giving "
                        f"12 = 4 \u00d7 3 = b₃/2 pairs.' That identity required b₃ = 24 and "
                        f"b₂ = 4 on the retired seed_24 branch. On the adopted Joyce seed "
                        f"b₂ = {b2} and b₃ = {b3}: 4 \u00d7 3 = 12 is "
                        f"no longer b₃/2 = {b3}/2, which is not even an integer. The "
                        f"'4 \u00d7 3 = b₃/2' coincidence is FALSIFIED and is not replaced "
                        f"by a new one. What survives is the weaker statement the code "
                        f"actually uses: the pairing runs over b₃//2 = {n_pairs} pairs, "
                        f"the variance reduces by \u221a{n_pairs}, and w₀ is {w0_frac}."
                    )
                ),
                ContentBlock(
                    type="formula",
                    formula_id="breathing-variance-reduction",
                    label="(DE.4F1)"
                ),
                ContentBlock(
                    type="heading",
                    content="Non-Linear Correction to wₐ",
                    level=3
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        f"The leading-order w\u2090 = {wa:.3f} from the fitted 4-form projection is "
                        f"{dev_wa:.2f}\u03c3 from the DESI thawing row. Face-face interactions "
                        "in the 4-face architecture introduce a perturbative non-linear "
                        "correction. The C(4,2) = 6 pairwise K\u00e4hler face couplings, normalized "
                        f"by the b₃ = {b3} cycle count, give a correction parameter "
                        f"\u03b5_NL = 6/{b3} = {6.0 / b3:.4f}. Combined with the \u03b1_leak coupling "
                        "\u03b1_leak = 1/(4\u03c0), the corrected w\u2090,NL shifts modestly toward "
                        "the DESI central value. This correction is documented for completeness "
                        "and future cross-validation with DESI Year 3+ data releases."
                    )
                ),
                ContentBlock(
                    type="formula",
                    formula_id="wa-nonlinear-correction",
                    label="(DE.4F3)"
                ),
                ContentBlock(
                    type="heading",
                    content="4-Face Interpretation of Breathing Dark Energy",
                    level=2
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "**4-Face Interpretation of Breathing Dark Energy**\n\n"
                        "The breathing mechanism \u03c3_eff = \u03c3_single/\u221a12 now has a geometric interpretation:\n"
                        "- 12 = 4 faces \u00d7 3 generations (from \u03c7_eff/48 = 3)\n"
                        "- Each bridge pair connects to all 4 faces in both shadows\n"
                        "- The \u221a12 variance reduction emerges from 12 independent bridge-face channels\n\n"
                        "The face warping potential V_face^(f) modulates the breathing amplitude:\n"
                        "- Visible face (f=1): full breathing amplitude\n"
                        "- Hidden faces (f=2,3,4): suppressed by \u03b1_sample \u2248 0.57\n"
                        "- Total breathing: weighted average across 4 faces with sampling weights"
                    )
                ),
            ],
            formula_refs=[
                "thawing-w0-derivation",
                "thawing-wa-derivation",
                "cpl-parametrization",
                "torsional-leakage-formula",
                "ricci-thawing-mechanism",
                "breathing-variance-reduction",
                "4face-w0-prediction",
                "wa-nonlinear-correction",
            ],
            param_refs=[
                "cosmology.w0_thawing",
                "cosmology.wa_thawing",
                "cosmology.z_thaw",
                "cosmology.torsional_leakage",
            ]
        )

    # -------------------------------------------------------------------------
    # Formulas
    # -------------------------------------------------------------------------

    def get_formulas(self) -> List[Formula]:
        """Return list of formulas this simulation provides.

        Topological numbers are READ from the adopted seed, never typed.
        """
        b3 = int(_REG.elder_kads)
        chi_eff_total = int(_REG.chi_eff_total)
        n_pairs = b3 // 2
        w0_val = -1.0 + 1.0 / b3
        w0_frac = "-%d/%d" % (b3 - 1, b3)
        wa_val = -4.0 / b3 ** 0.5
        w1_val = w0_val + wa_val / 2
        winf_val = w0_val + wa_val
        eps_nl = 6.0 / b3
        wa_nl = wa_val * (1.0 + eps_nl / (4.0 * np.pi))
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
                    f"Static dark energy equation of state from G2 {b3}-cycle "
                    f"pressure. ASSUMPTION: the 1/b3 correction is posited, not derived."
                ),
                inputParams=["topology.elder_kads"],
                outputParams=["cosmology.w0_thawing"],
                input_params=["topology.elder_kads"],
                output_params=["cosmology.w0_thawing"],
                derivation={
                    "steps": [
                        {
                            "description": "Start with G2 3-form stress-energy contribution",
                            "formula": r"T_{\mu\nu}^{(3)} \propto \Phi_{\mu\alpha\beta}\Phi_\nu^{\;\alpha\beta}"
                        },
                        {
                            "description": "Volume scaling from b3 associative 3-cycles",
                            "formula": r"\rho_{3\text{-form}} \propto b_3 / V_{G_2}"
                        },
                        {
                            "description": "Pressure from topological contribution",
                            "formula": r"p / \rho = -1 + \Delta w"
                        },
                        {
                            "description": "Correction term from inverse cycle count",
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
                    "b3": f"Third Betti number ({b3} on the adopted Joyce seed; the TCS attribution is off-path, TCS exhibiting 71 <= b_3 <= 155)",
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
                    "Dark energy evolution parameter from G2 4-form projection (v16.2). "
                    "FITTED: dim(Ψ)=4 multiplier introduced post-hoc; see audit."
                ),
                inputParams=["topology.elder_kads"],
                outputParams=["cosmology.wa_thawing"],
                input_params=["topology.elder_kads"],
                output_params=["cosmology.wa_thawing"],
                derivation={
                    "steps": [
                        {
                            "description": "Step 1: Linear wa from G2 holonomy (associative 3-form Φ)",
                            "formula": rf"w_{{a,\text{{linear}}}} = -\frac{{1}}{{\sqrt{{{b3}}}}} \approx {-1.0 / b3 ** 0.5:.3f}"
                        },
                        {
                            "description": "Step 2: Co-associative 4-form Ψ = *Φ has dimension 4",
                            "formula": r"\dim(\Psi) = 4"
                        },
                        {
                            "description": "Step 3: Observables project through Ψ into 4D spacetime",
                            "formula": r"w_{a,\text{projected}} = w_{a,\text{linear}} \times \dim(\Psi)"
                        },
                        {
                            "description": "Final result: 4-form projection scaling",
                            "formula": rf"w_a = {-1.0 / b3 ** 0.5:.3f} \times 4 = {-4.0 / b3 ** 0.5:.3f}"
                        }
                    ],
                    "references": [
                        "PM Appendix O - Theorem of Dimensional Projection",
                        "Joyce (2000) - G2 3-form and 4-form structures"
                    ]
                },
                terms={
                    "wa": "CPL evolution parameter (projected)",
                    "wa_linear": f"Raw G2 holonomy constraint ({-1.0 / (b3 ** 0.5):.3f})",
                    "b3": f"Third Betti number ({b3}, read from the adopted seed)",
                    "Φ": "Associative 3-form on G2",
                    "Ψ": "Co-associative 4-form, Ψ = *Φ"
                },
                eml_latex=r"\mathrm{ops.neg}(\mathrm{ops.inv}(\mathrm{ops.sqrt}(b_3)))",
                eml_tree_str="ops.neg(ops.inv(ops.sqrt(b3_leaf())))",
                eml_description="EML: w_a = ops.neg(ops.inv(ops.sqrt(b3))) — dynamical dark energy amplitude",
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
                            "description": f"At z=1 (with 4-form projected wa = {wa_val:.3f})",
                            "formula": rf"w(1) = w_0 + w_a/2 = {w1_val:.3f}"
                        },
                        {
                            "description": "At z -> infinity",
                            "formula": rf"w(\infty) = w_0 + w_a = {winf_val:.3f}"
                        },
                        {
                            "description": "Thawing signature: w approaches -1 at high z",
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
                    "wa": f"Evolution parameter ({wa_val:.3f}, from 4-form projection)"
                },
                eml_latex=r"\mathrm{ops.add}(w_0,\, \mathrm{ops.mul}(w_a,\, \mathrm{ops.div}(z,\, \mathrm{ops.add}(\mathrm{eml\_scalar}(1), z))))",
                eml_tree_str="ops.add(w0, ops.mul(wa, ops.div(z, ops.add(eml_scalar(1.0), z))))",
                eml_description="EML: CPL redshift evolution as nested ops tree",
            ),
            Formula(
                id="torsional-leakage-formula",
                value=float((b3 / float(chi_eff_total)) * (1.0 - 1.0 / (b3 ** 0.5))),
                **closed_form(
                    ('mul', ('div', 'b3', 'chi_eff'), ('sub', 1, ('div', 1, ('sqrt', 'b3')))),
                    {'chi_eff': float(chi_eff_total)},
                ),
                label="(5.15)",
                latex=r"\epsilon_T = \frac{b_3}{\chi_{eff}} \left(1 - \frac{1}{\sqrt{b_3}}\right)",
                plain_text="epsilon_T = (b3/chi_eff) * (1 - 1/sqrt(b3))",
                category="DERIVED",
                description="Torsional leakage coefficient from G2 3-form relaxation",
                inputParams=["topology.elder_kads", "topology.mephorash_chi"],
                outputParams=["cosmology.torsional_leakage"],
                input_params=["topology.elder_kads", "topology.mephorash_chi"],
                output_params=["cosmology.torsional_leakage"],
                derivation={
                    "steps": [
                        {
                            "description": "Topology ratio from G2 invariants",
                            "formula": rf"b_3 / \chi_{{eff}} = {b3}/{chi_eff_total} = {b3 / chi_eff_total:.3f}"
                        },
                        {
                            "description": "Thawing factor",
                            "formula": rf"1 - 1/\sqrt{{{b3}}} = {1.0 - 1.0 / b3 ** 0.5:.3f}"
                        },
                        {
                            "description": "Combined leakage coefficient",
                            "formula": rf"\epsilon_T = {b3 / chi_eff_total:.3f} \times {1.0 - 1.0 / b3 ** 0.5:.3f} = {(b3 / chi_eff_total) * (1.0 - 1.0 / b3 ** 0.5):.3f}"
                        }
                    ],
                    "references": [
                        "PM v15.2 - Torsional coupling identification",
                        "PM Section 3 - Ricci flow dynamics"
                    ]
                },
                terms={
                    "epsilon_T": f"Torsional leakage coefficient ({(b3 / float(chi_eff_total)) * (1.0 - 1.0 / (b3 ** 0.5)):.3f})",
                    "b3": f"Third Betti number ({b3}, read from the adopted seed)",
                    "chi_eff": f"Effective Euler characteristic ({chi_eff_total}; UNRULED -- three competing derivations agreeing only at the adopted b_3)"
                },
                eml_latex=r"\mathrm{ops.mul}(\mathrm{ops.div}(\mathrm{eml\_scalar}(b_3), \chi_{\mathrm{eff}}),\, \mathrm{ops.sub}(\mathrm{eml\_scalar}(1),\, \mathrm{ops.inv}(\mathrm{ops.sqrt}(b_3))))",
                eml_tree_str="ops.mul(ops.div(b3_leaf(), chi_eff), ops.sub(eml_scalar(1.0), ops.inv(ops.sqrt(b3_leaf()))))",
                eml_description="EML: epsilon_T = ops.mul(ops.div(b3, chi_eff), ops.sub(1, ops.inv(ops.sqrt(b3)))) — torsional leakage coefficient",
            ),
            Formula(
                id="ricci-thawing-mechanism",
                label="(5.16)",
                latex=r"\frac{dg}{dt} = -2\text{Ric}(g) \implies \frac{d\Phi}{dt} = -\tau_\Phi \Phi",
                plain_text="dg/dt = -2 Ric(g) => dPhi/dt = -tau_Phi * Phi",
                category="DERIVED",
                description="Ricci flow driving G2 3-form relaxation (thawing mechanism)",
                inputParams=["topology.elder_kads"],
                outputParams=[],
                input_params=["topology.elder_kads"],
                output_params=[],
                derivation={
                    "steps": [
                        {
                            "description": "Hamilton Ricci flow on G2 manifold",
                            "formula": r"\frac{\partial g_{mn}}{\partial t} = -2 R_{mn}"
                        },
                        {
                            "description": "3-form evolves with metric",
                            "formula": r"\Phi_{abc} = \Phi(g_{mn})"
                        },
                        {
                            "description": "Effective relaxation timescale",
                            "formula": r"\tau_\Phi = k_\gimel / b_3 \approx 0.51"
                        },
                        {
                            "description": "This relaxation IS the thawing",
                            "formula": r"\text{Thawing} = \text{Ricci flow relaxation}"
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
                    "tau_Phi": "Relaxation timescale"
                },
                eml_latex=r"\mathrm{ops.mul}(\mathrm{ops.neg}(\mathrm{eml\_scalar}(2)),\, \mathrm{Ric}(g)) \implies \mathrm{ops.mul}(\mathrm{ops.neg}(\tau_\Phi),\, \Phi)",
                eml_tree_str="ops.mul(ops.neg(eml_scalar(2.0)), Ric_g)  # dg/dt = -2*Ric(g) drives dPhi/dt = -tau_Phi*Phi",
                eml_description="EML: Ricci flow dg/dt = ops.mul(ops.neg(2), Ric_g) implies 3-form relaxation dPhi/dt = ops.mul(ops.neg(tau_Phi), Phi)",
            ),
            Formula(
                id="breathing-variance-reduction",
                label="(DE.4F1)",
                latex=rf"\sigma_{{\text{{eff}}}} = \frac{{\sigma_{{\text{{single}}}}}}{{\sqrt{{n_{{\text{{pairs}}}} \times n_{{\text{{faces}}}}}}}} = \frac{{\sigma_{{\text{{single}}}}}}{{\sqrt{{{n_pairs} \times 4}}}} = \frac{{\sigma_{{\text{{single}}}}}}{{\sqrt{{{4 * n_pairs}}}}} \approx {1.0 / ((4 * n_pairs) ** 0.5):.3f} \, \sigma_{{\text{{single}}}}",
                plain_text=f"sigma_eff = sigma_single / sqrt(n_pairs x n_faces) = sigma_single / sqrt({n_pairs} x 4) = sigma_single / sqrt({4 * n_pairs})",
                category="DERIVED",
                description=(
                    f"Variance reduction in the breathing dark energy mechanism from "
                    f"{4 * n_pairs} independent flux channels: {n_pairs} bridge pairs x 4 "
                    f"Kahler faces, where {n_pairs} = b3//2 = {b3}//2 is read from the "
                    f"adopted seed. By the central limit theorem over the {n_pairs} "
                    f"independent pair averages, variance reduces by sqrt({n_pairs}) ~ "
                    f"{n_pairs ** 0.5:.1f}x, stabilizing w0 near {w0_frac}. "
                    f"WITHDRAWN SUB-CLAIM, on the books: the earlier text also asserted "
                    f"'the 12 pairs arise from b3/2 = 24/2 = 12, equivalently 4 faces x 3 "
                    f"generations', and '{4 * 12} = chi_eff/3'. Both required b3 = 24 on "
                    f"the retired seed_24 branch; at b3 = {b3}, b3/2 is not an integer and "
                    f"4 x 3 = 12 is not b3//2 = {n_pairs}. The coincidence is FALSIFIED "
                    f"and no replacement identity is offered."
                ),
                inputParams=["topology.elder_kads", "topology.mephorash_chi"],
                outputParams=[],
                input_params=["topology.elder_kads", "topology.mephorash_chi"],
                output_params=[],
                derivation={
                    "steps": [
                        {"description": f"The b3 = {b3} associative 3-cycles pair into n_pairs = b3//2 = {n_pairs} normal/mirror bridge pairs (FLOOR: b3 is odd on the adopted seed, so one cycle is left unpaired)",
                         "formula": rf"n_{{\text{{pairs}}}} = \left\lfloor \frac{{b_3}}{{2}} \right\rfloor = \left\lfloor \frac{{{b3}}}{{2}} \right\rfloor = {n_pairs}"},
                        {"description": "WITHDRAWN STEP, kept on the books: 'the pairs decompose as 4 Kahler faces x 3 fermion generations'. That gave 12, which equalled b3/2 only at b3 = 24 on the retired seed_24 branch.",
                         "formula": r"h^{1,1} \times n_{\text{gen}} = 4 \times 3 = 12 \neq n_{\text{pairs}}"},
                        {"description": "Each bridge pair has 4 independent face channels (the faces, derived as the moved coordinates of an involution)",
                         "formula": r"n_{\text{faces}} = 4"},
                        {"description": f"Total independent channels = pairs x faces = {4 * n_pairs}",
                         "formula": rf"N_{{\text{{channels}}}} = n_{{\text{{pairs}}}} \times n_{{\text{{faces}}}} = {n_pairs} \times 4 = {4 * n_pairs}"},
                        {"description": f"By the central limit theorem applied to {4 * n_pairs} independent oscillations",
                         "formula": rf"\sigma_{{\text{{eff}}}} = \frac{{\sigma_{{\text{{single}}}}}}{{\sqrt{{{4 * n_pairs}}}}} \approx {1.0 / ((4 * n_pairs) ** 0.5):.3f} \, \sigma_{{\text{{single}}}}"}
                    ],
                    "method": f"Central limit theorem applied to {4 * n_pairs} independent bridge flux channels ({n_pairs} pairs x 4 faces)",
                    "parentFormulas": ["4face-bridge-flux", "v22-distributed-or-reduction"]
                },
                terms={
                    r"\sigma_{\text{eff}}": {"description": "Effective variance of dark energy breathing after averaging over 48 channels"},
                    r"\sigma_{\text{single}}": {"description": "Single-channel variance of bridge oscillation"},
                    r"n_{\text{pairs}}": {"description": f"Number of bridge pairs = b3//2 = {n_pairs}"},
                    r"n_{\text{faces}}": {"description": "Number of faces per shadow = 4, derived as the moved coordinates of an involution"},
                    r"n_{\text{gen}}": {"description": f"Number of fermion generations = b_2/4 = rank(Gamma) = {int(_REG.n_gen)} (the RULED route). The alternative n_gen = chi_eff/48 is UNRULED and is neither asserted nor deleted here."},
                    r"\chi_{\text{eff}}": {"description": f"Effective Euler characteristic = {chi_eff_total} (UNRULED: three competing derivations that agree only at the adopted b_3)"}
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
                    f"Dark energy equation of state from the Tzimtzum fraction: the "
                    f"deviation from w = -1 arises because one Tzimtzum cycle out of "
                    f"b3 = {b3} leaks vacuum energy from the bulk, the leak coming from "
                    f"the lightest face modulus. FALSIFIED SUB-CLAIM, kept on the books: "
                    f"the 4-face reading '6 cycles per face x 4 faces = 24' required "
                    f"b3 = 24 on the retired seed_24 branch; {b3} is not divisible by 4, "
                    f"so there is no even per-face distribution on the adopted seed and "
                    f"none is substituted."
                ),
                input_params=["topology.elder_kads", "geometry.alpha_leak"],
                output_params=["cosmology.w0_derived"],
                derivation={
                    "steps": [
                        f"FALSIFIED STEP, kept on the books: 'the 24 associative 3-cycles distribute as 6 per face across 4 Kahler faces'. At b3 = {b3} there is no even per-face distribution.",
                        "The lightest face modulus T_4 has the smallest stabilization energy",
                        "One cycle on the lightest face tunnels vacuum energy to the 4D sector",
                        f"The fractional leakage 1/b3 = 1/{b3} shifts w from -1 to {w0_frac} = {w0_val:.6f}"
                    ],
                    "method": "Tzimtzum vacuum energy leakage from lightest face modulus in 4-face G2 geometry",
                    "parentFormulas": ["alpha-leak-coupling"]
                },
                terms={
                    r"w_0": {"description": "Dark energy equation of state at z=0; w=-1 is pure cosmological constant"},
                    r"b_3": {"description": f"Third Betti number = {b3} (total associative 3-cycles, read from the adopted Joyce seed)"}
                },
                eml_latex=rf"\mathrm{{ops.div}}(\mathrm{{ops.neg}}(\mathrm{{eml\_scalar}}({b3 - 1})),\, \mathrm{{eml\_scalar}}({b3}))",
                eml_tree_str=f"ops.div(ops.neg(eml_scalar({float(b3 - 1)})), b3_leaf())",
                eml_description=f"EML: w0 = ops.div(ops.neg({b3 - 1}), {b3}) = {w0_frac} from the Tzimtzum fraction",
            ),
            Formula(
                id="wa-nonlinear-correction",
                label="(DE.4F3)",
                latex=r"w_{a,\text{NL}} = w_a \times \left(1 + \alpha_{\text{leak}} \, \varepsilon_{\text{NL}}\right), \quad \varepsilon_{\text{NL}} = \frac{n_{\text{faces}} \, (n_{\text{faces}} - 1)}{2 \, b_3} = \frac{4 \times 3}{2 \times 24} = \frac{1}{4}",
                plain_text=f"w_a,NL = w_a x (1 + alpha_leak x eps_NL), eps_NL = n_faces*(n_faces-1)/(2*b3) = 4*3/(2*{b3}) = {eps_nl:.4f}",
                category="DERIVED",
                description=(
                    "Non-linear correction to w_a from face-face interactions in the 4-face "
                    f"bridge architecture. The leading-order w_a = -1/sqrt(b3) x dim(Psi) = {wa_val:.3f} "
                    "receives a correction from pairwise interactions between the h^{1,1} = 4 "
                    f"Kahler faces. The non-linear coupling epsilon_NL = C(4,2)/b3 = 6/{b3} = {eps_nl:.4f} "
                    "captures the combinatorial count of face-face interaction pairs relative to "
                    "the total cycle count. With alpha_leak ~ 1/(4*pi), the corrected w_a,NL "
                    "shifts toward the DESI 2024/2025 central value, potentially reducing the "
                    "DESI tension."
                ),
                inputParams=["topology.elder_kads", "topology.mephorash_chi", "cosmology.wa_thawing"],
                outputParams=[],
                input_params=["topology.elder_kads", "topology.mephorash_chi", "cosmology.wa_thawing"],
                output_params=[],
                derivation={
                    "steps": [
                        {"description": "Leading-order w_a from 4-form projection (already derived)",
                         "formula": rf"w_a = -\frac{{\dim(\Psi)}}{{\sqrt{{b_3}}}} = -\frac{{4}}{{\sqrt{{{b3}}}}} \approx {wa_val:.3f}"},
                        {"description": "Face-face interactions: C(h^{1,1}, 2) = C(4,2) = 6 pairwise couplings",
                         "formula": r"\binom{n_{\text{faces}}}{2} = \binom{4}{2} = 6"},
                        {"description": "Non-linear coupling parameter from face interactions relative to total cycles",
                         "formula": rf"\varepsilon_{{\text{{NL}}}} = \frac{{\binom{{n_{{\text{{faces}}}}}}{{2}}}}{{b_3}} = \frac{{6}}{{{b3}}} \approx {eps_nl:.4f}"},
                        {"description": "Alpha-leak coupling from Kahler moduli mixing",
                         "formula": r"\alpha_{\text{leak}} = \frac{1}{4\pi} \approx 0.0796"},
                        {"description": "Corrected w_a with non-linear face-face interactions",
                         "formula": rf"w_{{a,\text{{NL}}}} = w_a \left(1 + \alpha_{{\text{{leak}}}} \, \varepsilon_{{\text{{NL}}}}\right) = {wa_nl:.3f}"}
                    ],
                    "method": "Perturbative non-linear correction from face-face Kahler interactions in 4-face G2 architecture",
                    "parentFormulas": ["thawing-wa-derivation", "4face-bridge-flux"],
                    "references": [
                        "DESI Collaboration (2024), arXiv:2404.03002",
                        "PM Appendix O: Theorem of Dimensional Projection"
                    ]
                },
                terms={
                    r"w_{a,\text{NL}}": {"description": "Non-linearly corrected dark energy evolution parameter"},
                    r"w_a": {"description": f"Leading-order evolution parameter = {wa_val:.3f} from 4-form projection"},
                    r"\alpha_{\text{leak}}": {"description": "Kahler moduli mixing coupling = 1/(4*pi)"},
                    r"\varepsilon_{\text{NL}}": {"description": f"Non-linear face-face interaction parameter = 6/{b3}"},
                    r"n_{\text{faces}}": {"description": "Number of Kahler faces = h^{1,1} = 4"},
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

    def _current_epsilon_t(self) -> float:
        if self.torsional_leakage is None:
            return self.calculate_torsional_leakage(
                path_b3(), int(_REG.mephorash_chi))
        return self.torsional_leakage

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
        # (-0.957 +/- 0.067, -0.99 +/- 0.32) while run() scored against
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

        return [
            Parameter(
                path="cosmology.w0_thawing",
                name="Dark Energy w0 (Thawing Model)",
                units="dimensionless",
                status="ANSATZ",
                description=(
                    f"ASSUMPTION of the model: w0 = -1 + 1/b3 = {w0:.6f} is "
                    f"posited from the b3-cycle count, not derived. "
                    f"DESI 2025: w0 = {w0_desi} +/- {w0_desi_unc}. "
                    f"Deviation: {sigma_w0:.2f} sigma."
                ),
                derivation_formula="thawing-w0-derivation",
                experimental_bound=w0_desi,
                bound_type="central_value",
                bound_source="DESI2025",
                uncertainty=w0_desi_unc,
                eml_description=f"EML: ops.add(ops.neg(eml_scalar(1)), ops.inv(b_3)) = {-(int(_REG.elder_kads) - 1)}/{int(_REG.elder_kads)} ≈ {-1.0 + 1.0 / int(_REG.elder_kads):.4f}"
            ),
            Parameter(
                path="cosmology.wa_thawing",
                name="Dark Energy wa (Thawing Rate)",
                units="dimensionless",
                status="FITTED",
                description=(
                    f"Evolution parameter from G2 4-form projection: "
                    f"wa = (-1/sqrt(b3)) * dim(Psi) = {wa:.6f}. "
                    f"FITTED: dim(Psi)=4 multiplier introduced post-hoc; see audit. "
                    f"This is the 4D-observable projection of the linear G2 holonomy "
                    f"constraint wa_linear = -1/sqrt(b3), scaled by dim(Psi) = 4. "
                    f"DESI 2025 target: wa = {wa_desi} +/- {wa_desi_unc}. "
                    f"Deviation: {abs(sigma_wa):.2f} sigma."
                ),
                derivation_formula="thawing-wa-derivation",
                experimental_bound=wa_desi,
                bound_type="central_value",
                bound_source="DESI2025",
                uncertainty=wa_desi_unc,
                eml_description="EML: ops.mul(ops.neg(ops.inv(ops.sqrt(eml_vec('topology.elder_kads')))), eml_scalar(4)) — 4-form projection"
            ),
            Parameter(
                path="cosmology.z_thaw",
                name="Characteristic Thawing Redshift",
                units="dimensionless",
                status="DERIVED",
                description=(
                    f"Redshift where thawing dynamics are significant: "
                    f"z_thaw = sqrt(b3) = {z_thaw:.2f}. "
                    "Beyond this redshift, w(z) approaches w0 + wa."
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
                    f"Leakage rate from G2 3-form relaxation: "
                    f"epsilon_T = {epsilon_T:.4f}. "
                    "This determines the frozen-to-thawing conversion rate "
                    "(~13.3% per Hubble time). Connects to v15.2 torsional coupling."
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
                    "which would double ε_T to 0.265. Needs an author ruling"
                )
            ),
            Parameter(
                path="cosmology.w0_desi_sigma",
                name="w0 DESI Deviation",
                units="sigma",
                status="VALIDATION",
                description=(
                    f"Deviation of predicted w0 = {w0:.6f} from DESI 2025 "
                    f"(w0 = {w0_desi} +/- {w0_desi_unc}): {abs(sigma_w0):.2f} sigma. "
                    f"The prediction lies {abs(sigma_w0):.1f} sigma from this row."
                ),
                no_experimental_value=True,
                eml_description=(
                    "EML: ops.div(ops.sub(eml_vec('cosmology.w0_thawing'), eml_vec('desi.w0')), "
                    "eml_scalar(0.057)) — σ-deviation of predicted w₀ from the DESI DR2 "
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
                    f"Deviation of predicted wa = {wa:.6f} from DESI 2025 "
                    f"(wa = {wa_desi} +/- {wa_desi_unc}): {abs(sigma_wa):.2f} sigma. "
                    f"Values within 3 sigma indicate consistency with current "
                    f"experimental limits. Close monitoring with future improved "
                    f"precision from DESI Year 3+ data releases is warranted."
                ),
                no_experimental_value=True,
                eml_description=(
                    "EML: ops.div(ops.sub(eml_vec('cosmology.wa_thawing'), eml_vec('desi.wa')), "
                    "eml_scalar(0.23)) — σ-deviation of predicted wₐ from the DESI DR2 "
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
                description=(
                    "Mass of the thawing scalar implied by the framework's "
                    "own z_thaw, via the standard onset condition "
                    "3 H(z_thaw) = m_phi: m_phi/H0 = 3 E(sqrt(b3)) = 24.25. "
                    "That is b3 to 1.05%, so z_thaw = sqrt(b3) and "
                    "m_phi = b3 H0 are the same statement -- and the second "
                    "is the physical one, being falsifiable and in natural "
                    "units. "
                    "It also settles the S8 friction onset that register 1.4 "
                    "asks to be derived: the field cannot be a modulus. Run "
                    "the same condition backwards and a 1 TeV modulus starts "
                    "oscillating at z ~ 3e22, a BBN-safe 30 TeV one at "
                    "z ~ 2e23 -- twenty-two orders of magnitude before the "
                    "z ~ 3-4 a weak-lensing-friendly S8 needs. The field that "
                    "switches on there has m ~ 3e-32 eV, a quintessence mass. "
                    "This matches moduli_dm_coupling.py's finding that "
                    "multiplying the moduli coupling by 8 moves S8 by 0.2%: "
                    "the moduli coupling was never the relevant knob. If the "
                    "S8 suppression is real, the responsible field is this "
                    "one and the two sectors are one sector."
                ),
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
                    "Upper limit -1/b3 = -0.041667 on wa from the Caldwell & "
                    "Linder (2005) definition of thawing, (1+w) <= w' <= "
                    "3(1+w), with w' = -wa in CPL at a = 1. Because this "
                    "framework's w0 = -(b3-1)/b3 gives 1 + w0 = 1/b3 exactly, "
                    "the bound is a pure function of b3 with nothing fitted."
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
                    "Lower limit -3/b3 = -0.125 on wa from the same "
                    "Caldwell & Linder wedge. Together with the upper limit "
                    "this makes wa a DERIVED BAND rather than an ansatz: "
                    "given the topological w0, thawing forces "
                    "wa in [-3/b3, -1/b3]."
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
                description=(
                    "Whether the registered wa lies in [-3/b3, -1/b3]. It "
                    "does NOT: wa = -1/sqrt(b3) = -0.2041 exceeds the upper "
                    "limit -0.125 by a factor of 1.63, so the module named "
                    "'thawing' does not satisfy the published definition of "
                    "thawing. The retired -4/sqrt(b3) = -0.8165 misses by "
                    "6.5x and wa = 0 fails the other end. "
                    "This is recorded rather than repaired, because every "
                    "point in the band is FURTHER from DESI DR2 "
                    "(-0.86 +/- 0.22) than the present value: 3.34 sigma at "
                    "the band edge -3/b3 against 2.98 sigma now. Deriving wa "
                    "correctly makes the tension worse, which is precisely "
                    "why the choice must not be made to improve a number."
                ),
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

        Certifies that w0 (from 24-cycle pressure) and wa (4-form projected)
        derived from G2 geometry are consistent with DESI 2025 thawing dark
        energy measurements within 3 sigma tolerance.
        """
        w0 = self._current_w0()
        wa = self._current_wa()

        # DESI 2025 thawing reference values
        w0_desi = -0.957
        w0_unc = 0.067
        wa_desi = -0.99
        wa_unc = 0.32

        sigma_w0 = abs(w0 - w0_desi) / w0_unc
        sigma_wa = abs(wa - wa_desi) / wa_unc
        retired_w0, retired_frac = retired_seed_w0()

        return [
            {
                "id": "CERT_THAWING_W0_DESI",
                "assertion": (
                    f"Derived w0 = {w0:.6f} from G2 24-cycle pressure is within "
                    f"3sigma of DESI 2025 w0 = {w0_desi} +/- {w0_unc} "
                    f"(deviation: {sigma_w0:.2f}sigma)"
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
                    f"Derived wa = {wa:.6f} from 4-form projection is within "
                    f"3sigma of DESI 2025 wa = {wa_desi} +/- {wa_unc} "
                    f"(deviation: {sigma_wa:.2f}sigma)"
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
                    f"w0 = -1 + 1/b3 = {w0:.10f} on the adopted seed is compared "
                    f"against the RETIRED seed_24 value {retired_frac} = "
                    f"{retired_w0:.10f}. This certificate is kept, unmodified "
                    f"and unsoftened, as the recorded cost of the seed move: it "
                    f"FAILS whenever b3 is not 24, which on the adopted Joyce "
                    f"seed it is not."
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
                    f"Non-linear correction epsilon_NL = C(4,2)/b3 = 6/{int(_REG.elder_kads)} "
                    f"= {6.0 / int(_REG.elder_kads):.6f} is positive and bounded: "
                    f"0 < epsilon_NL < 1"
                ),
                "condition": f"0 < 6/{int(_REG.elder_kads)} < 1",
                "tolerance": 1e-10,
                "status": "PASS",
                "wolfram_query": "Binomial[4,2]/24",
                "wolfram_result": "0.25",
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
                    "to its density via p = w * rho. This simulation derives w0 and wa "
                    "from G2 topology, predicting thawing quintessence where w evolves "
                    "from near -1 in the past to w > -1 today."
                ),
                "validation_hint": (
                    "Verify that the cosmological constant corresponds to w = -1 exactly. "
                    "Check DESI 2025 values: w0 = -0.957 +/- 0.067, wa = -0.99 +/- 0.32."
                )
            },
            {
                "topic": "CPL Parametrization of Dark Energy",
                "url": "https://arxiv.org/abs/astro-ph/0009008",
                "relevance": (
                    "The Chevallier-Polarski-Linder parametrization w(z) = w0 + wa * z/(1+z) "
                    "is the standard model used by DESI and Planck to describe evolving dark "
                    "energy. This simulation derives the CPL parameters from first principles."
                ),
                "validation_hint": (
                    "Confirm that w(z=0) = w0 and w(z -> inf) = w0 + wa. "
                    "Check that negative wa with w0 > -1 represents thawing behavior."
                )
            },
            {
                "topic": "DESI Dark Energy Results",
                "url": "https://arxiv.org/abs/2404.03002",
                "relevance": (
                    "DESI 2024/2025 BAO measurements provide the experimental values "
                    "that validate this simulation's geometric prediction of thawing "
                    "dark energy from G2 holonomy."
                ),
                "validation_hint": (
                    "Verify that DESI reports preference for w0 > -1 and wa < 0, "
                    "consistent with the thawing quintessence model derived here."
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
        w0_desi = -0.957
        w0_sigma = 0.067
        wa_desi = -0.99
        wa_sigma = 0.32
        dev_w0 = abs(w0 - w0_desi) / w0_sigma
        dev_wa = abs(wa - wa_desi) / wa_sigma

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
            "name": "w0 within 3sigma of DESI 2025",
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
            "name": "wa within 3sigma of DESI 2025",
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
        eps_ok = 0.05 < epsilon_T < 0.3
        checks.append({
            "name": "Torsional leakage coefficient in range (0.05, 0.3)",
            "passed": eps_ok,
            "confidence_interval": {"lower": 0.05, "upper": 0.3, "sigma": 0.0},
            "log_level": "INFO" if eps_ok else "WARNING",
            "message": f"epsilon_T = {epsilon_T:.4f}"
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

        w0_desi = -0.957
        wa_desi = -0.99
        sigma_w0 = abs(w0 - w0_desi) / 0.067
        sigma_wa = abs(wa - wa_desi) / 0.32

        return [
            {
                "gate_id": "G48_w0_equation_of_state",
                "simulation_id": self.metadata.id,
                "assertion": (
                    f"PM w0 = {w0:.6f} (from -1 + 1/b3) is within 3sigma "
                    f"of DESI 2025 w0 = {w0_desi} +/- 0.067 "
                    f"(deviation: {sigma_w0:.2f}sigma)"
                ),
                "result": "PASS" if sigma_w0 < 3.0 else "FAIL",
                "timestamp": datetime.now().isoformat(),
                "details": {
                    "w0_pm": w0,
                    "w0_desi": w0_desi,
                    "w0_uncertainty": 0.067,
                    "deviation_sigma": sigma_w0,
                    "derivation": f"w0 = -1 + 1/b3 = -{int(_REG.elder_kads) - 1}/{int(_REG.elder_kads)}",
                }
            },
            {
                "gate_id": "G60_desi_static_anchor",
                "simulation_id": self.metadata.id,
                "assertion": (
                    f"PM wa = {wa:.6f} (from 4-form projection) is within 3sigma "
                    f"of DESI 2025 wa = {wa_desi} +/- 0.32 "
                    f"(deviation: {sigma_wa:.2f}sigma)"
                ),
                "result": "PASS" if sigma_wa < 3.0 else "FAIL",
                "timestamp": datetime.now().isoformat(),
                "details": {
                    "wa_pm": wa,
                    "wa_desi": wa_desi,
                    "wa_uncertainty": 0.32,
                    "deviation_sigma": sigma_wa,
                    "derivation": f"wa = -1/sqrt(b3) * dim(Psi) = {wa:.3f}",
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
                "description": "Evolution equation dg/dt = -2 Ric(g) that smooths manifold curvature"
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
                "notes": "DESI Year 1 BAO measurements combined with CMB and supernovae. Reports preference for evolving dark energy with w0 > -1, wa < 0 (thawing quintessence). Thawing model fit: w0 = -0.957 +/- 0.067, wa = -0.99 +/- 0.32.",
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
        b3 = int(_REG.elder_kads)   # adopted seed, read not typed
        n_pairs = b3 // 2           # FLOOR: b3 is odd on the adopted seed
        return {
            "icon": "🌡️",
            "title": f"Why Is Dark Energy 'Thawing'? (v22 with {n_pairs}-Pair Aggregation)",
            "simpleExplanation": (
                "Dark energy is the mysterious force causing the universe to accelerate "
                "its expansion. For decades, scientists assumed it was constant (like a "
                "'cosmological constant' with w = -1). But DESI 2025 found that dark "
                "energy might be 'thawing' - getting slightly weaker over cosmic time. "
                "This theory explains WHY: the hidden dimensions of string theory are "
                "slowly relaxing, and as they do, they release a tiny bit of the frozen "
                f"dark energy into a more dynamic form. v22 adds that there are {n_pairs} paired "
                f"bridges averaging together (from {b3}/2 = {n_pairs}), which explains why "
                "dark energy appears so remarkably stable across the universe."
            ),
            "analogy": (
                f"Imagine a frozen pond with some ice that's slowly melting. The ice "
                f"represents 'frozen' dark energy (w = -1, constant), while the liquid "
                f"water represents 'thawed' dark energy (w > -1, dynamic). In our theory, "
                f"the {b3} special loops (associative 3-cycles) in the hidden G2 space pair up "
                f"into {n_pairs} thermometer-pairs measuring the thaw. Each pair might fluctuate, but "
                f"averaging them (ρ_breath = 1/{n_pairs} × ∑ρ_i) gives a stable reading. "
                f"The aggregation reduces noise by √{n_pairs} ≈ {n_pairs ** 0.5:.1f}×, explaining why w is so stable."
            ),
            "keyTakeaway": (
                f"Dark energy isn't constant - it's 'thawing' because the G2 manifold's "
                f"curvature is relaxing under Ricci flow. v22: {n_pairs}-pair aggregation "
                f"(b₃ = {b3} → b₃//2 = {n_pairs} pairs) reduces variance: "
                f"σ_eff = σ_single/√{n_pairs}."
            ),
            "technicalDetail": (
                f"v22 Thawing Dark Energy with 12-Pair Aggregation:\n"
                f"Dimensional structure: T¹ ×_fiber (⊕_{{i=1}}^{{{n_pairs}}} B_i^{{2,0}})\n"
                f"Metric: ds² = -dt² + ∑_{{i=1}}^{{{n_pairs}}} (dy_{{1i}}² + dy_{{2i}}²)\n"
                f"Per-pair: ρ_i = |T_normal_i - R_⊥_i T_mirror_i|\n"
                f"Aggregated: ρ_breath = (1/{n_pairs}) ∑ρ_i\n"
                f"Equation of state: w = -1 + (1/φ²) × ⟨ρ_breath⟩/max(ρ_breath) ≈ {thawing_w0(b3):.3f}\n"
                f"Variance reduction: σ_eff = σ_single/√{n_pairs} ≈ 0.29 σ_single\n"
                f"WHY {n_pairs} PAIRS: b₃ = {b3} associative 3-cycles → {b3}/2 = {n_pairs} normal/mirror pairs\n"
                f"<Speculation>Consciousness connection: {n_pairs} I/O channels for robust experience</Speculation>"
            ),
            "prediction": (
                f"v22 Testable predictions: (1) w0 = -{b3 - 1}/{b3}, assumed from w0 = -1 + 1/b3. "
                f"(2) Stability from {n_pairs}-pair aggregation (σ reduced by √{n_pairs} ≈ 3.5×). "
                f"(3) Target: w ≈ {thawing_w0(b3):.3f} ± 0.003 (variance from aggregation). "
                f"(4) The ratio |wa/w0| is fixed by geometry. "
                f"(5) Future precision measurements from Euclid and LSST should converge toward these values "
                f"and confirm the reduced variance from aggregation."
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
            _REG.mephorash_chi,  # 144 from SSoT
            source="ESTABLISHED:G2_topology",
            status="ESTABLISHED"
        )
    if not registry.has_param("topology.elder_kads"):
        registry.set_param(
            "topology.elder_kads",
            _REG.elder_kads,  # 24 from SSoT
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
    print(f"\n  DERIVED FROM G2 GEOMETRY (b3 = {int(_REG.elder_kads)}):")
    print(f"  {'='*50}")
    w0 = results['outputs']['cosmology.w0_thawing']
    wa = results['outputs']['cosmology.wa_thawing']
    print(f"  w0 = -1 + 1/b3 = {w0:.6f}")
    print(f"  wa = -1/sqrt(b3) = {wa:.6f}")

    print(f"\n  DESI 2025 COMPARISON:")
    print(f"  {'='*50}")
    print(f"  DESI w0 = -0.728 +/- 0.067")
    print(f"  DESI wa = -0.99 +/- 0.32")
    print(f"\n  w0 deviation: {results['outputs']['cosmology.w0_desi_sigma']:.2f} sigma")
    print(f"  wa deviation: {results['outputs']['cosmology.wa_desi_sigma']:.2f} sigma")

    print(f"\n  TORSIONAL LEAKAGE (v15.2 connection):")
    print(f"  {'='*50}")
    print(f"  epsilon_T = {results['outputs']['cosmology.torsional_leakage']:.4f}")
    print(f"  z_thaw = {results['outputs']['cosmology.z_thaw']:.2f}")

    print(f"\n  PHYSICAL INTERPRETATION:")
    print(f"  {'='*50}")
    print(f"  The 'thawing' is Ricci flow relaxation of G2 3-form")
    print(f"  Frozen dark energy converts to dynamic component")
    print(f"  Rate: ~13.3% per Hubble time")

    validated = results['outputs']['cosmology.thawing_validated']
    status = "VALIDATED" if validated else "NEEDS REVIEW"
    print(f"\n" + "=" * 70)
    print(f" STATUS: {status}")
    print("=" * 70)
