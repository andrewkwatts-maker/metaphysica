"""
EML Math Integration Utilities
================================

Provides helper functions for implementing EML Math computation paths
in Principia Metaphysica simulations.

The EML Sheffer operator: eml(x, y) = exp(x) - ln(y)
All 36 elementary functions are generated from this single operator.

Usage in simulation run_eml() methods:
    from metaphysica.simulations.core.eml_integration import (
        eml_scalar, eml_compute, eml_pi, eml_add, eml_mul, eml_div,
        eml_sub, eml_neg, eml_sqrt, eml_pow, eml_exp, eml_ln,
        eml_sin, eml_cos, eml_agree, eml_tree_str
    )

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import math
from typing import Union

try:
    # Core EML node + operator library — the universal-math foundation.
    from eml_math import EMLPoint
    from eml_math import operators as ops
    from eml_math import eml_pi as _eml_math_pi
    from eml_math.constants import PLANCK_D
    # Algebras + lattices + spacetime types live in the sister `eml-spectral`
    # package as of eml-math v1.2.0 (algebras moved out of the slim core).
    from eml_spectral import (
        EMLPair, EMLState, EMLNDVector,
        MetricTensor, Octonion, EMLMultivector,
        FourMomentum, MinkowskiFourVector,
        e8_lattice_points, leech_lattice_points,
    )
    EML_AVAILABLE = True
except ImportError:
    EML_AVAILABLE = False


# ── Type alias ────────────────────────────────────────────────────────────────

_Num = Union[float, int]


# ── Availability guard ────────────────────────────────────────────────────────

def require_eml() -> None:
    """Raise ImportError with install instructions if EML libraries are missing."""
    if not EML_AVAILABLE:
        raise ImportError(
            "eml-math + eml-spectral not installed. "
            "Install with: pip install eml-math eml-spectral"
        )


# ── Core scalar helpers ───────────────────────────────────────────────────────

def eml_scalar(v: _Num) -> "EMLPoint":
    """
    Wrap a scalar value as an EMLPoint literal node.

    EMLPoint(log(|v|), 1.0): tension() = exp(log(|v|)) - ln(1) = |v|.
    For v < 0: returns ops.neg(EMLPoint(log(-v), 1.0)) so tension() = v.
    For v == 0: returns EMLPoint(-1e300, 1.0) (tension ≈ 0).
    """
    require_eml()
    fv = float(v)
    if fv == 0.0:
        return EMLPoint(-1e300, 1.0)
    elif fv > 0:
        return EMLPoint(math.log(fv), 1.0)
    else:
        return ops.neg(EMLPoint(math.log(-fv), 1.0))


def eml_lit(v: _Num) -> "EMLPoint":
    """
    Wrap a value as a literal EMLPoint constant (same as eml_scalar).
    Alias for clarity in formula trees.
    """
    return eml_scalar(v)


def b3_leaf() -> "EMLPoint":
    """
    Labelled b₃ leaf node for EML formula trees.

    Returns an ``EMLPoint`` carrying the third Betti number b₃ of the ADOPTED
    seed path, sourced from the SSoT :class:`FormulasRegistry` (which reads
    the ``b3_seed`` fork -- 43 on the adopted ``seed_43_joyce`` branch,
    24 under the ``seed_24`` override). This helper is the *canonical site*
    for any kernel that depends on b₃, which is exactly why it must never
    carry a literal.
    """
    require_eml()
    # Lazy import to avoid circular dependency at module load time.
    from metaphysica.simulations.core.FormulasRegistry import get_registry
    return eml_scalar(float(get_registry().elder_kads))


def flavour_b3_leaf() -> "EMLPoint":
    """b3 leaf for the FLAVOUR sector's EML trees, per flavour_seed_coupling.

    The flavour formulas claim b_3 but were calibrated at 24; the fork decides
    which value they consume (follow_seed -> the live seed; calibrated_24 ->
    the admitted calibration constant). Their EML trees must route through
    the SAME resolution or the triple-track check would compare a followed
    value against a calibrated one and report a phantom divergence.
    """
    require_eml()
    from metaphysica.simulations.PM.particle.yukawa_derivation import (
        resolve_flavour_b3,
    )
    return eml_scalar(float(resolve_flavour_b3()))


def eml_compute(expr: "EMLPoint") -> float:
    """Evaluate an EML expression tree to a float via .tension()."""
    require_eml()
    return float(expr.tension())


# ── EML constant factories ────────────────────────────────────────────────────

def eml_pi() -> "EMLPoint":
    """π as an EMLPoint literal."""
    require_eml()
    return _eml_math_pi()


def eml_e() -> "EMLPoint":
    """Euler's number e as EMLPoint. Value: ops.exp(1)."""
    require_eml()
    return ops.exp(eml_scalar(1.0))


