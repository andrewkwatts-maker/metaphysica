"""The PM chain 26D (24,2) -> 13D (12,1) -> 4D (3,1) as engine actions.

Step builders for `master_ladder`. Terms follow `master_action_audit.md` section 3;
every undefined term is OPEN with its audit reference, never filled in here.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction as Fr
from typing import Dict, Tuple

from metaphysica.actions.model import (
    DECLARED, HOLOMORPHIC, INPUT, OPEN, Action, Coefficient, Field, Term,
)
from metaphysica.actions.spinors import dirac_dim, weyl_dim
from metaphysica.simulations.PM.gauge import master_ladder_declared as D

P_MASTER = "metaphysica.simulations.PM.gauge.master_action"
P_LADDER = "metaphysica.simulations.PM.gauge.master_ladder"
AUDIT = "master_action_audit.md"

# term key "<action id>:<term id>" -> (audit reference, owner items blocking it)
OPEN_TERMS: Dict[str, Tuple[str, Tuple[int, ...]]] = {
    "A26:psi_mass": (AUDIT + " s4 (m Psi-bar Psi: no value and no coefficient source)", (2,)),
    "A26:psi_quartic": (AUDIT + " s4 (lambda (Psi-bar Psi)^2: no value; 0.408 unproven)", (2, 3)),
    "A26:ym": (AUDIT + " s4 (-(1/4g^2) Tr F^2: g map and E8xE8 vs SM unreconciled)", (1, 8)),
    "A26:kT": (AUDIT + " s4 (-K|dT|^2: no value)", (1,)),
    "A26:V": (AUDIT + " s4 (V(T,phi): off-path calibration, moduli OPEN)", (1,)),
    "A26:xi_R_phi2": (AUDIT + " s4 (xi R phi^2: phi dimension 12 vs g_s = e^phi)", (1, 8)),
    "A26:L_bridge": (AUDIT + " s4 (sum_12 L_bridge: rho_breath, OR^i undefined)", (1,)),
    "A26:L_C": (AUDIT + " s4 (L_C: no definition)", (1,)),
    "A13:V_face": (AUDIT + " s4 (V_face: no definition)", (1,)),
    "A4:L_SM": (AUDIT + " s2 F and J (SU(3)/SU(2) sources OPEN, D-011)", ()),
    "A4:L_portal": (AUDIT + " s2 F (named, not defined)", ()),
    "A4:L_DM": (AUDIT + " s2 F (named, not defined)", ()),
    "A4:L_nu_mass": ("MASTER_ACTION_2026-12-23.md s1 (Majorana or Dirac is undecided)", ()),
    # not a term: what still blocks gauge checks above 4D once the SM is declared input
    "A4:gauge_source": (AUDIT + " s2 F and J (SU(3)/SU(2) sources OPEN, D-011; the 4D "
                        "gauge terms are declared input)", ()),
}
UNDEFINED_SYMBOLS: Dict[str, str] = {
    "rho_breath": AUDIT + " s4 (L_bridge row)",
    "OR^i": AUDIT + " s4 (L_bridge row)",
    "V_bridge": AUDIT + " s4 (statements C, D; double counts L_bridge)",
    "V_face": AUDIT + " s4 (statements C, D, F)",
    "V_tor": AUDIT + " s4 (statement D)",
}

# child coefficient -> the relation between rungs it rests on; assumed, never derived
RUNG_RELATIONS: Dict[str, str] = {
    "M13_11": "M_13^11 = M_*^24 Vol_13",
    "M_Pl_2": "M_Pl^2 = M_13^11 Vol_7 Vol_2",
}


# "<action id>:<term id>" -> display form of the summand (the term carries the sign).
TERM_LATEX: Dict[str, str] = {
    "A26:R": r"\frac{M_*^{24}}{2}R",
    "A26:psi_kin": r"\bar\Psi_P\, i\Gamma^M D_M \Psi_P",
    "A26:psi_mass": r"m\,\bar\Psi_P \Psi_P",
    "A26:psi_quartic": r"\lambda\,(\bar\Psi_P \Psi_P)^2",
    "A26:ym": r"\frac{1}{4g^2}\mathrm{Tr}\,F_{MN}F^{MN}",
    "A26:kT": r"K_{T\bar T}\,|\partial T|^2",
    "A26:V": r"V(T,\phi)",
    "A26:xi_R_phi2": r"\xi R\,\phi^2",
    "A26:L_bridge": r"\sum_{i=1}^{12}\mathcal{L}^{i}_{\mathrm{bridge}}",
    "A26:L_C": r"\mathcal{L}_{C}",
    "A13:R": r"\frac{M_{13}^{11}}{2}R_{13}",
    "A13:psi_kin": r"\bar\Psi_P\, i\gamma^m D_m \Psi_P",
    "A13:V_face": r"V_{\mathrm{face}}^{(f)}",
    "A4:R": r"\frac{M_{\mathrm{Pl}}^{2}}{2}R",
    "A4:psi_kin": r"\bar\Psi_P\, i\gamma^\mu D_\mu \Psi_P",
    "A4:L_SM": r"\mathcal{L}_{\mathrm{SM}}",
    "A4:L_portal": r"\mathcal{L}_{\mathrm{portal}}",
    "A4:L_DM": r"\mathcal{L}_{\mathrm{DM}}",
    "A4:L_nu_mass": r"\mathcal{L}_{\nu\,\mathrm{mass}}",
}


def _term(aid, tid, sym, dim, source, provider, factors=(), sign=1, derivs=0):
    coef = Coefficient(sym, Fr(dim), source, provider)
    return Term(tid, coef, tuple(factors), derivs, sign, source == OPEN,
                TERM_LATEX["%s:%s" % (aid, tid)])


def _open(aid, tid, dim, factors=(), sign=1):
    return _term(aid, tid, "c_" + tid, dim, OPEN, None, factors, sign)


def _gravity(aid, sym, dim, source, provider):
    return _term(aid, "R", sym, dim, source, provider, ("R",))


def _kinetic(aid, source, provider):
    return _term(aid, "psi_kin", "c_kin_" + aid, 0, source, provider, ("Psi", "Psi", "d"))


def _spinor(components, dim, chirality=None):
    return Field("Psi", "spinor", components, Fr(dim - 1, 2), chirality)


HOLOMORPHIC_KINETIC_LATEX = (
    r"\tfrac{1}{2}\left(\Psi_P^{T} C\,\Gamma^M D_M \Psi_P + \mathrm{h.c.}\right)")
BULK_SPINORS = ("weyl_holomorphic", "weyl", "dirac")


def _bulk_kinetic(spinor: str) -> Term:
    term = _kinetic("A26", INPUT, P_MASTER)
    if spinor != "weyl_holomorphic":
        return term
    return replace(term, bilinear=HOLOMORPHIC, latex=HOLOMORPHIC_KINETIC_LATEX)


def action_26(spinor: str, exponent: int, convention: str) -> Action:
    """Audit section 3 canonical statement, one term per summand."""
    if spinor not in BULK_SPINORS:
        raise ValueError("bulk spinor %r; use one of %s" % (spinor, BULK_SPINORS))
    weyl = spinor != "dirac"
    psi = _spinor(weyl_dim(26) if weyl else dirac_dim(26), 26, "weyl" if weyl else None)
    fields = (Field("G", "metric", 1, Fr(0)), psi, Field("A", "form:1", 1, Fr(1)),
              Field("T", "scalar", 1, Fr(0)), Field("phi", "scalar", 1, Fr(12)))
    a = "A26"
    terms = [
        _gravity(a, "M_star_24", exponent, INPUT, P_MASTER),
        _bulk_kinetic(spinor),
        _open(a, "ym", 22, ("d", "A", "d", "A"), -1),
        _open(a, "kT", 24, ("d", "T", "d", "T"), -1),
        _open(a, "V", 26, (), -1),
        _open(a, "xi_R_phi2", 0, ("R", "phi", "phi")),
        _open(a, "L_bridge", 26),
        _open(a, "L_C", 26),
    ]
    if not weyl:  # mass and quartic are only carried for Dirac
        terms[2:2] = [_open(a, "psi_mass", 1, ("Psi", "Psi"), -1),
                      _open(a, "psi_quartic", -24, ("Psi",) * 4)]
    return Action(a, 26, (24, 2), fields, tuple(terms), convention)


def _simple(aid, dim, sig, comps, grav_sym, grav_dim, extra, convention, extra_fields=()):
    fields = (Field("G", "metric", 1, Fr(0)), _spinor(comps, dim)) + extra_fields
    terms = (_gravity(aid, grav_sym, grav_dim, DECLARED, P_LADDER),
             _kinetic(aid, DECLARED, P_LADDER)) + extra
    return Action(aid, dim, sig, fields, terms, convention)


def action_13(convention: str) -> Action:
    return _simple("A13", 13, (12, 1), dirac_dim(13), "M13_11", 11,
                   (_open("A13", "V_face", 13),), convention)


def action_4(convention: str, matter: str, vacuum: str) -> Action:
    """The 4D step under the `action_matter_sector` and `action_vacuum_sector` options."""
    matter_fields, matter_terms = D.matter(matter, convention)
    vacuum_fields, vacuum_terms = D.vacuum(vacuum, convention)
    names = ("L_SM", "L_portal", "L_DM") if matter == D.NONE else ("L_nu_mass",)
    extra = matter_terms + tuple(_open("A4", n, 4) for n in names) + vacuum_terms
    return _simple("A4", 4, (3, 1), dirac_dim(4), "M_Pl_2", 2, extra, convention,
                   matter_fields + vacuum_fields)
