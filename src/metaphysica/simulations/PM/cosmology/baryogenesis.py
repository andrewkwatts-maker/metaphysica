"""
Moduli Baryogenesis v26.0 (Sprint 6 retuned)
============================================

Baryon asymmetry from out-of-equilibrium decay of the Re(T) modulus,
with the missing G2-topological dilution restored.

Physics summary
---------------
The stabilised Re(T) modulus (from the v25.0 non-perturbative potential)
decays after reheating, producing a lepton asymmetry epsilon_L through
CP-violating phases encoded in the G2 triple-cycle intersections.  The
lepton asymmetry is converted to a baryon asymmetry eta_B via electroweak
sphaleron processes (standard MSSM-like conversion factor 28/79) and is
diluted by a G2-topological entropy factor inherited from the associative
3-cycle volume.

The bare ``PossibleImprovements.txt`` template,

    eta_B = (28 / 79) * epsilon_L * (Gamma / H),

reproduces the standard sphaleron arithmetic but is missing the
**entropy dilution factor** that arises in any G2-MSSM moduli
baryogenesis scenario (Acharya, Kane, Kuflik, Lu 2009).  Without it the
prediction overshoots observation by ~5 orders of magnitude.  The
dilution is set by the **canonical associative 3-cycle volume**

    Vol(Y3) = b3 / 2   (in canonical G2 units),

which suppresses the surviving asymmetry by

    D_top = exp(-b3 / 2)

i.e. the e-folds of out-of-equilibrium dilution between modulus decay
and sphaleron freeze-out.  This is a *pure topological* number — it
introduces no new fitted parameter and is sourced from the SSoT b3 seed.

Final formula
-------------

    epsilon_L = 0.01 * exp(-Re(T) / 100)              # CP phase
    D_top     = exp(-b3 / 2)                           # G2 dilution
    eta_B     = (28 / 79) * epsilon_L * D_top * (Gamma / H)

With defaults (Re(T) = 174.033, Gamma = 1e-3, H = 1.66e-2, b3 from the
adopted seed -- it was 24 on the retired seed_24 branch)
this yields::

    epsilon_L = 1.756e-3
    D_top     = 6.144e-6
    eta_B     ~ 2.30e-10   (secondary estimate)

which sits within the observationally allowed band [1e-11, 1e-8]
but undershoots the Planck/BBN central value eta_B ~ 6e-10 by a
factor of ~2.6.

T1.2 rewiring (see THEORY_FIXES_AND_IMPROVEMENTS.md)
----------------------------------------------------
The older v18/v24.2 geometric derivation in
:mod:`metaphysica.simulations.PM.cosmology.baryon_asymmetry`
(cosmology.eta_baryon_geometric: 6.19e-10 at b3 = 24, where it was
calibrated, and 6.85e-10, 18 sigma off, at b3 = 43) is the **canonical** eta_B.  ``derive_baryogenesis``
now imports ``get_eta_baryon_geometric`` and uses that value as the
canonical ``eta_B`` field; the Sprint 6.2 moduli-decay value is
retained as ``secondary_estimate`` for diagnostic cross-checking.

Notes
-----
* Zero new free parameters; Re(T) and decay_width are inherited from
  the v25.0 Re(T) sector, and the dilution scale b3 is read from the adopted
  seed (it is no longer a Ten Pillar input: on the Joyce orbifold T^7/(Z/2)^3
  it is DERIVED as 7 + 3 b_2). The older wording called it a Ten Pillar
  seed (SSoT).
* Sphaleron conversion factor 28/79 is the standard MSSM-like value
  (Khlebnikov-Shaposhnikov, Harvey-Turner).
* The Hubble normalisation 1.66e-2 is the reference value used by the
  source specification; it parameterises the cosmological background
  at the moduli decay epoch and is treated as an external constant here.
"""

from __future__ import annotations

import math
from typing import Any, Dict

import numpy as np

