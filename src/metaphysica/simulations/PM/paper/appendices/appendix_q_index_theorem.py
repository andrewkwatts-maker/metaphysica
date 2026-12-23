#!/usr/bin/env python3
"""
PRINCIPIA METAPHYSICA - Appendix Q: Index Theorem Applications
==============================================================

This appendix reviews the Atiyah-Singer index theorem and what it says about
the internal space Y_7: Joyce's resolution of T^7/(Z/2)^3, a compact
7-manifold with a torsion-free G2-structure and (b_2, b_3) = (12, 43).

- The index of an elliptic differential operator on a smooth closed
  7-manifold is 0, for every bundle. A four-dimensional chiral spectrum needs
  codimension-7 singularities, and chirality is OPEN (D-011).
- chi_eff / 48 restates the generation count; it is not an index.
- index.family_index is published as b_3/8 and is not a family index.

The wording and counts for the seed in force are in appendix_q_text.

References:
- Atiyah, M.F. & Singer, I.M. (1963) "The Index of Elliptic Operators" I-V
- Alvarez-Gaume, L. (1983) "Supersymmetry and the Atiyah-Singer Index Theorem"
- Acharya, B.S. (2001) "M-theory compactifications on G2 manifolds"

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.

Dedicated To:
    My Wife: Elizabeth May Watts
    Our Messiah: Jesus Of Nazareth
"""

import numpy as np
from typing import Dict, Any, List, Optional
import sys
import os

# Add parent directories to path for imports
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, project_root)

from metaphysica.simulations.base import (
    SimulationBase,
    SimulationMetadata,
    Formula,
    Parameter,
    SectionContent,
    ContentBlock,
    ReferenceEntry,
    FoundationEntry,
)
from metaphysica.simulations.PM.paper.appendices import appendix_q_text as text
try:  # pragma: no cover - optional during early migration
    # Probed, not merely imported: a stub arithma imports cleanly and
    # binds Expression to None, which `except ImportError` cannot see.
    from metaphysica.simulations.core.arithma_backend import ARITHMA as _A
    if _A is None:
        raise ImportError('arithma backend is not usable')
    def _arithma_num(v):
        return _A.Expression.number(float(v))
except Exception:  # pragma: no cover
    _A = None  # type: ignore[assignment]
    def _arithma_num(v):
        return None
from metaphysica.simulations.core.eml_integration import (
    eml_scalar as _eml_scalar,
)


#: In the order the section and the simulation list them.
FORMULA_IDS = (
    "as-index-theorem-v19",
    "dirac-index-definition-v19",
    "a-roof-genus-v19",
    "chern-character-v19",
    "fermion-zero-modes-v19",
    "chiral-anomaly-index-v19",
    "family-index-v19",
    "g2-index-specialization-v19",
    "generation-counting-index-v19",
    "principia-3-generations-v19",
    "euler-index-relation-v19",
    "topological-constraint-v19",
)

ZERO_MODE_LATEX = r"n_+ - n_- = \int_M \text{ch}(E) \wedge \hat{A}(TM)"
ANOMALY_LATEX = r"\int_{M_4} d{*}j_5 = \pm 2\,\text{ind}(D_{M_4})"
FAMILY_LATEX = (r"\text{ch}(\text{Ind}\,D) = \pi_*\big(\hat{A}(T_{\rm fib})\,"
                r"\text{ch}(E)\big) \in H^*(B)")
DIRAC_LATEX = r"\text{ind}(D) = n_+ - n_-"
THEOREM_LATEX = r"\text{ind}(D) = \int_M \hat{A}(M) \cdot \text{ch}(E)"
A_ROOF_LATEX = (r"\hat{A}(M) = 1 - \frac{p_1}{24} + "
                r"\frac{7p_1^2 - 4p_2}{5760} + \ldots")
CHERN_LATEX = (r"\text{ch}(E) = \text{rank}(E) + c_1(E) + "
               r"\frac{1}{2}(c_1^2 - 2c_2) + \ldots")


def _factor_latex(c: text.Case) -> str:
    return (r"\text{ind}(D_{Y_7}) = 0, \qquad "
            r"\frac{\chi_{\text{eff}}}{48} = %g" % c.quotient)


def _counting_latex(c: text.Case) -> str:
    return (r"N_{\text{gen}} = \left|\frac{\chi_{\text{eff}}}{48}\right| = %g"
            % abs(c.quotient))


def _count_latex(c: text.Case) -> str:
    return (r"N_{\text{gen}} = \left|\frac{%d}{48}\right| = %g"
            % (c.chi, abs(c.quotient)))


def _euler_latex(c: text.Case) -> str:
    sign = "=" if c.six_b3_holds else r"\neq"
    return (r"\chi_{\text{eff}} = %d %s 6\,b_3 = 6 \times %d = %d"
            % (c.chi, sign, c.b3, 6 * c.b3))


def _spinor_latex(c: text.Case) -> str:
    sign = "=" if c.b3_over_8_holds else r"\neq"
    return (r"N_{\text{gen}} = %g %s \frac{b_3}{8} = \frac{%d}{8} = %g"
            % (c.n_gen, sign, c.b3, c.b3 / 8))


# -------------------------------------------------------------- parameters
_OBSERVED_BOUND = {"experimental_bound": text.OBSERVED_GENERATIONS,
                   "bound_type": "measured"}


def _param(path: str, name: str, description: str, formula_id: str,
           **bound: Any) -> Parameter:
    bound = bound or {"no_experimental_value": True}
    return Parameter(path=path, name=name, units="dimensionless",
                     status="ANSATZ", description=description,
                     derivation_formula=formula_id, **bound)


