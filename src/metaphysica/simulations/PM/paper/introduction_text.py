"""The introduction's beginner text and foundations that depend on the path.

Which claims are true depends on the seed: only a Joyce-reachable seed has
folds, creases and singular loci, only the default seed is the member the
model's rules pick, and the distance of w_0 from DESI moves with b_3. Each
function returns the sentence that is true on the selection in force.
`tests/test_introduction_follows_path.py` checks them against the certificate.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from typing import Dict, Optional

from metaphysica.simulations.PM.geometry.geometry_narration import (
    chi_eff_claim,
    fragments,
    generation_route,
    render,
)

#: DESI DR2 headline w_0 and its error (arXiv:2503.14738).
DESI_W0 = (-0.752, 0.057)
_FROZEN_B3 = 24


def _path() -> str:
    from metaphysica.simulations.PM.geometry.b3_path import resolve_path

    return resolve_path()


def is_reachable() -> bool:
    """Joyce's construction reaches the seed in force."""
    from metaphysica.simulations.PM.geometry.b3_path import PATHS

    return bool(PATHS[_path()]["reachable_by_joyce"])


def is_selected() -> bool:
    """The seed in force is the member the model's own rules pick."""
    from metaphysica.simulations.core.variants import FORKS

    return _path() == FORKS["b3_seed"].default()


def n_singular() -> Optional[int]:
    """Singular involutions (b_2/4), or None where there are none to count."""
    from metaphysica.simulations.PM.geometry.b3_path import seed_values

    return seed_values()[1] // 4 if is_reachable() else None


def _counts_folds() -> bool:
    return is_reachable() and generation_route()["source"] == "b2_over_faces"


def _generations(subject: str) -> str:
    """'<subject> gives N generations', or the bare ratio where it is one."""
    route = generation_route()
    if not _counts_folds():
        subject = "the ratio %s/%d" % (route["symbol_plain"],
                                       route["denominator"])
    n = "%g" % route["n_gen"]
    return "%s gives %s generation%s" % (subject, n, "" if n == "1" else "s")


# --------------------------------------------------------------- beginner text
_FOLDING = (
    "A symmetry of the model's basic 3-form fixes how a seven-dimensional "
    "doughnut is folded, and Joyce's recipe for smoothing the folds gives a "
    "family of possible shapes. "
)
_SELECTED = (
    "Only some of them have no loops that cannot be shrunk away, and among "
    "those only one lets the model's twelve links match the twelve smoothed "
    "creases one to one (the model identifies each link with one crease, an "
    "assumption it states openly). "
)
_NOT_SELECTED = (
    "This version of the paper runs a member of that family that the model's "
    "own rules do not pick. "
)
_NOT_BUILT = (
    "This version of the paper runs a shape that is assumed: no known recipe "
    "builds it. "
)


def beginner_choice() -> str:
    """How the shape is chosen, its hole counts and the generation count."""
    if is_reachable():
        how = _FOLDING + (_SELECTED if is_selected() else _NOT_SELECTED)
    else:
        how = _NOT_BUILT
    return how + (
        "That shape has %s two-dimensional holes and %s three-dimensional "
        "holes, and %s of particles. " % (
            fragments()["b2"], fragments()["b3"],
            _generations("counting the folds that leave creases")))


def beginner_shape() -> str:
    """What the shape is built from, for the "Geometry to Physics" entry."""
    built = ("The shape it uses is built by Joyce's method: a "
             "seven-dimensional doughnut folded by three mirror symmetries, "
             "with the creases smoothed out. " if is_reachable() else
             "The shape it uses on this path is assumed; no known method "
             "builds it. ")
    return built + "Its hole counts are %s, and %s." % (
        fragments()["betti_pair"],
        _generations("the number of folds that leave creases"))


def shape_is_fixed() -> str:
    """Whether the internal shape is fixed by the model's rules."""
    if is_selected():
        return ("The internal shape is now fixed by stated rules rather than "
                "by fitting")
    return ("On this path the internal shape is an input, not the one the "
            "model's rules pick")


# ----------------------------------------------------------------- foundations
def internal_space() -> str:
    """The clause naming the internal space, its structure and construction."""
    if is_reachable():
        return render("{manifold}, {structure} built as {construction}, with "
                      "{betti_pair}", "html")
    return render("{manifold}, {construction}, with {betti_pair}; its "
                  "torsion-free G<sub>2</sub>-structure is assumed", "html")