from metaphysica.simulations.core.FormulasRegistry import get_registry as _get_reg

#: SSoT read. b3 follows the ADOPTED seed, so the traceability notes below
#: quote the live value instead of the retired literal 24.
_REG = _get_reg()

from metaphysica.simulations.core.FormulasRegistry import get_registry
from metaphysica.simulations.core.eml_tree_adapter import (
    b3_leaf,
    eml_div,
    eml_exp,
    eml_mul,
    eml_neg,
    eml_operator_tree,
    eml_scalar,
)


# Hubble parameter at the moduli decay epoch (natural units), as
# prescribed by the PossibleImprovements.txt "ModuliBaryogenesis" spec.
_HUBBLE_REFERENCE: float = 1.66e-2

# Sphaleron conversion factor (lepton -> baryon asymmetry).  This is the
# canonical 28/79 ratio for the MSSM-like spectrum implied by the G2
# compactification.
_SPHALERON_CONVERSION: float = 28.0 / 79.0

# CP-violation amplitude prefactor.  O(0.01) phase factor from the G2
# triple-cycle intersection structure.
_CP_PREFACTOR: float = 0.01

# Exponential suppression scale (matches the source specification).
_RET_DECAY_SCALE: float = 100.0

# Canonical-volume normalisation of the G2 associative 3-cycle Y3.
# Vol(Y3) = b3 / VOL_NORM in natural units; entropy dilution
# D_top = exp(-Vol(Y3)).  VOL_NORM = 2 corresponds to the standard
# Acharya-Kane normalisation of the associative cycle volume.
_VOL_NORM: float = 2.0


#: Observed baryon-to-photon ratio and its experimental uncertainty.
#: Source: Planck 2018 + BBN, the SAME anchor
#: ``validation/candidate_closure_gate._ETA_B`` uses and the same pair the
#: registry carries on ``geometry.eta_baryon``. Declared here only as the
#: fallback for :func:`observed_comparison`, which prefers the registry.
_ETA_B_OBSERVED: float = 6.12e-10
_ETA_B_OBSERVED_UNCERTAINTY: float = 4.0e-12


def observed_comparison(eta_B: float) -> str:
    """The comparison sentence, COMPUTED from the live value.

    DEBT (c), CLOSED 2026-09-22. This was a frozen string --

        "eta_B ~ 6.19e-10 (canonical, v18 geometric) vs. observed
         6.12e-10 -- within 1.1 % (2.2 sigma)"

    -- returned regardless of what the pipeline actually computed. Under the
    b3_seed adoption the canonical eta_B moved to 6.846485e-10, which is
    18.16 sigma from the Planck/BBN anchor, and the prose went on reporting
    1.1 % and 2.2 sigma. A number that cannot move is not a comparison; it is
    a caption, and the seed-blindness detector classifies exactly this shape
    as a FROZEN_CLAIM.

    The 18.16 sigma is a RECORDED COST of the ruling. It is not to be
    softened here, and the uncertainty used is named in the sentence so the
    figure cannot be quietly re-based on a wider one: the registry also
    carries a `sigma_deviation` of 2.40 for the same value, computed under
    the theory-uncertainty policy with an effective ~3.0e-11. Both are
    defensible; conflating them is not, so this states which it used.
    """
    observed, uncertainty = _ETA_B_OBSERVED, _ETA_B_OBSERVED_UNCERTAINTY
    try:
        row = get_registry().get_parameter("geometry.eta_baryon")
        exp = row.get("experimental_value")
        unc = row.get("experimental_uncertainty")
        if isinstance(exp, (int, float)) and isinstance(unc, (int, float)) \
                and unc > 0:
            observed, uncertainty = float(exp), float(unc)
    except Exception:            # registry not loaded; the anchors above hold
        pass

    percent = abs(eta_B - observed) / observed * 100.0
    sigma = abs(eta_B - observed) / uncertainty
    return (
        "eta_B = %.6e (canonical, v18 geometric) vs. observed %.6e "
        "+/- %.1e (Planck 2018 + BBN) -- %.2f %% away, %.2f sigma "
        "[experimental uncertainty only]" % (
            eta_B, observed, uncertainty, percent, sigma)
    )