def _param_dirac(c: text.Case) -> Parameter:
    return _param(
        "index.dirac_index", "Dirac Operator Index",
        "Published as chi_eff / 48 = %g. It is not the index of Y_7: the index "
        "of a smooth closed 7-manifold is 0. It restates the generation count "
        "and is not an index theorem for chirality, which is OPEN (D-011)."
        % c.quotient,
        "g2-index-specialization-v19")


def _param_n_plus(c: text.Case) -> Parameter:
    return _param(
        "index.n_plus", "Left-Handed Zero Modes",
        "Number of positive chirality (left-handed) fermion zero modes, "
        "ASSIGNED by hand as |chi_eff / 48| = %g rather than computed from a "
        "Dirac operator: chirality is OPEN (D-011)." % abs(c.quotient),
        "dirac-index-definition-v19",
        bound_source="PDG2024 (3 observed generations)", **_OBSERVED_BOUND)


def _param_n_minus() -> Parameter:
    return _param(
        "index.n_minus", "Right-Handed Zero Modes",
        "Number of negative chirality (right-handed) fermion zero modes, set "
        "to 0 by hand (the Pneuma chiral filter), not computed: chirality is "
        "OPEN (D-011).",
        "dirac-index-definition-v19")


def _param_generations(c: text.Case) -> Parameter:
    return _param(
        "index.n_generations", "Number of Fermion Generations",
        "Number of fermion generations, evaluated here as |chi_eff / 48| = %g "
        "(chi_eff = %d). The count in force is %s; this restates it rather "
        "than deriving it, and it carries no chirality (OPEN, D-011)."
        % (abs(c.quotient), c.chi, text.geo("{n_gen_route}", "plain")),
        "principia-3-generations-v19",
        bound_source="PDG2024", **_OBSERVED_BOUND)


def _param_anomaly() -> Parameter:
    return _param(
        "index.chiral_anomaly_coefficient", "Chiral Anomaly Coefficient",
        "C = chi_eff / (24 * pi^2), a normalisation the model chose. It is not "
        "derived from the anomaly formula.",
        "chiral-anomaly-index-v19")


def _param_family(c: text.Case) -> Parameter:
    return _param(
        "index.family_index", "Family Index",
        "Published as b_3 / 8 = %d / 8 = %g. It is not a family index, and no "
        "family index of Y_7 is computed. 8 divides no reachable b_3 (all are "
        "odd)." % (c.b3, c.b3 / 8),
        "family-index-v19")


# ----------------------------------------------- certificates, checks, gates
def _certificate(cert_id: str, status: str, assertion: str, condition: str,
                 query: str, result: str) -> Dict[str, Any]:
    return {"id": cert_id, "assertion": assertion, "condition": condition,
            "tolerance": 0, "status": status, "wolfram_query": query,
            "wolfram_result": result}


def _certificates(c: text.Case) -> List[Dict[str, Any]]:
    holds = c.n_gen == text.OBSERVED_GENERATIONS
    return [
        _certificate(
            "cert-index-fermion-generations", "PASS" if holds else "FAIL",
            "At b_3 = %d the generation count in force is %g, compared with 3 "
            "observed. It is a ratio of the seed, not an index" % (c.b3, c.n_gen),
            "%g == 3" % c.n_gen,
            "Third Betti number of Joyce G2 manifold", "%g" % c.n_gen),
        _certificate(
            "cert-index-anomaly-cancellation", "OFFLINE",
            "Anomaly cancellation: not evaluated. No gauge or gravitational "
            "anomaly is computed here",
            "not evaluated", "Fujikawa method anomaly", "not evaluated"),
        _certificate(
            "cert-family-index", "OFFLINE",
            "Family index of Y_7: not evaluated. b_3 / 8 is not a family index",
            "not evaluated", "Family index theorem", "not evaluated"),
    ]


def _check(name: str, passed: bool, bounds: tuple,
           message: str) -> Dict[str, Any]:
    lower, upper = bounds
    return {
        "name": name, "passed": bool(passed),
        "confidence_interval": {"lower": lower, "upper": upper, "sigma": 0.0},
        "log_level": "INFO" if passed else "ERROR", "message": message,
    }


def _number_checks(c: text.Case) -> List[Dict[str, Any]]:
    expected = 7 + 3 * c.b2
    return [
        _check("betti_3_value", c.b3 == expected, (expected, expected),
               "Live b_3 = %d, compared with 7 + 3 b_2 = %d" % (c.b3, expected)),
        _check("fermion_generation_count",
               c.n_gen == text.OBSERVED_GENERATIONS, (3, 3),
               "Live n_gen = %g, compared with 3 observed" % c.n_gen),
    ]


def _count_check(name: str, count: int, noun: str) -> Dict[str, Any]:
    return _check(name, count >= 3, (3, 10), "%d %s available" % (count, noun))


def _gates(c: text.Case) -> List[tuple]:
    """(gate id, assertion, result)."""
    return [
        ("G17", "Generation triality at b_3 = %d: n_gen = %g, compared with 3"
         % (c.b3, c.n_gen), c.n_gen == text.OBSERVED_GENERATIONS),
        ("G16", "Fermionic Dirac mapping: not evaluated. No Dirac zero modes "
         "are computed", False),
        ("G66", "Chiral orthogonality lock: not evaluated. No chiral zero "
         "modes are derived", False),
    ]


# ----------------------------------------------------------------- learning
def _material(topic: str, url: str, relevance: str,
              hint: str) -> Dict[str, str]:
    return {"topic": topic, "url": url, "relevance": relevance,
            "validation_hint": hint}


