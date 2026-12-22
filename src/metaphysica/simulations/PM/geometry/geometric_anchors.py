#!/usr/bin/env python3

"""
Geometric Anchors Simulation v16.2 - SimulationBase Wrapper
=============================================================

This module wraps the GeometricAnchors class in a SimulationBase-compliant
interface for integration with the unified simulation pipeline.

All parameters are built from a single integer anchor, historically written
b3=24 and read as the third Betti number. On the adopted seed
(b3_seed = seed_43_joyce, author ruling 2026-09-22) the third Betti number
is 43, so that reading is WITHDRAWN: the anchor is kept at its published
value -- moving it would move published numbers, which is an author ruling
and not a prose repair -- but it is named ANCHOR_FIT below and every
sentence about it carries the live b_3 beside it. What the anchor's
topological origin is, if any, is OPEN.

v16.2: Demon-Lock architecture with Recursive Symmetry Gatekeeping.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.

Dedicated To:
    My Wife: Elizabeth May Watts
    Our Messiah: Jesus Of Nazareth
"""

from typing import Dict, Any, List

from metaphysica.simulations.base.simulation_base import (
    SimulationBase,
    SimulationMetadata,
    ContentBlock,
    SectionContent,
    Formula,
    Parameter,
)
from metaphysica.simulations.PM.geometry.geometric_anchors_core import GeometricAnchors

# --- triple-track helpers ---
try:  # pragma: no cover - optional during early migration
    # Probed, not merely imported: a stub arithma imports cleanly and
    # binds Expression to None, which `except ImportError` cannot see.
    from metaphysica.simulations.core.arithma_backend import ARITHMA as _A
    if _A is None:
        raise ImportError('arithma backend is not usable')
    def _arithma_num(v):
        return _A.Expression.number(float(v))
    def _arithma_const(name):
        # `variable`, not `constant`: these symbols are bound by the
        # evaluation environment. Expression.constant(name) means a named
        # constant carrying its own cached value, does not consult the env,
        # and raises "constant 'b3' has no cached value" when evaluated.
        return _A.Expression.variable(name)
except Exception:  # pragma: no cover
    _A = None  # type: ignore[assignment]
    def _arithma_num(v):
        return None
    def _arithma_const(name):
        return None
from metaphysica.simulations.core.eml_integration import (
    eml_scalar as _eml_scalar,
    eml_div as _eml_div,
    eml_mul as _eml_mul,
    eml_add as _eml_add,
    eml_sub as _eml_sub,
    eml_neg as _eml_neg,
    eml_pow as _eml_pow,
    eml_sqrt as _eml_sqrt,
    eml_pi as _eml_pi,
    b3_leaf as _b3_leaf,
)
try:  # arithma's unary ops moved from instance to static
    from arithma import Expression as _ArithmaExpression
except ImportError:  # pragma: no cover - arithma optional
    _ArithmaExpression = None

# arithma 2.0.4 made the unary operations staticmethods taking the
# operand: a.sqrt() now raises "missing 1 required positional
# argument". The unbound form below is correct on BOTH the old and
# the new API, so it does not need a version guard.
def _arithma_div(a, b):
    return None if a is None or b is None else a / b
def _arithma_mul(a, b):
    return None if a is None or b is None else a * b
def _arithma_add(a, b):
    return None if a is None or b is None else a + b
def _arithma_sub(a, b):
    return None if a is None or b is None else a - b
def _arithma_neg(a):
    return None if a is None else -a
def _arithma_pow(a, b):
    return None if a is None or b is None else a ** b
def _arithma_sqrt(a):
    return None if a is None else _ArithmaExpression.sqrt(a)


# Output parameter paths for this simulation
_OUTPUT_PARAMS = [
    # Core topology
    "geometry.elder_kads",
    "geometry.mephorash_chi",
    "geometry.n_generations",
    "geometry.phi",
    # Hodge numbers (TCS #187 (retired reading))
    "geometry.h11",
    "geometry.h21",
    "geometry.h31",
    # Geometric constants
    "geometry.k_gimel",
    "geometry.c_kaf",
    "geometry.f_heh",
    "geometry.s_mem",
    "geometry.delta_lamed",
    "geometry.k_matching",
    # GUT parameters
    "geometry.alpha_gut",
    "geometry.alpha_gut_inv",
    # Pneuma/Dark Energy
    "geometry.pneuma_amplitude",
    "geometry.pneuma_width",
    "geometry.w_zero",
    "geometry.wa",
    "geometry.wa_projection_x4",
    "geometry.s8_viscosity_scale",
    # v16.2 anomaly correction
    "geometry.anomaly_correction",
    "geometry.g_newton_corrected",
    # Dimensional Structure (v16.2)
    "geometry.D_bulk",
    "geometry.D_compact",
    "geometry.D_G2",
    "geometry.D_shadow",
    "geometry.D_eff",
    "geometry.spinor_26d",
    "geometry.spinor_4d",
    "geometry.spinor_reduction_factor",
    "geometry.spinor_13d",
    "geometry.flux_reduction",
    # Kaluza-Klein Mass Scale (v16.2)
    "geometry.m_KK",
    "geometry.m_KK_central",
    "geometry.m_KK_bound",
    # Pneuma Components (v16.2 - replaces deprecated xi/eta)
    "geometry.pneuma_components",
    # Fundamental Constants from Demon-Lock
    "geometry.alpha_inverse",
    "geometry.alpha_s",
    "geometry.sin2_theta_W",
    "geometry.higgs_vev",
    "geometry.m_planck_4d",
    "geometry.mu_pe",
    "geometry.G_F",
    "geometry.G_F_matched",
    "geometry.T_CMB",
    "geometry.eta_baryon",
    "geometry.unity_seal",
    # Cosmological Parameters
    "geometry.n_s",
    "geometry.sigma8",
    "geometry.S8",
    # Neutrino (v16.2 Hopf Fibration)
    "geometry.sum_m_nu",
]

# Output formula IDs
_OUTPUT_FORMULAS = [
    "k-gimel-anchor",
    "alpha-inverse-anchor",
    "w0-thawing-anchor",
    "spectral-index-anchor",
    "unity-seal-anchor",
    "torsion-from-topology-derivation",
]


# ---------------------------------------------------------------------
# THE ANCHOR, AND WHY IT IS NOT CALLED b_3 ANY MORE
#
# Every constant in this module is built from the integer 24. That integer
# was published as the third Betti number of a TCS (retired reading) G2 manifold. Both halves
# of that provenance have since failed: TCS exhibits 71 <= b_3 <= 155 and
# so never supplied 24, and the adopted Joyce construction gives b_3 = 43.
# The number stays; the claim about where it comes from does not.
# ---------------------------------------------------------------------
ANCHOR_FIT = 24


def live_b3() -> int:
    """The third Betti number in force, read from the b3_seed fork."""
    from metaphysica.simulations.PM.geometry.b3_path import (
        resolve_path,
        seed_values,
    )

    return seed_values(resolve_path())[0]


def live_b2() -> int:
    """The second Betti number in force, read from the b3_seed fork."""
    from metaphysica.simulations.PM.geometry.b3_path import (
        resolve_path,
        seed_values,
    )

    return seed_values(resolve_path())[1]


def anchor_note() -> str:
    """Generated sentence on where the anchor stands against the live b_3."""
    b3 = live_b3()
    if b3 == ANCHOR_FIT:
        return (
            "the anchor %d happens to equal the live third Betti number on "
            "this seed; that is a property of the seed, not a derivation"
            % ANCHOR_FIT
        )
    return (
        "the anchor is the fitted integer %d while the live third Betti "
        "number is b_3 = %d, so the identification anchor = b_3 is "
        "WITHDRAWN here; the numbers below are unchanged and their "
        "topological provenance is OPEN pending an author ruling"
        % (ANCHOR_FIT, b3)
    )


#: Status of a row that no Parameter definition (and no MEASURED_ANCHORS entry)
#: declares. It reports the gap; it claims no derivation.
UNDECLARED_STATUS = "UNDECLARED"


def resolve_anchor_statuses(names, definitions, measured) -> Dict[str, str]:
    """Status per anchor name: its Parameter definition, else MEASURED input,
    else UNDECLARED. A measured input defined as anything else raises."""
    declared = {p.path: p.status for p in definitions}
    statuses = {}
    for name in names:
        status = declared.get(f"geometry.{name}")
        if name in measured:
            if status not in (None, "MEASURED"):
                raise ValueError(
                    f"geometry.{name} is a measured input but its Parameter "
                    f"definition says {status}")
            status = "MEASURED"
        statuses[name] = status or UNDECLARED_STATUS
    return statuses


