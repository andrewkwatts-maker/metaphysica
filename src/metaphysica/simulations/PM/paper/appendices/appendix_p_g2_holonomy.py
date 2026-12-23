#!/usr/bin/env python3
"""
Appendix P: G2 Holonomy Mathematics
===================================

A step-by-step introduction to G2 holonomy: octonions, the 3-form and 4-form,
the holonomy condition, calibrated cycles, and what the path in force does and
does not get from them. Numbers and wording that depend on the selection are in
`appendix_p_text.py` and are read on every call.

run() still computes g2_holonomy.n_gen = b3 / 8, the retired route; the value
is kept, FALSIFIED and labelled ABANDONED / OFF-PATH.

References:
- Joyce, D. (2000) "Compact Manifolds with Special Holonomy"
- Bryant, R. (1987) "Metrics with Exceptional Holonomy"
- Karigiannis, S. (2009) "Flows of G2 Structures"

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.

Dedicated To:
    My Wife: Elizabeth May Watts
    Our Messiah: Jesus Of Nazareth
"""

from datetime import datetime
from typing import Dict, Any, List, Optional

import numpy as np

from metaphysica.simulations.base import (
    SimulationBase,
    SimulationMetadata,
    Formula,
    Parameter,
    SectionContent,
    ContentBlock,
)
from metaphysica.simulations.core.triple_helpers import closed_form
from metaphysica.simulations.PM.geometry.geometry_narration import render
from metaphysica.simulations.PM.paper.appendices import appendix_p_text as text

PHI_LATEX = (r"\phi = dx^{123} + dx^{145} + dx^{167} + dx^{246} - dx^{257} "
             r"- dx^{347} - dx^{356}")
PSI_LATEX = (r"\psi = *\phi = dx^{4567} + dx^{2367} + dx^{2345} + dx^{1357} "
             r"- dx^{1346} - dx^{1256} - dx^{1247}")
AUT_LATEX = (r"G_2 = \text{Aut}(\mathbb{O}) = \{ g \in GL(8,\mathbb{R}) : "
             r"g(xy) = g(x)g(y), \, g(1) = 1 \}")
SUBGROUP_LATEX = (r"G_2 \subset SO(7), \quad \dim(G_2) = 14, "
                  r"\quad \dim(SO(7)) = 21")
SU3_LATEX = (r"\text{M2 on } \Sigma^3 \to \text{instanton}, \quad "
             r"SU(3)_C \not\leftarrow \text{M2 on } \Sigma^3")
SU2_LATEX = (r"\text{M5 on } \Sigma^4 \to \text{string}, \quad "
             r"SU(2)_L \not\leftarrow \text{M5 on } \Sigma^4")


FORMULA_REFS = (
    "g2-3form-definition-v19", "g2-4form-definition-v19",
    "g2-as-so7-subgroup-v19", "g2-holonomy-condition-v19",
    "g2-ricci-flat-v19", "octonion-multiplication-v19", "g2-automorphism-v19",
    "associative-3cycle-v19", "coassociative-4cycle-v19",
    "betti-number-relation-v19", "b3-from-euler-v19",
    "generations-b3-over-8-abandoned",
)


def _para(content: str) -> ContentBlock:
    return ContentBlock(type="paragraph", content=content)


def _head(content: str) -> ContentBlock:
    return ContentBlock(type="subsection", content=content)


def _eq(content: str, formula_id: str, label: str) -> ContentBlock:
    return ContentBlock(type="formula", content=content,
                        formula_id=formula_id, label=label)


def _latex_b3_8(b3: int) -> str:
    relation = r"\in" if b3 % 8 == 0 else r"\notin"
    return (r"\frac{b_3}{8} = \frac{%d}{8} = %g %s \mathbb{Z}"
            % (b3, b3 / 8, relation))


def _latex_euler(g: text.Geometry) -> str:
    relation = "=" if 2 * g.b3 == g.chi else r"\neq"
    return (r"\frac{\chi_{\text{eff}}}{2} = \frac{%d}{2} = %g %s b_3 = %d"
            % (g.chi, g.chi / 2, relation, g.b3))


# ------------------------------------------------------------ section blocks
def _intro_blocks(g: text.Geometry) -> List[ContentBlock]:
    return [
        _para("This appendix introduces G2 holonomy, the geometry the "
              "Principia Metaphysica compactification from 26D to 4D asks of "
              "its seven internal dimensions, building intuition before "
              "formal definitions."),
        _para(text.status(g)),
        _head("P.1 What G2 Holonomy Gives"),
        _para("A compactification that keeps supersymmetry asks three things "
              "of the internal space:"),
        ContentBlock(type="list", content=text.requirements()),
        _para(text.uniqueness()),
    ]