def _learning_materials() -> List[Dict[str, str]]:
    return [
        _material(
            "Atiyah-Singer Index Theorem",
            "https://en.wikipedia.org/wiki/Atiyah%E2%80%93Singer_index_theorem",
            "Central theorem connecting analytical index to topological "
            "invariants",
            "ind(D) = integral of characteristic class (A-hat genus)"),
        _material(
            "Dirac Operator on Curved Manifolds",
            "https://ncatlab.org/nlab/show/Dirac+operator",
            "The index counts the net chirality of Dirac zero modes",
            "On a closed odd-dimensional manifold the index is 0"),
        _material(
            "G2 Manifolds and M-Theory Compactification",
            "https://ncatlab.org/nlab/show/G2+manifold",
            "A compact 7-manifold with a torsion-free G2-structure provides "
            "the compact space for dimensional reduction",
            text.geo("On Y_7, {betti_pair}; the generation count is "
                     "{n_gen_route}", "plain")),
        _material(
            "Chiral Anomaly and Path Integrals",
            "https://en.wikipedia.org/wiki/Chiral_anomaly",
            "Fujikawa method derives anomaly from path integral measure",
            "Anomaly = Jacobian of chiral transformation in path integral"),
    ]


# ---------------------------------------------------------------- formulas
def _formula(fid: str, label: str, latex: str, plain: str, category: str,
             description: str, derivation: Dict[str, Any],
             terms: Dict[str, str], inputs: tuple = (), outputs: tuple = (),
             value: float = 0.0, tree: Optional[str] = None) -> Formula:
    extra = {} if tree is None else {"eml_tree_str": tree}
    return Formula(
        id=fid, label=label, latex=latex, plain_text=plain,
        category=category, description=description,
        input_params=list(inputs), output_params=list(outputs),
        derivation=derivation, terms=terms, arithma=_arithma_num(value),
        eml=_eml_scalar(value), value=float(value), **extra)


def _formula_dirac() -> Formula:
    return _formula(
        "dirac-index-definition-v19", "(Q.1)", DIRAC_LATEX,
        "ind(D) = n+ - n-", "ESTABLISHED",
        "Definition of the Dirac operator index as the difference between the "
        "number of positive (left-handed) and negative (right-handed) "
        "chirality zero modes.",
        {"method": "Definition from spectral theory of elliptic operators",
         "steps": [
             "Consider Dirac operator D acting on spinor fields",
             "Zero modes satisfy D psi = 0",
             "Decompose by chirality: n+ = dim ker(D) on left-handed",
             "n- = dim ker(D^dagger) on right-handed",
             "Index is the difference: ind(D) = n+ - n-"]},
        {"ind(D)": "Index of the Dirac operator",
         "n+": "Number of positive chirality (left-handed) zero modes",
         "n-": "Number of negative chirality (right-handed) zero modes"},
        outputs=("index.dirac_index", "index.n_plus", "index.n_minus"),
        tree="ops.sub(eml_vec('n_plus'), eml_vec('n_minus'))")


def _formula_theorem() -> Formula:
    return _formula(
        "as-index-theorem-v19", "(Q.2)", THEOREM_LATEX,
        "ind(D) = integral of A-roof genus times Chern character",
        "ESTABLISHED",
        "The Atiyah-Singer index theorem expressing the index as an integral "
        "of characteristic classes over the manifold. This is the fundamental "
        "bridge between analysis and topology.",
        {"method": "Atiyah-Singer index theorem (1963)",
         "steps": [
             "Start with Dirac operator D on manifold M with bundle E",
             "Compute A-roof genus from Pontryagin classes of TM",
             "Compute Chern character from Chern classes of E",
             "Integrate product over M to get topological invariant",
             "Result equals analytical index ind(D)"],
         "references": [
             "Atiyah & Singer (1963): The Index of Elliptic Operators I",
             "Atiyah & Singer (1968): The Index of Elliptic Operators III"]},
        {"A-hat(M)": "A-roof genus of manifold M",
         "ch(E)": "Chern character of gauge bundle E",
         "M": "Compact manifold"},
        inputs=("topology.mephorash_chi",), outputs=("index.dirac_index",),
        tree="ops.mul(eml_vec('A_hat_M'), eml_vec('ch_E'))")


def _formula_a_roof() -> Formula:
    return _formula(
        "a-roof-genus-v19", "(Q.3)", A_ROOF_LATEX,
        "A-hat(M) = 1 - p1/24 + (7*p1^2 - 4*p2)/5760 + ...", "ESTABLISHED",
        "The A-roof (A-hat) genus as a polynomial in Pontryagin classes. "
        "Encodes the intrinsic differential geometry of the manifold.",
        {"method": "Formal power series in Pontryagin classes",
         "steps": [
             "Define generating function: A-hat = product over roots x_i",
             "A-hat = product_i (x_i/2) / sinh(x_i/2)",
             "Expand in power series of elementary symmetric functions",
             "Identify coefficients as Pontryagin classes p_i"]},
        {"p_1": "First Pontryagin class", "p_2": "Second Pontryagin class"},
        tree="ops.sub(eml_scalar(1.0), ops.div(eml_vec('p1'), "
             "eml_scalar(24.0)))")


def _formula_chern() -> Formula:
    return _formula(
        "chern-character-v19", "(Q.4)", CHERN_LATEX,
        "ch(E) = rank(E) + c1(E) + (1/2)(c1^2 - 2*c2) + ...", "ESTABLISHED",
        "The Chern character of a vector bundle E, encoding how the gauge "
        "bundle twists over the base manifold.",
        {"method": "Splitting principle",
         "steps": [
             "Split E formally into line bundles with first Chern classes x_i",
             "ch(E) = sum over i of exp(x_i)",
             "Rewrite the symmetric functions of x_i as Chern classes c_i"]},
        {"rank(E)": "Rank of the vector bundle",
         "c_1(E)": "First Chern class", "c_2": "Second Chern class"},
        tree="ops.add(eml_vec('rank_E'), eml_vec('c1_E'))")


