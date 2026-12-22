"""Section 3's statements that depend on the path in force.

w_0, H_0, the vacuum exponent and the generation row all move with a fork, and
the section used to type the values of the retired seed b_3 = 24. Each function
returns the sentence, or the number behind it, that is true on the selection in
force. `tests/test_results_follow_path.py` compares them with the registry.

Two w_0 values exist on most paths: the published one, whose integer n is set
by the `dark_energy_betti` fork, and the same formula on the live b_3.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import math
from typing import List, Tuple

from metaphysica.simulations.PM.cosmology import late_time_routes as routes
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route,
    render,
)
from metaphysica.simulations.PM.paper.introduction_text import (
    DESI_W0,
    moduli_status,
)

#: (value, error) of the measurements the section compares with.
DESI_BAO_W0 = (-0.957, 0.067)
SHOES_H0 = (73.04, 1.04)
PLANCK_H0 = (67.4, 0.5)
DESI_BAO_H0 = (68.5, 2.0)
#: The seed and index the section's retired arithmetic was written at.
RETIRED = (24, 144)
#: Below this many sigma a row is CONSISTENT, below the second MARGINAL.
_CONSISTENT, _MARGINAL = 2.0, 3.0


def sigma(value: float, measured: Tuple[float, float]) -> float:
    """Distance of `value` from a (value, error) measurement, in its errors."""
    return abs(value - measured[0]) / measured[1]


def verdict(distance: float) -> str:
    """The status word for a distance in sigma."""
    if distance < _CONSISTENT:
        return "CONSISTENT"
    return "MARGINAL" if distance < _MARGINAL else "TENSION"


def live_b3() -> int:
    """b_3 of the seed in force, read from the fork and not from a cache."""
    from metaphysica.simulations.PM.geometry.b3_path import seed_values

    return int(seed_values()[0])


def _registry():
    """A registry for the selection in force; `get_registry()` keeps the first."""
    from metaphysica.simulations.core.FormulasRegistry import FormulasRegistry

    return FormulasRegistry()


def _num(value: float, digits: int) -> str:
    return ("%.*f" % (digits, value)).replace("-", "−")


# ------------------------------------------------------------------------ w_0
def w0_published() -> float:
    """w_0 as cosmology.w0_derived publishes it."""
    return float(_registry().calculate_w0())


def w0_live() -> float:
    """The thawing formula on the live b_3."""
    from metaphysica.simulations.PM.cosmology.dark_energy_thawing import (
        DarkEnergyEvolution,
    )

    return float(DarkEnergyEvolution().calculate_w_params_w0(live_b3()))


def _thawing() -> bool:
    return routes.resolve_de_mechanism() == "thawing_quintessence"


def _thawing_n() -> int:
    return routes.de_betti_n(routes.resolve_de_betti())


def w0_fraction() -> str:
    """The published w_0 as an exact fraction."""
    if _thawing():
        n = _thawing_n()
        return "−%d/%d" % (n - 1, n)
    return "−%d/%d" % (routes.MEP_D - 1, routes.MEP_D + 1)


def w0_value() -> str:
    """'−23/24 ≈ −0.9583': the published w_0 as fraction and decimal."""
    return "%s ≈ %s" % (w0_fraction(), _num(w0_published(), 4))


def w0_basis() -> str:
    """Where the published w_0 comes from, and whether it is a prediction."""
    b3 = live_b3()
    live = "−%d/%d ≈ %s" % (b3 - 1, b3, _num(w0_live(), 4))
    if not _thawing():
        return ("The published value is w₀ = −(D − 1)/(D + 1) with D = %d "
                "(dark_energy_mechanism = %s). It does not use b₃."
                % (routes.MEP_D, routes.resolve_de_mechanism()))
    if routes.resolve_de_betti() == "b3_live":
        return ("The published value is w₀ = −1 + 1/b₃ on the live seed, "
                "b₃ = %d." % b3)
    text = ("The published value is w₀ = −1 + 1/n with n = %d, an input "
            "(dark_energy_betti = %s). " % (_thawing_n(),
                                           routes.resolve_de_betti()))
    if _thawing_n() == b3:
        return text + "On this path n equals the live b₃."
    return text + ("It is not the live b₃ = %d, so w₀ is an input here, not "
                   "a prediction. The same formula on the live b₃ gives %s."
                   % (b3, live))


def _against_desi(value: float) -> str:
    return ("%.2fσ from the DESI 2025 BAO-only fit (−0.957 ± 0.067) and "
            "%.1fσ from DESI DR2 (−0.752 ± 0.057)"
            % (sigma(value, DESI_BAO_W0), sigma(value, DESI_W0)))


def w0_against_desi() -> str:
    """How far the published w_0, and the live one, lie from both DESI fits."""
    published, live = w0_published(), w0_live()
    text = "The published w₀ = %s lies %s." % (w0_value(),
                                               _against_desi(published))
    if not math.isclose(published, live):
        text += " The live-seed value %s lies %s." % (_num(live, 4),
                                                      _against_desi(live))
    return text


def w0_status() -> str:
    """The table's status word: the worse of the two DESI comparisons."""
    value = w0_published()
    return verdict(max(sigma(value, DESI_BAO_W0), sigma(value, DESI_W0)))


