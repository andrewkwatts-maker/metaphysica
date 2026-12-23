"""Section 6.2.1's statements that depend on the path in force.

The section used to print the arithmetic of b_3 = 24 on every path, and quoted
6.05e-10 for a formula that gives 6.19e-10 there. Every number here is computed
by `BaryonAsymmetryV18` on the selection in force.
`tests/test_baryon_asymmetry_follows_path.py` checks them.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from metaphysica.simulations.PM.cosmology.cosmology_intro_text import (
    FROZEN_B3,
    calibrated,
    construction_in_force,
    frozen_seed,
    no_racetrack,
    volume_open,
)
from metaphysica.simulations.PM.paper.results_text import live_b3

#: Beyond this many sigma the section does not claim agreement.
AGREEMENT_SIGMA = 3.0
_SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def _split(value: float) -> tuple:
    mantissa, exponent = ("%.2e" % value).split("e")
    return mantissa, int(exponent)


def sci(value: float) -> str:
    """'6.85 × 10⁻¹⁰'."""
    mantissa, exponent = _split(value)
    return "%s × 10%s" % (mantissa.replace("-", "−"),
                          str(exponent).translate(_SUPERSCRIPT))


def tex(value: float) -> str:
    return r"%s \times 10^{%d}" % _split(value)


def _sim(b3=None):
    from metaphysica.simulations.PM.cosmology.baryon_asymmetry import (
        BaryonAsymmetryV18,
    )

    return BaryonAsymmetryV18(b3=b3)


def _value(b3=None) -> str:
    out = _sim(b3).compute_baryon_asymmetry()
    return "η_b = %s, %.1fσ from the measurement" % (sci(out.eta_b),
                                                     out.sigma_deviation)


def sign_note() -> str:
    """Said where the cycle count is negative and so is the asymmetry."""
    sim = _sim()
    if sim.N_eff > 0:
        return ""
    return (" Here N_eff = %d is negative, because b₃ is below 14, so the "
            "formula gives an excess of antimatter and fails on this path."
            % sim.N_eff)


def comparison() -> str:
    """The value at the calibration seed and on the live one."""
    if live_b3() == FROZEN_B3:
        return ("This path has %s, where Re(T) was calibrated; the product "
                "gives %s." % (frozen_seed("b₃"), _value()))
    return ("At %s, where Re(T) was calibrated, the product gives %s; at the "
            "live seed (b₃ = %d) it gives %s.%s"
            % (frozen_seed("b₃"), _value(FROZEN_B3), live_b3(), _value(),
               sign_note()))


def agrees() -> bool:
    return _sim().compute_baryon_asymmetry().sigma_deviation < AGREEMENT_SIGMA


def verdict() -> str:
    if agrees():
        return ("The value on this path agrees with the measurement, but "
                "Re(T) was tuned to this observable, so the agreement does "
                "not test the mechanism.")
    return ("The value on this path disagrees with the measurement, although "
            "Re(T) was tuned to this observable at b₃ = %d." % FROZEN_B3)


def quoted_elsewhere() -> str:
    """The published value and its distance, for other sections (HTML)."""
    sim = _sim()
    out = sim.compute_baryon_asymmetry()
    off = abs(out.eta_b / sim.eta_experimental - 1.0)
    mantissa, exponent = _split(out.eta_b)
    return ("<code>cosmology.eta_baryon_geometric = %s&times;10%s</code> "
            "(CALIBRATED) lies %.0f%% (%.1fσ) from the observed %s"
            % (mantissa.replace("-", "−"),
               str(exponent).translate(_SUPERSCRIPT), 100 * off,
               out.sigma_deviation, sci(sim.eta_experimental)))


# -------------------------------------------------------------------- Re(T)
def _computed_vacuum_selected() -> bool:
    from metaphysica.simulations.core.variants import resolve

    return resolve("re_t_adoption") == "computed_vacuum"


def re_t_is_calibrated() -> bool:
    from metaphysica.simulations.PM.cosmology.baryon_asymmetry import (
        RE_T_CALIBRATED,
    )

    return abs(_sim().Re_T - RE_T_CALIBRATED) < 1e-9


def re_t_basis() -> str:
    """Where the Re(T) in use comes from."""
    value = "Re(T) = %.4g" % _sim().Re_T
    if not re_t_is_calibrated():
        return (value + " is the minimum of the declared racetrack "
                "(re_t_adoption = computed_vacuum), not a fit")
    text = value + " was chosen to match the observed baryon asymmetry"
    if _computed_vacuum_selected():
        text += (" and is used here because the declared racetrack has no "
                 "minimum for re_t_adoption = computed_vacuum to adopt")
    return text


def re_t_status() -> str:
    return "CALIBRATED" if re_t_is_calibrated() else "COMPUTED"


__all__ = [
    "AGREEMENT_SIGMA", "agrees", "calibrated", "comparison",
    "construction_in_force", "frozen_seed", "live_b3", "no_racetrack",
    "quoted_elsewhere", "re_t_basis", "re_t_is_calibrated", "re_t_status",
    "sci", "sign_note", "tex", "verdict", "volume_open",
]
