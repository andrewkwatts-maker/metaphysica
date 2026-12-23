"""The speed-of-light chain and the wording of Section 5.8.

`chain(b3)` is the arithmetic of the chain for any b_3, and `live_chain()` is
the chain on the selection in force. Each wording function returns a statement
that is true on that selection.
`tests/test_speed_of_light_follows_path.py` checks them.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass

from metaphysica.simulations.PM.cosmology.cosmology_intro_text import (
    FROZEN_B3,
    frozen_seed,
)
from metaphysica.simulations.PM.geometry.geometry_narration import (
    holonomy_claim,
)
from metaphysica.simulations.PM.paper.introduction_text import is_selected
from metaphysica.simulations.PM.paper.results_text import live_b3

#: Exact in SI by definition since 1983.
CODATA_C = 299792458
#: This section's own comparison band, about 1 ppm. It is not an uncertainty.
BAND = 300
#: The chosen integers of the chain.
N_ROOT, N_BDY, N_SHADOW, N_VIS, D_RES = 288, 163, 153, 135, 10
DELTA = N_SHADOW - N_VIS
SCALE = 10 ** 7
PROJ_DENOM = N_ROOT * D_RES ** 2


@dataclass(frozen=True)
class Chain:
    """Every factor of the chain at one b_3."""

    b3: int
    c_geo: float
    z6: float
    stretch: float
    bulk: float
    chi: float
    proj: float
    c: float

    @property
    def diff(self) -> float:
        """Chain value minus CODATA, in m/s."""
        return self.c - CODATA_C

    @property
    def gap(self) -> float:
        return abs(self.diff)

    @property
    def accuracy(self) -> float:
        return (1 - self.gap / CODATA_C) * 100

    @property
    def bands(self) -> float:
        """The gap in units of the section's band."""
        return self.gap / BAND

    @property
    def inside(self) -> bool:
        return self.bands < 1.0

    @property
    def unprojected_gap(self) -> float:
        return abs(self.c / self.proj - CODATA_C)


def chain(b3: int) -> Chain:
    """The chain at `b3`, multiplied in the registry's order."""
    c_geo = DELTA / b3
    z6 = D_RES / b3
    stretch = z6 * b3 + 1 / z6
    bulk = (N_ROOT / N_BDY) * (N_SHADOW / N_VIS)
    chi = (N_ROOT - b3) / (N_BDY + 1)
    proj = 1 + 1 / PROJ_DENOM
    c = c_geo * stretch * bulk * chi * SCALE * proj
    return Chain(b3, c_geo, z6, stretch, bulk, chi, proj, c)


def live_chain() -> Chain:
    return chain(live_b3())


def fitted_seed() -> str:
    return frozen_seed("b₃")


def side(value: Chain) -> str:
    return "low" if value.diff < 0 else "high"


def band_place(value: Chain) -> str:
    return "inside" if value.inside else "outside"


# ----------------------------------------------------------------- the status
def calibration() -> str:
    fitted = chain(FROZEN_B3)
    return ("The chain was fitted at %s, where it gives c = %s m/s, %.0f m/s "
            "%s." % (fitted_seed(), format(fitted.c, ",.0f"), fitted.gap,
                     side(fitted)))


def live_result() -> str:
    live = live_chain()
    return ("In this build b₃ = %d and the chain gives c = %s m/s, %s m/s %s "
            "(%.2f%% of the defined value)."
            % (live.b3, format(live.c, ",.2f"), format(live.gap, ",.2f"),
               side(live), live.c / CODATA_C * 100))


def verdict() -> str:
    if live_chain().inside:
        return ("That is inside the band because this build uses the seed the "
                "chain was fitted at. It is the fit, not a confirmation.")
    return "That is outside the band: here the chain does not reproduce c."


def neighbours() -> str:
    """The values one step either side of the fitted seed."""
    below, above = chain(FROZEN_B3 - 1), chain(FROZEN_B3 + 1)
    return ("One step below and above %s it gives %s and %s m/s, %.1f%% %s and "
            "%.1f%% %s. The match exists only at the seed it was fitted at."
            % (fitted_seed(), format(below.c, ",.0f"), format(above.c, ",.0f"),
               below.gap / CODATA_C * 100, side(below),
               above.gap / CODATA_C * 100, side(above)))


def not_a_prediction() -> str:
    return (
        "This chain cannot be a prediction on any path. The metre has been "
        "defined from c since 1983, and the 2019 SI revision kept this, so "
        "c = %s m/s exactly. Its number in m/s is set by the choice of the "
        "metre and the second. A compactification gives dimensionless "
        "numbers. The factor 10⁷ supplies the units and has no geometric "
        "origin. So no σ exists. The %d m/s band (about 1 ppm) is a "
        "convention of this section." % (format(CODATA_C, ","), BAND))