def _formula_zero_modes() -> Formula:
    return _formula(
        "fermion-zero-modes-v19", "(Q.5)", ZERO_MODE_LATEX,
        "n+ - n- = integral(ch(E) wedge A-hat(TM))", "ESTABLISHED",
        "Fermion zero mode counting from the index theorem on an "
        "even-dimensional closed manifold. On a smooth closed 7-manifold the "
        "integrand has no degree-7 part and the index is 0.",
        {"parentFormulas": ["as-index-theorem-v19"],
         "method": "Application of Atiyah-Singer to fermions",
         "steps": [
             "Apply AS theorem to Dirac operator on spinors",
             "Include gauge bundle E (Standard Model gauge group)",
             "Take the top-degree part of ch(E) wedge A-hat(TM)",
             "Result = difference in chiral zero modes"]},
        {"n": "Dimension of manifold M", "TM": "Tangent bundle of M"},
        inputs=("topology.mephorash_chi",),
        outputs=("index.n_plus", "index.n_minus"),
        tree="ops.mul(eml_vec('ch_E'), eml_vec('A_hat_TM'))")


def _formula_anomaly() -> Formula:
    return _formula(
        "chiral-anomaly-index-v19", "(Q.6)", ANOMALY_LATEX,
        "integral over M_4 of d*j_5 = +/- 2 ind(D_M4)", "ESTABLISHED",
        "The integrated chiral anomaly of one Dirac fermion on a closed "
        "4-manifold, up to sign convention. It is not a statement about Y_7. "
        "The published index.chiral_anomaly_coefficient = chi_eff / (24 pi^2) "
        "is a normalisation the model chose and is not derived from it.",
        {"parentFormulas": ["as-index-theorem-v19"],
         "method": "Fujikawa path integral derivation",
         "steps": [
             "Consider chiral transformation in path integral",
             "Jacobian is non-trivial due to regulator",
             "The regulated Jacobian gives the local anomaly density",
             "Its integral over M_4 is 2 ind(D_M4), up to sign"],
         "references": [
             "Fujikawa (1979): Path integral for gauge theories with fermions",
             "Alvarez-Gaume (1983): Supersymmetry and the Atiyah-Singer "
             "theorem"]},
        {"j_5": "Axial current 1-form", "M_4": "Closed 4-manifold"},
        inputs=("topology.mephorash_chi",),
        outputs=("index.chiral_anomaly_coefficient",))


def _formula_family(c: text.Case) -> Formula:
    return _formula(
        "family-index-v19", "(Q.7)", FAMILY_LATEX,
        "ch(Ind D) = pi_*(A-hat(T_fib) ch(E)) in H^*(B)", "ESTABLISHED",
        "The families index theorem: the Chern character of the index class "
        "is a cohomology class on the parameter space B. No family index of "
        "Y_7 is computed; index.family_index is b_3 / 8 = %g, which is not a "
        "family index." % (c.b3 / 8),
        {"parentFormulas": ["as-index-theorem-v19"],
         "method": "Families index theorem",
         "steps": [
             "Consider Dirac operators D_t parameterized by t in B",
             "They define an index class Ind D in the K-theory of B",
             "Its Chern character is the fibre integral of A-hat ch",
             "The numerical index is constant on a connected B"]},
        {"B": "Parameter space", "T_fib": "Tangent bundle along the fibres",
         "pi_*": "Integration over the fibres"},
        inputs=("topology.elder_kads",), outputs=("index.family_index",))


def _formula_factor(c: text.Case) -> Formula:
    return _formula(
        "g2-index-specialization-v19", "(Q.8)", _factor_latex(c),
        "ind(D_Y7) = 0; chi_eff / 48 = %g" % c.quotient, "ANSATZ",
        "The index of a smooth Y_7 is 0. chi_eff / 48 = %g is a separate "
        "number: no index theorem on Y_7 produces the factor 1/48, it is not "
        "an index theorem for chirality (OPEN, D-011), and chi_eff is not the "
        "Euler characteristic of Y_7 (which is 0)." % c.quotient,
        {"parentFormulas": ["as-index-theorem-v19"],
         "method": "Odd-dimensional index, and the K3 reading of chi_eff",
         "steps": [
             "Y_7 is 7-dimensional: an elliptic differential operator on it "
             "has index 0",
             "Earlier text set ind(D) = chi_eff / 48 (no derivation)",
             "The K3 reading (D-015) writes chi_eff = 48 n" if c.k3_reads
             else "chi_eff = 48 n_gen by definition on this path",
             "chi_eff / 48 = %g" % c.quotient],
         "references": [
             "Acharya (2001): M-theory compactification on G2 manifolds"]},
        {"chi_eff": "%d here; not the Euler characteristic of Y_7" % c.chi},
        inputs=("topology.mephorash_chi",), outputs=("index.dirac_index",))