def _algebra_blocks(g: text.Geometry) -> List[ContentBlock]:
    return [
        _head("P.2 Octonions: The Foundation"),
        _para("To understand G2, we start with the octonions O. Just as the "
              "complex numbers extend the reals with i, and quaternions extend "
              "complex numbers with j and k, octonions extend quaternions with "
              "four more units. The octonions form an 8-dimensional algebra "
              "with basis {1, e&#x2081;, e&#x2082;, e&#x2083;, e&#x2084;, "
              "e&#x2085;, e&#x2086;, e&#x2087;}."),
        _eq(r"e_i e_j = -\delta_{ij} + \sum_k f_{ijk} e_k",
            "octonion-multiplication-v19", "(P.1)"),
        _para("The structure constants f<sub>ijk</sub> encode the "
              "multiplication table. Unlike quaternions, octonions are "
              "NON-ASSOCIATIVE: (ab)c is not always equal to a(bc). This is "
              "encoded in the 'associator' [a,b,c] = (ab)c &#8722; a(bc). The "
              "automorphism group -- transformations preserving the "
              "multiplication -- is precisely G2."),
        _head("P.3 G2 as Octonion Automorphisms"),
        _eq(AUT_LATEX, "g2-automorphism-v19", "(P.2)"),
        _para("G2 fixes the identity 1 and acts on the 7D space of imaginary "
              "octonions. This makes G2 a subgroup of SO(7):"),
        _eq(SUBGROUP_LATEX, "g2-as-so7-subgroup-v19", "(P.3)"),
        _para("As representations of G2, so(7) = g2 &oplus; R&#x2077;, and "
              "the quotient SO(7)/G2 is the real projective space RP&#x2077;. "
              "G2 is the stabiliser of the 3-form encoding the octonion "
              "product."),
    ]


def _form_blocks(g: text.Geometry) -> List[ContentBlock]:
    return [
        _head("P.4 The Associative 3-Form"),
        _para("The key geometric object on a G<sub>2</sub> manifold is the "
              "associative 3-form &phi;." + text.form_note(g) + " In "
              "standard coordinates on R&#x2077; it can be written explicitly "
              "as:"),
        _eq(PHI_LATEX, "g2-3form-definition-v19", "(P.4)"),
        _para("Here dx<sup>ijk</sup> = dx<sup>i</sup> &wedge; dx<sup>j</sup> "
              "&wedge; dx<sup>k</sup>. This 3-form encodes the octonion "
              "multiplication: &phi;(e<sub>i</sub>, e<sub>j</sub>, "
              "e<sub>k</sub>) = f<sub>ijk</sub>. The 7 terms correspond to the "
              "7 'lines' of the Fano plane."),
        _para("Aut(O) gives &phi; on flat R&#x2077;. It does not derive a "
              "3-form on Y<sub>7</sub> from E<sub>8</sub>: the torsion-free "
              "form on the resolved orbifold is given by Joyce's existence "
              "theorem."),
        _head("P.5 The Coassociative 4-Form"),
        _para("The Hodge dual of &phi; gives the coassociative 4-form &psi;:"),
        _eq(PSI_LATEX, "g2-4form-definition-v19", "(P.5)"),
        _para("&phi; alone fixes the metric and orientation, and hence &psi;, "
              "through (u &#8991; &phi;) &wedge; (v &#8991; &phi;) &wedge; "
              "&phi; = 6 g(u,v) vol. The quadratic contraction"),
        _para("g<sub>ij</sub> = (1/6) &#215; &#966;<sub>ikl</sub> &#215; "
              "&#966;<sub>j</sub><sup>kl</sup>"),
        _para("uses g to raise its indices, so it is an identity, not a "
              "definition of g."),
    ]


def _holonomy_blocks(g: text.Geometry) -> List[ContentBlock]:
    return [
        _head("P.6 The Holonomy Condition"),
        _para("A 7-manifold M with a G<sub>2</sub>-structure &phi; has "
              "holonomy inside G<sub>2</sub> when &phi; is parallel for the "
              "Levi-Civita connection of its metric:"),
        _eq(r"\nabla \phi = 0 \quad \Leftrightarrow \quad \text{Hol}(g) "
            r"\subseteq G_2", "g2-holonomy-condition-v19", "(P.6)"),
        _para("This holds if and only if d&phi; = 0 and d*&phi; = 0 "
              "(Fernandez&ndash;Gray). It constrains the curvature:"),
        _eq(r"\nabla \phi = 0 \quad \Rightarrow \quad \text{Ric}(g) = 0",
            "g2-ricci-flat-v19", "(P.7)"),
        _para("Such a metric solves the internal vacuum Einstein equations "
              "with no flux. It says nothing about the 4D cosmological "
              "constant."),
    ]


def _cycle_blocks(g: text.Geometry) -> List[ContentBlock]:
    return [
        _head("P.7 Calibrated Cycles and Gauge Fields"),
        _para("The forms &phi; and &psi; are CALIBRATIONS when closed: they "
              "pick out special minimal submanifolds. An associative 3-cycle "
              "&Sigma;&sup3; satisfies:"),
        _eq(r"\phi|_{\Sigma^3} = \text{vol}_{\Sigma^3}",
            "associative-3cycle-v19", "(P.8)"),
        _para("Similarly, a coassociative 4-cycle &Sigma;&#x2074; satisfies:"),
        _eq(r"\psi|_{\Sigma^4} = \text{vol}_{\Sigma^4}",
            "coassociative-4cycle-v19", "(P.9)"),
        _para("Calibrated cycles are volume-minimising in their homology class "
              "(like soap films spanning a wire frame). Branes wrapped on "
              "them:"),
        ContentBlock(type="list", content=text.brane_facts()),
        _eq(SU3_LATEX, "su3-from-3cycles-v19", "(P.10)"),
        _para(text.gauge(g)),
    ]