# ------------------------------------------------------------------------ H_0
def h0() -> float:
    """H_0 as cosmology.H0_local publishes it."""
    return float(_registry().calculate_h0_local())


def h0_value() -> str:
    return "%.2f km/s/Mpc" % h0()


def h0_sigma() -> str:
    """The distance from SH0ES, as the headings print it."""
    return "%.1fσ" % sigma(h0(), SHOES_H0)


def h0_basis() -> str:
    """How the route in force reaches its H_0, and what it takes as input."""
    route = routes.resolve_h0_route()
    if route == "odowd_composite":
        return ("The engine computes H₀ = 288/4 − (7b₃ − 5)/(b₃²/4) + "
                "163/(10b₃ − 1) = %s at b₃ = %d. This is a composite with "
                "three fitted inputs, not a derivation."
                % (h0_value(), live_b3()))
    if route == "ricci_flow":
        return ("The engine computes H₀ = H₀(Planck) · (1 + sin²θ/2) = %s. "
                "The angle θ = 31° is fitted." % h0_value())
    if route == "kk_bridge":
        return ("The engine takes H₀ from a Kaluza–Klein shift of the sound "
                "horizon. The shift is negligible, so H₀ stays at the Planck "
                "value, %s." % h0_value())
    raise ValueError("no sentence for h0_route %r" % (route,))


def h0_comparison() -> str:
    """H_0 against SH0ES, Planck and the DESI BAO-only range."""
    def side(measured: Tuple[float, float]) -> str:
        where = "above" if h0() > measured[0] else "below"
        distance = sigma(h0(), measured)
        return ("at" if distance < 0.05 else "%.1fσ %s" % (distance, where))

    return ("H₀ = %s is %s SH0ES 2022 (73.04 ± 1.04), %s Planck 2018 "
            "(67.4 ± 0.5) and %s the DESI 2025 BAO-only value (68.5 ± 2.0)."
            % (h0_value(), side(SHOES_H0), side(PLANCK_H0),
               side(DESI_BAO_H0)))


def h0_resolves_nothing() -> str:
    """Why the number does not settle the tension on this route."""
    if sigma(h0(), PLANCK_H0) < 0.05:
        return "On this route the Hubble tension is left where it was."
    return ("Agreement with one side of the tension is disagreement with the "
            "other: no value of H₀ removes it without a mechanism that also "
            "fits the CMB, and none is established here.")


# --------------------------------------------------------------------- vacuum
def chi_eff() -> int:
    """The effective index 48 n_gen that {chi_eff} prints."""
    return int(round(48 * generation_route()["n_gen"]))


def on_retired_values() -> bool:
    """The path has the b_3 and index the retired arithmetic was written at."""
    return (live_b3(), chi_eff()) == RETIRED


def vacuum_exponent() -> int:
    """b_3 times chi_eff on the path in force."""
    return live_b3() * chi_eff()


def _tenfold(exponent: int) -> str:
    """'10<sup>−1501</sup>' for e^-exponent."""
    return "10<sup>−%d</sup>" % round(exponent / math.log(10))


def vacuum_evaluation() -> str:
    """The exponential evaluated on this path, and what it fails to give."""
    n = vacuum_exponent()
    if n == 0:
        return ("On this path χ<sub>eff</sub> = 0, so the exponent is zero and "
                "the formula gives no suppression at all.")
    return ("On this path b₃ · χ<sub>eff</sub> = %d × %d = %d, and "
            "e<sup>−%d</sup> ≈ %s. The observed ratio is about "
            "10<sup>−120</sup>, so the formula oversuppresses by far. It does "
            "not give the 10<sup>−50</sup> floor quoted in earlier versions."
            % (live_b3(), chi_eff(), n, n, _tenfold(n)))