def _formula_counting(c: text.Case) -> Formula:
    reading = ("Restates the ruled route n_gen = b_2/4 through the K3 reading "
               "(D-015): |chi_eff / 48| = n, the number of singular "
               "involutions." if c.k3_reads else
               "chi_eff = 48 n_gen by definition on this path, so |chi_eff / "
               "48| returns n_gen.")
    return _formula(
        "generation-counting-index-v19", "(Q.9)", _counting_latex(c),
        "N_gen = |chi_eff / 48| = %g" % abs(c.quotient), "ANSATZ",
        reading + " A restatement, not a derivation, and not an index theorem "
        "for chirality, which is OPEN (D-011).",
        {"parentFormulas": ["g2-index-specialization-v19"],
         "method": "Generation counting through chi_eff",
         "steps": [
             "Assumption: N_gen is |chi_eff / 48|",
             "Take absolute value (generations are positive)",
             "N_gen = |%d / 48| = %g" % (c.chi, abs(c.quotient))]},
        {"N_gen": "Number of fermion generations"},
        inputs=("topology.mephorash_chi",), outputs=("index.n_generations",),
        value=abs(c.quotient))


def _formula_count(c: text.Case) -> Formula:
    n = abs(c.quotient)
    observed = text.OBSERVED_GENERATIONS
    return _formula(
        "principia-3-generations-v19", "(Q.10)", _count_latex(c),
        "N_gen = |%d / 48| = %g" % (c.chi, n), "ANSATZ",
        "Restates the generation count in force, %g, as chi_eff / 48 with "
        "chi_eff = %d. It is not a prediction of an index theorem. The "
        "observed number is %d. The earlier attribution to a 'TCS G2 manifold "
        "#187' was false and is retired." % (c.n_gen, c.chi, observed),
        {"parentFormulas": ["generation-counting-index-v19"],
         "method": "Evaluation of chi_eff / 48 on the seed in force",
         "steps": [
             "n = %d singular involutions; the K3 reading gives chi_eff = 48 n "
             "= %d" % (c.n_sing, c.chi) if c.k3_reads
             else "chi_eff = 48 n_gen = %d by definition" % c.chi,
             "Divide by 48: N_gen = |%d / 48|" % c.chi,
             "Result: %g, the count it restates" % n,
             ("Equals" if n == observed else "Differs from")
             + " the observed %d generations" % observed]},
        {"%d" % c.chi: "chi_eff (not the Euler characteristic of Y_7, which "
                       "is 0)",
         "48": "48 = 2 x chi(K3): two shadows times chi(K3) = 24 (the K3 "
               "reading, D-015)",
         "TCS #187": "RETIRED: an earlier, false attribution of the internal "
                     "space"},
        inputs=("topology.mephorash_chi",), outputs=("index.n_generations",),
        value=n)


def _formula_euler(c: text.Case) -> Formula:
    six = 6 * c.b3
    verdict = ("It holds on this seed, whose b_3 = 24 is an input Joyce's "
               "construction from Gamma does not reach."
               if c.six_b3_holds else
               "OFF-PATH (b3_seed = seed_24): it holds only at b_3 = 24; on "
               "this path 6 b_3 = %d and chi_eff = %d." % (six, c.chi))
    return _formula(
        "euler-index-relation-v19", "(Q.11)", _euler_latex(c),
        "chi_eff = %d, 6 * b_3 = %d" % (c.chi, six),
        "ANSATZ" if c.six_b3_holds else "FALSIFIED",
        "The relation chi_eff = 6 b_3. " + verdict,
        {"method": "Comparison of chi_eff with 6 b_3",
         "steps": [
             "b_3 counts independent 3-cycles (homology classes)",
             "Assumed flux quantization factor: 6 (no derivation)",
             "6 * b_3 = 6 * %d = %d; chi_eff = %d" % (c.b3, six, c.chi)]},
        {"b_3": "Third Betti number, %d on the seed in force" % c.b3},
        inputs=("topology.elder_kads",), outputs=("topology.mephorash_chi",),
        value=six)


def _formula_spinor(c: text.Case) -> Formula:
    ratio = c.b3 / 8
    verdict = ("It agrees with n_gen = %g on this seed." % c.n_gen
               if c.b3_over_8_holds else
               "OFF-PATH (n_gen_source = b3_over_dim_O): it gives %g here, not "
               "n_gen = %g." % (ratio, c.n_gen))
    return _formula(
        "topological-constraint-v19", "(Q.12)", _spinor_latex(c),
        "b_3 / 8 = %d / 8 = %g; n_gen = %g" % (c.b3, ratio, c.n_gen),
        "ANSATZ" if c.b3_over_8_holds else "FALSIFIED",
        "The spinor saturation route N_gen = b_3 / 8. " + verdict + " 8 "
        "divides no reachable b_3 (all are odd).",
        {"parentFormulas": ["generation-counting-index-v19",
                            "euler-index-relation-v19"],
         "method": "Spinor saturation counting",
         "steps": [
             "Premise: b_3 3-cycles support flux (no derivation)",
             "Premise: each generation needs 8 spinor components",
             "b_3 / 8 = %d / 8 = %g" % (c.b3, ratio)]},
        {"8": "Spinor DOF in 7D (Spin(7) representation)",
         "b_3": "Third Betti number, %d on the seed in force" % c.b3},
        inputs=("topology.elder_kads",), outputs=("index.n_generations",),
        value=ratio)


# ---------------------------------------------------------- section blocks
def _head(title: str) -> ContentBlock:
    return ContentBlock(type="heading", content=title, level=2)


def _para(content: str) -> ContentBlock:
    return ContentBlock(type="paragraph", content=content)


def _eq(latex: str, formula_id: str, label: str) -> ContentBlock:
    return ContentBlock(type="formula", content=latex,
                        formula_id=formula_id, label=label)


