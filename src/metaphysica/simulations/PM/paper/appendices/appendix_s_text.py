"""Appendix S's numbers and wording on the path in force.

`live()` reads b_3, chi_eff, k_gimel and the construction from the forks on
every call. `run()`, the parameters, certificates, checks and prose use it.
`tests/test_appendix_s_follows_path.py` checks these.

No Laplacian spectrum of Y_7 is computed anywhere in the model.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional

from metaphysica.simulations.PM.cosmology.cosmology_intro_text import (
    construction_in_force,
    holonomy_note,
)
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route,
    holonomy_claim,
)
from metaphysica.simulations.PM.paper.introduction_text import (
    is_selected,
    n_singular,
)
from metaphysica.simulations.PM.paper.results_text import chi_eff, live_b3

#: The model's classification of its active count: (modes, label). Chosen.
MODE_SPLIT = (
    ("1-12", 12, "gauge bosons"),
    ("13", 1, "Higgs boson"),
    ("14-49", 36, "fermions"),
    ("50-67", 18, "CKM and PMNS mixing"),
    ("68-94", 27, "couplings"),
    ("95-125", 31, "mass scales"),
)
#: An input (registry.node_count), split as above.
ACTIVE = sum(count for _, count, _ in MODE_SPLIT)
#: The b_3 at which k_gimel was calibrated (D-007).
CALIBRATION_B3 = 24
K_GIMEL_AT_CALIBRATION = CALIBRATION_B3 / 2 + 1 / math.pi


# --------------------------------------------- the model's three normalisations
def volume_normalisation(chi: float) -> float:
    """chi_eff in the place of Vol in a_0 / ((4 pi)^(7/2) Gamma(7/2))."""
    gamma_7_2 = math.sqrt(math.pi) * 15 / 8
    return 1.0 / ((4 * math.pi) ** (7 / 2) * gamma_7_2) * chi


def curvature_normalisation(b3: float) -> float:
    """b_3 / (4 pi)^2. The true residue at 5/2 is 0."""
    return b3 / (4 * math.pi) ** 2


def euler_normalisation(chi: float) -> float:
    """chi_eff / ((4 pi)^(3/2) Gamma(3/2)). Not an Euler number."""
    gamma_3_2 = math.sqrt(math.pi) / 2
    return chi / ((4 * math.pi) ** (3 / 2) * gamma_3_2)


@dataclass(frozen=True)
class Spectral:
    """The numbers of the selection in force."""

    b3: int
    chi: int
    n: Optional[int]
    n_gen: float
    gen_ratio: str
    k_gimel: float
    selected: bool
    riemannian: bool

    @property
    def volume(self) -> float:
        return volume_normalisation(self.chi)

    @property
    def curvature(self) -> float:
        return curvature_normalisation(self.b3)

    @property
    def euler(self) -> float:
        return euler_normalisation(self.chi)

    @property
    def k_gimel_at_calibration(self) -> bool:
        return abs(self.k_gimel - K_GIMEL_AT_CALIBRATION) < 1e-10


def live() -> Spectral:
    """Read every number from the forks in force."""
    b3 = live_b3()
    route = generation_route()
    return Spectral(
        b3=b3, chi=chi_eff(), n=n_singular(), n_gen=route["n_gen"],
        gen_ratio="%s/%s" % (route["symbol_plain"], route["denominator"]),
        k_gimel=b3 / 2 + 1 / math.pi, selected=is_selected(),
        riemannian=holonomy_claim()["may_claim_g2_holonomy"],
    )


# ------------------------------------------------------------------- wording
def seed_name(s: Spectral) -> str:
    adopted = ", the adopted seed" if s.selected else ""
    return "b₃ = %d%s" % (s.b3, adopted)


def manifold_note(s: Spectral) -> str:
    """What the spectral statements stand on."""
    if not s.riemannian:
        return ("On this path the model's 3-form is the split real form, whose "
                "induced metric has signature (4,3). Its Laplacian is not "
                "elliptic, so the discrete spectrum, heat kernel and zeta "
                "statements below do not follow for it; they are stated for a "
                "closed Riemannian 7-manifold.")
    return ("The statements below are for a closed Riemannian 7-manifold; "
            "those that use Ricci-flatness say so. At %s, %s.%s"
            % (seed_name(s), construction_in_force(), holonomy_note()))


def status_note(s: Spectral) -> str:
    return ("<strong>Status.</strong> <em>Established mathematics:</em> the "
            "heat-kernel expansion, the zeta function and its poles, the "
            "determinant and the wave-trace singularities. <em>Not "
            "computed:</em> no Laplacian spectrum of Y<sub>7</sub> has been "
            "computed, so no eigenvalue, heat coefficient, zeta value or "
            "determinant of Y<sub>7</sub> appears here. <em>Posited:</em> "
            "that %d of the model's quantities correspond to Laplacian modes; "
            "%d is an input (registry.node_count). <em>Chosen:</em> the split "
            "of that count and the three published “residues”. %s"
            % (ACTIVE, ACTIVE, manifold_note(s)))


def split_sum() -> str:
    return " + ".join(str(count) for _, count, _ in MODE_SPLIT)


def table_rows() -> List[List[str]]:
    return [[modes, str(count), label, "chosen; no eigenvalue computed"]
            for modes, count, label in MODE_SPLIT]


def split_note() -> str:
    return ("The count %d is an input, and the split %s = %d into the rows "
            "above is a chosen classification. No eigenvalue has been computed "
            "or matched to a particle, so the table is not a result."
            % (ACTIVE, split_sum(), ACTIVE))


def chi_note(s: Spectral) -> str:
    """Where chi_eff comes from on this path."""
    closed = ("It is not the Euler characteristic of V<sub>7</sub>: a closed "
              "odd-dimensional manifold has χ = 0.")
    if s.n is None:
        return ("χ<sub>eff</sub> = 48 n<sub>gen</sub> = %d, with n<sub>gen</sub> "
                "= %s = %g. No singular involutions are established on this "
                "path, so the K3 reading does not apply. %s"
                % (s.chi, s.gen_ratio, s.n_gen, closed))
    return ("χ<sub>eff</sub> = 2 Σ χ(K3) = 48n = %d at n = %d (the K3 reading, "
            "D-015). χ<sub>eff</sub>/48 restates n<sub>gen</sub> = %s = %g; it "
            "derives nothing. %s"
            % (s.chi, s.n, s.gen_ratio, s.n_gen, closed))


def volume_note(s: Spectral) -> str:
    return ("a<sub>0</sub> = Vol(V<sub>7</sub>), which is not computed. The "
            "published spectral.volume_residue is a normalisation the model "
            "chose: it puts χ<sub>eff</sub> = %d where the volume belongs and "
            "equals %.6e. It is not the residue of any computed zeta function "
            "and fixes no Planck mass." % (s.chi, s.volume))


def curvature_note(s: Spectral) -> str:
    return ("a<sub>1</sub> = (1/6) ∫R = 0 on a Ricci-flat metric, so the "
            "residue at s = 5/2 is 0. The published spectral.curvature_residue "
            "= b₃/(4π)<sup>2</sup> = %.6f at %s is a normalisation the model "
            "chose, not this residue. No gauge coupling is read from it."
            % (s.curvature, seed_name(s)))


def euler_note(s: Spectral) -> str:
    return ("On a Ricci-flat metric a<sub>2</sub> = (1/180) ∫|Riem|<sup>2"
            "</sup>, which sets the residue at s = 3/2. It is not an Euler "
            "number and is not computed here. The published "
            "spectral.euler_residue = %.6f is a normalisation the model chose "
            "from χ<sub>eff</sub>. %s" % (s.euler, chi_note(s)))


def k_gimel_note(s: Spectral) -> str:
    return ("The published spectral.regularization_scale is k<sub>ℷ</sub> = "
            "b₃/2 + 1/π = %.6f at %s. It is a chosen scale, and no determinant "
            "is computed with it. 12 + 1/π is its value at b₃ = 24, where the "
            "k<sub>ℷ</sub> layer was CALIBRATED (D-007)."
            % (s.k_gimel, seed_name(s)))


def trace_note() -> str:
    return ("For a general closed manifold the trace of the wave group is "
            "singular only at t = 0 and at lengths of closed geodesics "
            "(Duistermaat–Guillemin). Selberg's identity between eigenvalues "
            "and closed geodesics is for special spaces such as compact "
            "hyperbolic surfaces, and no such identity is stated for "
            "V<sub>7</sub>. No geodesic length is computed, and closed "
            "geodesics have not been shown to be gauge fields.")


def mass_note() -> str:
    return ("In Kaluza–Klein reduction a nonzero eigenvalue λ<sub>n</sub> "
            "gives a mode of mass m<sub>n</sub><sup>2</sup> = λ<sub>n</sub>/L"
            "<sup>2</sup>, with L = Vol(V<sub>7</sub>)<sup>1/7</sup> setting "
            "the length scale and λ<sub>n</sub> taken at unit volume. These "
            "masses lie near the compactification scale. Standard Model "
            "particles would be zero modes, so this relation gives none of "
            "their masses.")


def abstract() -> str:
    return ("What the spectrum of the Laplacian on a closed 7-manifold does "
            "and does not fix. No spectrum of Y<sub>7</sub> has been computed. "
            "The count %d is an input, its split is chosen, and the published "
            "“residues” are normalisations the model chose. No Standard Model "
            "parameter is derived here." % ACTIVE)


def summary_items() -> List[str]:
    return [
        "Established: the zeta function has poles at s = 7/2 − k with "
        "residues set by heat coefficients; the residue at 5/2 vanishes on a "
        "Ricci-flat metric.",
        "Not computed: the spectrum, volume, a₂, zeta values and determinant "
        "of Y<sub>7</sub>.",
        "Chosen: the three published “residues”, the regularisation scale and "
        "the split of the count.",
        "Posited: that %d quantities of the model correspond to Laplacian "
        "modes. Nothing here tests it." % ACTIVE,
    ]
