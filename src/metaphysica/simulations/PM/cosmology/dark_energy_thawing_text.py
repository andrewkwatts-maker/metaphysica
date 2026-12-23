"""Section 5.6's statements that depend on the path in force.

The section printed the first seed a process loaded, named Joyce's
construction where none is known, called b_3 = 24 falsified on seed_24 itself,
and gave Ricci flow as an established cause. Each function returns the wording
that is true on the selection in force.
`tests/test_dark_energy_thawing_follows_path.py` checks them.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import math
from typing import Dict, Optional, Tuple

from metaphysica.simulations.PM.cosmology.cosmology_intro_text import (
    FROZEN_B3,
    construction_in_force,
)
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route,
    holonomy_claim,
)
from metaphysica.simulations.PM.paper.introduction_text import is_selected
from metaphysica.simulations.PM.paper.results_text import (
    DESI_BAO_W0,
    chi_eff,
    live_b3,
    sigma,
    w0_against_desi,
    w0_basis,
)

#: The row the gates score against, as `established.py` loads it. That file
#: records its attribution as UNVERIFIED.
THAWING_ROW: Dict[str, Tuple[float, float]] = {
    "w0": DESI_BAO_W0, "wa": (-0.99, 0.33)}
#: Bridge pairs, once read as 4 faces x 3 generations = b_3/2.
N_BRIDGES = 12
N_FACES = 4


# ------------------------------------------------------------------- leakage
def leakage(b3: int, chi: int) -> Optional[float]:
    """epsilon_T = (b3/chi)(1 - 1/sqrt(b3)); None where chi = 0."""
    if chi == 0:
        return None
    return b3 / chi * (1.0 - 1.0 / math.sqrt(b3))


def live_leakage() -> Optional[float]:
    return leakage(live_b3(), chi_eff())


def leakage_value(value: Optional[float]) -> str:
    return "undefined, because chi_eff = 0" if value is None else "%.4f" % value


def leakage_tex() -> str:
    value = live_leakage()
    return (r"\text{ is undefined at } \chi_{eff} = 0" if value is None
            else r"\approx %.4f" % value)


def leakage_steps() -> list:
    """The formula's worked steps on the live seed."""
    b3, chi, value = live_b3(), chi_eff(), live_leakage()
    factor = 1.0 - 1.0 / math.sqrt(b3)
    if value is None:
        return [{"description": "chi_eff = 0 on this path, so the ratio is "
                                "undefined",
                 "formula": r"\chi_{eff} = 0"}]
    return [
        {"description": "Ratio of the cycle count to the effective index",
         "formula": r"b_3 / \chi_{eff} = %d/%d = %.3f" % (b3, chi, b3 / chi)},
        {"description": "Assumed thawing factor",
         "formula": r"1 - 1/\sqrt{%d} = %.3f" % (b3, factor)},
        {"description": "Combined leakage coefficient",
         "formula": r"\epsilon_T = %.3f \times %.3f = %.3f"
                    % (b3 / chi, factor, value)},
    ]


def leakage_note() -> str:
    """What the coefficient is on this path, and what it is not."""
    value = live_leakage()
    head = "With b₃ = %d and χ_eff = %d, " % (live_b3(), chi_eff())
    head += ("ε_T is undefined. " if value is None
             else "ε_T = %.4f. " % value)
    return head + (
        "The formula is an assumption. The earlier text called ε_T a rate per "
        "Hubble time, but nothing sets a time scale for it. χ_eff follows the "
        "ruled K3 reading χ_eff = 48 n (D-015), and that ruling does not "
        "derive this ratio.")


# ----------------------------------------------------------------- mechanism
def no_relaxation() -> str:
    """Why Ricci flow does not supply the thawing."""
    text = ("Earlier text said the thawing was Ricci flow relaxing the G₂ "
            "3-form and releasing its torsion. That is not established. A "
            "metric of holonomy G₂ is Ricci-flat, so Ricci flow leaves it "
            "unchanged, and its 3-form is torsion-free, so there is no "
            "torsion to release.")
    if holonomy_claim()["may_claim_g2_holonomy"] and is_selected():
        return text
    return text + (" No metric of holonomy G₂ is established on this path, "
                   "and no relaxation has been derived without one.")


def mechanism_note() -> str:
    """Whether the selected dark-energy mechanism is the one described here."""
    from metaphysica.simulations.PM.cosmology.late_time_routes import (
        resolve_de_mechanism,
    )

    name = resolve_de_mechanism()
    if name == "thawing_quintessence":
        return ""
    return ("Thawing is not the mechanism selected in this build "
            "(dark_energy_mechanism = %s), so this section describes an "
            "option that is not in force. " % name)


def published_note() -> str:
    """The published w_0 is not this section's; say which it is."""
    return "%s%s %s" % (mechanism_note(), w0_basis(), w0_against_desi())