def _blocks_intro(c: text.Case) -> List[ContentBlock]:
    """Q.1 and Q.2."""
    return [
        _head("Q.1 Why the Index Theorem Matters for Physics"),
        _para(
            "The Atiyah-Singer index theorem is one of the deepest results in "
            "mathematics, connecting analysis (differential operators) to "
            "topology (characteristic classes). For physics, it provides the "
            "rigorous foundation for understanding why "
            "<strong>topology constrains particle physics</strong>."),
        _para(text.generation_paragraph(c)),
        ContentBlock(type="note", content=text.insight_note(),
                     label="index-insight"),
        _head("Q.2 The Dirac Operator Index: Building Intuition"),
        _para(
            "Let's build up the index theorem step by step, following the "
            "eigenchris pedagogy of starting with intuition before diving into "
            "formalism."),
        _para(
            "<strong>Step 1: What is the Dirac operator?</strong><br/>"
            "The Dirac operator D acts on spinor fields (fermions). Its zero "
            "modes are solutions to the equation D&psi; = 0. These zero modes "
            "correspond to massless fermions before symmetry breaking."),
        _para(
            "<strong>Step 2: Chirality and the index</strong><br/>"
            "Fermions come in two chiralities: left-handed (+) and "
            "right-handed (-). The index of D counts the <em>difference</em> "
            "between left and right zero modes:"),
        _eq(DIRAC_LATEX, "dirac-index-definition-v19", "(Q.1)"),
        _para(text.topological_note()),
    ]


def _blocks_theorem() -> List[ContentBlock]:
    """Q.3."""
    return [
        _head("Q.3 The Atiyah-Singer Index Theorem"),
        _para(
            "The Atiyah-Singer theorem (1963) is a landmark result that "
            "expresses the index as an integral of characteristic classes over "
            "the manifold M:"),
        _eq(THEOREM_LATEX, "as-index-theorem-v19", "(Q.2)"),
        _para("This formula has two key ingredients:"),
        ContentBlock(type="list", content=[
            "<strong>A-roof genus</strong> (A-hat, A-dach): Encodes the "
            "intrinsic geometry of M",
            "<strong>Chern character</strong> ch(E): Encodes how the gauge "
            "bundle E twists over M",
        ]),
    ]


def _blocks_classes() -> List[ContentBlock]:
    """Q.4 and Q.5."""
    return [
        _head("Q.4 The A-Roof Genus (A-hat)"),
        _para(
            "The A-roof genus is a characteristic class built from the "
            "curvature of M. Its terms sit in degrees divisible by 4:"),
        _eq(A_ROOF_LATEX, "a-roof-genus-v19", "(Q.3)"),
        _para(text.A_HAT_NOTE),
        _head("Q.5 The Chern Character"),
        _para(
            "The Chern character encodes how the gauge bundle E twists over M. "
            "It is built from the curvature 2-form F of the gauge connection:"),
        _eq(CHERN_LATEX, "chern-character-v19", "(Q.4)"),
        _para(text.CHERN_NOTE),
    ]


def _blocks_zero_modes() -> List[ContentBlock]:
    """Q.6 and Q.7."""
    return [
        _head("Q.6 Fermion Zero Modes from the Index"),
        _para(
            "The index theorem tells us that fermion zero modes are counted by "
            "topology. For a Dirac operator coupled to a gauge field on an "
            "even-dimensional closed manifold M:"),
        _eq(ZERO_MODE_LATEX, "fermion-zero-modes-v19", "(Q.5)"),
        _para(text.ZERO_MODE_NOTE),
        _head("Q.7 Chiral Anomaly from the Index Theorem"),
        _para(text.ANOMALY_LEAD),
        _eq(ANOMALY_LATEX, "chiral-anomaly-index-v19", "(Q.6)"),
        _para(text.ANOMALY_NOTE),
    ]


def _blocks_family(c: text.Case) -> List[ContentBlock]:
    """Q.8."""
    return [
        _head("Q.8 Family Index for Varying Moduli"),
        _para(text.FAMILY_LEAD),
        _eq(FAMILY_LATEX, "family-index-v19", "(Q.7)"),
        _para(text.family_note(c)),
    ]


def _blocks_factor(c: text.Case) -> List[ContentBlock]:
    """Q.9."""
    return [
        _head("Q.9 The Factor 1/48: the K3 Reading"),
        _para(text.factor_lead()),
        _eq(_factor_latex(c), "g2-index-specialization-v19", "(Q.8)"),
        _para(text.factor_note(c)),
    ]


def _blocks_counting(c: text.Case) -> List[ContentBlock]:
    """Q.10 and Q.11."""
    return [
        _head("Q.10 Fermion Generation Counting"),
        _para(text.counting_lead(c)),
        _eq(_counting_latex(c), "generation-counting-index-v19", "(Q.9)"),
        _para(text.counting_note(c)),
        _head(text.count_title(c)),
        _para(text.count_lead(c)),
        _eq(_count_latex(c), "principia-3-generations-v19", "(Q.10)"),
        ContentBlock(type="note", content=text.derived_note(c),
                     label="exact-3-gen"),
    ]


def _blocks_relations(c: text.Case) -> List[ContentBlock]:
    """Q.12."""
    return [
        _head(text.relations_title(c)),
        _para(text.relations_lead(c)),
        _eq(_euler_latex(c), "euler-index-relation-v19", "(Q.11)"),
        _para(text.spinor_lead(c)),
        _eq(_spinor_latex(c), "topological-constraint-v19", "(Q.12)"),
        _para(text.relations_note(c)),
    ]


def _blocks_summary(c: text.Case) -> List[ContentBlock]:
    """Q.13."""
    return [
        _head("Q.13 Summary: What the Index Theorem Does and Does Not Give"),
        _para(text.summary_lead(c)),
        ContentBlock(type="list", content=text.summary_bullets(c)),
        _para(text.summary_note(c)),
    ]


