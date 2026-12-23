"""Appendix H's counts and wording on the path in force.

`budget(n)` returns the root count for n passed to n(n-1)/2. `run()`, the
formulas, certificates, checks, gates and prose all read it.
`tests/test_appendix_h_follows_path.py` checks these.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List

from metaphysica.simulations.PM.cosmology.cosmology_intro_text import (
    chirality_status,
    frozen_seed,
    volume_open,
)
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route,
)
from metaphysica.simulations.PM.paper.introduction_text import is_selected
from metaphysica.simulations.PM.paper.results_text import chi_eff, live_b3

#: Posited: torsion pins on each of the two shadows.
TORSION_PER_SHADOW = 12
#: The term subtracted in 276 + 24 - 12. Chosen; no derivation (D-012).
MANIFOLD_PROJECTION_COST = 12
#: Roots of E8 (theorem).
E8_ROOT_COUNT = 240
#: Defined as 288 - 240.
E8_TILDE_COMPACTIFIED_ROOTS = 48
#: The active count, an input (registry.node_count).
ACTIVE = 125
#: The bulk's space directions.
BULK_N = 24
#: The root count the appendix is named for.
ROOTS = 288

TORSION_TOTAL = 2 * TORSION_PER_SHADOW
E8_SUM = E8_ROOT_COUNT + E8_TILDE_COMPACTIFIED_ROOTS


@dataclass(frozen=True)
class Budget:
    """The counts for one n."""

    n: int
    generators: int
    torsion: int
    cost: int
    roots: int
    active: int
    hidden: int
    ratio: float
    angle: float
    pressure: float
    chi: int

    @property
    def so24_holds(self) -> bool:
        return self.n == BULK_N

    @property
    def closes(self) -> bool:
        return self.roots == ROOTS

    @property
    def pressure_holds(self) -> bool:
        return self.pressure == self.chi


def budget(n: int) -> Budget:
    """The counts at this n. The angle is NaN where 125 exceeds the roots."""
    generators = n * (n - 1) // 2
    roots = generators + TORSION_TOTAL - MANIFOLD_PROJECTION_COST
    ratio = ACTIVE / roots
    angle = (math.degrees(math.asin(ratio)) if abs(ratio) <= 1
             else float("nan"))
    return Budget(
        n=n, generators=generators, torsion=TORSION_TOTAL,
        cost=MANIFOLD_PROJECTION_COST, roots=roots, active=ACTIVE,
        hidden=roots - ACTIVE, ratio=ratio, angle=angle,
        pressure=n * n / 4, chi=chi_eff(),
    )


def live() -> Budget:
    """The counts of the seed in force."""
    return budget(live_b3())


def bulk() -> Budget:
    """The counts at the bulk's n = 24."""
    return budget(BULK_N)


# ------------------------------------------------------------------- wording
def seed_name(b: Budget) -> str:
    """'b₃ = 43, the adopted seed', naming the seed in force."""
    adopted = ", the adopted seed" if is_selected() else ""
    return "b₃ = %d%s" % (b.n, adopted)


def angle_clause(b: Budget) -> str:
    """The published ratio and angle, or why there is no angle."""
    if math.isnan(b.angle):
        return ("ratio %.4f, and the arcsine is undefined because %d exceeds "
                "the root count %d" % (b.ratio, b.active, b.roots))
    return "ratio %.4f and angle %.2f°" % (b.ratio, b.angle)


def reading_note(b: Budget) -> str:
    if b.so24_holds:
        return ("At %s, the build passes n = 24, equal to the bulk's 24 space "
                "directions, so it publishes 276 SO(24) generators and "
                "276 + 24 − 12 = 288." % seed_name(b))
    return ("SO(24) acts on the bulk's 24 space directions and has 276 "
            "generators. The build passes n = b₃ instead, so at %s, it "
            "publishes %d generators and a root count of %d. Ruling D-018: n "
            "is the bulk's 24, but the correction was reverted because it "
            "moves other published rows; it waits for an owner decision."
            % (seed_name(b), b.generators, b.roots))


def balance_note(b: Budget) -> str:
    outcome = "" if b.closes else ", not 288"
    return ("ANSATZ: 276 + 24 − 12 = 288 is a chosen balance. D-012 classes "
            "the +24 − 12 as having no derivation. At %s, the build "
            "publishes %d + %d − %d = %d%s."
            % (seed_name(b), b.generators, b.torsion, b.cost, b.roots,
               outcome))