# ----------------------------------------------------------------------- CPL
def crossing_redshift(w0: float, wa: float) -> Optional[float]:
    """Where w0 + wa z/(1+z) = -1, or None if it never does."""
    if wa == 0.0:
        return None
    x = -(1.0 + w0) / wa
    return x / (1.0 - x) if 0.0 <= x < 1.0 else None


def early_limit(w0: float, wa: float) -> str:
    """What w(z) does at high redshift. It does not tend to -1."""
    z = crossing_redshift(w0, wa)
    limit = "tends to w₀ + w\u2090 = %.3f at high redshift" % (w0 + wa)
    if z is None:
        return "w(z) %s" % limit
    return "w(z) falls below −1 beyond z = %.3f and %s" % (z, limit)


def dr2(key: str, value: float) -> Tuple[float, float, float]:
    """(centre, error on the value's side, distance) for the DESI DR2 row."""
    from metaphysica.simulations.data.experimental_data_loader import get_loader

    row = get_loader().get_desi(key)
    error = float(row.uncertainty_toward(value))
    return float(row.value), error, sigma(value, (float(row.value), error))


def thawing_sigma(key: str, value: float) -> float:
    return sigma(value, THAWING_ROW[key])


def comparison(w0: float, wa: float) -> str:
    """Both DESI rows, and which of them has a source."""
    d0, da = dr2("w0", w0), dr2("wa", wa)
    return (
        "The assumed w₀ = %.3f and the fitted w\u2090 = %.3f lie %.2fσ and "
        "%.2fσ from the row w₀ = %.3f ± %.3f, w\u2090 = %.2f ± %.2f. The "
        "attribution of that row to a DESI fit is unverified. From DESI DR2 "
        "(w₀ = %.3f, w\u2090 = %.2f) they lie %.2fσ and %.2fσ. Agreement in "
        "w\u2090 is agreement of a fitted number."
        % ((w0, wa, thawing_sigma("w0", w0), thawing_sigma("wa", wa))
           + THAWING_ROW["w0"] + THAWING_ROW["wa"]
           + (d0[0], da[0], d0[2], da[2])))


# --------------------------------------------------------- pairs and faces
def cycles_note() -> str:
    b3 = live_b3()
    return ("The 1/b₃ term is posited; no stress-energy calculation gives it. "
            "On this path b₃ = %d, and %s. CORRECTION ON THE RECORD: an "
            "earlier text attributed the count to a Twisted Connected Sum. The "
            "exhibited TCS range is 71 <= b₃ <= 155, which excludes b₃ = %d."
            % (b3, construction_in_force(), b3))


def halving() -> str:
    """b_3//2, and the cycle it leaves over where b_3 is odd."""
    half, odd = divmod(live_b3(), 2)
    if odd:
        return ("b3//2 = %d is a floor, because b3 = %d is odd, and one cycle "
                "is left unpaired" % (half, live_b3()))
    return "b3/2 = %d" % half


def identity_status() -> str:
    """What '12 = 4 faces x 3 generations = b_3/2' amounts to on this path."""
    b3 = live_b3()
    if b3 == 2 * N_BRIDGES:
        return ("On this path b3 = %d, so 4 x 3 = %d does equal b3/2. That is "
                "arithmetic at this seed; nothing derives the bridge pairs "
                "from it." % (b3, N_BRIDGES))
    why = ("%d/2 is not an integer" % b3 if b3 % 2
           else "b3/2 = %d" % (b3 // 2))
    return ("FALSIFIED, KEPT ON THE BOOKS: the earlier text read the 12 "
            "bridge pairs as 4 faces x 3 generations = b3/2. That needs "
            "b3 = %d. Here b3 = %d and %s. No replacement identity is offered."
            % (FROZEN_B3, b3, why))


def per_face() -> str:
    """Whether the cycles share out evenly over the four faces."""
    b3 = live_b3()
    if b3 % N_FACES == 0:
        return ("The %d cycles could share out as %d per face over %d faces, "
                "but nothing assigns them so." % (b3, b3 // N_FACES, N_FACES))
    return ("FALSIFIED, KEPT ON THE BOOKS: the earlier text put 6 cycles on "
            "each of 4 faces. That needs b3 = %d; %d is not divisible by 4."
            % (FROZEN_B3, b3))


def n_gen_note() -> str:
    route = generation_route()
    return "%s/%d = %g on this path (%s)" % (
        route["symbol_plain"], route["denominator"], route["n_gen"],
        route["meaning"])


def relaxation_time() -> float:
    """The assumed tau_Phi = kappa/b_3, with kappa = b_3/2 + 1/pi."""
    b3 = live_b3()
    return (b3 / 2.0 + 1.0 / math.pi) / b3