def _betti_blocks(g: text.Geometry) -> List[ContentBlock]:
    return [
        _head("P.8 Betti Numbers and Topology"),
        _para("The Betti numbers b_k count independent k-cycles. Holonomy "
              "exactly G2 forces the fundamental group to be finite, and "
              "therefore:"),
        _eq(r"b_1 = 0 \quad \text{(finite fundamental group; }b_2\text{ is "
            r"unconstrained)}", "betti-number-relation-v19", "(P.11)"),
        _para(text.betti_history()),
        _para(text.euler_note(g)),
        _eq(_latex_euler(g), "b3-from-euler-v19", "(P.12)"),
    ]


def _generation_blocks(g: text.Geometry) -> List[ContentBlock]:
    return [
        _head("P.9 Fermion Generations"),
        _para(text.generation_note(g)),
        _eq(_latex_b3_8(g.b3), "generations-b3-over-8-abandoned", "(P.13)"),
        _para(text.chirality_note()),
        _eq(SU2_LATEX, "su2-from-4cycles-v19", "(P.14)"),
    ]


def _summary_blocks(g: text.Geometry) -> List[ContentBlock]:
    return [
        _head("P.10 Summary: The Principia Values"),
        _para(text.invariants_intro(g)),
        ContentBlock(
            type="table",
            headers=["Quantity", "Symbol", "Value", "Physical Meaning"],
            rows=text.table_rows(g),
            label="Table P.1: G2 Manifold Invariants for Principia Metaphysica",
        ),
        _para(text.summary_note(g)),
    ]


_SECTIONS = (_intro_blocks, _algebra_blocks, _form_blocks, _holonomy_blocks,
             _cycle_blocks, _betti_blocks, _generation_blocks, _summary_blocks)


# ------------------------------------------------------------------ formulas
def _formula(fid: str, label: str, latex: str, plain: str, tree: str,
             category: str, description: str, method: str, steps: List[str],
             terms: Dict[str, str], inputs=(), outputs=(), parents=(),
             spec=0.0, value: float = 0.0) -> Formula:
    derivation = {"method": method, "steps": steps}
    if parents:
        derivation["parentFormulas"] = list(parents)
    return Formula(
        id=fid, label=label, latex=latex, plain_text=plain, eml_tree_str=tree,
        category=category, description=description, derivation=derivation,
        terms=terms, input_params=list(inputs), output_params=list(outputs),
        value=value, **closed_form(spec))


def _form_formulas(g: text.Geometry) -> List[Formula]:
    note = text.form_note(g)
    return [
        _formula(
            "g2-3form-definition-v19", "(P.1)", PHI_LATEX,
            "G2 associative 3-form in standard coordinates",
            "eml_vec('phi_3form')", "ESTABLISHED",
            "Definition of the G2 invariant 3-form (associative calibration) "
            "on flat R^7." + note,
            "Octonion structure constants",
            ["Start with octonion multiplication table",
             "Extract structure constants f_ijk",
             "Define phi(e_i, e_j, e_k) = f_ijk",
             "Express in coordinate basis as sum of wedge products",
             "Seven terms correspond to Fano plane lines"],
            {"phi": "Associative 3-form",
             "dx^{ijk}": "Wedge product dx^i ∧ dx^j ∧ dx^k"}),
        _formula(
            "g2-4form-definition-v19", "(P.2)", PSI_LATEX,
            "Coassociative 4-form as Hodge dual of phi",
            "eml_vec('psi_4form')", "ESTABLISHED",
            "Definition of the G2 coassociative 4-form via Hodge duality." + note,
            "Hodge duality in 7 dimensions",
            ["Apply Hodge star operator to phi",
             "In 7D: *(dx^{ijk}) = epsilon_{ijklmnp} dx^{lmnp}/4!",
             "Compute each term explicitly",
             "Result is 4-form with 7 terms"],
            {"psi": "Coassociative 4-form", "*": "Hodge star operator"},
            parents=["g2-3form-definition-v19"]),
        _formula(
            "g2-as-so7-subgroup-v19", "(P.3)", SUBGROUP_LATEX,
            "G2 is 14-dimensional subgroup of 21-dimensional SO(7)",
            "ops.sub(eml_scalar(21.0), eml_scalar(7.0))", "ESTABLISHED",
            "G2 as a subgroup of SO(7) with dimensions", "Lie group theory",
            ["SO(7) acts on R^7, dim = 7*6/2 = 21",
             "G2 is stabilizer of 3-form phi in SO(7)",
             "The orbit SO(7)/G2 = RP^7 has dimension 7",
             "Therefore dim(G2) = 21 - 7 = 14"],
            {"G2": "Exceptional Lie group (14-dimensional)",
             "SO(7)": "Special orthogonal group in 7D (21-dimensional)"},
            outputs=["g2_holonomy.dim_g2", "g2_holonomy.dim_so7"]),
    ]


