"""Derivation text for the geometry.* rows that do not move with the anchor.

GeometricAnchors is evaluated at ANCHOR_FIT = 24, and its rows used to carry one
default text saying so. These rows give the same value at any anchor, so that
text was false for them. tests/test_anchor_free_rows.py measures the set.
"""

from metaphysica.simulations.PM.geometry.dimension_rows import DIMENSION_DERIVATIONS

__all__ = ["ANCHOR_FREE_DERIVATIONS"]

_FIXED = "A fixed number in the code (%s), not derived. Does not depend on b3."
_DIMENSION = "Dimension arithmetic: %s. Does not depend on b3."
_BULK = _DIMENSION % "%s, from the ruled bulk dimension 26 (fork bulk_signature)"

ANCHOR_FREE_DERIVATIONS = {
    **DIMENSION_DERIVATIONS,
    # Arithmetic on the ruled dimensions.
    "D_ancestral_total": _BULK % "26",
    "D_compact": _BULK % "26 - 4 = 22",
    "D_shadow_total": _BULK % "26 / 2 = 13",
    "D_shadow": _BULK % "13 - 1 = 12",
    "D_shadow_space": _BULK % "13 - 1 = 12",
    "D_eff": _BULK % "the shadow dimension 13",
    "D_external_total": _DIMENSION % "13 - 7 = 6",
    "D_visible_total": _DIMENSION % "4, the observed spacetime dimension",
    "spinor_26d": _BULK % "Weyl spinor of Cl(24,2), 2^(26/2 - 1) = 4096",
    "spinor_13d": _BULK % "2^(12/2) = 64",
    "pneuma_components": _FIXED % "64, equal to the 13D spinor dimension",
    "spinor_4d": _DIMENSION % "2^(4/2) = 4",
    "spinor_reduction_factor": _BULK % "4096 / 4 = 1024",
    # Mathematical constants.
    "phi": "The golden ratio (1 + sqrt 5)/2. Does not depend on b3.",
    "theta_45deg": "The angle pi/4. Does not depend on b3.",
    "a_swampland": "sqrt(2/3) times the golden ratio. Does not depend on b3.",
    # Literals.
    "h11": _FIXED % "h11 = 4, off-path TCS Hodge data",
    "h21": _FIXED % "h21 = 0, off-path TCS Hodge data",
    "h31": _FIXED % "h31 = 68, off-path TCS Hodge data",
    "f_heh": _FIXED % "9/2",
    "s_mem": _FIXED % "45.714 x 7/8",
    "s8_viscosity_scale": _FIXED % "0.01",
    "flux_reduction": _FIXED % "2",
    "m_KK_central": _FIXED % "5.0",
    "tau_proton": _FIXED % "1e36",
    "k_LISA_typical": _FIXED % "0.001",
    # Values read from elsewhere, and one that is only its cap.
    "Omega_Lambda": (
        "The formula is min(bare x factor, 0.7), and the cap is what is "
        "published: 0.7 is a fixed number, not a derived one, at the anchor "
        "24 and at the live b3."),
    "H0_tension_ratio": (
        "Ratio of two inputs, H0_local / H0_early. Does not depend on b3."),
    "w_zero": (
        "Read from the dark-energy mechanism in force "
        "(cosmology.late_time_routes), not computed at the anchor."),
    "eta_baryon": (
        "Read from cosmology.baryon_asymmetry, not computed at the anchor."),
}