def chosen_integers() -> str:
    return (
        "The integers %d, %d, %d and %d are chosen. No physical reading of them "
        "is established: E₈ has 240 roots and E₈×E₈ has 480, so %d is not a "
        "root count. With this many free choices a product can be made "
        "to hit one number. This is a fit, not a derivation."
        % (N_ROOT, N_BDY, N_SHADOW, N_VIS, N_ROOT))


# ---------------------------------------------------------------- the factors
def cycle_note() -> str:
    live = live_chain()
    if live.b3 == FROZEN_B3:
        reach = "It equals b₃ − 6 at this seed and at no other."
    else:
        reach = "It equals b₃ − 6 only at %s." % fitted_seed()
    return ("C_geo = %d/b₃ = %d/%d = %.4f. The %d is %d − %d, kept at every "
            "seed. %s Reading it as cycles that carry light is not "
            "established." % (DELTA, DELTA, live.b3, live.c_geo, DELTA,
                              N_SHADOW, N_VIS, reach))


def ricci_note() -> str:
    """Why no Ricci flow stands behind the second factor."""
    text = ("No Ricci flow is computed. A metric of holonomy G₂ is Ricci-flat, "
            "so Ricci flow leaves it unchanged.")
    if holonomy_claim()["may_claim_g2_holonomy"] and is_selected():
        return text
    return text + " No metric of holonomy G₂ is established on this path."


def stretch_note() -> str:
    live = live_chain()
    return ("Z₆ = %d/b₃ = %d/%d = %.4f. Z₆·b₃ = %d on every seed, so b₃ drops "
            "out of the first term of S_f = Z₆·b₃ + 1/Z₆ = %d + b₃/%d = %g. %s"
            % (D_RES, D_RES, live.b3, live.z6, D_RES, D_RES, D_RES,
               live.stretch, ricci_note()))


def bulk_note() -> str:
    return ("B_v = (%d/%d)(%d/%d) = %.6f. The sector names given to these "
            "integers are labels, not derivations." % (
                N_ROOT, N_BDY, N_SHADOW, N_VIS, live_chain().bulk))


def rescaling_note() -> str:
    live = live_chain()
    return ("χ = (%d − b₃)/%d = %d/%d = %.6f. It is not a derived Weyl "
            "factor." % (N_ROOT, N_BDY + 1, N_ROOT - live.b3, N_BDY + 1,
                         live.chi))


def projection_note() -> str:
    fitted = chain(FROZEN_B3)
    return ("P_3D = 1 + 1/(%d × %d²) = 1 + 1/%d = %.10f. It was added because "
            "it closes the gap at %s: there the chain is %s m/s off without it "
            "and %.0f m/s off with it. It is not a computed Kaluza-Klein "
            "correction." % (N_ROOT, D_RES, PROJ_DENOM, fitted.proj,
                             fitted_seed(),
                             format(fitted.unprojected_gap, ",.0f"),
                             fitted.gap))


# ------------------------------------------------------------- worked algebra
def cycle_tex() -> str:
    live = live_chain()
    return (r"C_{\text{geo}} = \frac{%d}{b_3} = \frac{%d}{%d} = %.4f"
            % (DELTA, DELTA, live.b3, live.c_geo))


def z6_tex() -> str:
    live = live_chain()
    return (r"Z_6 = \frac{d_{\text{residual}}}{b_3} = \frac{%d}{%d} = %.4f"
            % (D_RES, live.b3, live.z6))


def stretch_tex() -> str:
    live = live_chain()
    return (r"\mathcal{S} = Z_6 \cdot b_3 + \frac{1}{Z_6} = %d + %g = %g"
            % (D_RES, live.b3 / D_RES, live.stretch))


def bulk_tex() -> str:
    return (r"B_v = \frac{%d}{%d} \cdot \frac{%d}{%d} = %.6f"
            % (N_ROOT, N_BDY, N_SHADOW, N_VIS, live_chain().bulk))


def rescaling_tex() -> str:
    live = live_chain()
    return (r"\chi_{\text{gc}} = \frac{%d - %d}{%d + 1} = \frac{%d}{%d} = %.6f"
            % (N_ROOT, live.b3, N_BDY, N_ROOT - live.b3, N_BDY + 1, live.chi))


def projection_tex() -> str:
    return (r"P_{3D} = 1 + \frac{1}{%d \times %d^2} = 1 + \frac{1}{%d} = %.10f"
            % (N_ROOT, D_RES, PROJ_DENOM, live_chain().proj))


def assembly_tex() -> str:
    live = live_chain()
    return (r"c = %.4f \times %g \times %.6f \times %.6f \times 10^7 \times "
            r"%.10f = %s \text{ m/s}"
            % (live.c_geo, live.stretch, live.bulk, live.chi, live.proj,
               format(live.c, ",.2f")))


def comparison_tex() -> str:
    live = live_chain()
    return (r"c_{\text{SI}} = %d \text{ m/s (exact)} \quad \Rightarrow \quad "
            r"|\Delta c| = %.2f \text{ m/s}" % (CODATA_C, live.gap))