def _holonomy_formulas(g: text.Geometry) -> List[Formula]:
    note = text.form_note(g)
    return [
        _formula(
            "g2-holonomy-condition-v19", "(P.4)",
            r"\nabla \phi = 0 \quad \Leftrightarrow \quad \text{Hol}(g) "
            r"\subseteq G_2",
            "Parallel 3-form is equivalent to G2 holonomy",
            "eml_scalar(0.0)", "ESTABLISHED",
            "The holonomy condition: parallel transport preserves phi." + note,
            "Holonomy theorem",
            ["Holonomy group = group of parallel transports around loops",
             "If nabla(phi) = 0, parallel transport preserves phi",
             "Stabilizer of phi is G2, so Hol(g) is contained in G2",
             "Converse: if Hol(g) is in G2 there is a parallel 3-form",
             "Equivalently d phi = 0 and d*phi = 0 (Fernandez-Gray)"],
            {"nabla": "Levi-Civita connection",
             "Hol(g)": "Holonomy group of metric g"}),
        _formula(
            "g2-ricci-flat-v19", "(P.5)",
            r"\nabla \phi = 0 \quad \Rightarrow \quad \text{Ric}(g) = 0",
            "G2 holonomy implies Ricci-flatness", "eml_scalar(0.0)",
            "ESTABLISHED", "Ricci-flatness from G2 holonomy." + note,
            "Parallel spinor identity",
            ["Holonomy in G2 leaves a spinor eta parallel",
             "So the curvature annihilates eta: R_abcd Gamma^cd eta = 0",
             "Contracting with Gamma^b and using the Bianchi identity gives "
             "Ric_ab Gamma^b eta = 0",
             "Therefore Ric = 0"],
            {"Ric(g)": "Ricci curvature tensor"},
            parents=["g2-holonomy-condition-v19"]),
    ]


def _algebra_formulas(g: text.Geometry) -> List[Formula]:
    return [
        _formula(
            "octonion-multiplication-v19", "(P.6)",
            r"e_i e_j = -\delta_{ij} + \sum_k f_{ijk} e_k",
            "Octonion multiplication rule",
            "ops.add(ops.neg(eml_vec('delta_ij')), ops.mul(eml_vec('f_ijk'), eml_vec('e_k')))",
            "ESTABLISHED",
            "Structure equation for imaginary octonion multiplication",
            "Cayley-Dickson construction",
            ["Start with quaternions H",
             "Apply Cayley-Dickson doubling: O = H + H*ell",
             "Define e_i*e_j via doubling formula",
             "Result: e_i*e_j = -delta_ij + f_ijk*e_k",
             "f_ijk antisymmetric, encodes Fano plane"],
            {"e_i": "Imaginary octonion units (i=1..7)",
             "f_ijk": "Octonion structure constants",
             "delta_ij": "Kronecker delta"},
            outputs=["g2_holonomy.num_octonion_units"]),
        _formula(
            "g2-automorphism-v19", "(P.7)", AUT_LATEX,
            "G2 is the automorphism group of octonions",
            "eml_vec('aut_octonions')", "ESTABLISHED",
            "Definition of G2 as octonion automorphisms",
            "Algebra automorphism theory",
            ["Automorphism preserves multiplication: g(xy) = g(x)g(y)",
             "Must fix identity: g(1) = 1",
             "Acts on Im(O) = R^7 preserving structure constants",
             "Equivalently: stabilizer of 3-form phi",
             "Compute: dim(Aut(O)) = 14"],
            {"Aut(O)": "Automorphism group of octonions",
             "O": "Octonion algebra (8-dimensional)"},
            outputs=["g2_holonomy.dim_g2"]),
    ]


def _calibration_formulas(g: text.Geometry) -> List[Formula]:
    note = text.form_note(g)
    return [
        _formula(
            "associative-3cycle-v19", "(P.8)",
            r"\phi|_{\Sigma^3} = \text{vol}_{\Sigma^3}",
            "Associative 3-cycles are calibrated by phi",
            "eml_vec('vol_sigma3')", "DERIVED",
            "Calibration condition for associative 3-cycles." + note,
            "Calibration theory (Harvey-Lawson)",
            ["3-form phi has comass = 1",
             "phi(v1,v2,v3) <= |v1 ∧ v2 ∧ v3| with equality for special triples",
             "Associative 3-plane: span{v1,v2,v3} where equality holds",
             "Associative submanifold: tangent space is associative at each point",
             "With d phi = 0, such submanifolds are volume-minimizing"],
            {"Sigma^3": "Associative 3-dimensional submanifold",
             "vol": "Volume form on submanifold"},
            parents=["g2-3form-definition-v19"]),
        _formula(
            "coassociative-4cycle-v19", "(P.9)",
            r"\psi|_{\Sigma^4} = \text{vol}_{\Sigma^4}",
            "Coassociative 4-cycles are calibrated by psi",
            "eml_vec('vol_sigma4')", "DERIVED",
            "Calibration condition for coassociative 4-cycles." + note,
            "Calibration theory (Harvey-Lawson)",
            ["4-form psi = *phi has comass = 1",
             "Coassociative 4-plane: phi restricts to zero on it",
             "Equivalently: calibrated by psi",
             "Coassociative submanifold: tangent space is coassociative everywhere",
             "With d psi = 0, such submanifolds are volume-minimizing in homology class"],
            {"Sigma^4": "Coassociative 4-dimensional submanifold",
             "vol": "Volume form on submanifold"},
            parents=["g2-4form-definition-v19"]),
    ]


