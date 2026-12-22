"""What the paper says about the 4D action, written from the ladder's 4D step.

`path_status.json` copies each term's coefficient status from the ladder report; these
functions read the same terms when the text is built, so text and status record
cannot disagree, whichever `action_matter_sector` and `action_vacuum_sector` are in force.
A term this module does not know is an error, not an omission.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, NamedTuple, Tuple

from metaphysica.actions.model import INPUT, Term
from metaphysica.simulations.PM.gauge import master_ladder as L
from metaphysica.simulations.PM.gauge import master_ladder_declared as D
from metaphysica.simulations.PM.gauge import master_ladder_render as R
from metaphysica.simulations.PM.gauge import master_ladder_steps as S


class Sector(NamedTuple):
    """One summand of the 4D action as prose names it."""

    key: str     # stress-energy label, and the key of the term table
    plain: str   # plain-text summand
    eml: str     # name in the operator tree
    latex: str   # stress-energy label in latex
    name: str    # what the sector is


GRAVITY = Sector("R", "(M_Pl^2/2) R", "", "", "Einstein-Hilbert term")
COSMOLOGICAL = Sector("Lambda", "-V_0", "neg_V_0", "", "constant vacuum energy V_0")
SECTORS: Tuple[Tuple[Tuple[str, ...], Sector], ...] = (
    (("R",), GRAVITY),
    (("psi_kin",), Sector("Pneuma", "L_Pneuma", "L_Pneuma", r"\Psi",
                          "kinetic term of the projected Pneuma spinor")),
    (("ym_", "kin_", "higgs_", "yuk_", "L_SM"),
     Sector("SM", "L_SM", "L_SM", r"\mathrm{SM}", "Standard Model Lagrangian")),
    (("L_nu_mass",), Sector("nuMass", "L_nu_mass", "L_nu_mass",
                            r"\nu\,\mathrm{mass}", "neutrino mass term")),
    (("L_portal",), Sector("portal", "L_portal", "L_portal", r"\mathrm{portal}",
                           "portal coupling to the hidden faces")),
    (("L_DM",), Sector("DM", "L_DM", "L_DM", r"\mathrm{DM}", "dark matter Lagrangian")),
    (("sigma_",), Sector("sigma", "L_sigma", "L_sigma", r"\sigma",
                         "canonical volume modulus sigma with its mass term")),
    (("chi_",), Sector("chi", "L_chi", "L_chi", r"\chi",
                       "scalar chi with its exponential potential")),
    (("lambda_const",), COSMOLOGICAL),
)


def _sector_of(term: Term) -> Sector:
    for prefixes, sector in SECTORS:
        for p in prefixes:
            if term.id == p or (p.endswith("_") and term.id.startswith(p)):
                return sector
    raise KeyError("the 4D term %s has no sector in master_ladder_prose" % term.id)


def sectors() -> Dict[Sector, List[Term]]:
    """The 4D action's terms grouped by sector, in the order the action writes them."""
    out: Dict[Sector, List[Term]] = {}
    for term in R.step_actions()["4D"].terms:
        out.setdefault(_sector_of(term), []).append(term)
    return out


def standing(terms: List[Term]) -> str:
    """How a sector got into the action, from its terms' coefficient sources."""
    if any(t.open for t in terms):
        return "OPEN (named, not defined)"
    if any(t.origin == "declared_sector" for t in terms):
        return "declared input, not derived"
    if any(t.coefficient.source == INPUT for t in terms):
        return "input"
    return "declared; its relation to the step above is assumed, not derived"


def matter() -> Dict[Sector, List[Term]]:
    """The sectors that source gravity: all but the Ricci term and a constant."""
    return {s: t for s, t in sectors().items() if s not in (GRAVITY, COSMOLOGICAL)}


def action_plain() -> str:
    return " + ".join(s.plain for s in sectors()).replace("+ -", "- ")


def action_eml() -> str:
    """Operator tree of the integrand; the Ricci summand carries its own coefficient."""
    ricci = ("ops.mul(ops.div(ops.pow(eml_vec('M_Pl'), eml_scalar(2.0)), "
             "eml_scalar(2.0)), eml_vec('R_4D'))")
    parts = [ricci if s == GRAVITY else "eml_vec('%s')" % s.eml for s in sectors()]
    tree = parts[-1]
    for part in reversed(parts[:-1]):
        tree = "ops.add(%s, %s)" % (part, tree)
    return "ops.mul(eml_vec('sqrt_neg_g'), %s)" % tree


def sector_sentences() -> str:
    """One clause per sector beyond gravity: what it is and how it got there."""
    return "; ".join("%s (%s) is %s" % (s.plain, s.name, standing(t))
                     for s, t in sectors().items() if s != GRAVITY) + "."


