"""Appendix Z's numbers and wording on the path in force.

`ledger(b3)` returns every row's value. `run()`, the formulas, certificates,
checks and prose all read it. The appendix printed the arithmetic of the
retired seed b3 = 24 whatever seed was in force.
`tests/test_appendix_z_follows_path.py` checks these.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np

from metaphysica.simulations.PM.cosmology.cosmology_intro_text import (
    FROZEN_B3,
    frozen_seed,
)
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route,
)
from metaphysica.simulations.PM.paper.introduction_text import is_selected
from metaphysica.simulations.PM.paper.results_text import (
    SHOES_H0,
    chi_eff,
    live_b3,
    sigma,
)

# Fixed inputs of the ledger. None of them depends on the seed.
ROOTS = 288
ACTIVE = 125
HIDDEN = ROOTS - ACTIVE
SO24 = 24 * 23 // 2
TAX = 12
DIMS = 4
SHELLS = (1, 12, 112)
PIN_PATTERN = (6, 6, 6, 6)
#: The generation count run() publishes. Typed, on every seed.
PUBLISHED_GENERATIONS = 3
#: Two unsourced constants; only their product enters H0.
H0_GEOMETRIC_SCALE = 400.0
H0_UNWINDING_SCALE = 10.1
#: Measured Cabibbo angle in degrees, approximate.
CABIBBO_MEASURED = 13.0


@dataclass(frozen=True)
class Ledger:
    """Every row's value for one b3."""

    b3: int
    lhs: int
    tau_needed: int
    shell_sum: int
    theta_qcd: float
    omega: float
    theta_s: float
    g_residue: float
    gauge_sum: float
    hierarchy: float
    c_geo: int
    theta_c: float
    h0_geometric: float
    h0: float

    @property
    def at_frozen(self) -> bool:
        return self.b3 == FROZEN_B3

    @property
    def closes(self) -> bool:
        return self.lhs == ROOTS

    @property
    def pins_complete(self) -> bool:
        return self.b3 == sum(PIN_PATTERN)

    @property
    def gauge_holds(self) -> bool:
        return abs(self.gauge_sum - 2.0 / 3.0) < 1e-12

    @property
    def hierarchy_holds(self) -> bool:
        return self.hierarchy == (ROOTS / FROZEN_B3) ** 2

    @property
    def c_holds(self) -> bool:
        return ROOTS == 12 * self.b3

    @property
    def h0_in_range(self) -> bool:
        return 70.0 < self.h0 < 76.0


def ledger(b3: int) -> Ledger:
    """The ledger's values at this b3."""
    theta_s = np.degrees(np.arcsin(ACTIVE / ROOTS))
    g_residue = (1 / ROOTS) * (np.sin(np.radians(theta_s)) ** 4)
    h0_geometric = (ACTIVE / ROOTS) / b3 * H0_GEOMETRIC_SCALE
    return Ledger(
        b3=b3,
        lhs=SO24 + b3 - TAX,
        tau_needed=SO24 + b3 - ROOTS,
        shell_sum=sum(SHELLS),
        theta_qcd=float(np.var(PIN_PATTERN) * (ACTIVE / ROOTS)),
        omega=(ACTIVE + HIDDEN) / ROOTS,
        theta_s=float(theta_s),
        g_residue=float(g_residue),
        gauge_sum=8 / b3 + 3 / 12 + 1 / 12,
        hierarchy=(ROOTS / b3) ** 2,
        c_geo=ROOTS // b3,
        theta_c=float(np.degrees(np.arcsin(np.sqrt(1 / b3)))),
        h0_geometric=h0_geometric,
        h0=h0_geometric * H0_UNWINDING_SCALE,
    )


def live() -> Ledger:
    """The ledger of the seed in force."""
    return ledger(live_b3())


def frozen() -> Ledger:
    """The ledger at b3 = 24, the seed the arithmetic was written at."""
    return ledger(FROZEN_B3)


# ------------------------------------------------------------------- wording
def seed_name(led: Ledger) -> str:
    """'b₃ = 43, the adopted seed', naming the seed in force."""
    adopted = ", the adopted seed" if is_selected() else ""
    return "b₃ = %d%s" % (led.b3, adopted)


def category(holds: bool, kept: str = "ANSATZ") -> str:
    return kept if holds else "FALSIFIED"


def verdict(led: Ledger, holds: bool) -> str:
    """Whether a relation written at b3 = 24 holds on the seed in force."""
    word = "holds" if holds else "FALSIFIED"
    return "%s at %s" % (word, seed_name(led))


def only_frozen() -> str:
    return "only at %s" % frozen_seed("b₃")


def h0_distance(led: Ledger) -> str:
    return "%.1fσ from SH0ES %.2f ± %.2f" % (
        sigma(led.h0, SHOES_H0), SHOES_H0[0], SHOES_H0[1])