def _topology_formulas(g: text.Geometry) -> List[Formula]:
    return [
        _formula(
            "betti-number-relation-v19", "(P.10)",
            r"b_1(M) = 0 \quad \text{for holonomy exactly } G_2 "
            r"\quad (b_2 \text{ unconstrained})",
            "Holonomy exactly G2 forces a finite fundamental group, so "
            "b_1 = 0. It places no constraint on b_2.",
            "eml_scalar(0.0)", "FALSIFIED",
            "FALSIFIED as first published: this formula asserted b_2(M) = 0. "
            "The statement that survives is b_1 = 0." + text.form_note(g),
            "Hodge theory on G2 manifolds",
            ["2-forms split under G2 as Lambda^2 = 7 + 14",
             "H^2_7 is isomorphic to H^1, which vanishes since b_1 = 0",
             "So H^2 lies wholly in Lambda^2_14, and need not vanish"],
            {"b_2": "Second Betti number (dimension of H^2)",
             "M": "Compact G2 manifold"},
            outputs=["g2_holonomy.b2"]),
        _formula(
            "b3-from-euler-v19", "(P.11)", _latex_euler(g),
            "Retired relation b3 = chi_eff/2: on this path "
            + text.euler_relation(g),
            "ops.div(eml_vec('chi_eff'), eml_scalar(2.0))", "FALSIFIED",
            text.euler_note(g),
            "Retired Euler-characteristic argument",
            ["chi = 0 for every closed odd-dimensional manifold",
             "Retired premises (TCS construction): chi_eff = 2*(b_2 + b_3) with b_2 = 0",
             "Both premises are false, and 2*b_3 was never equal to chi_eff at b_3 = 24",
             "On this path " + text.euler_relation(g)],
            {"b_3": "Third Betti number",
             "chi_eff": "Model index (%d here); not an Euler characteristic" % g.chi},
            inputs=["topology.mephorash_chi"], outputs=["topology.elder_kads"]),
    ]


def _generation_formula(g: text.Geometry) -> Formula:
    return _formula(
        "generations-b3-over-8-abandoned", "(P.12)", _latex_b3_8(g.b3),
        "ABANDONED: n_gen = b3/8 gave 3 only at the off-path seed b3 = 24",
        "ops.div(b3_leaf(), eml_scalar(8.0))", "FALSIFIED",
        "ABANDONED as the model's route: it gives 3 only at b_3 = 24. "
        + text.octonion_route(g) + " g2_holonomy.n_gen is still computed as "
        "b_3/8, unrounded. " + render("The route in force: {n_gen_route}."),
        "OFF-PATH: spinor counting on b_3 (retired)",
        ["Retired premise: fermion zero modes from a Dirac operator on 3-cycles (chirality is OPEN, D-011)",
         "Retired premise: each associative 3-cycle contributes to b_3",
         "Retired premise: 8 spinor components per generation",
         "OFF-PATH: n_gen = b_3 / 8 = 3 at b_3 = 24 only"],
        {"n_gen": "Number of fermion generations",
         "b_3": "Third Betti number (%d on this path)" % g.b3},
        inputs=["topology.elder_kads"], outputs=["g2_holonomy.n_gen"],
        spec=("div", g.b3, 8), value=g.b3 / 8)


def _brane_formulas(g: text.Geometry) -> List[Formula]:
    return [
        _formula(
            "su3-from-3cycles-v19", "(P.13)", SU3_LATEX,
            "An M2-brane on an associative 3-cycle is an instanton, not a "
            "source of SU(3)",
            "eml_vec('SU3_from_3cycles')", "FALSIFIED",
            "FALSIFIED: SU(3) color does not come from wrapped M2-branes. "
            + text.gauge(g),
            "M-theory brane dynamics", text.brane_facts() + [text.gauge(g)],
            {"SU(3)_C": "Color gauge group", "M2": "M-theory 2-brane"}),
        _formula(
            "su2-from-4cycles-v19", "(P.14)", SU2_LATEX,
            "An M5-brane on a coassociative 4-cycle is a string, not a source "
            "of SU(2) weak",
            "eml_vec('SU2_from_4cycles')", "FALSIFIED",
            "FALSIFIED: SU(2) does not come from wrapped M5-branes, and "
            "chi(Sigma^4) = 2 selects no gauge group. " + text.gauge(g),
            "M-theory brane dynamics", text.brane_facts() + [text.gauge(g)],
            {"SU(2)_L": "Left-handed weak gauge group", "M5": "M-theory 5-brane",
             "Sigma^4": "Coassociative 4-cycle"}),
    ]


# ----------------------------------------------- certificates, checks, gates
def _certificate(cert_id: str, holds: Optional[bool], assertion: str,
                 condition: str, query: Optional[str] = None) -> Dict[str, Any]:
    """holds is None where nothing was evaluated: OFFLINE, not FAIL."""
    status = "OFFLINE" if holds is None else "PASS" if holds else "FAIL"
    return {"id": cert_id, "assertion": assertion, "condition": condition,
            "tolerance": 0.0, "status": status,
            "wolfram_query": query, "wolfram_result": "OFFLINE"}


def _ricci_statement(g: text.Geometry) -> str:
    if g.established:
        return ("Ricci-flat by theorem: Joyce's metric on Y_7 has holonomy "
                "exactly G2. No curvature is computed")
    return ("Ricci-flatness not evaluated: no metric of holonomy exactly G2 is "
            "established on this path")


def _certificates(g: text.Geometry) -> List[Dict[str, Any]]:
    dim = text.stabiliser_dim()
    return [
        _certificate(
            "CERT_APPENDIX_P_G2_DIM", dim == 14,
            "On flat R^7 the stabiliser of the standard 3-form in gl(7) has "
            "dimension %d (computed). Nothing on Y_7 is tested" % dim,
            "g2_dim == 7", "Dimensions[G2] == 14"),
        _certificate("CERT_APPENDIX_P_RICCI_FLAT", g.established or None,
                     _ricci_statement(g), "ricci_flat == True"),
        _certificate(
            "CERT_APPENDIX_P_BETTI", g.b3 == 24,
            "Third Betti number on this path is b3 = %d, compared with 24, the "
            "retired seed" % g.b3, "b3 == 24"),
        _certificate(
            "CERT_APPENDIX_P_CHIRAL_SPECTRUM", None,
            "Anomaly freedom of a chiral spectrum: not evaluated. No chiral "
            "spectrum is derived (OPEN, D-011)", "anomaly_coefficient == 0"),
    ]