def pins_note() -> str:
    return ("12 pins per shadow is POSITED. 26 − 13 − 1 = 12 is arithmetic, "
            "not a stability argument. The rigid-body analogy does not give it "
            "either: a rigid body in d dimensions has d(d+1)/2 freedoms, 6 for "
            "d = 3 but 91 for d = 13. No anomaly cancellation is computed. The "
            "match with the Leech lattice's 24 dimensions is a coincidence of "
            "two numbers.")


def filter_note(b: Budget) -> str:
    return ("The active count 125 is an input (registry.node_count). No "
            "spectrum of the V7 Laplacian has been computed that selects 125 "
            "modes. The sterile angle is only the arcsine of a ratio of two "
            "counts. 112 is not an icosahedral shell size: those are "
            "10k² + 2 = 12, 42, 92, 162. At %s, the build publishes %s."
            % (seed_name(b), angle_clause(b)))


def hidden_note(b: Budget) -> str:
    count = " A negative value counts nothing." if b.hidden < 0 else ""
    return ("Hidden supports are roots minus active, by subtraction, so active "
            "+ hidden = roots holds by construction on every seed. At %s: "
            "%d − %d = %d.%s The hidden count fixes no modulus. For the volume "
            "modulus, %s."
            % (seed_name(b), b.roots, b.active, b.hidden, count,
               volume_open()))


def e8_note(b: Budget) -> str:
    match = "equals" if b.roots == E8_SUM else "does not equal"
    return ("E8 has 240 roots (theorem). 48 is defined as 288 − 240, so "
            "240 + 48 = 288 is no second derivation. E8×E8 has 480 roots. No "
            "compactification here leaves 48. Any R<sup>24</sup> splits into "
            "three R<sup>8</sup> blocks, so the LatticeBridgeConnector check "
            "of that split does not support 288. The Leech lattice has no "
            "norm-2 vectors. At %s, the root count is %d, which %s 240 + 48."
            % (seed_name(b), b.roots, match))


def pressure_note(b: Budget) -> str:
    agree = "they agree" if b.pressure_holds else "they disagree"
    route = generation_route()
    return ("b₃²/4 = 144 only at %s. At %s, it is %g, beside χ_eff = %d, so "
            "%s. It is not an integer at any odd b₃. The generation count in "
            "force is n_gen = %s/%s = %g, and %s."
            % (frozen_seed("b₃"), seed_name(b), b.pressure, b.chi, agree,
               route["symbol_plain"], route["denominator"], route["n_gen"],
               chirality_status()))


def split_note() -> str:
    return ("The 4 × 6 split of the 24 pins is chosen. 24 divisible by 4 does "
            "not make space isotropic, and time is not a direction that "
            "isotropy covers.")


def status_note(b: Budget) -> str:
    return ("<strong>Status.</strong> SO(24) has 276 generators and E8 has 240 "
            "roots: these are theorems. The count 276 + 24 − 12 = 288 is a "
            "chosen balance, 12 pins per shadow is posited, and 125 is an "
            "input. " + reading_note(b))


# --------------------------------------------------------------------- table
TABLE_HEADERS = ["Quantity", "Formula", "Published on this path",
                 "At n = 24", "Status"]


def _cells(b: Budget) -> List[str]:
    """The values in table order."""
    return [
        "%d" % b.generators, "%d" % b.torsion, "%d" % b.roots,
        "%d" % b.active, "%d" % b.hidden, "%.4f" % b.ratio,
        "%.2f°" % b.angle,
    ]


def _statuses(b: Budget) -> List[str]:
    generators = ("theorem" if b.so24_holds
                  else "n = %d passed, so not SO(24)" % b.n)
    angle = ("undefined here" if math.isnan(b.angle)
             else "arcsine of a count ratio")
    return [generators, "posited", "ansatz", "input", "by construction",
            "ratio of two counts", angle]


def table_rows(b: Budget) -> List[List[str]]:
    names = [
        ("Generators", "n(n−1)/2"),
        ("Torsion pins", "12 + 12"),
        ("Root count", "n(n−1)/2 + 24 − 12"),
        ("Active count", "input"),
        ("Hidden count", "roots − 125"),
        ("Ratio", "125 / roots"),
        ("Angle", "arcsin(125 / roots)"),
    ]
    return [[name, formula, here, there, status]
            for (name, formula), here, there, status in zip(
                names, _cells(b), _cells(bulk()), _statuses(b))]
