"""Appendix P's numbers and wording on the selection in force.

`live()` reads the forks on every call. The two flat-space computations
(`stabiliser_dim`, `metric_from_phi`) use the standard compact 3-form on R^7
and say nothing about a metric on Y_7.
`tests/test_appendix_p_follows_path.py` checks these.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import permutations
from typing import List, Optional

import numpy as np

from metaphysica.simulations.PM.cosmology.cosmology_intro_text import (
    chirality_status,
)
from metaphysica.simulations.PM.geometry.b3_path import seed_values
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route,
    holonomy_claim,
    render,
)
from metaphysica.simulations.PM.paper.introduction_text import (
    is_reachable,
    is_selected,
    n_singular,
)
from metaphysica.simulations.PM.paper.results_text import chi_eff, live_b3

#: The terms of the standard 3-form of P.4: (indices, sign).
PHI_TERMS = (
    ((1, 2, 3), 1), ((1, 4, 5), 1), ((1, 6, 7), 1), ((2, 4, 6), 1),
    ((2, 5, 7), -1), ((3, 4, 7), -1), ((3, 5, 6), -1),
)


@dataclass(frozen=True)
class Geometry:
    """The live numbers Appendix P states."""

    b2: int
    b3: int
    chi: int
    n: Optional[int]
    n_gen: float
    compact: bool
    reachable: bool
    selected: bool

    @property
    def established(self) -> bool:
        """A metric of holonomy exactly G2 stands behind this selection."""
        return self.compact and self.reachable and self.selected


def live() -> Geometry:
    """The selection in force. A failure to read it raises."""
    return Geometry(
        b2=int(seed_values()[1]), b3=int(live_b3()), chi=int(chi_eff()),
        n=n_singular(), n_gen=generation_route()["n_gen"],
        compact=bool(holonomy_claim()["may_claim_g2_holonomy"]),
        reachable=is_reachable(), selected=is_selected(),
    )


# ------------------------------------------------- computed on flat R^7
def _sign(order: tuple) -> int:
    inversions = sum(a > b for i, a in enumerate(order) for b in order[i + 1:])
    return -1 if inversions % 2 else 1


def _antisymmetric(rank: int, terms) -> np.ndarray:
    tensor = np.zeros((7,) * rank)
    for indices, value in terms:
        for order in permutations(range(rank)):
            place = tuple(indices[i] - 1 for i in order)
            tensor[place] = value * _sign(order)
    return tensor


def stabiliser_dim() -> int:
    """Dimension of the stabiliser of the standard 3-form in gl(7)."""
    phi = _antisymmetric(3, PHI_TERMS)
    columns = []
    for unit in np.eye(49):
        a = unit.reshape(7, 7)
        image = (np.einsum("li,ljk->ijk", a, phi)
                 + np.einsum("lj,ilk->ijk", a, phi)
                 + np.einsum("lk,ijl->ijk", a, phi))
        columns.append(image.ravel())
    return 49 - int(np.linalg.matrix_rank(np.array(columns).T))


def metric_from_phi() -> np.ndarray:
    """g from (u . phi) ^ (v . phi) ^ phi = 6 g(u,v) vol, standard phi."""
    phi = _antisymmetric(3, PHI_TERMS)
    volume = _antisymmetric(7, [((1, 2, 3, 4, 5, 6, 7), 1)])
    top = np.einsum("uab,vcd,efg,abcdefg->uv", phi, phi, phi, volume,
                    optimize=True)
    return top / (2 * 2 * 6) / 6


# ------------------------------------------------------------------- wording
def form_note(g: Geometry) -> str:
    """Appended where a statement needs the compact real form."""
    if g.compact:
        return ""
    return (" This is the standard compact form and its theory, not the "
            "model's 3-form on this path, which is the split real form.")


def status(g: Geometry) -> str:
    """What of this appendix is established, computed, posited or open."""
    if not g.compact:
        head = (holonomy_claim()["sentence"] + " The explicit forms of P.4 and "
                "P.5 are the standard compact ones, not the model's.")
    elif not g.reachable:
        head = ("No construction is known for the manifold in force (b3 = %d), "
                "so a metric of holonomy G2 on it is assumed. The statements "
                "about G2 manifolds below are not results about it." % g.b3)
    elif not g.selected:
        head = ("The seed in force is a member of Joyce's family that the "
                "model's own rules do not pick; a metric of holonomy exactly "
                "G2 on it is not established on this path.")
    else:
        head = render(
            "Y_7 is {construction}. Its fundamental group is finite, so by "
            "Joyce's theorem it has a metric of holonomy exactly G2.")
    return head + (
        " Established mathematics: the algebra of P.2 to P.5 and the theorems "
        "of P.6. Computed here: two identities of the standard 3-form on flat "
        "R^7. Posited by the model: the choice of internal space and its "
        "generation rule. Not evaluated: any metric or curvature on Y_7, and "
        "any chiral spectrum.")


def uniqueness() -> str:
    return (
        "Ricci-flatness with a parallel spinor does not single out G2 in seven "
        "dimensions: the holonomy groups SU(3), SU(2) and the trivial group "
        "also have both. G2 is the only irreducible case in Berger's list, and "
        "it gives exactly one parallel spinor, hence N = 1 supersymmetry in "
        "4D. A closed manifold with a torsion-free G2-structure has holonomy "
        "exactly G2 if and only if its fundamental group is finite (Joyce)."
    )


def requirements() -> List[str]:
    return [
        "Ricci-flat: with no flux, the internal space solves the vacuum "
        "Einstein equations. This does not solve the 4D cosmological-constant "
        "problem.",
        "Parallel spinor: a covariantly constant spinor preserves "
        "supersymmetry.",
        "Calibration forms: closed forms that single out volume-minimising "
        "submanifolds.",
    ]


def _own_gauge(g: Geometry) -> str:
    if not g.compact:
        return ("No G2-holonomy manifold exists for the model's 3-form on this "
                "path, so no gauge content follows from one.")
    if not g.reachable:
        return ("No singular set is established for the manifold in force, so "
                "no non-abelian gauge group is established and the model has "
                "no SU(3) source.")
    if not g.n:
        return ("The manifold in force has no singular loci and b2 = %d, so it "
                "gives no non-abelian factor and no SU(3) source." % g.b2)
    return ("On Y_7 the content is U(1)^%d on the smooth manifold and SU(2)^%d "
            "at the orbifold point (CG.5): the singular loci are A1, which "
            "give SU(2) only, so the model has no SU(3) source."
            % (g.b2, g.b2))


def brane_facts() -> List[str]:
    return [
        "An M2-brane wrapped on an associative 3-cycle is an instanton.",
        "An M5-brane wrapped on an associative 3-cycle is a domain wall; on a "
        "coassociative 4-cycle it is a string.",
        "None of these carries a 4D gauge field.",
    ]


def gauge(g: Geometry) -> str:
    return (
        "In M-theory, abelian gauge fields come from the 3-form C expanded on "
        "harmonic 2-forms, and non-abelian ones from codimension-4 ADE "
        "singularities. " + _own_gauge(g)
    )


def euler_relation(g: Geometry) -> str:
    """chi_eff/2 set against the live b3."""
    relation = "equals" if 2 * g.b3 == g.chi else "is not"
    return ("chi_eff/2 = %g %s b3 = %d" % (g.chi / 2, relation, g.b3))


def euler_note(g: Geometry) -> str:
    return (
        "Retired relation. An earlier version set b3 = chi_eff/2 and printed "
        "24 as the quotient, which is wrong arithmetic: on this path %s. "
        "chi_eff is not an Euler characteristic of the internal space, which "
        "is 0 for any closed 7-manifold." % euler_relation(g))


def betti_history() -> str:
    return (
        "An earlier version stated b2 = 0, which confuses b2 with b1: since "
        "b1 = 0, H^2 lies wholly in Lambda^2_14, and it need not vanish."
    )


def octonion_route(g: Geometry) -> str:
    """The status of b3/8, which is in force only where the fork selects it."""
    if generation_route()["source"] == "b3_over_dim_O":
        return ("This path uses the b_3/8 route, which the default path "
                "retired. It is an integer at the assumed b_3 = %d, but 8 "
                "divides no b_3 that Joyce's family reaches (all are odd)."
                % g.b3)
    return ("OFF-PATH (n_gen_source = b3_over_dim_O): b_3/8 is the retired "
            "route. 8 divides no b_3 that Joyce's family reaches (all are "
            "odd), and at b_3 = %d it gives %g, so it is not a generation "
            "count." % (g.b3, g.b3 / 8))


def generation_note(g: Geometry) -> str:
    route = render("{n_gen_route}", "html")
    lead = ("The model's generation rule (a posited correspondence, not an "
            "index theorem): " + route + ". ")
    return lead + (
        octonion_route(g) + " g2_holonomy.n_gen is still computed from it.")


def chirality_note() -> str:
    return (
        "The factor of 8 was attributed to spinor structure; no calculation "
        "supports that. " + chirality_status()[0].upper()
        + chirality_status()[1:] + ". The Euler characteristic of a "
        "coassociative 4-cycle does not select a gauge group."
    )


def table_rows(g: Geometry) -> List[List[str]]:
    chi_meaning = (
        "48 n: the K3 reading (D-015), not the Euler characteristic of Y_7, "
        "which is 0" if g.n is not None else
        "Model index; not an Euler characteristic of the internal space")
    b3_meaning = ("Independent 3-cycles: 7 flat + 3 b_2 twisted"
                  if g.reachable else "Independent 3-cycles (assumed)")
    return [
        ["Effective index", "chi_eff", "%d" % g.chi, chi_meaning],
        ["Second Betti", "b_2", "%d" % g.b2,
         "Harmonic 2-forms (U(1) vector multiplets)"],
        ["Third Betti", "b_3", "%d" % g.b3, b3_meaning],
        ["Generation count", "n_gen", "%g" % g.n_gen,
         "The model's counting rule in force"],
        ["G2 dimension", "dim(G2)", "14", "Lie group dimension"],
        ["Manifold dimension", "dim(M)", "7", "Internal space dimension"],
    ]


def invariants_intro(g: Geometry) -> str:
    if g.established:
        return render(
            "The internal space is {construction}, a compact G<sub>2</sub> "
            "manifold. (Earlier text called it a TCS, a twisted connected "
            "sum; that attribution was false.) The values on this path:",
            "html")
    return ("A compact manifold of holonomy exactly G<sub>2</sub> is not "
            "established on this path. The values it publishes:")


def summary_note(g: Geometry) -> str:
    text = ("b<sub>2</sub> and b<sub>3</sub> are topological invariants of the "
            "internal space; n<sub>gen</sub> and &chi;<sub>eff</sub> come from "
            "the model's rules. ")
    if g.established:
        text += render(
            "On the n = 3 line, where the fundamental group is finite, the "
            "bridge&ndash;component correspondence (WA-1, adopted) selects "
            "{betti_pair} without data (CG.8). ", "html")
    return text + (
        "For a torsion-free G<sub>2</sub>-structure, &nabla;&phi; = 0 gives "
        "Ricci-flatness, a parallel spinor and the two calibration forms.")