def generation_note() -> str:
    """What the generation count in force is, beside the typed 3."""
    route = generation_route()
    count = route["n_gen"]
    text = "The generation count in force is n_gen = %s/%s = %g. " % (
        route["symbol_plain"], route["denominator"], count)
    if count == PUBLISHED_GENERATIONS:
        return text + ("The published value %d is typed here; the shells do "
                       "not give it." % PUBLISHED_GENERATIONS)
    return text + ("The published value %d is typed here and disagrees with "
                   "it." % PUBLISHED_GENERATIONS)


def closure_note(led: Ledger) -> str:
    outcome = "so it closes" if led.closes else "not %d, so it FAILS" % ROOTS
    return ("The closure flag is typed True. The arithmetic gives 276 + %d − "
            "12 = %d at %s, %s." % (led.b3, led.lhs, seed_name(led), outcome))


def tax_note(led: Ledger) -> str:
    return ("τ = 12 is fixed by 276 + 24 − τ = 288, where 24 is %s. "
            "At %s, 276 + b₃ − τ = 288 would need τ = %d."
            % (frozen_seed("b₃"), seed_name(led), led.tau_needed))


def free_scale_note() -> str:
    return ("The factor 4040 = 400 × 10.1 is one number with no source, "
            "back-solved to the SH0ES value. It is a free scale, so the "
            "ledger is not free of parameters.")


def h0_note(led: Ledger) -> str:
    return ("H₀ = (125/288)/b₃ × 4040 = %.2f km/s/Mpc at %s, %s. %s"
            % (led.h0, seed_name(led), h0_distance(led), free_scale_note()))


def closure_summary(led: Ledger) -> str:
    split = ("Four sixes need 24 pins, and b₃ = %d is %s by 4."
             % (led.b3, "divisible" if led.b3 % DIMS == 0
                else "not divisible"))
    return " ".join([
        closure_note(led), tax_note(led),
        "125 + 163 = 288 holds by construction, since 163 = 288 − 125, so "
        "Ω = 1 is no evidence of flatness.",
        "Var([6,6,6,6]) = 0 because four equal numbers were chosen.", split,
        "This does not solve the strong CP problem or remove the axion."])


def other_rows_note() -> str:
    return ("The shell sizes 1, 12 and 112 are inputs. 288 is not the number "
            "of E₈ roots: E₈ has 240, and the 48 extra are an assumption. "
            "(1/288) sin⁴θ_s has no link to Newton's G and does not explain "
            "why gravity is weak. 288/b₃ is a bare ratio, not a speed.")


# --------------------------------------------------------------------- table
TABLE_HEADERS = ["Quantity", "Formula", "Value on this path",
                 "Value at b₃ = 24", "Status"]


def _cells(led: Ledger) -> List[str]:
    """The values in table order."""
    return [
        "%d" % TAX, "%d" % led.shell_sum, "%g" % led.theta_qcd,
        "%g" % led.omega, "%.4e" % led.g_residue, "%.4f" % led.gauge_sum,
        "%.1f" % led.hierarchy, "%d" % led.c_geo,
        "%.2f°" % led.theta_c, "%d" % led.lhs, "%.2f" % led.h0,
    ]


def _statuses(led: Ledger) -> List[str]:
    def state(holds: bool) -> str:
        return "%s at b₃ = %d" % ("holds" if holds else "FALSIFIED", led.b3)
    return [
        "identity with b₃ = 24 typed", "identity; inputs chosen",
        "identity; input chosen", "identity by construction", "ansatz",
        state(led.gauge_holds), state(led.hierarchy_holds),
        state(led.c_holds), "FALSIFIED", state(led.closes),
        "fitted; " + state(led.h0_in_range),
    ]


def table_rows(led: Ledger) -> List[List[str]]:
    names = [
        ("Manifold tax τ", "276 + 24 − 288"),
        ("Shell sum", "1 + 12 + 112"),
        ("θ_QCD", "Var([6,6,6,6]) × 125/288"),
        ("Ω", "(125 + 163)/288"),
        ("G residue", "(1/288) sin⁴θ_s"),
        ("Gauge sum", "8/b₃ + 3/12 + 1/12"),
        ("Hierarchy ratio", "(288/b₃)²"),
        ("c ratio", "288 // b₃"),
        ("Cabibbo angle", "arcsin √(1/b₃)"),
        ("Closure left side", "276 + b₃ − 12"),
        ("H₀ (km/s/Mpc)", "(125/288)/b₃ × 4040"),
    ]
    return [[name, formula, here, there, status]
            for (name, formula), here, there, status in zip(
                names, _cells(led), _cells(frozen()), _statuses(led))]


def chi_note(led: Ledger) -> str:
    return "(288/b₃)² = %.1f against χ_eff = %d" % (led.hierarchy, chi_eff())