def eml_two_pi() -> "EMLPoint":
    """2π as EMLPoint tree."""
    require_eml()
    return ops.mul(eml_scalar(2.0), eml_pi())


def eml_four_pi() -> "EMLPoint":
    """4π as EMLPoint tree."""
    require_eml()
    return ops.mul(eml_scalar(4.0), eml_pi())


# ── Arithmetic operator wrappers ──────────────────────────────────────────────

def eml_add(a: Union[_Num, "EMLPoint"], b: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """a + b via EML operator tree."""
    require_eml()
    return ops.add(_ensure_eml(a), _ensure_eml(b))


def eml_sub(a: Union[_Num, "EMLPoint"], b: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """a - b via EML operator tree."""
    require_eml()
    return ops.sub(_ensure_eml(a), _ensure_eml(b))


def _split_sign(p: "EMLPoint") -> "tuple[bool, EMLPoint]":
    """(is negative, |p|). ``ops.mul``/``div``/``inv`` go through ln and drop signs."""
    negative = p.tension() < 0
    return negative, (ops.neg(p) if negative else p)


def _signed(op, a: "EMLPoint", b: "EMLPoint") -> "EMLPoint":
    """Apply a log-space product or quotient to |a|, |b|, then restore the sign."""
    a_negative, a_abs = _split_sign(a)
    b_negative, b_abs = _split_sign(b)
    result = op(a_abs, b_abs)
    return ops.neg(result) if a_negative != b_negative else result


def eml_mul(a: Union[_Num, "EMLPoint"], b: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """a × b via EML operator tree."""
    require_eml()
    return _signed(ops.mul, _ensure_eml(a), _ensure_eml(b))


def eml_div(a: Union[_Num, "EMLPoint"], b: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """a / b via EML operator tree."""
    require_eml()
    return _signed(ops.div, _ensure_eml(a), _ensure_eml(b))


def eml_neg(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """-x via EML operator tree."""
    require_eml()
    return ops.neg(_ensure_eml(x))


def eml_inv(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """1/x via EML operator tree."""
    require_eml()
    negative, magnitude = _split_sign(_ensure_eml(x))
    return ops.neg(ops.inv(magnitude)) if negative else ops.inv(magnitude)


def eml_sqrt(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """√x via EML operator tree."""
    require_eml()
    return ops.sqrt(_ensure_eml(x))


def eml_sqr(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """x² via EML operator tree."""
    require_eml()
    return ops.sqr(_ensure_eml(x))


def eml_pow(base: Union[_Num, "EMLPoint"], exp: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """
    base^exp = exp(exp_val × ln(base)) via EML operator tree.

    Handles 0 < base < 1 case: ops.mul drops signs, so when ln(base) < 0
    we negate both sides: exp(-(exp_val × |ln(base)|)).
    """
    require_eml()
    b_pt = _ensure_eml(base)
    e_pt = _ensure_eml(exp)
    ln_b = ops.ln(b_pt)
    if float(ln_b.tension()) >= 0:
        return ops.exp(ops.mul(e_pt, ln_b))
    else:
        return ops.exp(ops.neg(ops.mul(e_pt, ops.neg(ln_b))))


def eml_exp(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """e^x via EML operator tree."""
    require_eml()
    return ops.exp(_ensure_eml(x))


def eml_ln(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """ln(x) via EML operator tree."""
    require_eml()
    return ops.ln(_ensure_eml(x))


def eml_sin(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """sin(x) via EML operator tree."""
    require_eml()
    return ops.sin(_ensure_eml(x))


def eml_cos(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """cos(x) via EML operator tree."""
    require_eml()
    return ops.cos(_ensure_eml(x))


def eml_tan(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """tan(x) via EML operator tree."""
    require_eml()
    return ops.tan(_ensure_eml(x))


def eml_sinh(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """sinh(x) via EML operator tree."""
    require_eml()
    return ops.sinh(_ensure_eml(x))


def eml_cosh(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """cosh(x) via EML operator tree."""
    require_eml()
    return ops.cosh(_ensure_eml(x))


def eml_tanh(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """tanh(x) via EML operator tree."""
    require_eml()
    return ops.tanh(_ensure_eml(x))


def eml_arcsin(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """arcsin(x) via EML operator tree."""
    require_eml()
    return ops.arcsin(_ensure_eml(x))


def eml_arccos(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """arccos(x) via EML operator tree."""
    require_eml()
    return ops.arccos(_ensure_eml(x))


def eml_arctan(x: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """arctan(x) via EML operator tree."""
    require_eml()
    return ops.arctan(_ensure_eml(x))


def eml_avg(a: Union[_Num, "EMLPoint"], b: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """Arithmetic mean (a+b)/2 via EML operator tree."""
    require_eml()
    return ops.avg(_ensure_eml(a), _ensure_eml(b))


def eml_hypot(a: Union[_Num, "EMLPoint"], b: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """√(a²+b²) via EML operator tree."""
    require_eml()
    return ops.hypot(_ensure_eml(a), _ensure_eml(b))


# ── Compound physics helpers ──────────────────────────────────────────────────

def eml_ratio(numerator: _Num, denominator: _Num) -> float:
    """Compute numerator/denominator via EML div and return float."""
    require_eml()
    return eml_compute(eml_div(eml_scalar(numerator), eml_scalar(denominator)))


def eml_product(*factors: _Num) -> float:
    """Compute product of all factors via EML mul chain and return float."""
    require_eml()
    if not factors:
        return 1.0
    result = eml_scalar(factors[0])
    for f in factors[1:]:
        result = eml_mul(result, eml_scalar(f))
    return eml_compute(result)


def eml_sum_of_squares(*values: _Num) -> float:
    """Compute Σ(vᵢ²) via EML and return float."""
    require_eml()
    result = eml_scalar(0.0)
    for v in values:
        result = eml_add(result, eml_sqr(eml_scalar(v)))
    return eml_compute(result)


def eml_normalize_angle(theta_deg: _Num) -> float:
    """Convert degrees to radians via EML: θ_rad = θ_deg × π / 180."""
    require_eml()
    return eml_compute(
        eml_div(eml_mul(eml_scalar(theta_deg), eml_pi()), eml_scalar(180.0))
    )


# ── G₂ geometry helpers ───────────────────────────────────────────────────────

def eml_g2_metric() -> "MetricTensor":
    """Return the G₂-holonomy metric tensor from eml_math."""
    require_eml()
    return MetricTensor.g2_holonomy()


def eml_e8_points(n: int = 240, scale: float = 1.0) -> list:
    """Return E₈ root lattice points (240 minimal vectors) as EMLNDVectors."""
    require_eml()
    return e8_lattice_points(n_points=n, scale=scale)


def eml_leech_points(n: int = 24, scale: float = 1.0) -> list:
    """Return Leech lattice (24D) sample points as EMLNDVectors."""
    require_eml()
    return leech_lattice_points(n_points=n, scale=scale)


def eml_octonion_norm(components: list) -> float:
    """Compute the norm of an octonion with given real components via EML."""
    require_eml()
    pts = [eml_scalar(c) for c in components]
    o = Octonion(pts)
    return float(o.norm())


#: chi_eff per K3 generation: chi_eff = 48 n_gen (the K3 reading).
K3_CHI_PER_GENERATION = 48


def eml_g2_chi_eff(n_gen: Union[int, None] = None) -> float:
    """χ_eff = 48 × n_gen via EML (the K3 reading).

    ``n_gen`` None reads n_gen of the path in force (active_path.topology).
    """
    require_eml()
    if n_gen is None:
        from metaphysica.simulations.core.active_path import topology

        n_gen = topology().n_gen
    return eml_compute(eml_mul(eml_scalar(float(K3_CHI_PER_GENERATION)),
                               eml_scalar(float(n_gen))))


def eml_n_gen(chi_eff: float) -> float:
    """n_gen = χ_eff / 48 via EML (the K3 reading, inverse of eml_g2_chi_eff)."""
    require_eml()
    return eml_compute(
        eml_div(eml_scalar(chi_eff), eml_scalar(float(K3_CHI_PER_GENERATION)))
    )


# ── Agreement checking ────────────────────────────────────────────────────────

def eml_agree(normal_val: float, eml_val: float, rtol: float = 1e-6) -> bool:
    """
    Check that normal_val and eml_val agree within relative tolerance.

    Uses: |normal - eml| / max(|normal|, 1e-300) < rtol
    Integer / zero special cases handled.
    """
    if normal_val == eml_val:
        return True
    if normal_val == 0.0:
        return abs(eml_val) < rtol
    rel_diff = abs(normal_val - eml_val) / max(abs(normal_val), 1e-300)
    return rel_diff < rtol


def eml_deviation(normal_val: float, eml_val: float) -> float:
    """Return the relative deviation |normal - eml| / |normal|."""
    if normal_val == 0.0:
        return abs(eml_val)
    return abs(normal_val - eml_val) / max(abs(normal_val), 1e-300)


# ── Tree string representation ────────────────────────────────────────────────

def eml_tree_str(expr: "EMLPoint") -> str:
    """
    Return a compact string representation of an EML expression tree.
    Falls back to repr() if the EMLPoint has no __str__ override.
    """
    try:
        return str(expr)
    except Exception:
        return repr(expr)


# ── Formula LaTeX helpers ─────────────────────────────────────────────────────

def eml_latex_div(num_latex: str, den_latex: str) -> str:
    """Format a/b as EML LaTeX: ops.div(num, den)."""
    return rf"\operatorname{{ops.div}}\!\left({num_latex},\, {den_latex}\right)"


def eml_latex_mul(a_latex: str, b_latex: str) -> str:
    """Format a×b as EML LaTeX: ops.mul(a, b)."""
    return rf"\operatorname{{ops.mul}}\!\left({a_latex},\, {b_latex}\right)"


def eml_latex_add(a_latex: str, b_latex: str) -> str:
    """Format a+b as EML LaTeX: ops.add(a, b)."""
    return rf"\operatorname{{ops.add}}\!\left({a_latex},\, {b_latex}\right)"


def eml_latex_sqrt(x_latex: str) -> str:
    """Format √x as EML LaTeX: ops.sqrt(x)."""
    return rf"\operatorname{{ops.sqrt}}\!\left({x_latex}\right)"


def eml_latex_pow(base_latex: str, exp_latex: str) -> str:
    """Format base^exp as EML LaTeX: ops.pow(base, exp)."""
    return rf"\operatorname{{ops.pow}}\!\left({base_latex},\, {exp_latex}\right)"


# ── Internal helper ───────────────────────────────────────────────────────────

def _ensure_eml(v: Union[_Num, "EMLPoint"]) -> "EMLPoint":
    """Coerce a float/int to EMLPoint literal if needed."""
    if EML_AVAILABLE and isinstance(v, EMLPoint):
        return v
    return eml_scalar(float(v))


# ── Optional-dependency degradation ───────────────────────────────────────────
#
# EML is an OPTIONAL extra (`pip install metaphysica[sims]`), but ~20 physics
# modules build their provenance trees inline in __init__, interleaved with the
# physics:
#
#     b3_node = b3_leaf()                     # <- raised when EML was absent
#     self._C_tree = eml_mul(b3_over_2pi, suppression)
#
# Because every combinator called require_eml(), a MISSING PROVENANCE LAYER
# killed the PHYSICS. That is backwards: the EML tree is a cross-check on a
# derivation, not the derivation itself. CI reproduced it as 13 failures in
# axion_photon_coupling and baryogenesis -- including
# test_compute_anomaly_coefficient_matches_expected, a pure arithmetic check
# that has nothing to do with EML.
#
# The split below is deliberate and asymmetric:
#
#   * TREE BUILDERS degrade to an inert node. Provenance is simply not
#     recorded, and the physics runs.
#   * EVALUATORS (eml_compute) still raise. Fabricating a number when the
#     evaluator is absent would be dishonest -- a missing cross-check must
#     never masquerade as a passing one.
#
# When EML *is* installed this block rebinds nothing, so the working path is
# bit-for-bit unchanged.


class AbsentEMLNode:
    """Inert stand-in for an EML node when the optional EML libs are absent.

    Absorbs any combinator applied to it and is falsy, so callers can test
    ``if node:`` to detect that no real provenance was recorded.
    """

    __slots__ = ("label",)

    def __init__(self, label: str = "absent") -> None:
        self.label = label

    def __bool__(self) -> bool:
        return False

    def __repr__(self) -> str:
        return f"<AbsentEMLNode {self.label!r} (eml not installed)>"

    def tension(self) -> float:
        raise ImportError(
            "Cannot evaluate an EML tree: eml-math + eml-spectral are not "
            "installed. Install with: pip install metaphysica[sims]"
        )


#: Names that only BUILD tree structure. Everything here degrades to an inert
#: node. `eml_compute` is deliberately excluded -- see the note above.
_TREE_BUILDER_NAMES = (
    "eml_scalar", "b3_leaf", "eml_pi", "eml_e", "eml_two_pi", "eml_four_pi",
    "eml_add", "eml_sub", "eml_mul", "eml_div", "eml_neg", "eml_inv",
    "eml_sqrt", "eml_sqr", "eml_pow", "eml_exp", "eml_ln",
    "eml_sin", "eml_cos", "eml_tan", "eml_sinh", "eml_cosh", "eml_tanh",
    "eml_arcsin", "eml_arccos", "eml_arctan",
    "eml_avg", "eml_hypot", "eml_ratio", "eml_product", "eml_sum_of_squares",
    "eml_normalize_angle", "eml_g2_metric", "eml_e8_points",
    "eml_leech_points", "eml_octonion_norm", "eml_g2_chi_eff", "eml_n_gen",
)


def _absent_stub(name: str):
    """Build a replacement combinator that returns an inert node."""

    def _stub(*_args: Any, **_kwargs: Any) -> AbsentEMLNode:
        return AbsentEMLNode(name)

    _stub.__name__ = name
    _stub.__doc__ = (
        f"Inert stand-in for {name}() -- eml-math/eml-spectral not installed. "
        "Returns an AbsentEMLNode so provenance-tree construction is a no-op "
        "instead of breaking the physics that surrounds it."
    )
    _stub.__eml_absent__ = True  # type: ignore[attr-defined]
    return _stub


if not EML_AVAILABLE:  # pragma: no cover - exercised in the no-EML CI matrix
    for _builder_name in _TREE_BUILDER_NAMES:
        if _builder_name in globals():
            globals()[_builder_name] = _absent_stub(_builder_name)
    del _builder_name