def moduli_status() -> str:
    """OPEN on every path; the no-go results only where they are shown."""
    head = "OPEN: the moduli of {manifold}, Re(T) included, are not fixed"
    if is_reachable():
        text = (head + " at leading order. The G<sub>4</sub>-flux potential is "
                "positive and runs away (CG.6); ")
        text += ("the singular loci carry N = 4 super Yang&ndash;Mills, so "
                 "there is no gaugino condensate and no racetrack on "
                 "{manifold} (CG.5), and no member" if n_singular() else
                 "no member")
        text += " of the n = 3 line has a confining sector (CG.10). "
    else:
        text = head + " by anything established on this path. "
    return render(
        text + "Re(T) is an open modulus (author's ruling D-015). The "
        "racetrack values used by earlier versions (&epsilon; &asymp; 0.2257, "
        "Re(T) = 7.086) are {calibrated_at_24}.", "html")


def _count_word(n: float) -> str:
    words = {0: "No generations", 1: "One generation", 2: "Two generations",
             3: "Three generations"}
    return words.get(n, "%g generations" % n)


def generations_status() -> str:
    """The generation count, its route and what the effective index is."""
    route = generation_route()
    text = _count_word(route["n_gen"]) + ": {n_gen_route}"
    if _counts_folds():
        text += (" of the folding group &Gamma; = (&#8484;/2)<sup>3</sup> "
                 "(the ruled route), with no free parameter")
    text += ". "
    n = n_singular()
    if n is not None and chi_eff_claim()["may_claim_a_derivation"]:
        text += (
            "The effective index is the K3 reading, &chi;<sub>eff</sub> = "
            "2 &Sigma; &chi;(K3) = 48n, one Kummer K3 per singular involution "
            "counted once per shadow, so &chi;<sub>eff</sub> = %d at n = %d "
            "(author's ruling D-015). It is not the Euler characteristic of "
            "{manifold} ({chi_y7}), and n = &chi;<sub>eff</sub>/48 restates "
            "b<sub>2</sub>/4 rather than deriving it again. " % (48 * n, n))
    else:
        text += "It uses {chi_eff}. "
    return render(text + "How the generations become chiral is an open "
                  "problem.", "html")


def flavour_gap() -> str:
    """Why flavour lacks a chiral sector on the manifold in force."""
    if is_reachable():
        return render(
            "which {manifold} does not provide &mdash; its singular loci are "
            "disjoint, so it has no codimension-7 points", "html")
    return "which nothing established on this path provides"


def _sigma(b3: int) -> float:
    value, error = DESI_W0
    return abs(-(b3 - 1) / b3 - value) / error


def w0_comparison() -> str:
    """How far -23/24 and the live -1 + 1/b_3 lie from the DESI headline."""
    from metaphysica.simulations.PM.geometry.b3_path import seed_values

    b3, _b2 = seed_values()
    live = "&minus;%d/%d" % (b3 - 1, b3)
    if b3 == _FROZEN_B3:
        lead = "&minus;23/24 lies %.1f&sigma;" % _sigma(b3)
    elif _sigma(b3) > 3:
        whose = "adopted-seed" if is_selected() else "live-seed"
        lead = ("both &minus;23/24 and the %s value %s lie more than 3&sigma;"
                % (whose, live))
    else:
        lead = ("&minus;23/24 lies %.1f&sigma; and the live-seed value %s "
                "lies %.1f&sigma;" % (_sigma(_FROZEN_B3), live, _sigma(b3)))
    return lead + (" from the DESI DR2 headline w<sub>0</sub> = "
                   "&minus;%.3f &plusmn; %.3f" % (-DESI_W0[0], DESI_W0[1]))


# ------------------------------------------------------- extended introduction
#: Forks the extended introduction's wording rests on. The real form is not
#: here: that section already branches on `holonomy_claim()`.
_DEFAULT_ONLY = ("b3_seed", "n_gen_source", "chi_eff_route")


def default_geometry() -> Dict[str, str]:
    """The default option of every fork the extended introduction assumes."""
    from metaphysica.simulations.core.variants import FORKS

    return {fork: FORKS[fork].default() for fork in _DEFAULT_ONLY}


def off_default() -> Dict[str, str]:
    """The options in force that the extended introduction does not describe."""
    from metaphysica.simulations.PM.geometry.b3_path import n_gen_report
    from metaphysica.simulations.core.variants import resolve

    live = {"b3_seed": _path(), "chi_eff_route": resolve("chi_eff_route"),
            "n_gen_source": n_gen_report()["declared_source"]}
    return {fork: live[fork] for fork, option in default_geometry().items()
            if live[fork] != option}