def _check(name: str, passed: bool, message: str) -> Dict[str, Any]:
    mark = 1.0 if passed else 0.0
    return {
        "name": name, "passed": bool(passed),
        "confidence_interval": {"lower": mark, "upper": mark, "sigma": 3.0},
        "log_level": "INFO" if passed else "ERROR", "message": message,
    }


def _checks(g: text.Geometry) -> List[Dict[str, Any]]:
    dim = text.stabiliser_dim()
    flat = bool(np.allclose(text.metric_from_phi(), np.eye(7)))
    susy = ("Holonomy exactly G2 leaves one parallel spinor: N=1 in 4D, by "
            "theorem" if g.established else
            "N=1 not evaluated: holonomy exactly G2 is not established on "
            "this path")
    return [
        _check("G2 manifold dimensionality", dim == 14,
               "Stabiliser of the standard 3-form on R^7 has dimension %d" % dim),
        _check("Ricci-flatness condition", g.established, _ricci_statement(g)),
        _check("Associative 3-form existence", flat and g.compact,
               "The standard 3-form gives the flat metric on R^7 (computed)."
               + text.form_note(g)),
        _check("N=1 supersymmetry from G2 compactification", g.established,
               susy),
    ]


def _gates(g: text.Geometry) -> List[tuple]:
    """(gate id, assertion, result)."""
    holonomy = ("Y_7 has a metric of holonomy exactly G2 (Joyce's theorem)"
                if g.established else
                "Holonomy exactly G2 is not established on this path")
    return [
        ("GATE_APPENDIX_P_G2_HOLONOMY", holonomy, g.established),
        ("GATE_APPENDIX_P_BETTI_NUMBERS",
         "Not evaluated: retired gate that read b2=0, b3=24. This path has "
         "b2 = %d, b3 = %d" % (g.b2, g.b3), False),
        ("GATE_APPENDIX_P_CHIRAL_FERMIONS",
         "Anomaly freedom of chiral fermions: not evaluated. No chiral "
         "spectrum is derived (OPEN, D-011)", False),
    ]


