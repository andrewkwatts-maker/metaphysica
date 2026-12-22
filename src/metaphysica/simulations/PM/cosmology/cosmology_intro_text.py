"""Section 5.1's statements that depend on the path in force.

The section used to print one seed's facts on every path: it called b_3 = 24
"off-path" on seed_24 itself, named Joyce's construction where none is known,
and cited certificate rows that fail there. Each function returns the wording
that is true on the selection in force.
`tests/test_cosmology_intro_follows_path.py` checks them against the
certificate.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from metaphysica.simulations.PM.geometry.geometry_narration import (
    fragments,
    holonomy_claim,
)
from metaphysica.simulations.PM.paper.introduction_text import (
    is_reachable,
    is_selected,
    n_singular,
)
from metaphysica.simulations.PM.paper.results_text import (
    live_b3,
    w0_against_desi,
    w0_basis,
    w0_fraction,
)

#: The seed the racetrack and w_0 = -23/24 were computed at.
FROZEN_B3 = 24
#: Bridge pairs of the bulk: 24 space directions, two per pair.
N_BRIDGES = 12


def live_b2() -> int:
    from metaphysica.simulations.PM.geometry.b3_path import seed_values

    return int(seed_values()[1])


# --------------------------------------------------------- the calibration seed
def frozen_seed(symbol: str = "b_3") -> str:
    """'the off-path seed b_3 = 24', or 'the retired seed' on that seed."""
    kind = "retired" if live_b3() == FROZEN_B3 else "off-path"
    return "the %s seed %s = %d" % (kind, symbol, FROZEN_B3)


def no_racetrack(manifold: str = "Y_7") -> str:
    """Why the racetrack calibration has no gaugino sector behind it."""
    n = n_singular()
    if n is None:
        return "no gaugino racetrack is established on %s" % manifold
    if n == 0:
        return ("no gaugino racetrack exists on %s, which has no singular "
                "loci" % manifold)
    rows = "CG.5, CG.10" if is_selected() else "CG.5"
    return "no gaugino racetrack exists on %s (%s)" % (manifold, rows)


def calibrated(symbol: str = "b_3", manifold: str = "Y_7") -> str:
    return "CALIBRATED at %s; %s" % (frozen_seed(symbol),
                                     no_racetrack(manifold))


# --------------------------------------------------------------------- moduli
_NOTHING_FIXES = "nothing established on this path fixes it"


def volume_open() -> str:
    """Why the volume modulus is OPEN."""
    if is_reachable():
        return "the leading-order flux potential fixes no modulus (CG.6)"
    return _NOTHING_FIXES


def volume_runs_away() -> str:
    if is_reachable():
        return ("the leading-order flux potential is positive and runs away "
                "(CG.6)")
    return _NOTHING_FIXES


def moduli_unfixed() -> str:
    """The status of the b_3 scalar moduli, after 'there are N of them, '."""
    if is_reachable():
        return ("unfixed at leading order (OPEN: the flux potential is "
                "positive and runs away, CG.6)")
    return "OPEN: nothing established on this path fixes them"


# ------------------------------------------------------------------- geometry
def construction_in_force() -> str:
    if is_reachable():
        return ("the construction in force is %s"
                % fragments("plain")["construction"])
    return "no construction is known for the manifold in force"


def chirality_status() -> str:
    n = n_singular()
    if n is None:
        return "chirality itself is OPEN: nothing on this path establishes it"
    loci = ("its singular loci are disjoint, so there are" if n else
            "it has no singular loci, and so")
    return ("chirality itself is OPEN on Y_7: %s no codimension-7 points; "
            "D-011" % loci)


def holonomy_note() -> str:
    """Said where a holonomy-G2 metric is not established; else empty."""
    if not holonomy_claim()["may_claim_g2_holonomy"]:
        return (" On this path the model's 3-form is the split real form, "
                "whose induced metric has signature (4,3), so no G₂-holonomy "
                "metric stands behind it and this step is an assumption.")
    if not is_selected():
        return (" A metric of holonomy exactly G₂ on Y_7 is not established "
                "on this path, so this step is an assumption.")
    return ""


def earlier_betti_note() -> str:
    """The correction of the b_3 = 24 text, where this path is not that one."""
    if live_b3() == FROZEN_B3:
        return ""
    return ("(The earlier text gave b₂ = 4 and b₃ = 24, the retired seed_24 "
            "branch, and read matter generations off the harmonic 3-forms.) ")


# --------------------------------------------------------------- bridge pairs
def bridges(component: str) -> str:
    """What WA-1 makes of the 12 bridges; `component` names the A1 locus."""
    if live_b2() == N_BRIDGES:
        return ("under WA-1 (adopted) each bridge is one resolved A₁ "
                "component of %s, one U(1) (CG.8)" % component)
    why = ("this path has %d such components, not %d" % (live_b2(), N_BRIDGES)
           if is_reachable() else
           "no singular set is established on this path")
    return ("WA-1 would make each bridge one resolved A₁ component of %s, "
            "but %s, so that correspondence does not hold here"
            % (component, why))


def pairs_at_live_seed() -> str:
    """b_3/2 on the live seed: a floor where b_3 is odd."""
    half, odd = divmod(live_b3(), 2)
    return "the floor %d" % half if odd else "%d" % half


def pairing_status() -> str:
    """What the retired b_3/2 reading gives on the live seed."""
    b3 = live_b3()
    if b3 % 2 == 0:
        return ("on this path b₃ = %d is even and b₃/2 = %d, which equals the "
                "number of bridge pairs but does not derive it"
                % (b3, b3 // 2))
    return ("on %s seed b₃ is odd, so b₃//2 is a floor with one cycle left "
            "unpaired (live seed: b₃ = %d, b₃//2 = %d)"
            % ("the adopted" if is_selected() else "this path's", b3, b3 // 2))


def frozen_cycles_term() -> str:
    """The glossary row for 'b_3 = 24' in the bridge formula."""
    head = ("The seed of this path (b3_seed = seed_24): associative 3-cycles"
            if live_b3() == FROZEN_B3 else
            "OFF-PATH (b3_seed = seed_24): associative 3-cycles at the "
            "retired seed")
    return (head + ", formerly read as 12 normal/mirror pairs; the 12 pairs "
            "are the bulk's 12 bridge pairs")


# ------------------------------------------------------------------------ w_0
def published_w0_note() -> str:
    """Said where the published w_0 is not the -23/24 the target was set at."""
    if w0_fraction() == "−23/24":
        return ""
    return (" This build publishes a different w₀. %s %s"
            % (w0_basis(), w0_against_desi()))