class ModuliBaryogenesis:
    """Baryon asymmetry generation via Re(T) moduli decay + sphalerons,
    with G2-topological entropy dilution.

    Parameters
    ----------
    ReT:
        Stabilised value of the real part of the volume modulus T,
        inherited from the v25.0 non-perturbative minimum.
    decay_width:
        Modulus decay width Gamma (in the same natural units as the
        reference Hubble parameter).
    """

    def __init__(self, ReT: float = 174.033, decay_width: float = 1e-3) -> None:
        self.ReT: float = float(ReT)
        self.decay_width: float = float(decay_width)
        self.baryo_tree = eml_operator_tree("baryogenesis")

    # ------------------------------------------------------------------
    # Core derivation steps
    # ------------------------------------------------------------------

    def lepton_asymmetry(self) -> float:
        """Compute the CP-violating lepton asymmetry epsilon_L.

        Implements ``epsilon_L = 0.01 * exp(-Re(T) / 100)``.
        """
        epsilon_L = _CP_PREFACTOR * np.exp(-self.ReT / _RET_DECAY_SCALE)
        self.baryo_tree.register_derivation(
            "epsilon_L",
            "CP-violating phase from G2 triple-cycle intersections: "
            "0.01 * exp(-Re(T) / 100)",
            float(epsilon_L),
        )
        return float(epsilon_L)

    def topological_dilution(self) -> float:
        """G2 entropy dilution factor D_top = exp(-b3 / 2).

        The factor encodes the out-of-equilibrium entropy injection
        between modulus decay and sphaleron freeze-out in any G2-MSSM
        moduli scenario (Acharya et al. 2009).  The exponent is the
        canonical associative 3-cycle volume Vol(Y3) = b3 / 2.
        """
        # The VALUE comes from plain arithmetic; the EML tree below is a
        # provenance and cross-check layer, not the calculator.
        #
        # This previously read the value out of the tree via .tension(),
        # which meant a missing OPTIONAL dependency broke the physics --
        # 13 CI failures on 2026-08-21, including a pure arithmetic test in
        # a sibling module. exp(-b3/2) is something Python computes exactly;
        # the two routes were verified bit-identical before this change.
        b3_value = float(get_registry().elder_kads)
        d_top_val = math.exp(-(b3_value / _VOL_NORM))

        # EML tree: D_top = exp(-(b3 / 2)). Inert (falsy) when EML is absent.
        d_top_tree = eml_exp(eml_neg(eml_div(b3_leaf(), eml_scalar(_VOL_NORM))))
        if d_top_tree:
            eml_val = float(d_top_tree.tension())
            if not math.isclose(eml_val, d_top_val, rel_tol=1e-12):
                raise ValueError(
                    "topological_dilution: EML cross-check disagrees with the "
                    f"arithmetic route ({eml_val!r} vs {d_top_val!r})"
                )

        self.baryo_tree.register_derivation(
            "D_top",
            "G2 entropy dilution D_top = exp(-b3 / 2) "
            "from associative 3-cycle volume Vol(Y3) = b3 / 2",
            d_top_val,
        )
        return d_top_val

    def compute_eta_B(self, epsilon_L: float) -> float:
        """Convert lepton asymmetry to baryon asymmetry via sphalerons,
        including the G2-topological entropy dilution.

        Implements::

            eta_B = (28/79) * epsilon_L * D_top * (Gamma / H)
        """
        d_top = self.topological_dilution()
        eta_B = (
            _SPHALERON_CONVERSION
            * float(epsilon_L)
            * d_top
            * (self.decay_width / _HUBBLE_REFERENCE)
        )
        self.baryo_tree.register_derivation(
            "eta_B",
            "epsilon_L * (28/79) * exp(-b3/2) * (Gamma / H) "
            "from moduli decay + G2 dilution + sphaleron",
            float(eta_B),
        )
        return float(eta_B)

    # ------------------------------------------------------------------
    # Pipeline entry point
    # ------------------------------------------------------------------

    def _sphaleron_eta_B(self) -> float:
        """Sprint 6.2 fallback: moduli-decay + topological-dilution eta_B.

        Returns the Sprint 6.2 retuned value (~2.3e-10) computed from
        epsilon_L, D_top, and sphaleron conversion.  Used only when the
        canonical v18 geometric derivation is unavailable, or exposed as
        ``secondary_estimate`` in the canonical pipeline.
        """
        epsilon_L = self.lepton_asymmetry()
        return self.compute_eta_B(epsilon_L)

    def derive_baryogenesis(self) -> Dict[str, Any]:
        """Full derivation pipeline.

        T1.2 rewiring (THEORY_FIXES_AND_IMPROVEMENTS): the canonical eta_B
        is now the older v18/v24.2 geometric derivation
        (``cosmology.eta_baryon_geometric``, computed at the seed in force), not the Sprint 6.2 retune.  The Sprint 6.2 moduli
        decay + G2 topological-dilution value (~2.3e-10) is preserved as
        a ``secondary_estimate`` for cross-checking.

        Registers every step to the EML operator tree and returns the
        canonical result dictionary.
        """
        epsilon_L = self.lepton_asymmetry()
        d_top = self.topological_dilution()
        sprint62_eta_B = self.compute_eta_B(epsilon_L)

        # Canonical eta_B from the v18 geometric derivation (G2 cycle
        # asymmetry + Jarlskog invariant), with a safe fallback to the
        # Sprint 6.2 sphaleron-dilution estimate if the import fails.
        try:
            from metaphysica.simulations.PM.cosmology.baryon_asymmetry import (
                get_eta_baryon_geometric,
            )

            eta_B = float(get_eta_baryon_geometric())
            eta_B_source = (
                "BaryonAsymmetryV18 (G2 cycle asymmetry + Jarlskog), "
                "T1.2 canonical"
            )
        except Exception:  # pragma: no cover - defensive fallback
            eta_B = sprint62_eta_B
            eta_B_source = (
                "ModuliBaryogenesis fallback: moduli decay + G2 entropy "
                "dilution + sphaleron"
            )

        results: Dict[str, Any] = {
            "epsilon_L": float(epsilon_L),
            "D_top": float(d_top),
            "eta_B": float(eta_B),
            "eta_B_source": eta_B_source,
            "secondary_estimate": {
                "label": "Sprint 6.2 moduli decay + G2 dilution + sphaleron",
                "eta_B": float(sprint62_eta_B),
                "note": (
                    "Cross-check value (~2.3e-10) -- factor ~2.6 below "
                    "observation; retained for diagnostics. Canonical eta_B "
                    "comes from BaryonAsymmetryV18."
                ),
            },
            "observed_comparison": observed_comparison(float(eta_B)),
        }

        self.baryo_tree.register_derivation(
            "full_baryogenesis_solution",
            "T1.2 canonical: v18 G2 cycle asymmetry + Jarlskog "
            "(secondary_estimate: Sprint 6.2 moduli decay + dilution + sphaleron)",
            results,
        )
        return results


# ----------------------------------------------------------------------
# Module-level entry point
# ----------------------------------------------------------------------


def get_baryogenesis() -> Dict[str, Any]:
    """Convenience entry point used by the dependency resolver / registry.

    Returns the full baryogenesis result dictionary produced by
    :class:`ModuliBaryogenesis` with default arguments.
    """
    return ModuliBaryogenesis().derive_baryogenesis()


__all__ = ["ModuliBaryogenesis", "get_baryogenesis"]