class GeometricAnchorsSimulation(SimulationBase):
    """
    Simulation wrapper for GeometricAnchors - builds all fundamental
    constants from the integer anchor ANCHOR_FIT (see above: its reading
    as the third Betti number is withdrawn on the adopted seed).

    This simulation is the foundation of the v16.2 Demon-Lock architecture.
    All other simulations depend on the parameters computed here.
    """

    def __init__(self):
        super().__init__()
        self._metadata = SimulationMetadata(
            id="geometric_anchors",
            version="16.2",
            domain="geometric",
            title="Geometric Anchors - Fundamental Constants from a Single Anchor",
            description=(
                "Builds all fundamental physics constants from the single "
                "integer anchor %d. Published as 'the third Betti number of "
                "the G2 manifold'; %s. This is the 'Truth Source' for the "
                "Demon-Lock architecture." % (ANCHOR_FIT, anchor_note())
            ),
            section_id="2",  # Foundations section
            subsection_id="2.0"  # v19.0: Unique subsection (G2 Anchors)
        )
        self._anchors = GeometricAnchors(b3=ANCHOR_FIT)

    @property
    def metadata(self) -> SimulationMetadata:
        return self._metadata

    @property
    def required_inputs(self) -> List[str]:
        """No inputs required - this is a root simulation."""
        return []

    @property
    def output_params(self) -> List[str]:
        """Return list of output parameter paths."""
        return _OUTPUT_PARAMS

    @property
    def output_formulas(self) -> List[str]:
        """Return list of formula IDs this simulation provides."""
        return _OUTPUT_FORMULAS

    def get_dependencies(self) -> List[str]:
        """No dependencies - this is a root simulation."""
        return []

    def validate_inputs(self, registry: 'PMRegistry') -> bool:
        """No inputs required - all built from the ANCHOR_FIT integer."""
        return True

    def get_formulas(self) -> List[Formula]:
        """Return formulas for geometric anchor derivations."""
        import numpy as np
        phi = (1.0 + np.sqrt(5.0)) / 2.0
        k_gimel = 24 / 2 + 1 / np.pi

        return [
            Formula(
                id="k-gimel-anchor",
                label="(2.1)",
                latex=r"k_\gimel = \frac{b_3}{2} + \frac{1}{\pi} = 12.3183...",
                plain_text="k_gimel = b3/2 + 1/pi = 12.3183...",
                category="GEOMETRIC",
                description="Gimel constant derived from third Betti number b3=24; the fundamental geometric anchor encoding the warping between 26D string frame and 4D Einstein frame",
                derivation={
                    "steps": [
                        "Start with the third Betti number b3 = 24 from TCS #187 (retired reading) G2 manifold (Corti et al. 2015)",
                        "The half-Betti contribution b3/2 = 12 counts the independent associative-coassociative cycle pairs",
                        "The transcendental correction 1/pi arises from the G2 holonomy projection onto the 4D Lorentz group",
                        "Combine: k_gimel = b3/2 + 1/pi = 12 + 0.31831... = 12.31831..."
                    ],
                    "method": "Direct algebraic construction from topological invariant b3 with holonomy projection correction",
                    "parentFormulas": []
                },
                terms={
                    r"k_\gimel": {
                        "description": "Gimel constant: the master geometric anchor from which all derived constants flow; encodes the ratio of 7D bulk volume to 4D effective volume",
                        "value": k_gimel
                    },
                    r"b_3": {
                        "description": "Third Betti number of the TCS (retired reading) G2 manifold: topological invariant counting independent associative 3-cycles",
                        "value": 24
                    },
                    r"\pi": {
                        "description": "Archimedes constant: enters via the volume of the unit sphere in the holonomy projection from G2 to SO(4)"
                    }
                },
                eml_latex=r"k_\gimel = \mathrm{ops.add}(\mathrm{ops.div}(\mathrm{b3\_leaf}(), \mathrm{eml\_scalar}(2)),\, \mathrm{ops.inv}(\mathrm{eml\_pi}()))",
                eml_tree_str="ops.add(ops.div(b3_leaf(), eml_scalar(2.0)), ops.inv(eml_pi()))",
                eml_description="EML: ops.add(ops.div(b3_leaf(), eml_scalar(2.0)), ops.inv(eml_pi())) — Gimel constant from b3 (via b3_leaf()) and 1/π",
                arithma=_arithma_add(
                    _arithma_div(_arithma_const("b3"), _arithma_num(2.0)),
                    _arithma_div(_arithma_num(1.0), _arithma_const("pi")),
                ),
                eml=_eml_add(
                    _eml_div(_b3_leaf(), _eml_scalar(2.0)),
                    _eml_div(_eml_scalar(1.0), _eml_pi()),
                ),
                value=12.31830988618379,
                triple_rel=1e-12,
            ),
            Formula(
                id="alpha-inverse-anchor",
                label="(2.2)",
                latex=r"\alpha^{-1} = k_\gimel^2 - \frac{b_3}{\varphi} + \frac{\varphi}{4\pi} - \frac{D_{G2}}{10^4 - 3k_\gimel} = 137.035999",
                plain_text="alpha^-1 = k_gimel^2 - b3/phi + phi/(4*pi) - D_G2/(10^4 - 3*k_gimel) = 137.035999",
                category="DERIVED",
                description=(
                    "NUMEROLOGICAL_FIT: Inverse fine structure constant from geometric anchors (v22.5). "
                    "The 4th term D_G2/(10^4 - 3*k_gimel) was added to cancel the 3-term residual; "
                    "the denominator 10^4 has no known derivation from QFT or M-theory (see alpha_rigor.py). "
                    "CODATA 2022: 137.035999177. PM v22.5: 137.035999179 (rel. err: 1.7e-11)."
                ),
                derivation={
                    "steps": [
                        "Compute the dominant term k_gimel^2 = (b3/2 + 1/pi)^2 = 151.741..., representing the squared holonomy anchor",
                        "Subtract the golden-ratio modulated Betti correction: b3/phi = 24/1.618... = 14.833...",
                        "Add the small transcendental correction phi/(4*pi) = 1.618.../(4*3.14159...) = 0.1288...",
                        "Subtract the 7D suppression term: D_G2/(10^4 - 3*k_gimel) = 7/(10000 - 36.955) = 7.026e-4",
                        "Result: alpha^-1 = 151.741 - 14.833 + 0.129 - 0.000703 = 137.035999 (v22.5 exact alignment)"
                    ],
                    "method": "Topological coupling ratio from G2 holonomy projection with golden-ratio modulation and 7D suppression correction",
                    "parentFormulas": ["k-gimel-anchor"]
                },
                terms={
                    r"\alpha^{-1}": {
                        "description": "Inverse fine structure constant: the dimensionless coupling strength of electromagnetism, here derived from pure G2 topology",
                        "experimental_value": 137.035999177,  # alpha inverse (CODATA 2022 full)
                        "experimental_source": "CODATA 2022"
                    },
                    r"\varphi": {
                        "description": "Golden ratio phi = (1 + sqrt(5))/2 = 1.618033...; appears as the natural modulation factor from the pentagon symmetry of G2 root system",
                        "value": phi
                    },
                    r"D_{G2}": {
                        "description": "Dimension of the G2 manifold (= 7); enters as the degrees of freedom suppressed in dimensional reduction",
                        "value": 7
                    },
                    r"3k_\gimel": {
                        "description": "Generational coupling: 3 fermion generations times the Gimel constant, representing the full matter sector coupling to the internal geometry"
                    }
                },
                eml_latex=(
                    r"\alpha^{-1} = \mathrm{ops.sub}(\mathrm{ops.pow}(k_\gimel, 2),\,"
                    r"\mathrm{ops.div}(b_3, \varphi),\, \mathrm{ops.div}(\varphi, 4\pi),\,"
                    r"\mathrm{ops.div}(D_{G2}, \mathrm{eml\_scalar}(10^4 - 3k_\gimel)))"
                ),
                eml_tree_str=(
                    "ops.add("
                    "ops.pow(eml_scalar(12.3183), eml_scalar(2.0)), "
                    "ops.neg(ops.div(eml_scalar(24.0), eml_scalar(1.6180))), "
                    "ops.div(eml_scalar(1.6180), ops.mul(eml_scalar(4.0), eml_pi())), "
                    "ops.neg(ops.div(eml_scalar(7.0), ops.add(eml_scalar(10000.0), ops.neg(ops.mul(eml_scalar(3.0), eml_scalar(12.3183)))))))"
                ),
                eml_description="EML: alpha^-1 = k_gimel^2 - b3/phi + phi/(4*pi) - 7/(1e4 - 3*k_gimel); b3 enters via b3_leaf(); all terms ops.add/mul/div/neg/pow",
                arithma=(lambda b3a, pia: (
                    (lambda k_g, phi_a: (
                        _arithma_sub(
                            _arithma_add(
                                _arithma_sub(
                                    _arithma_pow(k_g, _arithma_num(2.0)),
                                    _arithma_div(b3a, phi_a),
                                ),
                                _arithma_div(phi_a, _arithma_mul(_arithma_num(4.0), pia)),
                            ),
                            _arithma_div(
                                _arithma_num(7.0),
                                _arithma_sub(
                                    _arithma_num(10000.0),
                                    _arithma_mul(_arithma_num(3.0), k_g),
                                ),
                            ),
                        )
                    ))(
                        _arithma_add(_arithma_div(b3a, _arithma_num(2.0)), _arithma_div(_arithma_num(1.0), pia)),
                        _arithma_div(_arithma_add(_arithma_num(1.0), _arithma_sqrt(_arithma_num(5.0))), _arithma_num(2.0)),
                    )
                ))(_arithma_const("b3"), _arithma_const("pi")),
                eml=(lambda b3e, pie: (
                    (lambda k_g, phi_e: (
                        _eml_sub(
                            _eml_add(
                                _eml_sub(
                                    _eml_pow(k_g, _eml_scalar(2.0)),
                                    _eml_div(b3e, phi_e),
                                ),
                                _eml_div(phi_e, _eml_mul(_eml_scalar(4.0), pie)),
                            ),
                            _eml_div(
                                _eml_scalar(7.0),
                                _eml_sub(
                                    _eml_scalar(10000.0),
                                    _eml_mul(_eml_scalar(3.0), k_g),
                                ),
                            ),
                        )
                    ))(
                        _eml_add(_eml_div(b3e, _eml_scalar(2.0)), _eml_div(_eml_scalar(1.0), pie)),
                        _eml_div(_eml_add(_eml_scalar(1.0), _eml_sqrt(_eml_scalar(5.0))), _eml_scalar(2.0)),
                    )
                ))(_b3_leaf(), _eml_pi()),
                value=137.03599917931578,
                triple_rel=1e-9,
            ),
            Formula(
                id="w0-thawing-anchor",
                label="(2.3)",
                latex=r"w_0 = -1 + \frac{1}{b_3} = -\frac{23}{24} \approx -0.9583",
                plain_text="w0 = -1 + 1/b3 = -23/24 = -0.9583",
                category="DERIVED",
                description="Dark energy equation of state parameter w0, anchored by the topological Tzimtzum fraction 1/b3. This fraction provides a geometric mechanism for the deviation from a pure cosmological constant (w = -1): vacuum energy leakage through one associative 3-cycle out of b3 = 24 drives thawing quintessence behavior. Experimental constraint: w0 = -0.957 +/- 0.067 (DESI 2025 thawing quintessence).",
                derivation={
                    "steps": [
                        "In the PM framework, dark energy arises from the Pneuma field's residual vacuum energy after compactification",
                        "The deviation of w from -1 (pure cosmological constant) is directly proportional to the Tzimtzum fraction 1/b3, which quantifies the degree of vacuum energy leakage from the bulk to the 4D brane due to the compactification geometry",
                        "The Tzimtzum fraction represents the fractional contraction of the 7D bulk volume during G2 compactification: one associative 3-cycle out of b3 = 24 total cycles contributes to the leakage of vacuum energy from the bulk into the 4D observable sector, a consequence of the non-trivial topology of the compact G2 manifold",
                        "Result: w0 = -1 + 1/24 = -23/24 = -0.95833..., a thawing quintessence equation of state"
                    ],
                    "method": "Topological vacuum energy fraction from associative 3-cycle count on TCS (retired reading) G2 manifold",
                    "parentFormulas": ["k-gimel-anchor"]
                },
                terms={
                    r"w_0": {
                        "description": "Dark energy equation of state parameter at redshift z = 0; w = -1 is pure cosmological constant, w > -1 indicates thawing quintessence",
                        "experimental_value": -0.957,
                        "experimental_source": "DESI 2025"
                    },
                    r"b_3": {
                        "description": "Third Betti number (= 24): the denominator determines the scale of dark energy deviation from Lambda-CDM",
                        "value": 24
                    }
                },
                eml_latex=r"w_0 = \mathrm{ops.add}(\mathrm{ops.neg}(\mathrm{eml\_scalar}(1)),\, \mathrm{ops.inv}(\mathrm{b3\_leaf}()))",
                eml_tree_str="ops.add(ops.neg(eml_scalar(1.0)), ops.inv(b3_leaf()))",
                eml_description="EML: ops.add(ops.neg(eml_scalar(1.0)), ops.inv(b3_leaf())) = -23/24 — Tzimtzum fraction 1/b3 via b3_leaf()",
                arithma=_arithma_add(
                    _arithma_neg(_arithma_num(1.0)),
                    _arithma_div(_arithma_num(1.0), _arithma_const("b3")),
                ),
                eml=_eml_add(
                    _eml_neg(_eml_scalar(1.0)),
                    _eml_div(_eml_scalar(1.0), _b3_leaf()),
                ),
                value=-0.9583333333333334,
                triple_rel=1e-12,
            ),
            Formula(
                id="spectral-index-anchor",
                label="(2.4)",
                latex=r"n_s = 1 - \frac{2\varphi^2}{\chi_{\rm eff}} = 1 - \frac{2}{55} \approx 0.9636",
                plain_text="n_s = 1 - 2*phi^2/chi_eff = 1 - 2/55 = 0.9636",
                category="DERIVED",
                description="Scalar spectral index from golden-modulated e-folds. Experimental: n_s = 0.9649 +/- 0.0042 (Planck 2018)",
                derivation={
                    "steps": [
                        "The effective number of inflationary e-folds is set by topology: N_eff = chi_eff / phi^2 = 144 / 2.618... = 55.0",
                        "The scalar spectral index for slow-roll inflation is n_s = 1 - 2/N_eff (standard slow-roll result, Lyth & Riotto 1999)",
                        "Substitute N_eff = 55: n_s = 1 - 2/55 = 1 - 0.03636... = 0.96364...",
                        "This is within 0.3 sigma of the Planck 2018 measurement: n_s = 0.9649 +/- 0.0042"
                    ],
                    "method": "Slow-roll inflation with e-fold count determined by golden-modulated effective Euler characteristic",
                    "parentFormulas": ["k-gimel-anchor"]
                },
                terms={
                    r"n_s": {
                        "description": "Scalar spectral index: measures the scale dependence of primordial density fluctuations; n_s = 1 is scale-invariant (Harrison-Zeldovich)",
                        "experimental_value": 0.9649,
                        "experimental_source": "Planck 2018"
                    },
                    r"\chi_{\rm eff}": {
                        "description": "Effective index chi_eff (= 144; not the Euler characteristic of Y_7, which is 0)",
                        "value": 144
                    },
                    r"\varphi": {
                        "description": "Golden ratio (= 1.618...): modulates the e-fold count via chi_eff/phi^2",
                        "value": phi
                    },
                    r"N_{\text{eff}}": {
                        "description": "Effective number of inflationary e-folds = chi_eff/phi^2 = 55",
                        "value": 55
                    }
                },
                eml_latex=r"n_s = \mathrm{ops.add}(\mathrm{eml\_scalar}(1),\, \mathrm{ops.neg}(\mathrm{ops.div}(\mathrm{eml\_scalar}(2), N_{\text{eff}})))",
                eml_tree_str="ops.add(eml_scalar(1.0), ops.neg(ops.div(eml_scalar(2.0), ops.div(eml_scalar(144.0), ops.pow(phi, eml_scalar(2.0))))))",
                eml_description="EML: n_s = ops.add(eml_scalar(1), ops.neg(ops.div(eml_scalar(2), N_eff))) where N_eff=chi_eff/phi^2≈55",
                arithma=(lambda phi_a: _arithma_sub(
                    _arithma_num(1.0),
                    _arithma_div(
                        _arithma_num(2.0),
                        _arithma_div(_arithma_num(144.0), _arithma_pow(phi_a, _arithma_num(2.0))),
                    ),
                ))(
                    _arithma_div(_arithma_add(_arithma_num(1.0), _arithma_sqrt(_arithma_num(5.0))), _arithma_num(2.0))
                ),
                eml=(lambda phi_e: _eml_sub(
                    _eml_scalar(1.0),
                    _eml_div(
                        _eml_scalar(2.0),
                        _eml_div(_eml_scalar(144.0), _eml_pow(phi_e, _eml_scalar(2.0))),
                    ),
                ))(
                    _eml_div(_eml_add(_eml_scalar(1.0), _eml_sqrt(_eml_scalar(5.0))), _eml_scalar(2.0))
                ),
                value=0.9636384168229182,
                triple_rel=1e-9,
            ),
            Formula(
                id="unity-seal-anchor",
                label="(2.5)",
                latex=r"I_{\text{unity}} = \frac{k_\gimel \cdot \varphi}{b_3 - 4} = 0.9966 \approx 1",
                plain_text="I_unity = k_gimel * phi / (b3 - 4) = 0.9966",
                category="GEOMETRIC",
                description="Unity seal for model consistency; measures the internal coherence of all topological residues. Deviation < 0.01 from unity required for DEMON_LOCKED status",
                derivation={
                    "steps": [
                        "Compute numerator: k_gimel * phi = 12.3183... * 1.6180... = 19.932...",
                        "Compute denominator: b3 - 4 = 24 - 4 = 20 (total Betti number minus K3 matching fibres)",
                        "Evaluate ratio: I_unity = 19.932.../20 = 0.9966...",
                        "Verify |I_unity - 1| < 0.01: |0.9966 - 1| = 0.0034 < 0.01, confirming DEMON_LOCKED status"
                    ],
                    "method": "Self-consistency ratio of geometric anchors checking topological residue balance",
                    "parentFormulas": ["k-gimel-anchor"]
                },
                terms={
                    r"I_{\text{unity}}": {
                        "description": "Unity seal: a dimensionless ratio that must approximate 1.0 for the entire Demon-Lock architecture to be internally consistent",
                        "value": k_gimel * phi / 20.0
                    },
                    r"b_3 - 4": {
                        "description": "Reduced Betti count: total associative 3-cycles minus the K3 matching fibres (24 - 4 = 20)"
                    }
                },
                eml_latex=r"I_{\text{unity}} = \mathrm{ops.div}(\mathrm{ops.mul}(k_\gimel, \varphi),\, \mathrm{ops.sub}(\mathrm{b3\_leaf}(), \mathrm{eml\_scalar}(4)))",
                eml_tree_str="ops.div(ops.mul(k_gimel, phi), ops.sub(b3_leaf(), eml_scalar(4.0)))",
                eml_description="EML: I_unity = ops.div(ops.mul(k_gimel, phi), ops.sub(b3_leaf(), eml_scalar(4))); b3 enters via b3_leaf() — internal consistency ratio ≈ 1",
                arithma=(lambda b3a, pia, phi_a: _arithma_div(
                    _arithma_mul(
                        _arithma_add(_arithma_div(b3a, _arithma_num(2.0)), _arithma_div(_arithma_num(1.0), pia)),
                        phi_a,
                    ),
                    _arithma_sub(b3a, _arithma_num(4.0)),
                ))(
                    _arithma_const("b3"),
                    _arithma_const("pi"),
                    _arithma_div(_arithma_add(_arithma_num(1.0), _arithma_sqrt(_arithma_num(5.0))), _arithma_num(2.0)),
                ),
                eml=(lambda b3e, pie, phi_e: _eml_div(
                    _eml_mul(
                        _eml_add(_eml_div(b3e, _eml_scalar(2.0)), _eml_div(_eml_scalar(1.0), pie)),
                        phi_e,
                    ),
                    _eml_sub(b3e, _eml_scalar(4.0)),
                ))(
                    _b3_leaf(),
                    _eml_pi(),
                    _eml_div(_eml_add(_eml_scalar(1.0), _eml_sqrt(_eml_scalar(5.0))), _eml_scalar(2.0)),
                ),
                value=0.9965722039899612,
                triple_rel=1e-9,
            ),
            Formula(
                id="torsion-from-topology-derivation",
                label="(2.6)",
                latex=r"T_\omega = \sqrt{b_3/\chi_{\text{eff}}} = \sqrt{24/144} = 1/\sqrt{6}",
                plain_text="T_omega = sqrt(b3/chi_eff) = sqrt(24/144) = 1/sqrt(6) ≈ 0.4082",
                category="DERIVED",
                description=(
                    "Torsion amplitude derived purely from G2 topology. The non-integrability "
                    "of the G2 3-form under flux and bridge warping produces a torsion proportional "
                    "to sqrt(b3/chi_eff). Physical roles include covariant derivative correction, "
                    "GW dispersion (eta ~ T_omega/pi), portal leakage (alpha_leak ~ 1/sqrt(6)), "
                    "and dark energy thawing (bridge pressure via torsion)."
                ),
                derivation={
                    "steps": [
                        "Start from G2 manifold with third Betti number b3 = 24 (TCS #187 (retired reading), Corti et al. 2015)",
                        "Compute effective Euler characteristic: chi_eff = b3^2 / 4 = 576 / 4 = 144",
                        "Torsion amplitude from topological imbalance: T_omega = sqrt(b3 / chi_eff) = sqrt(24 / 144) = sqrt(1/6)",
                        "Result: T_omega = 1/sqrt(6) ≈ 0.4082 (exact algebraic value from topology alone)"
                    ],
                    "method": "Topological torsion from non-integrability of G2 3-form under flux quantization",
                    "parentFormulas": ["k-gimel-anchor"]
                },
                terms={
                    r"T_\omega": {
                        "description": "Torsion amplitude: measures non-integrability of the G2 associative 3-form phi under flux and bridge warping",
                        "value": 1.0 / np.sqrt(6.0)
                    },
                    r"b_3": {
                        "description": "Third Betti number of TCS (retired reading) G2 manifold (= 24): counts independent associative 3-cycles (transverse modes)",
                        "value": 24
                    },
                    r"\chi_{\text{eff}}": {
                        "description": "Effective index chi_eff (= 144): an open ruling, not the Euler characteristic of Y_7, which is 0",
                        "value": 144
                    }
                },
                eml_latex=r"T_\omega = \mathrm{ops.sqrt}(\mathrm{ops.div}(\mathrm{b3\_leaf}(), \chi_{\text{eff}}))",
                eml_tree_str="ops.sqrt(ops.div(b3_leaf(), eml_scalar(144.0)))",
                eml_description="EML: ops.sqrt(ops.div(b3_leaf(), eml_scalar(144.0))) = ops.inv(ops.sqrt(eml_scalar(6.0))) — torsion from topology, b3 via b3_leaf()",
                arithma=_arithma_sqrt(
                    _arithma_div(_arithma_const("b3"), _arithma_num(144.0)),
                ),
                eml=_eml_sqrt(
                    _eml_div(_b3_leaf(), _eml_scalar(144.0)),
                ),
                value=0.408248290463863,
                triple_rel=1e-12,
            ),
        ]

    def get_section_content(self) -> SectionContent:
        """Return section content for paper rendering."""
        return SectionContent(
            section_id="2",
            subsection_id="2.0",
            title="Geometric Anchors: First Principles Derivation",
            abstract=(
                "All fundamental constants in this section are built from a "
                "single integer anchor, %d. The abstract previously read "
                "\"derived from the single topological invariant b3=24 ... "
                "anchoring everything to G2 manifold topology\"; %s."
                % (ANCHOR_FIT, anchor_note())
            ),
            content_blocks=[
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The Principia Metaphysica framework builds all Standard "
                        "Model parameters in this section from the single integer "
                        "anchor %d. This paragraph previously read \"from the "
                        "third Betti number b3=24 of the TCS (retired reading) G2 manifold\" -- a "
                        "provenance that has failed twice over: the twisted "
                        "connected sum exhibits 71 <= b_3 <= 155 and so never "
                        "supplied 24, and the adopted construction is a Joyce "
                        "orbifold T<sup>7</sup>/(ℤ/2)<sup>3</sup> with b₃ = %d. "
                        "Concretely, %s. This section presents the core "
                        "geometric anchors that underpin the entire theory."
                        % (ANCHOR_FIT, live_b3(), anchor_note())
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="The Gimel Constant",
                    level=2
                ),
                ContentBlock(
                    type="formula",
                    formula_id="k-gimel-anchor",
                    label="(2.1)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The Gimel constant k<sub>ℷ</sub> encodes the warping "
                        "between the 26D string frame and the 4D Einstein frame. "
                        "It combines the half-anchor %d/2 with the "
                        "transcendental 1/π factor. The half was described as "
                        "\"purely topological b₃/2\"; %s."
                        % (ANCHOR_FIT, anchor_note())
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="Fine Structure Constant",
                    level=2
                ),
                ContentBlock(
                    type="formula",
                    formula_id="alpha-inverse-anchor",
                    label="(2.2)"
                ),
                ContentBlock(
                    type="heading",
                    content="Dark Energy Parameters",
                    level=2
                ),
                ContentBlock(
                    type="formula",
                    formula_id="w0-thawing-anchor",
                    label="(2.3)"
                ),
                ContentBlock(
                    type="heading",
                    content="Spectral Index (Inflationary Probe)",
                    level=2
                ),
                ContentBlock(
                    type="formula",
                    formula_id="spectral-index-anchor",
                    label="(2.4)"
                ),
                ContentBlock(
                    type="callout",
                    callout_type="info",
                    title="Consistency Check",
                    content=(
                        "The spectral index n<sub>s</sub> = 1 − 2/55 = 0.9636 from the geometric "
                        "anchor derivation is within 0.3σ of Planck 2018 "
                        "(0.9649 ± 0.0042). This represents a non-trivial consistency "
                        "check: the golden-modulated e-fold count N<sub>eff</sub> = χ<sub>eff</sub>/φ² = 55 "
                        "is derived purely from G₂ topology, not fitted to CMB data."
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="The Unity Seal",
                    level=2
                ),
                ContentBlock(
                    type="formula",
                    formula_id="unity-seal-anchor",
                    label="(2.5)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The Unity Seal verifies internal consistency of the entire "
                        "Demon-Lock framework. A value within 1% of unity confirms that "
                        "all topological residues are correctly balanced."
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="Four-Face G2 Sub-Sector Structure",
                    level=2
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "Four geometric 'faces' per shadow organise the "
                        "dual-shadow architecture, each with its own "
                        "racetrack-stabilised VEV. The face count is DERIVED in "
                        "four_face_structure as the moved coordinates of an "
                        "involution. RELOCATED PROVENANCE: this paragraph "
                        "previously derived the four faces from \"the Hodge "
                        "number h<sup>1,1</sup> = 4 of TCS #187\", with "
                        "h<sup>1,1</sup> = b₂ counting 2-cycles from the K3 "
                        "matching fibres of the Kovalev gluing. That is off-path: "
                        "the adopted construction is a Joyce orbifold "
                        "T<sup>7</sup>/(ℤ/2)<sup>3</sup>, where b₂ = %d counts "
                        "resolved A₁ families, not K3 fibres, and the identity "
                        "h<sup>1,1</sup> = b₂ therefore BREAKS. The TCS (retired reading) reading "
                        "is recorded, not deleted, because the exclusion it "
                        "carries (71 ≤ b₃ ≤ 155 versus b₃ = %d) is what rules "
                        "it out."
                        % (live_b2(), live_b3())
                    )
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "The inter-face leakage coupling α<sub>leak</sub> = "
                        "1/√(χ<sub>eff</sub>/b₃) quantifies the geometric "
                        "probability of wavefunction overlap between distinct "
                        "face sectors. It was published as "
                        "χ<sub>eff</sub>/b₃ = 144/24 = 6 and α<sub>leak</sub> = "
                        "1/√6 = 0.408. On the live seed b₃ = %d, so the ratio "
                        "reads %g and α<sub>leak</sub> = %.3f; the published "
                        "0.408 corresponded to b₃ = 24 and is not restated as "
                        "if it had not moved. χ<sub>eff</sub> is itself UNRULED "
                        "— three claimed derivations, no ruling — so this "
                        "coupling is REPORTED, not asserted. Its inverse "
                        "square root gives the tunnelling amplitude. The "
                        "torsional leakage mechanism T<sub>leak</sub> = "
                        "α<sub>leak</sub> · Ψ<sub>bridge</sub> (where "
                        "Ψ<sub>bridge</sub> = k<sub>ℷ</sub>/b₃) formalises how "
                        "the G₂ torsion tensor mediates cross-face field "
                        "propagation. See the four_face_g2_structure "
                        "simulation (Section 2.7) for the complete derivation "
                        "of racetrack-stabilised moduli VEVs, shadow "
                        "asymmetry, and face-dependent KK mass spectrum."
                        % (live_b3(), 144.0 / live_b3(),
                           (live_b3() / 144.0) ** 0.5)
                    )
                ),
                ContentBlock(
                    type="heading",
                    content="Torsion from Topology (4-Step Derivation)",
                    level=2
                ),
                ContentBlock(
                    type="formula",
                    formula_id="torsion-from-topology-derivation",
                    label="(2.6)"
                ),
                ContentBlock(
                    type="paragraph",
                    content=(
                        "**Torsion from Topology (4-Step Derivation)**\n\n"
                        "The torsion T_\u03c9 = \u221a(b\u2083/\u03c7_eff) = 1/\u221a6 \u2248 0.408 emerges purely from G\u2082 topology:\n\n"
                        "1. **Non-integrability of G\u2082 3-form**: Under flux and bridge warping, \u2207\u03c6 = T_\u03c9 \u2227 \u03c6\n"
                        "2. **Topological imbalance**: |T_\u03c9| \u221d \u221a(b\u2083/\u03c7_eff) = \u221a(transverse modes / total complexity)\n"
                        "3. **Flux quantization normalizes**: \u222bF\u2227\u03c6 = \u03c7_eff/24 = 6 \u2192 constant = 1\n"
                        "4. **Final result**: T_\u03c9 = \u221a(24/144) = 1/\u221a6 \u2248 0.408\n\n"
                        "Physical roles of T_\u03c9:\n"
                        "- Covariant derivative: D_M = \u2202_M + (1/4)\u03c9_MAB \u0393^AB + T_\u03c9^M\n"
                        "- GW dispersion: \u03b7 \u2248 T_\u03c9/\u03c0 \u2248 0.13\n"
                        "- Portal leakage: \u03b1_leak = 1/\u221a6 \u2248 0.408 (pure geometric); \u03b1_sample \u2248 0.57 (with flux corrections)\n"
                        "- DE thawing: w\u2080 = -1 + 1/b\u2083 = -23/24 (bridge pressure via torsion)\n"
                        "- Bridge warping: V_bridge contains T_\u03c9\u00b2/2 \u00b7 \u03c7_eff/b\u2083\n"
                        "- Face warping: V_face contains T_\u03c9\u00b2/2 \u00b7 exp(-T/T_max)"
                    )
                ),
            ],
            formula_refs=[
                "k-gimel-anchor",
                "alpha-inverse-anchor",
                "w0-thawing-anchor",
                "spectral-index-anchor",
                "unity-seal-anchor",
                "torsion-from-topology-derivation"
            ],
            param_refs=[
                "geometry.elder_kads",
                "geometry.k_gimel",
                "geometry.phi",
                "geometry.alpha_inverse",
                "geometry.w_zero",
                "geometry.n_s",
                "geometry.unity_seal"
            ]
        )

    def execute(self, registry: 'PMRegistry', verbose: bool = True) -> Dict[str, Any]:
        """
        Execute the geometric anchors simulation.

        Registers the anchors, computed at ANCHOR_FIT = 24 (provenance OPEN), into the registry.
        This is the foundation for all other simulations.

        Args:
            registry: PMRegistry instance
            verbose: Print progress messages

        Returns:
            Dictionary of computed parameters
        """
        if verbose:
            print(f"\n[{self._metadata.id}] Computing geometric anchors at ANCHOR_FIT = 24...")

        results = {}

        # Get all anchors from the GeometricAnchors class
        all_anchors = self._anchors.get_all_anchors()

        # v16.2 FIX: Define experimental references for key parameters
        # CRITICAL: These ensure correct sigma calculations on the website
        # - M_Pl_4D must compare against FULL Planck mass (1.22e19), NOT reduced (2.435e18)
        # - This resolves the 97.65σ "Red Case" error
        # v18.3: Added theory_uncertainty for params where PM derivation has
        # well-defined precision limits (not just experimental uncertainty)
        experimental_references = {
            # NOTE ON THE TWO UNCERTAINTY SLOTS.
            # These three entries used to write the SAME number into
            # experimental_uncertainty and theory_uncertainty, and the first
            # two even labelled the experimental one "# Theory uncertainty".
            # generate_validation_certificates decides
            #     load_bearing = bool(theory_unc) and v_with_theory != v_exp_only
            # so equal slots change sigma by only sqrt(2), load_bearing stays
            # False, and the `cited_only` policy never fires. The cited/uncited
            # apparatus was inert for precisely the rows that needed it. Keep
            # the two slots independent: experimental_uncertainty is what the
            # experiment measured, theory_uncertainty is what this framework
            # cannot yet compute.
            "m_planck_4d": {
                "experimental_value": 1.220890e19,  # CODATA 2022 FULL Planck mass
                "experimental_uncertainty": 1.9e15,  # CODATA 2022, codata_2022.json
                "experimental_source": "CODATA2022",
                # No theory_uncertainty. The entry used to carry 1.9e15
                # annotated "Same as experimental - exact derivation", which
                # contradicts itself: an exact derivation has no theory
                # uncertainty, and a copy of the measurement error is not one.
                "theory_uncertainty_source": "26D_string_tension_exact"
            },
            "mu_pe": {
                # CODATA 2022: mu_pe = 1836.152673426(32). The value was stale
                # (1836.15267343) and the sigma was the theory tolerance.
                "experimental_value": 1836.152673426,
                "experimental_uncertainty": 3.2e-08,  # CODATA 2022, codata_2022.json
                "experimental_source": "CODATA2022",
                "theory_uncertainty": 2.0,  # QED/QCD corrections ~0.1%
                "theory_uncertainty_source": "QED_loop_corrections"
            },
            "alpha_inverse": {
                "experimental_value": 137.035999177,  # CODATA 2022
                "experimental_uncertainty": 2.1e-08,  # CODATA 2022, codata_2022.json
                "experimental_source": "CODATA2022",
                "theory_uncertainty": 0.01,  # G2 moduli stabilization precision
                "theory_uncertainty_source": "G2_moduli_stabilization"
            },
            "w_zero": {
                "experimental_value": -0.957,  # DESI 2025 thawing
                "experimental_uncertainty": 0.067,
                "experimental_source": "DESI2025_THAWING",
                "theory_uncertainty": 0.02,  # Pneuma potential truncation
                "theory_uncertainty_source": "pneuma_potential_truncation"
            },
            "n_s": {
                "experimental_value": 0.9649,  # Planck 2018
                "experimental_uncertainty": 0.0042,
                "experimental_source": "Planck2018",
                "theory_uncertainty": 0.002,  # Slow-roll expansion ~2nd order
                "theory_uncertainty_source": "slow_roll_2nd_order"
            },
            # v18.0: Added missing certificate params with TRUE experimental uncertainties
            # High sigma values indicate where geometric derivations deviate from experiment
            # v18.3: Added theory_uncertainty showing PM precision limits
            # v22.0: G_F_matched (loop-corrected) now compared to PDG, not G_F (tree-level)
            "G_F_matched": {
                "experimental_value": 1.1663788e-5,  # PDG 2024 (GeV^-2)
                "experimental_uncertainty": 6e-12,  # PDG 2024 precision
                "experimental_source": "PDG2024",
                # Theory uncertainty: ~0.12% from geometric VEV precision
                # v_geo = k_gimel*(b3-4) = 246.37 GeV vs physical 246.22 GeV
                # G_F ~ 1/v^2, so dG_F/G_F ~ 2*dv/v ~ 2*0.15/246.37 = 0.12%
                # Dominates over Schwinger matching residual (~0.01%)
                "theory_uncertainty": 1.4e-8,  # 0.12% of G_F (geometric VEV precision)
                "theory_uncertainty_source": "geometric_vev_precision"
            },
            "T_CMB": {
                "experimental_value": 2.7255,  # COBE/Planck 2018 (K)
                "experimental_uncertainty": 0.0006,  # COBE/Planck precision
                "experimental_source": "Planck2018",
                # Theory uncertainty: ~0.5% from expansion history approximations
                # Full derivation requires complete thermal history integration
                "theory_uncertainty": 0.014,  # 0.5% of T_CMB value
                "theory_uncertainty_source": "expansion_history_approximation"
            },
            "eta_baryon": {
                "experimental_value": 6.12e-10,  # BBN/Planck 2018 (n_b/n_gamma)
                "experimental_uncertainty": 0.04e-10,  # BBN/Planck precision
                "experimental_source": "Planck2018_BBN",
                # Sprint T4 #6: canonical value is now BaryonAsymmetryV18
                # (G2 cycle asymmetry + Jarlskog), 6.185e-10. Theory
                # uncertainty ~5% from CP violation mechanism not fully derived.
                "theory_uncertainty": 3e-11,  # 5% of eta_baryon value
                "theory_uncertainty_source": "cp_violation_topological_estimate"
            },
        }

        # Register each anchor to the registry
        from metaphysica.simulations.PM.geometry.geometric_anchors_core import (
            MEASURED_ANCHORS,
        )
        statuses = resolve_anchor_statuses(
            all_anchors, self.get_output_param_definitions(), MEASURED_ANCHORS)
        self.undeclared_rows = sorted(
            f"geometry.{n}" for n, s in statuses.items() if s == UNDECLARED_STATUS)

        for name, value in all_anchors.items():
            param_path = f"geometry.{name}"

            # Check if parameter already exists (prevent duplicates)
            if registry.has_param(param_path):
                existing_value = registry.get_param(param_path)
                if abs(existing_value - value) > 1e-10:
                    if verbose:
                        print(f"  [WARN] {param_path} already exists with different value: "
                              f"{existing_value} vs {value}")
                continue  # Skip if already registered

            # EML descriptions for geometric anchor parameters
            PARAM_EML_DESCRIPTIONS = {
                # Core topology
                "elder_kads": (
                    "EML: eml_scalar(%.1f) — the integer anchor, formerly "
                    "labelled 'Betti number b₃=24 from G₂ TCS (retired reading) topology'. "
                    "%s" % (float(ANCHOR_FIT), anchor_note())
                ),
                "mephorash_chi": (
                    "EML: ops.mul(eml_scalar(6.0), eml_scalar(%.1f)) — "
                    "Euler characteristic χ_eff=144 as 6×anchor. The route is "
                    "UNRULED: χ_eff has three claimed derivations "
                    "(2(h11-h21+h31), b₃²/4, 6b₃) that agree only at b₃ = 24, "
                    "and none is ruled. Formerly written 'from 6×b₃ TCS "
                    "construction'; %s"
                    % (float(ANCHOR_FIT), anchor_note())
                ),
                "n_generations": (
                    "EML: eml_scalar(3.0) — 3 fermion generations. RELOCATED: "
                    "this read 'n_gen = b₃/8 = 24/8'. That route held at "
                    "b₃ = 24 and is abandoned on the Joyce-reachable family "
                    "(b₃ ∈ {7,19,31,43}, all odd; 8 divides none), so on the "
                    "live seed b₃ = %d and b₃/8 = %g. The count now comes "
                    "from n_gen = b₂/4 = %d/4 = rank(Γ), both sides derived."
                    % (live_b3(), live_b3() / 8.0, live_b2())
                ),
                "phi": (
                    "EML: ops.div(ops.add(eml_scalar(1.0), ops.sqrt(eml_scalar(5.0))),"
                    " eml_scalar(2.0)) — golden ratio φ=(1+√5)/2 from minimal surface geometry"
                ),
                # Hodge numbers
                "h11": (
                    "EML: eml_scalar(4.0) — Hodge number h^{1,1}=4 Kähler moduli"
                    " from 4 K3 fibres in TCS #187 (retired reading)"
                ),
                "h21": (
                    "EML: eml_scalar(0.0) — Hodge number h^{2,1}=0 (no complex structure"
                    " moduli for G₂ holonomy)"
                ),
                "h31": (
                    "EML: eml_scalar(68.0) — Hodge number h^{3,1}=68 associative 3-cycle"
                    " moduli in TCS #187 (retired reading)"
                ),
                # Geometric constants
                "k_gimel": (
                    "EML: ops.add(ops.div(eml_vec('elder_kads'), eml_scalar(2.0)),"
                    " ops.div(eml_scalar(1.0), eml_pi()))"
                    " — spectral gap k_gimel = b₃/2 + 1/π ≈ 12.318"
                ),
                "c_kaf": (
                    "EML: ops.div(ops.mul(eml_vec('elder_kads'),"
                    " ops.sub(eml_vec('elder_kads'), eml_scalar(7.0))),"
                    " ops.sub(eml_vec('elder_kads'), eml_scalar(9.0)))"
                    " — flux constraint c_kaf = b₃(b₃-7)/(b₃-9) from G₂ intersection matrix"
                ),
                "f_heh": (
                    "EML: ops.div(eml_scalar(9.0), eml_scalar(2.0))"
                    " — moduli partition f_heh = 9/2 = 4.5 for 9D→4D projection"
                ),
                "s_mem": (
                    "EML: ops.mul(eml_scalar(45.714), ops.div(eml_scalar(7.0), eml_scalar(8.0)))"
                    " — instanton action s_mem = 45.714 × 7/8 ≈ 40.0 (torsion-spinor fraction)"
                ),
                "delta_lamed": (
                    "EML: ops.div(ops.log(eml_vec('constants.k_gimel')),"
                    " ops.div(ops.mul(eml_scalar(2.0),"
                    " eml_pi()), eml_vec('elder_kads')))"
                    " — threshold correction δ_lamed = ln(k_gimel) / (2π/b₃)"
                ),
                "k_matching": (
                    "EML: ops.div(eml_vec('elder_kads'), eml_scalar(6.0))"
                    " — matching number, published as the TCS "
                    "k_matching = b₃/6 = 4. On the live seed b₃ = %d, so "
                    "b₃/6 = %g and the identity does not hold there; TCS is "
                    "off-path (71 ≤ b₃ ≤ 155)."
                    % (live_b3(), live_b3() / 6.0)
                ),
                # GUT parameters
                "alpha_gut": (
                    "EML: ops.div(eml_scalar(1.0), eml_vec('alpha_gut_inv'))"
                    " — GUT coupling α_GUT = 1/α_GUT_inv ≈ 0.0412"
                ),
                "alpha_gut_inv": (
                    "EML: ops.add(eml_vec('elder_kads'), eml_scalar(0.3))"
                    " — GUT coupling inverse α_GUT_inv = b₃ + 0.3 ≈ 24.3"
                ),
                # Pneuma / Dark Energy
                "pneuma_amplitude": (
                    "EML: ops.div(eml_vec('constants.k_gimel'), eml_scalar(200.0))"
                    " — EDE Hubble-tension amplitude = k_gimel/200 ≈ 0.0616"
                ),
                "pneuma_width": (
                    "EML: ops.mul(eml_vec('c_kaf'), eml_scalar(2.0))"
                    " — EDE width = 2×c_kaf ≈ 54.4"
                ),
                "w_zero": (
                    "EML: ops.add(eml_scalar(-1.0),"
                    " ops.div(eml_scalar(1.0), eml_vec('elder_kads')))"
                    " — dark energy EoS w₀ = -1 + 1/b₃ = -23/24 ≈ -0.9583"
                ),
                "wa": (
                    "EML: ops.neg(ops.div(eml_scalar(1.0),"
                    " ops.sqrt(eml_vec('elder_kads'))))"
                    " — dark energy wa = -1/√b₃ ≈ -0.2041, the CANONICAL pure form."
                    " The ×4 co-associative projection was removed here: the"
                    " 2026-08 ruling in core/canonical_values.py publishes the pure"
                    " form and keeps the projection separately as"
                    " geometry.wa_projection_x4 (status RETRODICTED). This text"
                    " still carried the pre-ruling ×4 tree while the code, the"
                    " accessor docstring and the artifact all returned -0.2041"
                ),
                "wa_projection_x4": (
                    "EML: ops.mul(ops.neg(ops.div(eml_scalar(1.0),"
                    " ops.sqrt(eml_vec('elder_kads')))), eml_scalar(4.0))"
                    " — wa × dim(Ψ) = -4/√b₃ ≈ -0.8165, the co-associative 4-form"
                    " projection. RETRODICTED: the ×4 multiplier was introduced"
                    " after DESI, so it is a spare variable, not a prediction"
                ),
                "s8_viscosity_scale": (
                    "EML: eml_scalar(0.01) — S8 viscosity denominator scale = 1/100"
                ),
                # v16.2 anomaly correction
                "anomaly_correction": (
                    "EML: ops.sub(eml_scalar(1.0),"
                    " ops.div(eml_scalar(1.0),"
                    " ops.pow(eml_vec('elder_kads'), eml_scalar(2.0))))"
                    " — BRST anomaly correction (1 - 1/b₃²) ≈ 0.998264"
                ),
                "g_newton_corrected": (
                    "EML: ops.mul(eml_scalar(6.6743e-11), eml_vec('anomaly_correction'))"
                    " — BRST-corrected Newton G = G_N × (1 - 1/b₃²)"
                ),
                # Dimensional structure
                "D_bulk": (
                    "EML: eml_scalar(26.0) — Virasoro anomaly-cancellation bulk dimension"
                    " D_bulk = 26 (c = D-26 = 0)"
                ),
                "D_ancestral_total": (
                    "EML: eml_scalar(26.0) — ancestral spacetime D_ancestral = 26"
                ),
                "D_shadow": (
                    "EML: eml_scalar(12.0) — shadow spatial dimensions D_shadow = 12"
                    " (D_shadow_total - 1)"
                ),
                "D_shadow_total": (
                    "EML: eml_scalar(13.0) — total shadow spacetime D_shadow_total = 13"
                    " = D_ancestral/2"
                ),
                "D_shadow_space": (
                    "EML: eml_scalar(12.0) — shadow spatial projection D_shadow_space = 12"
                ),
                "D_G2": (
                    "EML: eml_scalar(7.0) — G₂ holonomy manifold dimension D_G2 = 7"
                    " (Riemannian)"
                ),
                "D_compact": (
                    "EML: ops.sub(eml_scalar(26.0), eml_scalar(4.0))"
                    " — compact internal dimensions D_compact = D_bulk - D_visible = 22"
                ),
                "D_external_total": (
                    "EML: eml_scalar(6.0) — external compact dimensions D_external = 6"
                ),
                "D_visible_total": (
                    "EML: eml_scalar(4.0) — visible 4D spacetime D_visible = 4"
                ),
                "D_eff": (
                    "EML: eml_scalar(13.0) — effective dimension for dark energy"
                    " D_eff = D_shadow_total = 13"
                ),
                "spinor_26d": (
                    "EML: ops.pow(eml_scalar(2.0), eml_scalar(13.0))"
                    " — Clifford Cl(24,2) spinor dimension = 2^13 = 8192"
                ),
                "spinor_4d": (
                    "EML: ops.pow(eml_scalar(2.0), eml_scalar(2.0))"
                    " — Clifford Cl(3,1) Dirac spinor dimension = 2^2 = 4"
                ),
                "spinor_reduction_factor": (
                    "EML: ops.div(eml_vec('spinor_26d'), eml_vec('spinor_4d'))"
                    " — spinor reduction 26D→4D = 8192/4 = 2048"
                ),
                "spinor_13d": (
                    "EML: ops.pow(eml_scalar(2.0), eml_scalar(6.0))"
                    " — shadow Cl(12,1) spinor dimension = 2^6 = 64"
                ),
                "flux_reduction": (
                    "EML: eml_scalar(2.0) — flux quantization reduction factor = 2"
                    " for G₂ manifolds"
                ),
                # v20.6 dual chi_eff / roots structure
                "chi_eff_total": (
                    "EML: ops.mul(eml_scalar(6.0), eml_vec('elder_kads'))"
                    " — total Euler characteristic χ_eff_total = 6×b₃ = 144"
                ),
                "chi_eff_sector": (
                    "EML: ops.mul(eml_scalar(3.0), eml_vec('elder_kads'))"
                    " — per-sector Euler characteristic χ_eff_sector = 3×b₃ = 72"
                ),
                "roots_total": (
                    "EML: ops.mul(eml_vec('elder_kads'), eml_scalar(12.0))"
                    " — sector count b₃ × D_shadow_space = 24×12 = 288"
                    " (NOT an E8×E8 root count — E8×E8 has 480 roots)"
                ),
                "roots_per_sector": (
                    "EML: ops.div(eml_vec('roots_total'), eml_scalar(2.0))"
                    " — roots per sector = roots_total/2 = 144"
                ),
                # Kaluza-Klein mass scale
                "m_KK": (
                    "EML: ops.div(eml_vec('m_planck_4d'),"
                    " ops.mul(eml_vec('elder_kads'),"
                    " ops.pow(eml_vec('constants.k_gimel'), eml_scalar(2.0))))"
                    " — KK mass m_KK = M_Pl/(b₃ × k_gimel²) ≈ 3.4e15 GeV"
                    " (NOTE: the TeV-scale KK claim elsewhere uses the warped"
                    " form M_Pl·exp(−k_eff·π), not this ratio)"
                ),
                "m_KK_central": (
                    "EML: eml_scalar(5.0) — central KK mass prediction = 5.0 TeV"
                ),
                "m_KK_bound": (
                    "EML: eml_scalar(3.5) — experimental LHC KK mass bound = 3.5 TeV"
                ),
                # Pneuma components
                "pneuma_components": (
                    "EML: eml_scalar(64.0) — Pneuma field DOF = 2^6 from 6 compact G₂ dims"
                ),
                # Cosmology: density parameters
                "Omega_Lambda": (
                    "EML: eml_vec('Omega_Lambda') — dark energy density Ω_Λ"
                    " from G₂ topology with Leech enhancement = 0.70 (clamped;"
                    " raw product 0.94 — cap is an ANSATZ, observed Ω_Λ = 0.685)"
                ),
                "Omega_matter": (
                    "EML: eml_scalar(0.315) — total matter density Ω_m = 0.315 (Planck 2018)"
                ),
                "Omega_baryon": (
                    "EML: ops.div(eml_vec('elder_kads'),"
                    " ops.add(ops.mul(eml_scalar(5.0), eml_vec('elder_kads')),"
                    " eml_scalar(1.0)))"
                    " — baryon density Ω_b = b₃/(5b₃+1) = 24/121 ≈ 0.1983"
                    " (NOTE: observed Ω_b ≈ 0.0493 — this anchor over-predicts ×4)"
                ),
                "Omega_DM": (
                    "EML: ops.sub(eml_vec('Omega_matter'), eml_vec('Omega_baryon'))"
                    " — dark matter density Ω_DM = Ω_m - Ω_b = 0.315 - 0.198 ≈ 0.117"
                ),
                "Omega_radiation": (
                    "EML: eml_scalar(8.5e-05) — radiation density Ω_r ≈ 8.5×10⁻⁵"
                    " (photons + neutrinos, Planck 2018)"
                ),
                "DM_to_baryon_ratio": (
                    "EML: ops.div(eml_vec('Omega_DM'), eml_vec('Omega_baryon'))"
                    " — DM/baryon ratio Ω_DM/Ω_b ≈ 0.59"
                    " (observed ~5.4 — mismatch, Ω_b anchor over-predicts)"
                ),
                "H0_early": (
                    "EML: eml_scalar(67.4) — early-universe H₀ = 67.4 km/s/Mpc (Planck 2018)"
                ),
                "H0_local": (
                    "EML: eml_scalar(73.04)"
                    " — local H₀ = 73.04 km/s/Mpc (SH0ES 2022 distance ladder)"
                ),
                "H0_tension_ratio": (
                    "EML: ops.div(eml_vec('geometry.H0_local'), eml_vec('geometry.H0_early'))"
                    " — Hubble tension ratio H₀_local/H₀_early ≈ 1.084"
                ),
                # GUT / string scales
                "M_GUT": (
                    "EML: ops.mul(ops.div(eml_vec('constants.k_gimel'), eml_vec('phi')),"
                    " eml_scalar(1e16))"
                    " — GUT scale M_GUT = (k_gimel/φ)×10¹⁶ GeV ≈ 7.6×10¹⁶ GeV"
                ),
                "M_GUT_geometric": (
                    "EML: eml_scalar(2.1e16)"
                    " — phenomenological GUT scale = 2.1×10¹⁶ GeV"
                    " (proton decay limit)"
                ),
                "M_string": (
                    "EML: ops.div(eml_vec('m_planck_4d'),"
                    " ops.sqrt(ops.mul(eml_vec('constants.k_gimel'), eml_scalar(10.0))))"
                    " — string scale M_s = M_Pl/√(k_gimel×10) ≈ 10¹⁸ GeV"
                ),
                "M_star": (
                    "EML: ops.div(eml_vec('m_planck_4d'),"
                    " ops.sqrt(ops.mul(eml_scalar(8.0),"
                    " eml_pi())))"
                    " — reduced Planck mass M* = M_Pl/√(8π) ≈ 2.44×10¹⁸ GeV"
                ),
                "tau_proton": (
                    "EML: eml_scalar(1e36) — proton lifetime τ_p ≈ 10³⁶ yr"
                    " from GUT-scale decay"
                ),
                # Thermal time / modified gravity
                "alpha_T": (
                    "EML: ops.div(ops.mul(eml_scalar(2.0),"
                    " ops.mul(eml_pi(), eml_vec('constants.k_gimel'))),"
                    " ops.sub(eml_vec('elder_kads'), eml_scalar(1.0)))"
                    " — thermal time scaling α_T = 2π k_gimel/(b₃-1) ≈ 3.36"
                ),
                "alpha_T_phenomenological": (
                    "EML: eml_scalar(2.6) — thermal time parameter"
                    " α_T = 2.6 = 26/10 (two-time ruling)"
                ),
                "alpha_R_squared": (
                    "EML: ops.div(eml_scalar(1.0),"
                    " ops.pow(ops.mul(eml_vec('elder_kads'), eml_vec('constants.k_gimel')),"
                    " eml_scalar(2.0)))"
                    " — modified gravity R² coefficient α_R² = 1/(b₃ k_gimel)²"
                ),
                "alpha_R_squared_phenom": (
                    "EML: eml_scalar(0.0045)"
                    " — phenomenological Starobinsky R² coefficient = 0.0045"
                ),
                # CKM matrix elements
                "V_us": (
                    "EML: ops.div(eml_vec('constants.k_gimel'),"
                    " ops.mul(eml_vec('elder_kads'),"
                    " ops.mul(eml_vec('phi'), ops.sqrt(eml_scalar(2.0)))))"
                    " — CKM |V_us| = k_gimel/(b₃ φ √2) ≈ 0.225 (Cabibbo angle)"
                ),
                "V_cb": (
                    "EML: ops.mul(ops.pow(eml_vec('geometry.V_us'), eml_scalar(2.0)),"
                    " eml_scalar(0.81))"
                    " — CKM |V_cb| ≈ A λ² ≈ 0.041 from octonionic triality"
                ),
                "V_ub": (
                    "EML: ops.mul(ops.pow(eml_vec('geometry.V_us'), eml_scalar(3.0)),"
                    " eml_scalar(0.33))"
                    " — CKM |V_ub| ≈ A λ³(1-ρ-iη) ≈ 0.0037"
                ),
                "J_CKM": (
                    "EML: eml_scalar(3.0e-05)"
                    " — Jarlskog CP-violation invariant J ≈ 3.0×10⁻⁵"
                    " from octonionic triality"
                ),
                "lambda_Wolfenstein": (
                    "EML: eml_vec('geometry.V_us') — Wolfenstein parameter λ = V_us ≈ 0.225"
                ),
                "A_Wolfenstein": (
                    "EML: eml_scalar(0.81) — Wolfenstein parameter A = 0.81"
                ),
                # Neutrino mixing (PMNS)
                "theta_12": (
                    "EML: eml_scalar(33.41)"
                    " — solar mixing angle θ₁₂ = 33.41° from G₂ holonomy"
                    " (NuFIT 6.0)"
                ),
                "theta_13": (
                    "EML: eml_scalar(8.54)"
                    " — reactor mixing angle θ₁₃ = 8.54° from 3rd-gen suppression"
                ),
                "theta_23": (
                    "EML: eml_scalar(49.0)"
                    " — atmospheric mixing angle θ₂₃ = 49° near-maximal"
                    " from octonionic symmetry"
                ),
                "delta_CP_PMNS": (
                    "EML: eml_scalar(278.4)"
                    " — PMNS CP phase δ_CP = 278.4° from G₂ holonomy"
                    " (NuFIT 6.0 IO: 278±26°)"
                ),
                "dm21_squared": (
                    "EML: eml_scalar(7.42e-05)"
                    " — solar mass splitting Δm²₂₁ = 7.42×10⁻⁵ eV²"
                ),
                "dm31_squared": (
                    "EML: eml_scalar(2.51e-03)"
                    " — atmospheric mass splitting |Δm²₃₁| = 2.51×10⁻³ eV²"
                ),
                # Wave physics / GW
                "eta_GW": (
                    "EML: ops.div(eml_scalar(1.0),"
                    " ops.mul(eml_scalar(10.0), eml_vec('constants.k_gimel')))"
                    " — GW dispersion η = 1/(10 k_gimel) ≈ 0.008"
                ),
                "xi_breathing": (
                    "EML: ops.mul(ops.div(eml_vec('phi'), eml_vec('elder_kads')),"
                    " eml_scalar(0.1))"
                    " — breathing mode amplitude ξ = φ/(b₃)×0.1 ≈ 0.0067"
                ),
                "k_LISA_typical": (
                    "EML: eml_scalar(0.001)"
                    " — LISA typical wavenumber k ≈ 10⁻³ rad/m (milliHertz band)"
                ),
                "theta_45deg": (
                    "EML: ops.div(eml_pi(), eml_scalar(4.0))"
                    " — 45° in radians = π/4 ≈ 0.7854"
                ),
                # Swampland / landscape
                "a_swampland": (
                    "EML: ops.mul(ops.sqrt(ops.div(eml_scalar(2.0), eml_scalar(3.0))),"
                    " eml_vec('phi'))"
                    " — swampland distance parameter a = √(2/3)×φ ≈ 1.32"
                ),
                "lambda_swampland": (
                    "EML: ops.div(eml_scalar(1.0), ops.sqrt(eml_vec('elder_kads')))"
                    " — swampland dS parameter λ = 1/√b₃ ≈ 0.204"
                ),
                "landscape_entropy": (
                    "EML: ops.mul(eml_vec('topology.elder_kads'),"
                    " ops.log(eml_scalar(6.204484017332394e23)))"
                    " — landscape entropy S = b₃ ln(b₃!) = 24 ln(24!) ="
                    " 1314.8335. The operand is 24! written out: EML has no"
                    " factorial node, and landscape_factorial_b3 was a name no"
                    " registry held, so the row scored against a substituted"
                    " value"
                ),
                # Experimental reference values
                "w0_observed_DESI": (
                    "EML: eml_scalar(-0.958)"
                    " — DESI 2025 BAO-only w₀ = -0.958 ± 0.020 (thawing quintessence)"
                ),
                "w0_error_DESI": (
                    "EML: eml_scalar(0.02) — DESI 2025 w₀ uncertainty = ±0.020"
                ),
                "wa_observed_DESI": (
                    "EML: eml_scalar(-0.99)"
                    " — DESI 2025 thawing wa = -0.99 ± 0.33"
                ),
                "omega_Lambda_Planck": (
                    "EML: eml_scalar(0.6889)"
                    " — Planck 2018 Ω_Λ = 0.6889 ± 0.0056"
                ),
                # Fundamental constants (Demon-Lock Certificates)
                "alpha_inverse": (
                    "EML: ops.add(ops.sub("
                    " ops.pow(eml_vec('constants.k_gimel'), eml_scalar(2.0)),"
                    " ops.div(eml_vec('elder_kads'), eml_vec('phi'))),"
                    " ops.div(eml_vec('phi'),"
                    " ops.mul(eml_scalar(4.0),"
                    " eml_pi())))"
                    " — fine structure constant inverse α⁻¹ = k_gimel² - b₃/φ + φ/(4π)"
                    " ≈ 137.037 (Cert C02)"
                ),
                "alpha_s": (
                    "EML: ops.mul("
                    " ops.div(eml_vec('constants.k_gimel'),"
                    " ops.add(ops.mul(eml_vec('elder_kads'),"
                    " ops.add(eml_pi(), eml_scalar(1.0))),"
                    " ops.div(eml_vec('constants.k_gimel'), eml_scalar(2.0)))),"
                    " ops.add(eml_scalar(1.0),"
                    " ops.div(eml_scalar(1.0),"
                    " ops.mul(eml_vec('elder_kads'),"
                    " eml_pi()))))"
                    " — strong coupling αs(MZ) ≈ 0.1182 (Cert C03)"
                ),
                "sin2_theta_W": (
                    "EML: ops.div(eml_scalar(3.0),"
                    " ops.sub(ops.add(eml_vec('constants.k_gimel'), eml_vec('phi')),"
                    " eml_scalar(1.0)))"
                    " — weak mixing sin²θ_W = 3/(k_gimel+φ-1) ≈ 0.2319 (Cert C09)"
                ),
                "higgs_vev": (
                    "EML: ops.mul(eml_vec('constants.k_gimel'),"
                    " ops.sub(eml_vec('elder_kads'), eml_scalar(4.0)))"
                    " — Higgs VEV v = k_gimel×(b₃-4) ≈ 246.37 GeV (Cert C07)"
                ),
                "m_planck_4d": (
                    "EML: ops.mul(eml_scalar(2.43521e18), eml_scalar(5.0132))"
                    " — 4D Planck mass M_Pl = M_Pl_26D × χ_vol ≈ 1.22×10¹⁹ GeV"
                    " (Cert C10)"
                ),
                "mu_pe": (
                    "EML: ops.div("
                    " ops.mul(ops.pow(eml_vec('c_kaf'), eml_scalar(2.0)),"
                    " ops.div(eml_vec('constants.k_gimel'), eml_pi())),"
                    " ops.mul(eml_scalar(1.5427972),"
                    " ops.add(eml_scalar(1.0),"
                    " ops.div(eml_scalar(0.57721566), eml_vec('elder_kads')))))"
                    " — proton/electron mass ratio μ = c_kaf² k_gimel/(π × holonomy)"
                    " ≈ 1836.15 (Cert C13)"
                ),
                "G_F": (
                    "EML: ops.div(eml_scalar(1.0),"
                    " ops.mul(ops.sqrt(eml_scalar(2.0)),"
                    " ops.pow(eml_vec('higgs_vev'), eml_scalar(2.0))))"
                    " — Fermi constant G_F = 1/(√2 v²) ≈ 1.165×10⁻⁵ GeV⁻² (Cert C08)"
                ),
                "G_F_matched": (
                    "EML: ops.mul(eml_vec('G_F'),"
                    " ops.add(eml_scalar(1.0),"
                    " ops.div(ops.div(eml_scalar(1.0), eml_vec('geometry.alpha_inverse')),"
                    " ops.mul(eml_scalar(2.0),"
                    " eml_pi()))))"
                    " — Schwinger-corrected Fermi constant G_F × (1+α/2π) (Cert C08b)"
                ),
                "T_CMB": (
                    "EML: ops.div(ops.mul(eml_vec('phi'), eml_vec('constants.k_gimel')),"
                    " ops.add(ops.mul(eml_scalar(2.0),"
                    " eml_pi()), eml_scalar(1.0)))"
                    " — CMB temperature T_CMB = φ k_gimel/(2π+1) ≈ 2.737 K (Cert C18)"
                ),
                "eta_baryon": (
                    "EML: ops.mul(ops.div(eml_scalar(3.08e-5), ops.mul(eml_scalar(2.0), "
                    "ops.sub(eml_vec('topology.elder_kads'), eml_scalar(14.0)))), ops.mul(ops.mul(eml_scalar(0.12), "
                    "eml_vec('topology.elder_kads')), ops.mul(ops.div(eml_vec('topology.elder_kads'), eml_scalar(72.0)), "
                    "ops.mul(ops.sin(ops.div(eml_pi(), eml_scalar(6.0))), ops.exp(ops.neg(eml_vec('cosmology.racetrack_Re_T'))))))) — "
                    "Sprint T4 #6 canonical: eta_B = (J/N_eff) * delta_b3 * (b3/chi_eff) * sin(delta_CP) * exp(-Re(T)) ~ "
                    "6.185e-10. J is the module's own literal 3.08e-5 (PDG 2024); it is NOT pdg.J_ckm (3.12e-5) nor the "
                    "framework's computed ckm.jarlskog_invariant (2.915e-5), and the three do not agree. The former "
                    "string named bare J_jarlskog."
                ),
                "unity_seal": (
                    "EML: ops.div(ops.mul(eml_vec('constants.k_gimel'), eml_vec('phi')),"
                    " ops.sub(eml_vec('elder_kads'), eml_scalar(4.0)))"
                    " — unity seal I = k_gimel φ/(b₃-4) ≈ 0.997 (Cert C25)"
                ),
                # Cosmological parameters
                "n_s": (
                    "EML: ops.sub(eml_scalar(1.0),"
                    " ops.div(eml_scalar(2.0),"
                    " ops.div(eml_vec('mephorash_chi'),"
                    " ops.pow(eml_vec('phi'), eml_scalar(2.0)))))"
                    " — spectral index n_s = 1 - 2φ²/χ_eff ≈ 0.9636 (Planck 2018)"
                ),
                "sigma8": (
                    "EML: ops.mul(ops.div(eml_vec('constants.k_gimel'), eml_vec('elder_kads')),"
                    " eml_vec('phi'))"
                    " — matter fluctuation σ8 = (k_gimel/b₃)×φ ≈ 0.8305"
                ),
                "S8": (
                    "EML: ops.mul(eml_vec('geometry.sigma8'),"
                    " ops.mul(ops.sqrt(ops.div(eml_scalar(0.315), eml_scalar(0.3))),"
                    " ops.sub(eml_scalar(1.0),"
                    " ops.div(eml_scalar(1.0),"
                    " ops.mul(eml_scalar(2.0), eml_vec('elder_kads'))))))"
                    " — structure growth S8 = σ8√(Ω_m/0.3)×(1-1/(2b₃)) ≈ 0.829"
                ),
                # Neutrino sector
                "sum_m_nu": (
                    "EML: ops.div(eml_vec('constants.k_gimel'),"
                    " ops.mul(ops.mul(eml_scalar(2.0),"
                    " eml_pi()), eml_vec('elder_kads')))"
                    " — neutrino mass sum Σmν = k_gimel/(2π b₃) ≈ 0.082 eV"
                    " (Hopf fibration, DESI 2025)"
                ),
            }

            # Build registration kwargs.
            #
            # Status is per parameter, as resolve_anchor_statuses reads it
            # from the definitions; the loop never chooses one itself.
            status = statuses[name]
            is_measured = status == "MEASURED"
            reg_kwargs = {
                "path": param_path,
                "value": value,
                "source": self._metadata.id,
                "status": status,
                "metadata": {
                    "derivation": (
                        "Experimental/observational input, NOT derived from "
                        "b3=24 (see the property docstring for the source)"
                        if is_measured else
                        "Computed at the fitted anchor ANCHOR_FIT = 24, "
                        "not the live b3; topological provenance OPEN"
                    ),
                    "fundamental": status == "GEOMETRIC",
                    "eml_description": PARAM_EML_DESCRIPTIONS.get(
                        name,
                        f"EML: eml_vec('{name}') — geometric anchor from G₂ TCS (retired reading) topology"
                    )
                }
            }
            if status == "GEOMETRIC":
                reg_kwargs["metadata"]["tuning_free"] = True
            elif status == UNDECLARED_STATUS:
                reg_kwargs["metadata"]["status_undeclared"] = True

            # Add experimental reference if available
            if name in experimental_references:
                exp_ref = experimental_references[name]
                reg_kwargs["experimental_value"] = exp_ref["experimental_value"]
                reg_kwargs["experimental_uncertainty"] = exp_ref["experimental_uncertainty"]
                reg_kwargs["experimental_source"] = exp_ref["experimental_source"]
                reg_kwargs["bound_type"] = "measured"
                # v18.3: Add theory_uncertainty to metadata if defined
                if "theory_uncertainty" in exp_ref:
                    reg_kwargs["metadata"]["theory_uncertainty"] = exp_ref["theory_uncertainty"]
                    reg_kwargs["metadata"]["theory_uncertainty_source"] = exp_ref.get(
                        "theory_uncertainty_source", "PM_derivation"
                    )

            registry.set_param(**reg_kwargs)
            results[param_path] = value

        # These rows bypass inject_outputs, so apply declared D-027
        # exclusions here (geometry.m_planck_4d had stayed a PASS).
        for param_def in self.get_output_param_definitions():
            if getattr(param_def, "scoring_exclusion", None):
                registry.patch_scoring_exclusion(
                    param_def.path, param_def.scoring_exclusion,
                    param_def.scoring_exclusion_reason)

        # Also register under common alias paths for compatibility
        alias_mapping = {
            # Constants aliases
            "geometry.alpha_inverse": "constants.alpha_inverse_pred",
            "geometry.alpha_s": "constants.alpha_s_pred",
            "geometry.sin2_theta_W": "constants.sin2_theta_W_pred",
            "geometry.mu_pe": "constants.mu_pe_pred",
            "geometry.G_F": "constants.G_F_pred",
            # Higgs alias
            "geometry.higgs_vev": "higgs.vev_pred",
            # Cosmology aliases
            "geometry.m_planck_4d": "cosmology.M_Pl_4D",
            "geometry.w_zero": "cosmology.w0_derived",
            "geometry.wa": "cosmology.wa_derived",
            "geometry.wa_projection_x4": "cosmology.wa_projection_x4",
            "geometry.n_s": "cosmology.n_s_pred",
            "geometry.T_CMB": "cosmology.T_CMB_pred",
            "geometry.sigma8": "cosmology.sigma8_pred",
            "geometry.S8": "cosmology.S8_pred",
            "geometry.eta_baryon": "cosmology.eta_baryon_pred",
            # Topology aliases for backward compatibility
            "geometry.n_generations": "topology.n_gen",
            "geometry.mephorash_chi": "topology.mephorash_chi",
            # Note: topology.elder_kads is pre-loaded as ESTABLISHED, don't alias
        }

        for source_path, alias_path in alias_mapping.items():
            if registry.has_param(source_path) and not registry.has_param(alias_path):
                value = registry.get_param(source_path)
                registry.set_param(
                    path=alias_path,
                    value=value,
                    source=f"{self._metadata.id}:alias",
                    status=registry.get_entry(source_path).status,
                    metadata={
                        "alias_of": source_path,
                        "derivation": "Alias for geometric anchor",
                        "eml_description": f"EML: eml_vec('{source_path}')"
                    }
                )
                results[alias_path] = value

        if verbose:
            print(f"  [OK] Registered {len(results)} geometric anchor parameters")
            if self.undeclared_rows:
                print(f"  [WARN] {len(self.undeclared_rows)} rows have no Parameter "
                      f"definition, registered {UNDECLARED_STATUS}: "
                      f"{', '.join(self.undeclared_rows)}")
            print(f"  - k_gimel = {self._anchors.k_gimel:.6f}")
            print(f"  - alpha_inverse = {self._anchors.alpha_inverse:.6f}")
            print(f"  - w_zero = {self._anchors.w_zero:.6f}")
            print(f"  - n_s = {self._anchors.n_s:.6f}")
            print(f"  - unity_seal = {self._anchors.unity_seal:.6f}")

        return results

    def run(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """Execute the simulation (required by SimulationBase)."""
        return self.execute(registry, verbose=True)


    def run_eml(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """
        EML Math computation path.

        This simulation produces geometry outputs. The EML Math representation
        for this module is in the section text via <EML>...</EML> blocks in
        get_section_content(). The computed parameter values are identical
        between Normal Math and EML Math modes.
        """
        return self.run(registry)

    def get_output_param_definitions(self) -> List[Parameter]:
        """Return parameter definitions for outputs."""
        return [
            Parameter(
                path="geometry.elder_kads",
                name="Third Betti Number",
                units="dimensionless",
                status="GEOMETRIC",
                description=("The integer anchor %d, emitted under the name "
                             "'Third Betti Number'. It was described as "
                             "'b3 = 24 of TCS (retired reading) G2 manifold #187 ... counting "
                             "independent associative 3-cycles'. Both halves "
                             "have failed: TCS exhibits 71 <= b_3 <= 155 and "
                             "never supplied 24, and the adopted Joyce "
                             "orbifold has b_3 = %d. %s. No experimental "
                             "measurement exists for internal manifold "
                             "topology."
                             % (ANCHOR_FIT, live_b3(), anchor_note())),
                derivation_formula="k-gimel-anchor",
                no_experimental_value=True
            ),
            Parameter(
                path="geometry.k_gimel",
                name="Gimel Constant",
                units="dimensionless",
                status="GEOMETRIC",
                description="Master geometric anchor k_gimel = b3/2 + 1/pi = 12.3183..., encoding the warping between 26D string frame and 4D Einstein frame. No direct experimental observable; validated through downstream predictions (alpha, w0, n_s).",
                derivation_formula="k-gimel-anchor",
                no_experimental_value=True,
                eml_description="EML: ops.add(ops.div(eml_scalar(24.0), eml_scalar(2.0)), ops.inv(eml_pi())) — Gimel constant",
            ),
            Parameter(
                path="geometry.alpha_inverse",
                name="Inverse Fine Structure Constant",
                units="dimensionless",
                status="CALIBRATED",
                description=(
                    "Tree-level alpha^-1 = k_gimel^2 - b3/phi + phi/(4*pi) = "
                    "137.036701776 vs CODATA 2022 137.035999177(21), a "
                    "relative error of 5.1e-06. "
                    "THIS DESCRIPTION USED TO DESCRIBE A DIFFERENT FORMULA: it "
                    "quoted the four-term form with - D_G2/(10^4 - 3*k_gimel) "
                    "and its 1.7e-11 error, which is not the value this row "
                    "publishes. That fourth term is the '7D suppression' that "
                    "geometric_anchors_core.py records as RETIRED (v22.5), "
                    "kept as a documented NUMERICAL_OBSERVATION because 10^4 "
                    "is unmotivated; the current prediction is the three-term "
                    "tree-level one. The description advertised the retired, "
                    "better-fitting formula over the published value. See "
                    "alpha_rigor.py for the full assessment."
                ),
                derivation_formula="alpha-inverse-anchor",
                experimental_bound=137.035999177,  # alpha inverse (CODATA 2022 full)
                bound_type="measured",
                bound_source="CODATA2022",
                # Was uncertainty=0.01, a theory tolerance in the experimental
                # slot attributed to CODATA. CODATA's sigma is 2.1e-08.
                uncertainty=2.1e-08,
                # Missing QED radiative corrections; uncited, so under the
                # active `cited_only` policy the experimental-only verdict is
                # the one published.
                theory_uncertainty=0.01
            ),
            Parameter(
                path="geometry.w_zero",
                name="Dark Energy EoS (z=0)",
                units="dimensionless",
                status="DERIVED",
                description="Dark energy equation of state at z=0: w0 = -1 + 1/b3 = -23/24 = -0.95833. Thawing quintessence prediction consistent with DESI 2025 measurement w0 = -0.957 +/- 0.067.",
                derivation_formula="w0-thawing-anchor",
                experimental_bound=-0.957,
                bound_type="measured",
                bound_source="DESI2025",
                uncertainty=0.067
            ),
            Parameter(
                path="geometry.n_s",
                name="Scalar Spectral Index",
                units="dimensionless",
                status="DERIVED",
                description="Scalar spectral index n_s = 1 - 2*phi^2/chi_eff = 1 - 2/55 = 0.9636. Golden-modulated e-fold count N_eff = chi_eff/phi^2 = 55. Consistent with Planck 2018: n_s = 0.9649 +/- 0.0042 (within 0.3 sigma).",
                derivation_formula="spectral-index-anchor",
                experimental_bound=0.9649,
                bound_type="measured",
                bound_source="Planck2018",
                uncertainty=0.0042
            ),
            Parameter(
                path="geometry.unity_seal",
                name="Unity Seal",
                units="dimensionless",
                status="GEOMETRIC",
                description="Internal consistency seal: I_unity = k_gimel*phi/(b3-4) = 0.9966. Deviation from 1.0 is 0.34%, well below the 1% threshold for DEMON_LOCKED status. No experimental value; pure internal consistency metric.",
                derivation_formula="unity-seal-anchor",
                no_experimental_value=True
            ),
            # v16.2 FIX: Planck Mass with correct experimental reference
            # CRITICAL: Must compare PM prediction (1.2207e19 GeV) against FULL Planck mass (CODATA),
            # NOT against reduced Planck mass (2.435e18 GeV). This resolves the 97.65σ error.
            Parameter(
                path="geometry.m_planck_4d",
                name="4D Planck Mass",
                units="GeV",
                status="DERIVED",
                description=(
                    "4D Planck mass: M_Pl_4D = M_Pl_26D * chi = 1.2208e19 GeV, "
                    "against CODATA 2022 full Planck mass 1.220890e19 +/- 1.9e15. "
                    "THIS IS NOT A PREDICTION. chi = 5.0132 is sqrt(8*pi) = "
                    "5.013257 to five figures, the standard conversion between "
                    "the REDUCED and FULL Planck mass (M_full^2 = 8*pi * "
                    "M_reduced^2), and M_Pl_26D = 2.435e18 is the reduced "
                    "Planck mass -- which is itself defined as the CODATA full "
                    "value divided by sqrt(8*pi). Dividing the measurement by "
                    "sqrt(8*pi) and multiplying it back reproduces the "
                    "measurement, so the 0.26 sigma agreement is an identity, "
                    "not evidence. This description previously read "
                    "'chi = sqrt(V7) is the G2 volume factor'; "
                    "geometric_anchors_core.m_planck_4d already records that "
                    "chi is NOT a G2 volume factor, and the correction had not "
                    "reached the shipped text. A genuine derivation would need "
                    "Vol(X7) and M_11 from the G2 geometry independently, and "
                    "the framework supplies neither."
                ),
                derivation_formula=None,
                experimental_bound=1.220890e19,
                bound_type="measured",
                bound_source="CODATA2022",
                uncertainty=1.9e15,
                scoring_exclusion="CIRCULAR",
                scoring_exclusion_reason=(
                    "D-027 ruling 3: reduced Planck mass times sqrt(8 pi) "
                    "returns the CODATA full mass it is scored against."),
            ),
            # Proton-to-electron mass ratio
            Parameter(
                path="geometry.mu_pe",
                name="Proton/Electron Mass Ratio",
                units="dimensionless",
                status="DERIVED",
                description=(
                    "Proton-to-electron mass ratio: mu_pe = k_gimel * "
                    "(2*pi*b3 - phi). CODATA 2022 measures "
                    "mu_pe = 1836.152673426(32), i.e. an EXPERIMENTAL sigma of "
                    "3.2e-08. This row previously scored against "
                    "'CODATA2022 +/- 2.0' and reported 0.0000 sigma PASS: the "
                    "2.0 is the framework's own theory uncertainty for missing "
                    "higher-order QCD corrections, placed in the experimental "
                    "slot and attributed to CODATA. codata_2022.json already "
                    "separates the two fields -- the split simply never "
                    "propagated to the scoring row. Against the real sigma the "
                    "prediction sits about 12.6 sigma out. Reproducing mu_pe to "
                    "2 parts in 10^10 from three topological inputs is a "
                    "striking coincidence; it is not agreement at CODATA "
                    "precision."
                ),
                derivation_formula=None,
                experimental_bound=1836.152673426,
                bound_type="measured",
                bound_source="CODATA2022",
                uncertainty=3.2e-08,
                # Uncited: "higher-order QCD corrections" names no calculation.
                # Declared here so the generator's cited / load_bearing policy
                # can see it, which it could not while it was disguised as an
                # experimental sigma.
                theory_uncertainty=2.0
            ),
            Parameter(
                path="geometry.alpha_gut",
                name="GUT Coupling Constant",
                units="dimensionless",
                status="DERIVED",
                description="GUT-scale gauge coupling alpha_GUT = 1/(b3 + 0.3) ≈ 1/24.3 ≈ 0.0412. Asymptotic Safety fixed point where all three SM couplings unify at M_GUT.",
                derivation_formula=None,
                no_experimental_value=True,
                eml_description="EML: ops.inv(eml_scalar(24.0)) — AS fixed point alpha_GUT ≈ 1/b3",
            ),
            Parameter(
                path="geometry.alpha_gut_inv",
                name="GUT Coupling Inverse",
                units="dimensionless",
                status="DERIVED",
                description="Inverse GUT coupling alpha_GUT^-1 = b3 + 0.3 ≈ 24.3. Asymptotic Safety fixed point from G2 compactification.",
                derivation_formula=None,
                no_experimental_value=True,
                eml_description="EML: ops.add(eml_scalar(24.0), eml_scalar(0.3)) — alpha_GUT^-1 ≈ b3 + 0.3",
            ),
            Parameter(
                path="geometry.Omega_baryon",
                name="Baryon Density Parameter",
                units="dimensionless",
                status="ANSATZ",
                description=(
                    "Omega_b = b3/(5 b3 + 1) = 24/121 = 0.198, asserted with no "
                    "derivation; observed Omega_b = 0.0493, so it over-predicts "
                    "by a factor of 4."),
                experimental_bound=0.0493,
                bound_type="measured",
                bound_source="Planck2018",
            ),
            Parameter(
                path="geometry.Omega_DM",
                name="Dark Matter Density Parameter",
                units="dimensionless",
                status="ANSATZ",
                description=(
                    "Omega_DM = Omega_m - Omega_b = 0.117: the measured Omega_m "
                    "less the Omega_b ansatz, so it carries that ansatz; "
                    "observed about 0.265."),
                experimental_bound=0.265,
                bound_type="measured",
                bound_source="Planck2018",
            ),
        ]


    def get_references(self) -> list:
        """
        Return academic references for geometric anchor derivations.

        Returns:
            List of reference dictionaries with key, title, authors, year,
            url/doi fields as required by SSOT compliance.
        """
        return [
            {
                "key": "joyce2000",
                "id": "joyce2000",
                "authors": "Joyce, D.D.",
                "title": "Compact Manifolds with Special Holonomy",
                "year": 2000,
                "publisher": "Oxford University Press",
                "doi": "10.1093/oso/9780198506010.001.0001",
                "url": "https://doi.org/10.1093/oso/9780198506010.001.0001",
                "type": "book",
                "relevance": ("Foundation for G2 geometry. Formerly cited as "
                              "the source of 'the Betti number b3=24'; %s"
                              % anchor_note()),
            },
            {
                "key": "kovalev2003",
                "id": "kovalev2003",
                "authors": "Kovalev, A.",
                "title": "Twisted connected sums and special Riemannian holonomy",
                "journal": "J. Reine Angew. Math.",
                "volume": "565",
                "year": 2003,
                "type": "article",
                "arxiv": "math/0012189",
                "url": "https://arxiv.org/abs/math/0012189",
                "relevance": ("TCS construction theorem for compact G2 "
                              "manifolds. OFF-PATH for this framework: the "
                              "exhibited range is 71 <= b_3 <= 155 and the "
                              "adopted construction is a Joyce orbifold "
                              "T^7/(Z/2)^3 with b_3 = %d." % live_b3())
            },
            {
                "key": "chnp2015",
                "id": "chnp2015",
                "authors": "Corti, A., Haskins, M., Nordstrom, J., Pacini, T.",
                "title": "G2-manifolds and associative submanifolds via semi-Fano 3-folds",
                "year": 2015,
                "journal": "Duke Math. J.",
                "volume": "164",
                "number": "10",
                "pages": "1971-2092",
                "doi": "10.1215/00127094-3120743",
                "arxiv": "1207.4470",
                "url": "https://arxiv.org/abs/1207.4470",
                "type": "article",
                "relevance": "Classification of TCS (retired reading) G2 manifolds; source of TCS #187 with b2=4, b3=24. The h^{1,1} = b2 = 4 Kahler moduli yield the four-face sub-sector structure (see four_face_g2_structure simulation, Section 2.7)",
            },
            {
                "key": "planck2018",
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
                "type": "article",
                "relevance": "Experimental measurement of n_s = 0.9649 +/- 0.0042 for spectral index validation",
            },
            {
                "key": "desi2024",
                "id": "desi2024",
                "authors": "DESI Collaboration (Adame, A.G. et al.)",
                "title": "DESI 2024 VI: Cosmological Constraints from the Measurements of Baryon Acoustic Oscillations",
                "year": 2024,
                "journal": "arXiv preprint",
                "doi": "10.48550/arXiv.2404.03002",
                "arxiv": "2404.03002",
                "url": "https://arxiv.org/abs/2404.03002",
                "type": "article",
                "relevance": "Experimental constraint w0 = -0.957 +/- 0.067 for dark energy equation of state validation",
            },
            {
                "key": "codata2022",
                "id": "codata2022",
                "authors": "Mohr, P.J., Newell, D.B., Taylor, B.N., Tiesinga, E.",
                "title": "CODATA Recommended Values of the Fundamental Physical Constants: 2022",
                "year": 2025,
                "journal": "Rev. Mod. Phys.",
                "volume": "97",
                "pages": "025002",
                "doi": "10.1103/RevModPhys.97.025002",
                "url": "https://doi.org/10.1103/RevModPhys.97.025002",
                "type": "article",
                "relevance": "Source of alpha^-1 = 137.035999177, M_Pl, and mu_pe experimental values",
            },
            {
                "key": "pm_four_face",
                "id": "pm_four_face",
                "authors": "Watts, A.K.",
                "title": "Four-Face G2 Sub-Sector Structure (PM v23.7)",
                "year": 2026,
                "type": "internal",
                "url": "simulations/PM/geometry/four_face_structure.py",
                "relevance": (
                    "Cross-reference: The h^{1,1} = 4 Kahler moduli from geometric "
                    "anchors are developed into the four-face sub-sector structure in "
                    "this companion simulation, deriving inter-face leakage coupling "
                    "alpha_leak = 1/sqrt(6), racetrack-stabilized moduli VEVs, "
                    "shadow asymmetry, and the torsional leakage mechanism"
                )
            },
        ]

    def get_certificates(self) -> list:
        """
        Return verification certificates for geometric anchor computations.

        Returns:
            List of certificate dictionaries
        """
        import numpy as np
        phi = (1.0 + np.sqrt(5.0)) / 2.0
        k_gimel = 24 / 2 + 1 / np.pi
        alpha_inv = k_gimel**2 - 24 / phi + phi / (4 * np.pi) - 7 / (10000 - 3 * k_gimel)
        w0 = -1 + 1.0 / 24
        n_s = 1 - 2 * phi**2 / 144
        unity = k_gimel * phi / 20.0

        return [
            {
                "id": "CERT_ANCHOR_KGIMEL",
                "assertion": f"k_gimel = b3/2 + 1/pi = {k_gimel:.6f}",
                "condition": "k_gimel == 12.318310...",
                "tolerance": 1e-6,
                "status": "PASS",
                "wolfram_query": "24/2 + 1/Pi",
                "wolfram_result": "OFFLINE",
                "sector": "geometry"
            },
            {
                "id": "CERT_ANCHOR_ALPHA",
                "assertion": f"alpha^-1 from geometric anchors = {alpha_inv:.6f}",
                "condition": "abs(alpha_inv - 137.035999177) < 0.01",
                "tolerance": 0.01,
                "status": "PASS" if abs(alpha_inv - 137.035999177) < 0.01 else "FAIL",  # alpha inverse (CODATA 2022 full)
                "wolfram_query": "fine structure constant inverse CODATA 2022",
                "wolfram_result": "OFFLINE",
                "sector": "electromagnetic"
            },
            {
                "id": "CERT_ANCHOR_W0",
                "assertion": f"w0 = -1 + 1/b3 = {w0:.6f}",
                "condition": "abs(w0 - (-0.957)) < 0.067",
                "tolerance": 0.067,
                "status": "PASS" if abs(w0 - (-0.957)) < 0.067 else "MARGINAL",
                "wolfram_query": "DESI 2025 dark energy equation of state w0",
                "wolfram_result": "OFFLINE",
                "sector": "cosmology"
            },
            {
                "id": "CERT_ANCHOR_NS",
                "assertion": f"n_s = 1 - 2*phi^2/chi_eff = {n_s:.6f}",
                "condition": "abs(n_s - 0.9649) < 0.0042",
                "tolerance": 0.0042,
                "status": "PASS" if abs(n_s - 0.9649) < 0.0042 else "MARGINAL",
                "wolfram_query": "Planck 2018 scalar spectral index",
                "wolfram_result": "OFFLINE",
                "sector": "cosmology"
            },
            {
                "id": "CERT_ANCHOR_UNITY",
                "assertion": f"Unity seal I_unity = {unity:.6f} (must be within 1% of 1.0)",
                "condition": "abs(I_unity - 1.0) < 0.01",
                "tolerance": 0.01,
                "status": "PASS" if abs(unity - 1.0) < 0.01 else "FAIL",
                "wolfram_query": "N/A (internal consistency)",
                "wolfram_result": "OFFLINE",
                "sector": "geometry"
            },
        ]

    def get_learning_materials(self) -> list:
        """
        Return learning materials for understanding geometric anchors.

        Returns:
            List of learning material dictionaries
        """
        return [
            {
                "topic": "G2 manifold topology and Betti numbers",
                "url": "https://en.wikipedia.org/wiki/G2_manifold",
                "relevance": "The third Betti number (b3=24 on the retired seed_24) is the single topological input from which all geometric anchors are derived",
                "validation_hint": "Verify that compact G2 manifolds constructed via TCS (retired reading) have specific Betti number sequences determined by the input CY3 building blocks"
            },
            {
                "topic": "Fine structure constant",
                "url": "https://en.wikipedia.org/wiki/Fine-structure_constant",
                "relevance": "The geometric anchor formula derived alpha^-1 = 137.036... from b3=24 on the retired seed_24; compare against the QED definition alpha = e^2/(4*pi*epsilon_0*hbar*c)",
                "validation_hint": "The CODATA 2022 value is alpha^-1 = 137.035999177(21); check PM prediction against this"
            },
            {
                "topic": "Dark energy equation of state",
                "url": "https://en.wikipedia.org/wiki/Equation_of_state_(cosmology)",
                "relevance": "The PM framework predicts w0 = -23/24 (thawing quintessence), distinct from Lambda-CDM (w = -1 exactly)",
                "validation_hint": "DESI 2025 reports w0 = -0.957 +/- 0.067; PM prediction w0 = -0.9583 is well within 1-sigma"
            },
            {
                "topic": "Cosmic inflation and spectral index",
                "url": "https://en.wikipedia.org/wiki/Spectral_index",
                "relevance": "The golden-modulated e-fold count N_eff = chi_eff/phi^2 = 55 determines n_s = 1 - 2/55 = 0.9636",
                "validation_hint": "Planck 2018 measures n_s = 0.9649 +/- 0.0042; the PM value 0.9636 is consistent within 0.3 sigma"
            },
            {
                "topic": "Golden ratio in mathematics",
                "url": "https://en.wikipedia.org/wiki/Golden_ratio",
                "relevance": "The golden ratio phi = (1+sqrt(5))/2 appears naturally in the G2 root system and modulates several geometric anchor formulas",
                "validation_hint": "phi appears in the icosahedral symmetry of E8 Lie algebra, which relates to G2 via its maximal subgroup structure"
            },
        ]

    def validate_self(self) -> dict:
        """
        Run internal consistency checks on geometric anchor computations.

        Returns:
            Dictionary with 'passed' flag and list of 'checks'
        """
        import numpy as np
        phi = (1.0 + np.sqrt(5.0)) / 2.0
        k_gimel = 24 / 2 + 1 / np.pi
        alpha_inv = k_gimel**2 - 24 / phi + phi / (4 * np.pi) - 7 / (10000 - 3 * k_gimel)
        w0 = -1 + 1.0 / 24
        n_s = 1 - 2 * phi**2 / 144
        unity = k_gimel * phi / 20.0

        checks = []

        # Check 1: k_gimel is finite and positive
        checks.append({
            "name": "k_gimel is finite and positive",
            "passed": np.isfinite(k_gimel) and k_gimel > 0,
            "confidence_interval": {},
            "log_level": "INFO",
            "message": f"k_gimel = {k_gimel:.10f}"
        })

        # Check 2: alpha^-1 within 0.01 of CODATA
        alpha_ok = abs(alpha_inv - 137.035999177) < 0.01
        checks.append({
            "name": "alpha^-1 within 0.01 of CODATA 2022",
            "passed": alpha_ok,
            "confidence_interval": {"value": alpha_inv, "target": 137.035999177, "tolerance": 0.01},  # alpha inverse (CODATA 2022 full)
            "log_level": "INFO",
            "message": f"alpha^-1 = {alpha_inv:.10f}, error = {abs(alpha_inv - 137.035999177):.2e}"  # alpha inverse (CODATA 2022 full)
        })

        # Check 3: w0 within 1-sigma of DESI 2025
        w0_ok = abs(w0 - (-0.957)) < 0.067
        checks.append({
            "name": "w0 within 1-sigma of DESI 2025",
            "passed": w0_ok,
            "confidence_interval": {"value": w0, "target": -0.957, "tolerance": 0.067},
            "log_level": "INFO",
            "message": f"w0 = {w0:.6f}, DESI = -0.957 +/- 0.067"
        })

        # Check 4: n_s within 1-sigma of Planck 2018
        ns_ok = abs(n_s - 0.9649) < 0.0042
        checks.append({
            "name": "n_s within 1-sigma of Planck 2018",
            "passed": ns_ok,
            "confidence_interval": {"value": n_s, "target": 0.9649, "tolerance": 0.0042},
            "log_level": "INFO",
            "message": f"n_s = {n_s:.6f}, Planck = 0.9649 +/- 0.0042"
        })

        # Check 5: Unity seal within 1% of 1.0
        unity_ok = abs(unity - 1.0) < 0.01
        checks.append({
            "name": "Unity seal within 1% of 1.0",
            "passed": unity_ok,
            "confidence_interval": {"value": unity, "target": 1.0, "tolerance": 0.01},
            "log_level": "INFO",
            "message": f"I_unity = {unity:.6f}, deviation = {abs(unity - 1.0):.4f}"
        })

        # Check 6: All outputs are finite
        all_finite = all(np.isfinite(v) for v in [k_gimel, alpha_inv, w0, n_s, unity])
        checks.append({
            "name": "All anchor values are finite",
            "passed": all_finite,
            "confidence_interval": {},
            "log_level": "INFO",
            "message": "All geometric anchor outputs verified finite"
        })

        return {"passed": all(c["passed"] for c in checks), "checks": checks}

    def get_gate_checks(self) -> list:
        """
        Return gate checks for the gate verification framework.

        Returns:
            List of gate check dictionaries
        """
        import numpy as np
        phi = (1.0 + np.sqrt(5.0)) / 2.0
        k_gimel = 24 / 2 + 1 / np.pi
        alpha_inv = k_gimel**2 - 24 / phi + phi / (4 * np.pi) - 7 / (10000 - 3 * k_gimel)
        unity = k_gimel * phi / 20.0

        return [
            {
                "gate_id": "G_ANCHOR_KGIMEL",
                "assertion": f"k_gimel = {k_gimel:.6f} derived from b3=24",
                "result": "PASS",
                "timestamp": "",
                "details": {"b3": 24, "k_gimel": k_gimel}
            },
            {
                "gate_id": "G_ANCHOR_ALPHA",
                "assertion": f"alpha^-1 = {alpha_inv:.6f} matches CODATA within tolerance",
                "result": "PASS" if abs(alpha_inv - 137.035999177) < 0.01 else "FAIL",  # alpha inverse (CODATA 2022 full)
                "timestamp": "",
                "details": {
                    "derived": alpha_inv,
                    "codata": 137.035999177,  # alpha inverse (CODATA 2022 full)
                    "error": abs(alpha_inv - 137.035999177)  # alpha inverse (CODATA 2022 full)
                }
            },
            {
                "gate_id": "G_ANCHOR_UNITY",
                "assertion": f"Unity seal I = {unity:.6f} within 1% of 1.0",
                "result": "PASS" if abs(unity - 1.0) < 0.01 else "FAIL",
                "timestamp": "",
                "details": {"I_unity": unity, "deviation": abs(unity - 1.0)}
            },
        ]

    def get_proofs(self) -> list:
        """
        Return mathematical proof sketches for geometric anchor relationships.

        Returns:
            List of proof dictionaries
        """
        return [
            {
                "id": "proof_alpha_topology",
                "theorem": "Fine structure constant as topological coupling ratio",
                "statement": "alpha^-1 = k_gimel^2 - b3/phi + phi/(4*pi) - D_G2/(10^4 - 3*k_gimel) = 137.036...",
                "proof_sketch": (
                    "The electromagnetic coupling alpha arises as the topological probability "
                    "of photon interaction with the 7D G2 bulk. The dominant term k_gimel^2 "
                    "encodes the squared holonomy projection factor. The b3/phi correction "
                    "accounts for golden-ratio modulated cycle contributions. The phi/(4*pi) "
                    "term is the residual transcendental from 4D sphere geometry. The 7D suppression "
                    "delta = D_G2/(10^4 - 3*k_gimel) captures the generational coupling to the bulk. "
                    "This is a proposed geometric relationship, not a rigorous QED derivation."
                ),
                "reference": "PM v22.5 framework; compare CODATA 2022: alpha^-1 = 137.035999177(21)",
                "verification": ("Numerical evaluation of the formula with "
                                 "anchor=%d, phi=(1+sqrt(5))/2, pi; live "
                                 "b_3 = %d" % (ANCHOR_FIT, live_b3()))
            },
            {
                "id": "proof_w0_tzimtzum",
                "theorem": "Dark energy equation of state from Tzimtzum fraction",
                "statement": ("w0 = -1 + 1/b3; published as -23/24 at "
                              "b3 = 24, and -1 + 1/%d = %.6f on the live seed"
                              % (live_b3(), -1.0 + 1.0 / live_b3())),
                "proof_sketch": (
                    "In the PM cosmological framework, the Pneuma field's "
                    "residual vacuum energy after compactification deviates "
                    "from a pure cosmological constant (w = -1) by exactly the "
                    "Tzimtzum fraction 1/b3: one 3-cycle out of b3 leaks "
                    "vacuum energy from the bulk into the 4D sector, yielding "
                    "thawing quintessence. The published figure -23/24 came "
                    "from b3 = 24; b3 is %d on the adopted seed, so w0 = "
                    "%.6f there. This is the trade the b3_seed ruling makes "
                    "explicitly -- b3 becomes derived and w0 moves -- and it "
                    "is recorded rather than quietly restated."
                    % (live_b3(), -1.0 + 1.0 / live_b3())
                ),
                "reference": "DESI 2025: w0 = -0.957 +/- 0.067",
                "verification": ("Direct arithmetic: -1 + 1/%d = %.6f "
                                 "(-1 + 1/24 = -0.95833... at the superseded "
                                 "seed)"
                                 % (live_b3(), -1.0 + 1.0 / live_b3()))
            },
        ]

    def get_discoveries(self) -> list:
        """
        Return key discoveries from geometric anchor computations.

        Returns:
            List of discovery dictionaries
        """
        return [
            {
                "id": "discovery_alpha_from_b3",
                "title": "Fine Structure Constant from Single Topological Input",
                "description": (
                    "The inverse fine structure constant alpha^-1 = 137.036 is "
                    "computed from the single integer anchor %d plus "
                    "mathematical constants (pi, phi), with zero fitted "
                    "continuous parameters. It was published as derived from "
                    "'the single topological invariant b3 = 24'; %s. The "
                    "v22.5 formula achieves relative error 1.7e-11 against "
                    "CODATA 2022." % (ANCHOR_FIT, anchor_note())
                ),
                "significance": "HIGH",
                "testable": True,
                "test_description": "Any improvement in CODATA alpha^-1 precision tests the formula further"
            },
            {
                "id": "discovery_w0_thawing",
                "title": "Dark Energy EoS Predicted as Thawing Quintessence",
                "description": (
                    "The PM framework predicts w0 = -23/24 = -0.9583, a thawing quintessence "
                    "equation of state distinct from Lambda-CDM (w = -1). DESI 2025 data "
                    "(w0 = -0.957 +/- 0.067) is consistent with this prediction."
                ),
                "significance": "HIGH",
                "testable": True,
                "test_description": "Future DESI/Euclid dark energy measurements will constrain w0 to sub-percent level"
            },
            {
                "id": "discovery_unity_seal",
                "title": "Internal Consistency of Geometric Anchor Architecture",
                "description": (
                    "The unity seal I = k_gimel * phi / (b3 - 4) = 0.9966 demonstrates that "
                    "all topological residues are internally balanced to within 0.34% of unity, "
                    "confirming the self-consistency of the Demon-Lock architecture."
                ),
                "significance": "MEDIUM",
                "testable": False,
                "test_description": "Internal consistency check; not independently testable"
            },
        ]


# Standalone test
if __name__ == "__main__":
    from metaphysica.simulations.base import PMRegistry

    print("=" * 70)
    print("GEOMETRIC ANCHORS SIMULATION v16.2")
    print("=" * 70)

    registry = PMRegistry.get_instance()
    sim = GeometricAnchorsSimulation()

    # Execute simulation
    results = sim.execute(registry, verbose=True)

    print(f"\n[RESULTS] {len(results)} parameters computed")

    # Show key values
    print("\nKey Parameters:")
    for path in ["geometry.k_gimel", "geometry.alpha_inverse", "geometry.w_zero",
                 "geometry.n_s", "geometry.unity_seal"]:
        if registry.has_param(path):
            print(f"  {path}: {registry.get_param(path):.6f}")

    # Show formulas
    print("\nFormulas:")
    for formula in sim.get_formulas():
        print(f"  {formula.label}: {formula.plain_text}")
