"""Appendix Q's counts and wording on the path in force.

`live()` reads the seed and n_gen source on each call. The section, formulas,
parameters, certificates, checks and gates all take their numbers from it.
`tests/test_appendix_q_follows_path.py` checks these.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from metaphysica.simulations.PM.cosmology.cosmology_intro_text import (
    chirality_status,
    frozen_seed,
    live_b2,
)
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route,
    render,
)
from metaphysica.simulations.PM.paper.introduction_text import (
    is_selected,
    n_singular,
)
from metaphysica.simulations.PM.paper.results_text import chi_eff, live_b3

#: Observed number of fermion generations.
OBSERVED_GENERATIONS = 3
#: Real dimension of the internal space.
INTERNAL_DIM = 7
_WORDS = {0: "No", 1: "One", 2: "Two", 3: "Three"}


@dataclass(frozen=True)
class Case:
    """The counts for the seed and n_gen source in force."""

    b3: int
    b2: int
    n_gen: float
    chi: int
    n_sing: Optional[int]
    source: str
    selected: bool

    @property
    def quotient(self) -> float:
        """chi_eff / 48."""
        return self.chi / 48.0

    @property
    def k3_reads(self) -> bool:
        """chi_eff / 48 counts the singular involutions of the member."""
        return self.n_sing is not None and self.n_gen == self.n_sing

    @property
    def six_b3_holds(self) -> bool:
        return 6 * self.b3 == self.chi

    @property
    def b3_over_8_holds(self) -> bool:
        return self.b3 / 8 == self.n_gen


def live() -> Case:
    route = generation_route()
    return Case(
        b3=live_b3(), b2=live_b2(), n_gen=float(route["n_gen"]),
        chi=chi_eff(), n_sing=n_singular(), source=route["source"],
        selected=is_selected(),
    )


# ------------------------------------------------------------------ shared
def geo(template: str, register: str = "html") -> str:
    """Fill a geometry phrase from the live seed."""
    return render(template, register)


def path_name(c: Case) -> str:
    return "adopted path" if c.selected else "path in force"


def chirality(capital: bool = True) -> str:
    said = chirality_status()
    return said[0].upper() + said[1:] if capital else said


def odd_index() -> str:
    """The theorem that fixes the index of a smooth closed 7-manifold."""
    return ("On a smooth closed manifold of odd dimension an elliptic "
            "differential operator has index 0, so on a smooth closed "
            "7-manifold such as Y<sub>7</sub> the index is computed: it is 0 "
            "for every bundle.")


def quotient_note(c: Case) -> str:
    """What chi_eff / 48 is on this path (HTML)."""
    if c.k3_reads:
        return ("&chi;<sub>eff</sub> = 2 &times; &Sigma; &chi;(K3) = 48n (the "
                "K3 reading, D-015) counts the Kummer K3 surfaces transverse "
                "to the n singular involutions, once per shadow: %d at n = %d. "
                "So &chi;<sub>eff</sub>/48 = n restates the same count."
                % (c.chi, c.n_sing))
    return ("Here &chi;<sub>eff</sub> = 48 n<sub>gen</sub> = %d by definition, "
            "with no K3 count behind it, so &chi;<sub>eff</sub>/48 = %g returns "
            "its own input." % (c.chi, c.quotient))


# ------------------------------------------------------------ front matter
def description(c: Case) -> str:
    return geo(
        "Reviews the Atiyah-Singer index theorem on the internal space "
        "{manifold}, {construction}. The generation count is {n_gen_route}. ",
        "plain") + (
        "chi_eff / 48 = %g restates that count. The index on a smooth closed "
        "7-manifold is 0 for every bundle; chirality is OPEN (D-011)."
        % c.quotient)


def abstract(c: Case) -> str:
    return geo(
        "This appendix reviews the Atiyah-Singer index theorem on the internal "
        "space {manifold}, {construction}. The generation count is "
        "{n_gen_route}. ") + (
        "&chi;<sub>eff</sub>/48 = %g restates that count rather than deriving "
        "it, and it is not an index. %s %s. A four-dimensional chiral spectrum "
        "needs codimension-7 singularities." % (
            c.quotient, odd_index(), chirality()))


# ---------------------------------------------------------------- Q.1, Q.2
def generation_paragraph(c: Case) -> str:
    return geo(
        "In Principia Metaphysica the generation count is fixed on the internal "
        "space {manifold} as {n_gen_route}. The index theorem does not supply "
        "that count. ") + quotient_note(c) + geo(
        " &chi;<sub>eff</sub> is not the Euler characteristic of {manifold}, "
        "which is 0.")


def insight_note() -> str:
    return ("<strong>Key Insight:</strong> The index theorem counts the "
            "difference between left-handed and right-handed fermion zero "
            "modes. %s A four-dimensional chiral spectrum in M-theory needs "
            "codimension-7 singularities. %s." % (odd_index(), chirality()))


def topological_note() -> str:
    return ("This difference is topological: it does not change under smooth "
            "deformations of the manifold, so a net number of chiral zero "
            "modes, once computed, is <em>protected by topology</em>. On a "
            "smooth internal 7-manifold that number is 0. %s." % chirality())


# ------------------------------------------------------------ Q.4 to Q.7
A_HAT_NOTE = (
    "where p<sub>i</sub> are the Pontryagin classes of M. In 7 dimensions "
    "&Acirc; = 1 &minus; p<sub>1</sub>/24: the p<sub>1</sub> term is there, "
    "but every term has degree divisible by 4, so there is nothing of degree 7."
)
CHERN_NOTE = (
    "where c<sub>i</sub> are the Chern classes. Every term of ch(E) has even "
    "degree, so none couples to the 3-form &#966; and none has degree 7."
)
ZERO_MODE_NOTE = (
    "Each zero mode corresponds to a massless fermion before symmetry "
    "breaking. The factors of 2&pi; are inside the Chern classes. Both &Acirc; "
    "and ch(E) have even degree, so on a smooth closed 7-manifold the "
    "integrand has no degree-7 part and the index is 0. The generation count "
    "is not read from this formula."
)
ANOMALY_LEAD = (
    "The chiral anomaly, the quantum breakdown of classical chiral symmetry, "
    "is tied to the index theorem. For one Dirac fermion on a closed "
    "4-manifold M<sub>4</sub>, up to the sign convention:"
)
ANOMALY_NOTE = (
    "This is a statement about four dimensions, not about Y<sub>7</sub>. No "
    "anomaly-cancellation condition of this model is evaluated here."
)


# --------------------------------------------------------------------- Q.8
FAMILY_LEAD = (
    "When the operator varies over a parameter space B, the family index is a "
    "K-theory class Ind D on B. Its Chern character is a cohomology class on B, "
    "given by the fibre integral:"
)


def family_b3_sentence(c: Case) -> str:
    if c.b3_over_8_holds and c.source == "b3_over_dim_O":
        return ("index.family_index publishes b<sub>3</sub>/8 = %g, the "
                "generation route in force on this seed. It is not a family "
                "index." % (c.b3 / 8))
    return ("OFF-PATH (n_gen_source = b3_over_dim_O): index.family_index "
            "still publishes b<sub>3</sub>/8 = %g, the retired generation "
            "route. It is not a family index and not a generation count; 8 "
            "divides no reachable b<sub>3</sub> (all are odd)." % (c.b3 / 8))


def family_note(c: Case) -> str:
    return (
        "The numerical index is constant on a connected parameter space. No "
        "family index of Y<sub>7</sub> is computed here: with 7-dimensional "
        "fibres the numerical index is 0, and families of self-adjoint "
        "operators have their index in K<sup>1</sup>(B). "
    ) + geo(
        "On {manifold}, {betti_pair}, with {b3_split}: b<sub>3</sub> counts "
        "the independent 3-cycles. "
    ) + family_b3_sentence(c) + (
        " The earlier attribution of b<sub>3</sub> = 24 to a &ldquo;TCS "
        "manifold #187&rdquo; was false; 24 is %s." % frozen_seed())


# ------------------------------------------------------------- Q.9, Q.10
def factor_lead() -> str:
    return ("Earlier text presented a G2 specialization of the index theorem "
            "that set the index to &chi;<sub>eff</sub>/48. No index theorem on "
            "the internal space produces the factor 1/48, and the index of a "
            "smooth Y<sub>7</sub> is 0. The two statements are separate:")


def factor_note(c: Case) -> str:
    said = ("&#967;<sub>eff</sub> is not an Euler characteristic of the "
            "internal space, which is 0. The old account of 48 as 8 spinor "
            "degrees of freedom times 6 from flux quantization has no "
            "derivation. ")
    if c.k3_reads:
        return said + (
            "The K3 reading (adopted, D-015) counts 48 = 2 &times; 24: one "
            "Kummer K3 surface (&#967; = 24) transverse to each singular "
            "involution, taken once per shadow, so &#967;<sub>eff</sub> = 48n "
            "(%d at n = %d) and &#967;<sub>eff</sub>/48 = n."
            % (c.chi, c.n_sing))
    return said + quotient_note(c)


def counting_lead(c: Case) -> str:
    if c.k3_reads:
        return ("Under the K3 reading the quotient returns the number of "
                "singular involutions n:")
    return "On this path the quotient returns the count it was built from:"


def counting_note(c: Case) -> str:
    tail = (" It is not an index theorem for chirality: the formula carries "
            "no chirality. %s." % chirality())
    if c.k3_reads:
        return ("This restates the ruled count, n<sub>gen</sub> = "
                "b<sub>2</sub>/4, the number of singular involutions; it is "
                "not a second derivation." + tail)
    return quotient_note(c) + tail


# -------------------------------------------------------------------- Q.11
def count_title(c: Case) -> str:
    word = _WORDS.get(c.n_gen, "%g" % c.n_gen)
    noun = "Generation" if c.n_gen == 1 else "Generations"
    where = "the Adopted Path" if c.selected else "the Path in Force"
    return "Q.11 %s %s on %s" % (word, noun, where)


def count_lead(c: Case) -> str:
    said = geo(
        "The internal space is {construction}, not a twisted connected sum: "
        "the earlier attribution to a &ldquo;TCS G2 manifold #187&rdquo; was "
        "false. ")
    if c.k3_reads:
        return said + (
            "It has n = %d singular involutions, and the K3 reading gives "
            "&#967;<sub>eff</sub> = 48n = %d. Dividing by 48 returns n:"
            % (c.n_sing, c.chi))
    return said + quotient_note(c)


def derived_note(c: Case) -> str:
    rank = ""
    if c.k3_reads and c.n_gen == OBSERVED_GENERATIONS:
        rank = (", the rank of the diagonal stabiliser &Gamma; = "
                "(&#8484;/2)<sup>3</sup>")
    head = ("Derived: " if c.k3_reads else "In force, not derived here: ")
    return geo(
        "<strong>What is derived, and what is not.</strong> " + head
        + "{n_gen_route}") + rank + (
        ". &#967;<sub>eff</sub>/48 = %g restates it%s. Not derived: the "
        "chirality of any generation (OPEN, D-011). "
        % (c.quotient, " through the K3 reading (D-015)" if c.k3_reads else "")
    ) + geo("&#967;<sub>eff</sub> is not the Euler characteristic: {chi_y7}.")


# -------------------------------------------------------------------- Q.12
def relations_title(c: Case) -> str:
    kind = "Relations of this Seed" if c.six_b3_holds else "Off-Path Relations"
    return "Q.12 %s: &#967;<sub>eff</sub> = 6b₃ and b₃/8" % kind


def relations_lead(c: Case) -> str:
    if c.six_b3_holds:
        return ("The two relations below were once offered as a consistency "
                "check. Both hold on this seed (b3_seed = seed_24), which "
                "Joyce's construction from &Gamma; does not reach. The "
                "relation between &#967;<sub>eff</sub> and b<sub>3</sub> is:")
    return geo(
        "OFF-PATH (b3_seed = seed_24): the two relations below were once "
        "offered as a consistency check. Both hold only at {off_path_seed}, "
        "which Joyce's construction from &Gamma; does not reach. On "
        "{manifold}, {betti_pair}, ") + (
        "and 6b<sub>3</sub> = %d is not &#967;<sub>eff</sub> = %d:"
        % (6 * c.b3, c.chi))


def spinor_lead(c: Case) -> str:
    if c.b3_over_8_holds:
        return "And the generation route by spinor saturation, b₃/8:"
    return ("And the retired generation route via spinor saturation, OFF-PATH "
            "(n_gen_source = b3_over_dim_O):")


def relations_note(c: Case) -> str:
    kind = ("a property of this seed's input" if c.six_b3_holds
            else "a property of the retired seed")
    return ("The agreement at b₃ = 24 is %s, not a consistency check: 8 "
            "divides no reachable b₃ (every reachable b₃ is odd), so b₃/8 "
            "yields an integer nowhere on Joyce's family. Both relations are "
            "kept, labelled; the adopted count is n<sub>gen</sub> = "
            "b<sub>2</sub>/4." % kind)


# -------------------------------------------------------------------- Q.13
def summary_lead(c: Case) -> str:
    return ("The Atiyah-Singer index theorem is the standard tool for counting "
            "chiral zero modes. On the %s its status is:" % path_name(c))


def summary_bullets(c: Case) -> List[str]:
    reading = (
        "chi_eff / 48 = n is the K3 reading (chi_eff = 2 x sum chi(K3) = 48 n, "
        "D-015), not an index theorem on the internal space" if c.k3_reads else
        "chi_eff = 48 n_gen is a definition on this path, not an index theorem "
        "on the internal space")
    return [
        "The index ind(D) = n+ - n- counts chiral fermion zero modes",
        "The index is topological - protected against smooth deformations",
        "On a smooth closed 7-manifold it is 0 for every bundle",
        reading,
        geo("Generations: {n_gen_route}; ", "plain")
        + "chi_eff / 48 = %g restates it rather than deriving it (the earlier "
          "TCS #187 attribution was false and is retired)" % c.quotient,
        "%s. A four-dimensional chiral spectrum needs codimension-7 "
        "singularities" % chirality(),
    ]


def summary_note(c: Case) -> str:
    origin = ("the singular involutions of the internal space" if c.k3_reads
              else "the ratio of the seed in force")
    return ("The generation count on the %s comes from %s, not from an index "
            "computation. Turning the index theorem into a derivation needs a "
            "chiral sector, which is open." % (path_name(c), origin))