class AppendixPG2Holonomy(SimulationBase):
    """
    Appendix P: G2 Holonomy Mathematics

    Pedagogical introduction to G2 geometry following eigenchris style:
    intuitive, step-by-step derivations with clear geometric motivation.

    Covers:
    - Octonions and G2 automorphisms
    - Associative and coassociative forms
    - Holonomy reduction and parallel spinors
    - Calibrated cycles and where gauge fields come from
    """

    @property
    def metadata(self) -> SimulationMetadata:
        """Return simulation metadata."""
        return SimulationMetadata(
            id="appendix_p_g2_holonomy_v24_2",
            version="24.2",
            domain="appendices",
            title="Appendix P: G2 Holonomy Mathematics",
            description=(
                "Pedagogical introduction to G2 holonomy geometry: octonions, "
                "calibrated forms, special cycles, and the gauge fields they do not give."
            ),
            section_id="2",
            subsection_id="P",
            appendix=True
        )

    @property
    def required_inputs(self) -> List[str]:
        """Return list of required input parameter paths."""
        return ["topology.b2"]

    @property
    def output_params(self) -> List[str]:
        """Return list of output parameter paths."""
        return [
            "g2_holonomy.dim_g2",
            "g2_holonomy.dim_so7",
            "g2_holonomy.num_octonion_units",
            "g2_holonomy.b2",
            "g2_holonomy.n_gen",
        ]

    @property
    def output_formulas(self) -> List[str]:
        """Return list of formula IDs this simulation provides."""
        return [
            "g2-3form-definition-v19",
            "g2-4form-definition-v19",
            "g2-as-so7-subgroup-v19",
            "g2-holonomy-condition-v19",
            "g2-ricci-flat-v19",
            "octonion-multiplication-v19",
            "g2-automorphism-v19",
            "associative-3cycle-v19",
            "coassociative-4cycle-v19",
            "betti-number-relation-v19",
            "b3-from-euler-v19",
            "generations-b3-over-8-abandoned",
            "su3-from-3cycles-v19",
            "su2-from-4cycles-v19",
        ]

    def run(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """
        Execute G2 holonomy mathematics computation.

        Verifies dimensional consistency and computes topological invariants.

        Args:
            registry: PMRegistry instance with input parameters

        Returns:
            Dictionary of G2 holonomy mathematical constants
        """
        # Get topological inputs
        chi_eff = registry.get_param("topology.mephorash_chi")
        b3 = registry.get_param("topology.elder_kads")

        # G2 manifold properties
        dim_g2 = 14          # dim(G2) as Lie group
        dim_so7 = 21         # dim(SO(7)) = 7*6/2
        num_octonion_units = 7  # Imaginary octonion units e1..e7

        # b2 is NOT zero for G2 holonomy manifolds, and this used to say it
        # was: "For G2 holonomy manifolds: b2 = 0 (no harmonic 2-forms)".
        #
        # That is false, and it is very likely a confusion with b1. Holonomy
        # exactly G2 forces the fundamental group to be finite and therefore
        # b1 = 0; it places NO constraint on b2. H^2 of a G2 manifold
        # decomposes under G2 as 14 + 7 and is generically non-trivial --
        # Joyce's orbifold resolutions of T^7/Gamma realise b2 anywhere in
        # [0, 28] over 252 distinct (b2, b3) pairs.
        #
        # Worse, the framework then carried topology.b2 = 4 (the off-path
        # seed's h^{1,1}), so this appendix was publishing 0 for the same
        # Betti number another module published as 4, and an assertion in
        # this file's __main__ block ("b2 should be 0 for G2 manifolds") was
        # pinning the wrong one. On the adopted path topology.b2 = 12. Read
        # the registry instead of restating a non-theorem.
        b2 = registry.get_param("topology.b2")

        # OFF-PATH (n_gen_source = b3_over_dim_O): n_gen = b3 / 8 is the
        # retired route ("8 spinor components per generation"). It gives 3
        # only at the off-path seed b3 = 24; 8 divides no reachable b3 (all
        # odd). At the adopted b3 = 43 it publishes g2_holonomy.n_gen = 5.375,
        # unrounded and FALSIFIED: NOT the generation count -- that is
        # n_gen = b2/4 = 3 (topology.n_gen). The value is kept as computed and
        # listed for the off-path register (D-013).
        n_gen = b3 / 8

        return {
            "g2_holonomy.dim_g2": dim_g2,
            "g2_holonomy.dim_so7": dim_so7,
            "g2_holonomy.num_octonion_units": num_octonion_units,
            "g2_holonomy.b2": b2,
            "g2_holonomy.n_gen": n_gen,
            "g2_holonomy.mephorash_chi": chi_eff,
            "g2_holonomy.elder_kads": b3,
        }


    def run_eml(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """
        EML Math computation path.

        This simulation produces paper outputs. The EML Math representation
        for this module is in the section text via <EML>...</EML> blocks in
        get_section_content(). The computed parameter values are identical
        between Normal Math and EML Math modes.
        """
        return self.run(registry)

    def get_section_content(self) -> Optional[SectionContent]:
        """
        Return section content for Appendix P - G2 Holonomy Mathematics.

        Returns:
            SectionContent with pedagogical exposition
        """
        g = text.live()
        return SectionContent(
            section_id="2",
            subsection_id="P",
            appendix=True,
            title="Appendix P: G2 Holonomy Mathematics",
            abstract=(
                "A step-by-step introduction to G2 holonomy geometry, with what "
                "the path in force does and does not get from it."
            ),
            content_blocks=[b for part in _SECTIONS for b in part(g)],
            formula_refs=list(FORMULA_REFS),
            param_refs=[
                "topology.mephorash_chi",
                "topology.elder_kads",
                "g2_holonomy.dim_g2",
                "g2_holonomy.b2",
                "g2_holonomy.n_gen",
            ]
        )

    def get_formulas(self) -> List[Formula]:
        """
        Return list of formulas with full mathematical definitions.

        Returns:
            List of Formula instances for G2 holonomy mathematics
        """
        g = text.live()
        return (
            _form_formulas(g) + _holonomy_formulas(g) + _algebra_formulas(g)
            + _calibration_formulas(g) + _topology_formulas(g)
            + [_generation_formula(g)] + _brane_formulas(g)
        )

    def get_output_param_definitions(self) -> List[Parameter]:
        """Parameter definitions for the G2 holonomy outputs."""
        return [
            Parameter(
                path="g2_holonomy.dim_g2",
                name="G2 Lie Group Dimension",
                units="dimensionless",
                status="FOUNDATIONAL",
                description="Dimension of the exceptional Lie group G2 (always 14)",
                eml_description="EML: eml_scalar(14.0)",
                no_experimental_value=True,
            ),
            Parameter(
                path="g2_holonomy.dim_so7",
                name="SO(7) Lie Group Dimension",
                units="dimensionless",
                status="FOUNDATIONAL",
                description="Dimension of SO(7) = 7*6/2 = 21",
                eml_description="EML: eml_scalar(21.0)",
                no_experimental_value=True,
            ),
            Parameter(
                path="g2_holonomy.num_octonion_units",
                name="Number of Imaginary Octonion Units",
                units="dimensionless",
                status="FOUNDATIONAL",
                description="Number of imaginary octonion basis elements e1..e7 (always 7)",
                eml_description="EML: eml_scalar(7.0)",
                no_experimental_value=True,
            ),
            Parameter(
                path="g2_holonomy.b2",
                name="Second Betti Number",
                units="dimensionless",
                status="FOUNDATIONAL",
                description=render(
                    "Second Betti number of the internal space, read from "
                    "topology.b2 ({b2} on this path). Holonomy exactly G2 forces "
                    "b_1 = 0 and places no such condition on b_2."
                ),
                eml_description="EML: eml_vec('topology.b2') — read from the registry, not asserted",
                no_experimental_value=True,
            ),
            Parameter(
                path="g2_holonomy.n_gen",
                name="Fermion Generations",
                units="dimensionless",
                status="FALSIFIED",
                description=(
                    "FALSIFIED. ABANDONED / OFF-PATH (n_gen_source = b3_over_dim_O): "
                    "computed as b3 / 8, unrounded. It equals 3 only at the off-path seed "
                    "b3 = 24; on the default seed it is not an integer. The count in "
                    "force is topology.n_gen."
                ),
                eml_description="EML: ops.div(eml_vec('topology.elder_kads'), eml_scalar(8.0))",
                experimental_bound=3,
                bound_type="measured",
                bound_source="PDG2024",
            ),
        ]

    def get_certificates(self):
        """Return certificates computed for the selection in force."""
        return _certificates(text.live())

    def get_learning_materials(self):
        """Return learning materials for G2 holonomy geometry."""
        return [
            {
                "topic": "G2 holonomy and exceptional geometry",
                "url": "https://en.wikipedia.org/wiki/G2_manifold",
                "relevance": "Mathematical foundation of G2 holonomy manifolds",
                "validation_hint": "G2 is the automorphism group of the octonions; manifolds are 7-dimensional and Ricci-flat"
            },
            {
                "topic": "M-theory compactification on G2 manifolds",
                "url": "https://en.wikipedia.org/wiki/M-theory",
                "relevance": "Physical context for G2 compactification from 11D to 4D",
                "validation_hint": "11D = 4D + 7D; holonomy exactly G2 yields N=1 supersymmetry in 4D"
            },
            {
                "topic": "Associative and coassociative cycles",
                "url": "https://en.wikipedia.org/wiki/Calibrated_geometry",
                "relevance": render("b3 counts independent 3-cycles; on this "
                                    "path {betti_pair} (b3 = 24 is the retired "
                                    "off-path seed)"),
                "validation_hint": "On Joyce's resolutions of T^7/(Z/2)^3, b3 = 7 + 3 b2"
            },
        ]

    def validate_self(self):
        """Run the checks for the selection in force."""
        checks = _checks(text.live())
        return {"passed": all(c["passed"] for c in checks), "checks": checks}

    def get_gate_checks(self):
        """Return gate results for the selection in force."""
        ts = datetime.now().isoformat()
        return [
            {"gate_id": gate, "simulation_id": self.metadata.id,
             "assertion": assertion, "result": bool(result), "timestamp": ts}
            for gate, assertion, result in _gates(text.live())
        ]

    def get_references(self) -> List[Dict[str, str]]:
        """Bibliographic references for G2 holonomy."""
        return [
            {
                "id": "joyce2000",
                "authors": "Joyce, D.D.",
                "title": "Compact Manifolds with Special Holonomy",
                "year": 2000,
                "journal": "Oxford University Press",
                "publisher": "Oxford University Press",
                "doi": "10.1093/oso/9780198506010.001.0001",
                "url": "https://doi.org/10.1093/oso/9780198506010.001.0001",
            },
            {
                "id": "bryant-1987",
                "doi": "10.2307/1971360",
                "authors": "Bryant, R. L.",
                "title": "Metrics with Exceptional Holonomy",
                "journal": "Annals of Mathematics",
                "volume": "126",
                "year": "1987",
            },
            {
                "id": "harvey_lawson1982",
                "doi": "10.1007/BF02392726",
                "authors": "Harvey, R. & Lawson, H. B.",
                "title": "Calibrated Geometries",
                "journal": "Acta Mathematica",
                "volume": "148",
                "pages": "47-157",
                "year": "1982",
            },
            {
                "id": "karigiannis2009",
                "doi": "10.1093/qmath/han020",
                "authors": "Karigiannis, S.",
                "title": "Flows of G2 Structures",
                "journal": "Quarterly Journal of Mathematics",
                "volume": "60",
                "pages": "487-522",
                "year": "2009",
                "arxiv": "math/0702077",
            },
            {
                "id": "acharya_witten2001",
                "authors": "Acharya, B. S. & Witten, E.",
                "title": "Chiral Fermions from Manifolds of G2 Holonomy",
                "journal": "arXiv",
                "year": "2001",
                "arxiv": "hep-th/0109152",
                # The reference rule requires a url or a doi; "arxiv" alone
                # does not satisfy it. Verified by fetching the abs page,
                # whose citation_title is "Chiral Fermions from Manifolds of
                # $G_2$ Holonomy".
                "url": "https://arxiv.org/abs/hep-th/0109152",
            },
        ]

    def get_foundations(self) -> List[Dict[str, str]]:
        """
        Return foundational concepts for this appendix.

        Returns:
            List of foundation dictionaries with schema fields
        """
        return [
            {
                "id": "octonions",
                "title": "Octonion Algebra",
                "category": "algebra",
                "description": "8-dimensional non-associative division algebra",
            },
            {
                "id": "g2-lie-group",
                "title": "G2 Exceptional Lie Group",
                "category": "lie_theory",
                "description": "14-dimensional exceptional Lie group, automorphisms of octonions",
            },
            {
                "id": "holonomy",
                "title": "Holonomy Groups",
                "category": "differential_geometry",
                "description": "Group of parallel transports around loops in a manifold",
            },
            {
                "id": "calibrations",
                "title": "Calibrated Geometry",
                "category": "differential_geometry",
                "description": "Special forms that pick out volume-minimizing submanifolds",
            },
            {
                "id": "m-theory",
                "title": "M-Theory",
                "category": "theoretical_physics",
                "description": "11-dimensional theory unifying string theories",
            },
        ]


def main():
    """Print the appendix's certificates, checks and gates."""
    appendix = AppendixPG2Holonomy()
    for certificate in appendix.get_certificates():
        print(certificate["id"], certificate["status"])
    for check in appendix.validate_self()["checks"]:
        print(check["name"], check["passed"])
    for gate in appendix.get_gate_checks():
        print(gate["gate_id"], gate["result"])


if __name__ == "__main__":
    main()