def declared_parameters() -> List[str]:
    """Parameters the declared sectors bring in; empty when nothing is declared."""
    choices = L.sector_choices()
    return [] if choices == (D.NONE, D.NONE) else D.summary(*choices)["parameters"]


def parameter_sentence() -> str:
    n = len(declared_parameters())
    if not n:
        return "No 4D matter or vacuum sector is declared; the terms marked OPEN are undefined."
    return "The declared sectors bring in %d parameters that the geometry does not fix." % n


def gauge_origin() -> str:
    """Where the Standard Model gauge terms come from on this path."""
    return standing(next(t for s, t in sectors().items() if s.key == "SM"))


def gauge_sentence() -> str:
    return ("The gauge group SU(3)_C x SU(2)_L x U(1)_Y is %s: the smooth Y7 gives "
            "U(1)^b2, and a geometric source of SU(3) and SU(2) is OPEN (D-011)."
            % gauge_origin())


def planck_sentence() -> str:
    return ("%s is assumed, not derived; the ladder checks only that the mass "
            "dimensions match." % S.RUNG_RELATIONS["M_Pl_2"])


def eom_latex() -> str:
    """Metric variation of S_4: one stress-energy tensor per matter sector."""
    lhs = r"G_{\mu\nu}"
    if COSMOLOGICAL in sectors():
        lhs += r" + \frac{V_0}{M_{Pl}^2} g_{\mu\nu}"
    rhs = " + ".join(r"T_{\mu\nu}^{%s}" % s.latex for s in matter())
    return (r"\frac{\delta S}{\delta g^{\mu\nu}} = 0 \implies %s = "
            r"\frac{1}{M_{Pl}^2}\left(%s\right)" % (lhs, rhs))


def eom_plain() -> str:
    lhs = "G_{mu nu}"
    if COSMOLOGICAL in sectors():
        lhs += " + (V_0 / M_Pl^2) g_{mu nu}"
    return "%s = (1 / M_Pl^2) (%s)" % (lhs, stress_sum())


def stress_sum() -> str:
    return " + ".join("T^%s_{mu nu}" % s.key for s in matter())


def eom_eml() -> str:
    names = ["eml_vec('T_%s')" % s.key for s in matter()]
    tree = names[-1]
    for name in reversed(names[:-1]):
        tree = "ops.add(%s, %s)" % (name, tree)
    return "ops.mul(ops.inv(ops.pow(eml_vec('M_Pl'), eml_scalar(2.0))), %s)" % tree


def undefined_sources() -> str:
    """Names the stress tensors that cannot be computed because their term is OPEN."""
    names = [s.plain for s, t in matter().items() if any(x.open for x in t)]
    if not names:
        return "Every source term is defined."
    listed = names[0] if len(names) == 1 else (
        ", ".join(names[:-1]) + " and " + names[-1])
    return ("%s %s OPEN, so the stress-energy named after %s cannot be computed yet."
            % (listed, *(("is", "it") if len(names) == 1 else ("are", "them"))))


def vacuum_sentence() -> str:
    """What plays the cosmological constant on this path."""
    present = {s.key for s in sectors()}
    if "chi" in present:
        return ("No cosmological constant is written: the potential V_0 "
                "exp(-lambda_chi chi / M_Pl) of chi, declared input, takes its place.")
    if "Lambda" in present:
        return "The cosmological constant is V_0 / M_Pl^2, with V_0 declared input."
    return "The action contains no cosmological constant and no scalar potential."


def term_table() -> Dict[str, Dict[str, Any]]:
    """The formula's term list: one row per sector of the action in force."""
    rows: Dict[str, Dict[str, Any]] = {}
    for s, terms in sectors().items():
        label = r"\frac{M_{Pl}^2}{2} R" if s == GRAVITY else (
            "V_0" if s == COSMOLOGICAL else r"\mathcal{L}_{%s}" % s.latex)
        name = s.name[0].upper() + s.name[1:]
        rows[label] = {"description": "%s: %s" % (name, standing(terms))}
    return rows


def stress_table() -> Dict[str, Dict[str, Any]]:
    return {r"T_{\mu\nu}^{%s}" % s.latex:
            {"description": "Stress-energy of the %s: %s" % (s.name, standing(t))}
            for s, t in matter().items()}


def html(text: str) -> str:
    """The same sentence with sub- and superscripts marked up for a section."""
    text = re.sub(r"_(?:\{([^}]*)\}|(\w+))",
                  lambda m: "<sub>%s</sub>" % (m.group(1) or m.group(2)), text)
    return re.sub(r"\^(\w+?)(?=<|\b)", r"<sup>\1</sup>", text)