class AppendixQIndexTheorem(SimulationBase):
    """
    Appendix Q: Index Theorem Applications

    Reviews the Atiyah-Singer index theorem and its reading on the internal
    G2 manifold Y_7 of the 26D master action.

    The index theorem is the standard tool for:
    1. Counting chiral fermion zero modes (n+ - n-)
    2. Relating topology to physics (chi_eff = 48 n -> N_gen, the K3 reading)
    3. Understanding chiral anomalies from geometry
    4. Stating what is not yet derived: chirality on Y_7 is OPEN, and the
       generation count comes from n_gen = b_2/4, not from an index

    Follows eigenchris pedagogical style:
    - Start with intuition before formalism
    - Build complexity step-by-step
    - Connect abstract math to physical observables
    """

    N_GEN_OBSERVED = text.OBSERVED_GENERATIONS

    @property
    def metadata(self) -> SimulationMetadata:
        """Return simulation metadata."""
        return SimulationMetadata(
            id="appendix_q_index_theorem_v24_2",
            version="24.2",
            domain="appendices",
            title="Appendix Q: Index Theorem Applications",
            description=text.description(text.live()),
            section_id="Q",
            subsection_id=None,
            appendix=True
        )

    @property
    def required_inputs(self) -> List[str]:
        """Return list of required input parameter paths."""
        # both read via registry.get_param in run().
        return ["topology.elder_kads", "topology.mephorash_chi"]

    @property
    def output_params(self) -> List[str]:
        """Return list of output parameter paths."""
        return [
            "index.dirac_index",
            "index.n_plus",
            "index.n_minus",
            "index.n_generations",
            "index.chiral_anomaly_coefficient",
            "index.family_index",
        ]

    @property
    def output_formulas(self) -> List[str]:
        """Return list of formula IDs this simulation provides."""
        return list(FORMULA_IDS)

    def run(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """
        Execute the index theorem calculations.

        Args:
            registry: PMRegistry instance with input parameters

        Returns:
            Dictionary of computed index theorem results
        """
        chi_eff = registry.get_param("topology.mephorash_chi")
        b3 = registry.get_param("topology.elder_kads")

        # chi_eff / 48 restates the generation count (n = b_2/4 through the K3
        # reading, D-015). It is not the index of Y_7, which is 0.
        dirac_index = chi_eff / 48.0

        # The split is assigned by hand, not computed: chirality is OPEN (D-011).
        n_plus = int(abs(dirac_index))
        n_minus = 0
        n_generations = int(abs(chi_eff / 48.0))
        matches_observed = (n_generations == self.N_GEN_OBSERVED)

        # A normalisation the model chose, not derived from the anomaly formula.
        chiral_anomaly_coeff = chi_eff / (24.0 * np.pi**2)

        # b_3 / 8 is a ratio of the seed, not a family index.
        family_index = b3 / 8.0

        return {
            "index.dirac_index": float(dirac_index),
            "index.n_plus": n_plus,
            "index.n_minus": n_minus,
            "index.n_generations": n_generations,
            "index.chiral_anomaly_coefficient": float(chiral_anomaly_coeff),
            "index.family_index": float(family_index),

            # Metadata for validation
            "_chi_eff": chi_eff,
            "_b3": b3,
            "_matches_observed": matches_observed,
            "_is_exact_integer": (dirac_index == int(dirac_index)),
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
        Return section content for Appendix Q - Index Theorem Applications.

        Follows eigenchris pedagogical style with step-by-step development.

        Returns:
            SectionContent with index theorem development
        """
        c = text.live()
        return SectionContent(
            section_id="Q",
            subsection_id=None,
            appendix=True,
            title="Appendix Q: Index Theorem Applications",
            abstract=text.abstract(c),
            content_blocks=(
                _blocks_intro(c) + _blocks_theorem() + _blocks_classes()
                + _blocks_zero_modes() + _blocks_family(c)
                + _blocks_factor(c) + _blocks_counting(c)
                + _blocks_relations(c) + _blocks_summary(c)
            ),
            formula_refs=list(FORMULA_IDS),
            param_refs=[
                "topology.mephorash_chi",
                "topology.elder_kads",
            ] + self.output_params,
        )

    def get_formulas(self) -> List[Formula]:
        """
        Return list of formulas with full mathematical definitions.

        Returns:
            List of Formula instances for index theorem applications
        """
        c = text.live()
        return [
            _formula_dirac(), _formula_theorem(), _formula_a_roof(),
            _formula_chern(), _formula_zero_modes(), _formula_anomaly(),
            _formula_family(c), _formula_factor(c), _formula_counting(c),
            _formula_count(c), _formula_euler(c), _formula_spinor(c),
        ]

    def get_output_param_definitions(self) -> List[Parameter]:
        """
        Return parameter definitions for index theorem outputs.

        Returns:
            List of Parameter instances for index calculations
        """
        c = text.live()
        return [
            _param_dirac(c), _param_n_plus(c), _param_n_minus(),
            _param_generations(c), _param_anomaly(), _param_family(c),
        ]

    # ── SSOT Protocol Methods ──────────────────────────────────────────

    def get_certificates(self) -> list:
        """Return verification certificates for the Atiyah-Singer index theorem application."""
        c = text.live()
        return _certificates(c)

    def get_learning_materials(self) -> list:
        """Return educational resources for understanding the index theorem."""
        return _learning_materials()

    def validate_self(self) -> dict:
        """Run internal consistency checks on index theorem simulation."""
        c = text.live()
        checks = _number_checks(c) + [
            _count_check("references_populated", len(self.get_references()),
                         "references"),
            _count_check("foundations_populated", len(self.get_foundations()),
                         "foundations"),
        ]
        all_passed = all(check["passed"] for check in checks)
        return {"passed": all_passed, "checks": checks}

    def get_gate_checks(self) -> list:
        """Return gate-level verification results for index theorem."""
        import datetime
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
        return [
            {"gate_id": gate_id, "simulation_id": self.metadata.id,
             "assertion": assertion, "result": result, "timestamp": ts}
            for gate_id, assertion, result in _gates(text.live())
        ]

    def get_references(self) -> List[Dict[str, str]]:
        """
        Return bibliographic references for index theorem.

        Returns:
            List of reference dictionaries
        """
        return [
            {
                "id": "atiyah-singer-1968",
                "authors": "Atiyah, M.F. & Singer, I.M.",
                "title": "The Index of Elliptic Operators I",
                "journal": "Annals of Mathematics",
                "volume": "87",
                "pages": "484-530",
                "year": "1968",
                "doi": "10.2307/1970715",
            },
            {
                "id": "alvarez-gaume-1983",
                "authors": "Alvarez-Gaume, L.",
                "title": "Supersymmetry and the Atiyah-Singer Index Theorem",
                "journal": "Communications in Mathematical Physics",
                "volume": "90",
                "pages": "161-173",
                "year": "1983",
                "doi": "10.1007/BF01205500",
            },
            {
                "id": "acharya1999",
                "authors": "Acharya, B.S.",
                "title": "M Theory, Joyce Orbifolds and Super Yang-Mills",
                "journal": "Advances in Theoretical and Mathematical Physics",
                "volume": "3",
                "pages": "227-248",
                "year": "1999",
                "doi": "10.4310/ATMP.1999.v3.n2.a3",
            },
            {
                "id": "fujikawa-1979",
                "authors": "Fujikawa, K.",
                "title": "Path-Integral Measure for Gauge-Invariant Fermion Theories",
                "journal": "Physical Review Letters",
                "volume": "42",
                "pages": "1195-1198",
                "year": "1979",
                "doi": "10.1103/PhysRevLett.42.1195",
            },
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
        ]

    def get_foundations(self) -> List[Dict[str, str]]:
        """
        Return foundational concepts for this appendix.

        Returns:
            List of foundation dictionaries
        """
        return [
            {
                "id": "index-theorem",
                "title": "Atiyah-Singer Index Theorem",
                "category": "differential_geometry",
                "description": "Fundamental theorem relating analytical and topological indices",
            },
            {
                "id": "dirac-operator",
                "title": "Dirac Operator",
                "category": "differential_geometry",
                "description": "First-order elliptic differential operator on spinor bundles",
            },
            {
                "id": "characteristic-classes",
                "title": "Characteristic Classes",
                "category": "algebraic_topology",
                "description": "Topological invariants (Chern, Pontryagin) measuring bundle twisting",
            },
            {
                "id": "chiral-anomaly",
                "title": "Chiral Anomaly",
                "category": "quantum_field_theory",
                "description": "Quantum breaking of classical chiral symmetry",
            },
            {
                "id": "g2-holonomy",
                "title": "G2 Structures",
                "category": "differential_geometry",
                "description": ("Seven-manifolds carrying a torsion-free G2-structure; for the "
                                "compact real form the holonomy lies in G2"),
            },
        ]


def main():
    """Run the appendix standalone for testing."""
    import io
    import sys

    # Ensure UTF-8 output encoding
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    from metaphysica.simulations.base import PMRegistry
    from metaphysica.simulations.base.established import EstablishedPhysics

    # Create registry and load established physics
    registry = PMRegistry()
    EstablishedPhysics.load_into_registry(registry)

    # Add required topology parameters. The 24 below is the off-path seed
    # (retired) kept for this standalone demo; the pipeline reads the live
    # seed, b_3 = 43.
    registry.set_param("topology.mephorash_chi", 144, source="foundational")
    registry.set_param("topology.elder_kads", 24, source="foundational")

    # Create and run appendix
    appendix = AppendixQIndexTheorem()

    print("=" * 70)
    print(f" {appendix.metadata.title}")
    print("=" * 70)
    print(f"Appendix ID: {appendix.metadata.id}")
    print(f"Version: {appendix.metadata.version}")
    print(f"Section: Q (Appendix)")
    print()

    _print_report(appendix, appendix.execute(registry, verbose=True))


def _print_report(appendix: AppendixQIndexTheorem,
                  results: Dict[str, Any]) -> None:
    # Print results
    print("\n" + "=" * 70)
    print(" INDEX THEOREM RESULTS")
    print("=" * 70)
    print(f"\nDirac operator index: {results['index.dirac_index']}")
    print(f"Left-handed zero modes (n+): {results['index.n_plus']}")
    print(f"Right-handed zero modes (n-): {results['index.n_minus']}")
    print(f"\nNumber of generations: {results['index.n_generations']}")
    print(f"Matches observed: {results['_matches_observed']}")
    print(f"Is exact integer: {results['_is_exact_integer']}")
    print(f"\nChiral anomaly coefficient: {results['index.chiral_anomaly_coefficient']:.6f}")
    print(f"Family index: {results['index.family_index']}")
    print()

    # Print formulas
    print("=" * 70)
    print(" FORMULAS")
    print("=" * 70)
    for formula in appendix.get_formulas():
        print(f"\n{formula.label} - {formula.id}")
        print(f"  {formula.description[:80]}...")
    print()


if __name__ == "__main__":
    main()