def retired_arithmetic_note() -> str:
    """Leads the formulas whose published value is the b_3 = 24 arithmetic."""
    if on_retired_values():
        return ("Evaluated at b3 = 24, chi_eff = 144, which this path has. ")
    return ("OFF-PATH (b3 = 24, chi = 144 literals; this path has b3 = %d, "
            "chi_eff = %d): value shown is the retired-seed arithmetic. "
            % (live_b3(), chi_eff()))


def vacuum_uniqueness() -> str:
    """What stands behind the single-vacuum claim on this path."""
    return ("This is asserted, not shown. " + moduli_status()).rstrip()


# ------------------------------------------------------------------- the rows
def generation_row() -> List[str]:
    """The n_gen row of the summary table, on the route in force."""
    route = generation_route()
    n = route["n_gen"]
    return ["n<sub>gen</sub> (fermion generations)",
            "%g (%s/%d, %s)" % (n, route["symbol_html"], route["denominator"],
                                route["meaning"]),
            "LEP Z-width: 3 light neutrinos",
            "Exact" if n == 3 else "Not 3",
            "CONSISTENT" if n == 3 else "EXCLUDED"]


def w0_row() -> List[str]:
    value = w0_published()
    return ["w₀ (dark energy EoS)", w0_value(),
            "DESI BAO 2025: −0.957 ± 0.067; DR2: −0.752 ± 0.057",
            "%.2fσ (BAO-only); %.1fσ (DR2)" % (sigma(value, DESI_BAO_W0),
                                              sigma(value, DESI_W0)),
            w0_status()]


def h0_row() -> List[str]:
    return ["H₀ (Hubble constant)", h0_value(), "SH0ES 2022: 73.04 ± 1.04",
            h0_sigma(), verdict(sigma(h0(), SHOES_H0))]


# ------------------------------------------------------------------ the notice
def path_notice() -> str:
    """Opens the section: the path, its w_0 and H_0, and what is a record."""
    from metaphysica.simulations.PM.paper.core_text import _this_path

    return ("<strong>Path notice.</strong> " + _this_path() + render(
        "The internal space has {betti_pair}. ", "html")
        + w0_basis() + " " + h0_basis() + " Passages marked "
        "&ldquo;Superseded path&rdquo; and the v2.1.0 scorecard (3.3b) keep "
        "numbers " + render("{calibrated_at_24}", "html") + ".")


#: (label, registry path, unit, measured) for the scorecard's live table.
SCORECARD_ROWS = (
    ("θ₁₃ (Yukawa texture)", "particle.theta_13_deg", "°", "8.67°",
     "8.63° ± 0.11° (NuFIT 6.0 IO)"),
    ("θ₁₃ (octonionic mixing)", "neutrino.theta_13_pred", "°", "8.65°",
     "8.63° ± 0.11° (NuFIT 6.0 IO)"),
    ("n<sub>s</sub> (inflation module)", "cosmology.n_s", "", "0.9996",
     "0.9649 ± 0.0042 (Planck 2018)"),
    ("η<sub>B</sub> (baryogenesis module)", "cosmology.eta_B", "",
     "2.3 × 10⁻¹⁰", "about 6 × 10⁻¹⁰"),
    ("m<sub>h</sub> (MSSM diagonalisation)", "particle.m_h_GeV", " GeV",
     "125.08 GeV", "125.2 GeV (PDG 2024)"),
    ("Ω<sub>mirror</sub>h²", "cosmology.omega_mirror_h2", "",
     "9.6 × 10⁻⁵", "below 0.12 (Planck 2018)"),
)


def scorecard_rows() -> List[List[str]]:
    """Audit value, this build's value and the measurement, per quantity.

    The build's value is a bound span, filled from this path's parameters.json.
    """
    from metaphysica.generators.headline_stats import NOT_AVAILABLE

    span = '<span class="pm-value" data-pm-value="%s">%s</span>%s'
    return [[label, audit, span % (path, NOT_AVAILABLE, unit), measured]
            for label, path, unit, audit, measured in SCORECARD_ROWS]
