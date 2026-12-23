#!/usr/bin/env python3
"""
Appendix S: Spectral Residue Methodology
========================================

The heat kernel, zeta function, determinant and wave trace of the Laplacian on
a closed 7-manifold, and what the model publishes beside them.

No Laplacian spectrum of Y_7 has been computed. The count 125 is an input, its
split is a chosen classification, and the published volume, curvature and
Euler "residues" are normalisations the model chose. The numbers and wording
for the path in force are in `appendix_s_text.py`.

References:
- Minakshisundaram, S. & Pleijel, A. (1949) "Some properties of eigenfunctions"
- Seeley, R. (1967) "Complex powers of an elliptic operator"
- Gilkey, P. (1984) "Invariance Theory, the Heat Equation, and the Atiyah-Singer Index Theorem"
- Dowker, J.S. & Critchley, R. (1976) "Effective Lagrangian and energy-momentum tensor in de Sitter space"
- Duistermaat, J.J. & Guillemin, V.W. (1975) "The spectrum of positive elliptic
  operators and periodic bicharacteristics"

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.

Dedicated To:
    My Wife: Elizabeth May Watts
    Our Messiah: Jesus Of Nazareth
"""

import datetime
from typing import Any, Dict, List, Optional

from metaphysica.simulations.base import (
    SimulationBase,
    SimulationMetadata,
    Formula,
    Parameter,
    SectionContent,
    ContentBlock,
)
from metaphysica.simulations.core.eml_integration import (
    eml_scalar as _eml_scalar,
)
from metaphysica.simulations.PM.paper.appendices import appendix_s_text as text

FORMULA_IDS = [
    "spectral-laplacian-eigenvalue-v19",
    "spectral-zeta-function-v19",
    "spectral-residue-general-v19",
    "spectral-volume-residue-v19",
    "spectral-curvature-residue-v19",
    "spectral-euler-residue-v19",
    "spectral-trace-formula-v19",
    "spectral-determinant-v19",
    "spectral-heat-kernel-v19",
    "spectral-mass-relation-v19",
]


# ------------------------------------------------------------------ formulas
def _formula(number: int, latex: str, plain: str, tree: str, description: str,
             method: str, steps: List[str], terms: Dict[str, str],
             inputs: List[str], outputs: List[str], parents: tuple = (),
             category: str = "ESTABLISHED", **numeric: Any) -> Formula:
    """Formula (S.<number>); without a value it says why it has none."""
    derivation: Dict[str, Any] = {"method": method, "steps": steps}
    if parents:
        derivation["parentFormulas"] = list(parents)
    if "value" not in numeric:
        numeric["non_numeric"] = "identity; nothing on Y_7 is evaluated"
    return Formula(
        id=FORMULA_IDS[number - 1], label="(S.%d)" % number, latex=latex,
        plain_text=plain, eml_tree_str=tree, category=category,
        description=description, derivation=derivation, terms=terms,
        input_params=inputs, output_params=outputs, **numeric)


def _spectrum_formulas(s: text.Spectral) -> List[Formula]:
    """(S.1) to (S.3)."""
    return [
        _formula(
            1, r"\Delta_{V_7} \psi_n = \lambda_n \psi_n, \quad "
            r"0 = \lambda_0 < \lambda_1 \leq \lambda_2 \leq \ldots",
            "Delta_V7 psi_n = lambda_n psi_n, 0 = lambda_0 < lambda_1 <= ...",
            "ops.mul(eml_vec('lambda_n'), eml_vec('psi_n'))",
            "The eigenvalue equation of the Laplacian on a closed Riemannian "
            "manifold. No eigenvalue of Y_7 has been computed; that %d model "
            "quantities are Laplacian modes is posited." % text.ACTIVE,
            "Spectral theory of elliptic operators",
            ["Delta = -div grad is non-negative, self-adjoint and elliptic",
             "A closed manifold has a discrete spectrum",
             "Weyl's law: N(lambda) ~ c_7 * Vol * lambda^{7/2}"],
            {"Delta_V7": "Laplacian on functions, -div grad",
             "lambda_n": "nth eigenvalue; lambda_0 = 0 is the constant mode"},
            ["topology.mephorash_chi"], ["spectral.n_eigenvalues"]),
        _formula(
            2, r"\zeta_{V_7}(s) = \sum_{n=1}^{\infty} \lambda_n^{-s}",
            "zeta_V7(s) = sum_{n>=1} lambda_n^{-s} (zero mode left out)",
            "ops.inv(ops.pow(eml_vec('lambda_n'), eml_vec('s')))",
            "The spectral zeta function, summed over the nonzero eigenvalues. "
            "It converges for Re(s) > 7/2 and continues meromorphically.",
            "Mellin transform of the heat trace",
            ["Sum over nonzero eigenvalues, leaving out the zero mode",
             "zeta(s) = (1/Gamma(s)) int t^{s-1} (K(t) - 1) dt",
             "Possible simple poles at s = 7/2 - k, k = 0, 1, 2, ..."],
            {"lambda_n": "nonzero Laplacian eigenvalues"},
            ["spectral.n_eigenvalues"], ["spectral.zeta_pole_dim"]),
        _formula(
            3, r"\text{Res}_{s = 7/2 - k}\, \zeta_{V_7}(s) = \frac{a_k}"
            r"{(4\pi)^{7/2} \, \Gamma(7/2 - k)}",
            "Res(zeta_V7, s=7/2-k) = a_k / ((4*pi)^{7/2} * Gamma(7/2-k))",
            "ops.div(eml_vec('a_k'), ops.mul(ops.pow(ops.mul(eml_scalar(4.0), "
            "eml_pi()), ops.div(eml_vec('geometry.D_G2'), eml_scalar(2.0))), "
            "eml_vec('Gamma_s')))",
            "The residues of the zeta function are set by the heat "
            "coefficients a_k of the expansion (S.9).",
            "Heat kernel asymptotic expansion",
            ["K(t) ~ (4 pi t)^{-7/2} sum_k a_k t^k",
             "int_0^1 t^{s-1} t^{k-7/2} dt = 1/(s - 7/2 + k), a simple pole",
             "Divide by Gamma(s) at s = 7/2 - k"],
            {"a_k": "heat coefficients", "Gamma(s)": "Euler gamma function"},
            ["topology.mephorash_chi", "topology.elder_kads"], []),
    ]


def _residue_formulas(s: text.Spectral) -> List[Formula]:
    """(S.4) to (S.6): the true residues."""
    parents = ("spectral-residue-general-v19",)
    return [
        _formula(
            4, r"\text{Res}(\zeta_{V_7}, 7/2) = \frac{\text{Vol}(V_7)}"
            r"{(4\pi)^{7/2} \, \Gamma(7/2)}",
            "Res(zeta_V7, 7/2) = Vol(V_7) / ((4*pi)^{7/2} * Gamma(7/2))",
            "ops.div(eml_vec('Vol_V7'), ops.mul(ops.pow(ops.mul(eml_scalar(4.0)"
            ", eml_pi()), ops.div(eml_scalar(7.0), eml_scalar(2.0))), "
            "eml_vec('Gamma_7_2')))",
            "The leading residue is set by the volume, which is not computed. "
            "The published spectral.volume_residue is not this: it is the "
            "model's normalisation with chi_eff = %d in place of Vol." % s.chi,
            "Heat coefficient a_0 = Vol",
            ["The heat kernel on the diagonal starts at (4 pi t)^{-7/2}",
             "Integrating it gives a_0 = Vol(V_7)",
             "Put k = 0 in (S.3), with Gamma(7/2) = 15 sqrt(pi)/8"],
            {"Vol(V_7)": "Riemannian volume"},
            ["topology.mephorash_chi"], ["spectral.volume_residue"], parents),
        _formula(
            5, r"\text{Res}(\zeta_{V_7}, 5/2) = \frac{\frac{1}{6}\int_{V_7} "
            r"R \, dV}{(4\pi)^{7/2} \, \Gamma(5/2)} = 0 \quad (\text{Ricci-flat})",
            "Res(zeta_V7, 5/2) = (1/6) int R dV / ((4*pi)^{7/2} Gamma(5/2)) = 0"
            " on a Ricci-flat metric",
            "eml_scalar(0.0)",
            "On a Ricci-flat metric this residue is 0. The published "
            "spectral.curvature_residue, b_3/(4 pi)^2 = %.6f at b_3 = %d, is "
            "a normalisation the model chose." % (s.curvature, s.b3),
            "Heat coefficient a_1",
            ["a_1 = (1/6) int R dV", "Ricci-flat implies R = 0",
             "Put k = 1 in (S.3): the residue is 0"],
            {"R": "scalar curvature"},
            ["topology.elder_kads"], ["spectral.curvature_residue"], parents,
            value=0.0, eml=_eml_scalar(0.0)),
        _formula(
            6, r"\text{Res}(\zeta_{V_7}, 3/2) = \frac{\frac{1}{180}\int_{V_7} "
            r"|\text{Riem}|^2 \, dV}{(4\pi)^{7/2} \, \Gamma(3/2)} \quad "
            r"(\text{Ricci-flat})",
            "Res(zeta_V7, 3/2) = (1/180) int |Riem|^2 dV / ((4*pi)^{7/2} "
            "Gamma(3/2)) on a Ricci-flat metric",
            "ops.div(eml_vec('int_Riem_sq'), ops.mul(eml_scalar(180.0), "
            "ops.mul(ops.pow(ops.mul(eml_scalar(4.0), eml_pi()), ops.div("
            "eml_scalar(7.0), eml_scalar(2.0))), eml_vec('Gamma_3_2'))))",
            "An integral of the curvature squared, not an Euler number, and "
            "not computed. The published spectral.euler_residue is the model's "
            "normalisation of chi_eff = %d; chi(V_7) is 0." % s.chi,
            "Heat coefficient a_2",
            ["a_2 = (1/360) int (5 R^2 - 2 |Ric|^2 + 2 |Riem|^2) dV",
             "Ricci-flat leaves (1/180) int |Riem|^2 dV",
             "Put k = 2 in (S.3)"],
            {"Riem": "Riemann curvature tensor"},
            ["topology.mephorash_chi"], ["spectral.euler_residue"], parents),
    ]


def _trace_formula(s: text.Spectral) -> Formula:
    return _formula(
        7, r"\text{sing supp}\, \sum_{n \geq 0} \cos(t\sqrt{\lambda_n}) "
        r"\subseteq \{0\} \cup \{\pm L_\gamma\}",
        "sing supp sum_n cos(t sqrt(lambda_n)) is contained in {0} and "
        "{+-L_gamma}",
        "eml_vec('L_gamma')",
        "The wave trace of a closed manifold is singular only at t = 0 and at "
        "lengths of closed geodesics. Selberg's exact identity holds for "
        "special spaces such as hyperbolic surfaces, not for a general one.",
        "Duistermaat-Guillemin wave trace theorem",
        ["The trace of cos(t sqrt(Delta)) is a distribution in t",
         "Singularities of the wave kernel travel along geodesics",
         "Its singularities lie at 0 and at lengths of closed geodesics"],
        {"gamma": "closed geodesic", "L_gamma": "its length"},
        ["topology.elder_kads", "topology.mephorash_chi"], [])


def _operator_formulas(s: text.Spectral) -> List[Formula]:
    """(S.8) to (S.10)."""
    return [
        _formula(
            8, r"\det{}'(\Delta_{V_7}) = \exp\left(-\zeta'_{V_7}(0)\right)",
            "det'(Delta_V7) = exp(-zeta'_V7(0)) (zero mode left out)",
            "ops.exp(ops.neg(eml_vec('zeta_prime_0')))",
            "The zeta-regularised determinant over the nonzero eigenvalues. "
            "It is not computed for Y_7.",
            "Zeta function regularisation",
            ["log det' = sum log(lambda_n) over nonzero eigenvalues",
             "Formally zeta'(0) = -sum log(lambda_n)",
             "zeta is regular at 0, so define log det' = -zeta'(0)"],
            {"zeta'(0)": "derivative of the continued zeta function at 0"},
            ["spectral.regularization_scale"], [],
            ("spectral-zeta-function-v19",)),
        _formula(
            9, r"K(t) = \text{Tr}(e^{-t\Delta}) \sim \frac{1}{(4\pi t)^{7/2}} "
            r"\sum_{k=0}^{\infty} a_k \, t^k",
            "K(t) = Tr(e^{-t*Delta}) ~ (4*pi*t)^{-7/2} * sum a_k * t^k",
            "ops.exp(ops.neg(ops.mul(eml_vec('lambda_n'), eml_vec('t'))))",
            "The heat trace and its small-t expansion. The a_k are integrals "
            "of local curvature invariants.",
            "Parametrix construction for the heat equation",
            ["K(t) = sum e^{-t lambda_n}, zero mode included",
             "Build the kernel from a local parametrix near t = 0",
             "Expand it on the diagonal and integrate"],
            {"a_k": "Seeley-DeWitt coefficients", "t": "heat time"},
            ["topology.mephorash_chi", "topology.elder_kads"], []),
        _formula(
            10, r"m_n^2 = \frac{\lambda_n}{L^2}",
            "m_n^2 = lambda_n / L^2",
            "ops.div(eml_vec('lambda_n'), ops.pow(eml_vec('L_compact'), "
            "eml_scalar(2.0)))",
            "Kaluza-Klein masses of the nonzero modes, near the "
            "compactification scale. Standard Model particles would be zero "
            "modes, so this gives none of their masses.",
            "Kaluza-Klein dimensional reduction",
            ["Expand a higher-dimensional field in internal eigenfunctions",
             "Each eigenfunction gives a 4D field with mass squared equal to "
             "its eigenvalue",
             "L = Vol(V_7)^{1/7}, lambda_n taken at unit volume"],
            {"m_n": "4D mass of the nth mode", "L": "compactification length"},
            ["constants.M_PLANCK", "topology.mephorash_chi"], []),
    ]


def _formulas(s: text.Spectral) -> List[Formula]:
    return (_spectrum_formulas(s) + _residue_formulas(s)
            + [_trace_formula(s)] + _operator_formulas(s))


# ------------------------------------------------------------------- section
def _head(content: str, level: int = 2) -> ContentBlock:
    return ContentBlock(type="heading", content=content, level=level)


def _para(content: str) -> ContentBlock:
    return ContentBlock(type="paragraph", content=content)


def _block(formula: Formula) -> ContentBlock:
    return ContentBlock(type="formula", content=formula.latex,
                        formula_id=formula.id, label=formula.label)


def _spectrum_blocks(s: text.Spectral, f: List[Formula]) -> List[ContentBlock]:
    """Status, S.1 to S.3."""
    return [
        ContentBlock(type="note", content=text.status_note(s),
                     label="spectral-central-result"),
        _head("S.1 What a Spectrum Fixes"),
        _para("Mark Kac asked whether one can hear the shape of a drum. In "
              "general one cannot: there are closed manifolds with the same "
              "spectrum that are not isometric. The spectrum does fix the "
              "dimension, the volume and the integrals in the heat expansion."),
        _head("S.2 The Laplacian Eigenvalue Problem on V<sub>7</sub>"),
        _block(f[0]),
        _para("Weyl's law gives N(&lambda;) ~ c<sub>7</sub> &middot; "
              "Vol(V<sub>7</sub>) &middot; &lambda;<sup>7/2</sup> with "
              "c<sub>7</sub> = (4&pi;)<sup>&minus;7/2</sup> / "
              "&Gamma;(9/2). No eigenvalue of Y<sub>7</sub> has been "
              "computed."),
        _head("S.3 The Spectral Zeta Function"),
        _para("The sum runs over the nonzero eigenvalues; the zero mode is "
              "left out."),
        _block(f[1]),
        _para("&zeta;(s) = (1/&Gamma;(s)) &int;<sub>0</sub><sup>&infin;</sup> "
              "t<sup>s&minus;1</sup> [Tr(e<sup>&minus;t&Delta;</sup>) &minus; "
              "1] dt, with possible simple poles at s = 7/2 &minus; k for "
              "k = 0, 1, 2, &hellip;"),
    ]


def _residue_blocks(s: text.Spectral, f: List[Formula]) -> List[ContentBlock]:
    """S.4."""
    return [
        _head("S.4 Residues and Heat Coefficients"),
        _para("Each residue is set by one heat coefficient."),
        _block(f[2]),
        _head("S.4.1 The Volume Residue (s = 7/2)", 3),
        _block(f[3]),
        _para(text.volume_note(s)),
        _head("S.4.2 The Curvature Residue (s = 5/2)", 3),
        _block(f[4]),
        _para(text.curvature_note(s)),
        _head("S.4.3 The Residue at s = 3/2", 3),
        _block(f[5]),
        _para(text.euler_note(s)),
    ]


def _operator_blocks(s: text.Spectral, f: List[Formula]) -> List[ContentBlock]:
    """S.5 to S.7."""
    return [
        _head("S.5 The Wave Trace and Closed Geodesics"),
        _block(f[6]),
        _para(text.trace_note()),
        _head("S.6 Spectral Determinant and Regularization"),
        _block(f[7]),
        _para("The determinant leaves out the zero mode. It is not computed "
              "for Y<sub>7</sub>."),
        _block(f[8]),
        _para(text.k_gimel_note(s)),
        _head("S.7 Spectrum and Four-Dimensional Masses"),
        _block(f[9]),
        _para(text.mass_note()),
    ]


def _summary_blocks() -> List[ContentBlock]:
    """S.8 and S.9."""
    return [
        _head("S.8 The %d-Mode Classification" % text.ACTIVE),
        ContentBlock(
            type="table",
            headers=["Mode Range", "Count", "Label Given by the Model",
                     "Status"],
            rows=text.table_rows(),
            label="Table S.1: The %d-Mode Classification" % text.ACTIVE),
        _para(text.split_note()),
        _head("S.9 Summary"),
        ContentBlock(type="list", content=text.summary_items()),
    ]


# ------------------------------------------------- parameters and verification
def _parameter(path: str, name: str, status: str, description: str, eml: str,
               formula: Optional[str] = None) -> Parameter:
    return Parameter(path=path, name=name, units="dimensionless",
                     status=status, description=description,
                     eml_description=eml, derivation_formula=formula,
                     no_experimental_value=True)


def _count_parameters() -> List[Parameter]:
    return [
        _parameter(
            "spectral.n_eigenvalues", "Count Assigned to Laplacian Modes",
            "FOUNDATIONAL",
            "An input (registry.node_count), posited to number Laplacian "
            "modes of V_7. No eigenvalue has been computed.",
            "EML: eml_scalar(125.0)"),
        _parameter(
            "spectral.zeta_pole_dim", "Leading Zeta Pole", "FOUNDATIONAL",
            "Position of the leading pole of the zeta function of a closed "
            "7-manifold: s = 7/2.",
            "EML: ops.div(eml_vec('geometry.D_G2'), eml_scalar(2.0)) — pole "
            "at d/2 = 7/2, d being the dimension of the G2 manifold"),
    ]


def _residue_parameters(s: text.Spectral) -> List[Parameter]:
    """The model's three normalisations."""
    return [
        _parameter(
            "spectral.volume_residue", "Volume-Slot Normalisation", "ANSATZ",
            "A normalisation the model chose: chi_eff = %d put where Vol(V_7) "
            "belongs in the residue at s = 7/2. Not a computed residue."
            % s.chi,
            "EML: ops.div(eml_vec('topology.mephorash_chi'), ops.mul(ops.pow("
            "ops.mul(eml_scalar(4.0), eml_pi()), ops.div(eml_scalar(7.0), "
            "eml_scalar(2.0))), ops.div(ops.mul(eml_scalar(15.0), ops.sqrt("
            "eml_pi())), eml_scalar(8.0)))) — chi_eff, not a volume, over "
            "(4 pi)^(7/2) Gamma(7/2)", "spectral-volume-residue-v19"),
        _parameter(
            "spectral.curvature_residue", "Curvature-Slot Normalisation",
            "ANSATZ",
            "A normalisation the model chose, b_3/(4 pi)^2 at b_3 = %d. The "
            "residue at s = 5/2 of a Ricci-flat metric is 0." % s.b3,
            "EML: ops.div(eml_vec('b3'), ops.pow(ops.mul(eml_scalar(4.0), "
            "eml_pi()), eml_scalar(2.0)))", "spectral-curvature-residue-v19"),
        _parameter(
            "spectral.euler_residue", "Euler-Slot Normalisation", "ANSATZ",
            "A normalisation the model chose from chi_eff = %d. It is not an "
            "Euler number and not the residue at s = 3/2; chi(V_7) is 0."
            % s.chi,
            "EML: ops.div(eml_vec('topology.mephorash_chi'), ops.mul(ops.pow("
            "ops.mul(eml_scalar(4.0), eml_pi()), ops.div(eml_scalar(3.0), "
            "eml_scalar(2.0))), ops.div(ops.sqrt(eml_pi()), eml_scalar(2.0))))",
            "spectral-euler-residue-v19"),
    ]


def _scale_parameter(s: text.Spectral) -> Parameter:
    return _parameter(
        "spectral.regularization_scale", "Regularization Scale",
        "FOUNDATIONAL",
        "A chosen zeta-regularisation scale: k_gimel = b_3/2 + 1/pi, read "
        "from topology.k_gimel, at b_3 = %d. CALIBRATED (D-007): the k_gimel "
        "layer was fitted at b_3 = 24, where it is 12 + 1/pi. No determinant "
        "is computed with it." % s.b3,
        "EML: eml_vec('topology.k_gimel') — the regularization scale is "
        "k_gimel, read from that row")


def _not_evaluated_certificate(cert_id: str, assertion: str, condition: str,
                               query: str) -> Dict[str, Any]:
    return {"id": cert_id, "assertion": "Not evaluated: " + assertion,
            "condition": condition, "tolerance": 0,
            "status": "OFFLINE", "wolfram_query": query,
            "wolfram_result": "not evaluated"}


def _k_gimel_certificate(s: text.Spectral) -> Dict[str, Any]:
    return {
        "id": "cert-k-gimel-scale",
        "assertion": "At %s, k_gimel = b_3/2 + 1/pi = %.6f, compared with "
                     "12 + 1/pi, its value at the calibration b_3 = 24 (D-007)"
                     % (text.seed_name(s), s.k_gimel),
        "condition": "abs(k_gimel - (12 + 1/pi)) < 1e-10",
        "tolerance": 1e-10,
        "status": "PASS" if s.k_gimel_at_calibration else "FAIL",
        "wolfram_query": "12 + 1/Pi",
        "wolfram_result": "12.31830988618379...",
    }


def _check(name: str, passed: bool, bounds: tuple,
           message: str) -> Dict[str, Any]:
    lower, upper, spread = bounds
    return {
        "name": name, "passed": bool(passed),
        "confidence_interval": {"lower": lower, "upper": upper,
                                "sigma": spread},
        "log_level": "INFO" if passed else "ERROR", "message": message,
    }


_GATES = (
    ("G70", "Spectral gap: not evaluated. No eigenvalue of the Laplacian on "
            "Y_7 is computed"),
    ("G65", "Landauer limit: not evaluated. No information-theoretic bound is "
            "computed from a spectrum"),
    ("G62", "Von Neumann entropy ceiling: not evaluated. No spectral entropy "
            "is computed"),
)

_LEARNING = (
    ("Spectral Zeta Functions",
     "https://en.wikipedia.org/wiki/Minakshisundaram%E2%80%93Pleijel_zeta_function",
     "Zeta function of the nonzero Laplacian eigenvalues",
     "zeta_M(s) = sum over nonzero eigenvalues lambda_n^{-s}"),
    ("Heat Kernel Methods in Physics",
     "https://en.wikipedia.org/wiki/Heat_kernel",
     "Heat kernel expansion provides asymptotic spectral data",
     "K(t) ~ t^{-d/2} sum a_k t^k as t -> 0+"),
    ("Selberg Trace Formula",
     "https://en.wikipedia.org/wiki/Selberg_trace_formula",
     "Relates spectrum and closed geodesics on special spaces",
     "Stated for hyperbolic surfaces, not for a general manifold"),
    ("Ray-Singer Analytic Torsion",
     "https://en.wikipedia.org/wiki/Analytic_torsion",
     "Spectral invariant generalizing Reidemeister torsion",
     "log T = (1/2) sum (-1)^p p zeta'_p(0)"),
)


_REFERENCES = (
    {
        "id": "minakshisundaram_pleijel_1949",
        "authors": "Minakshisundaram, S. and Pleijel, A.",
        "title": "Some Properties of the Eigenfunctions of the Laplace-Operator on Riemannian Manifolds",
        "year": 1949,
        "journal": "Canad. J. Math.",
        "volume": "1",
        "pages": "242-256",
        "doi": "10.4153/CJM-1949-021-5",
        "url": "https://doi.org/10.4153/CJM-1949-021-5",
    },
    {
        "id": "seeley-1967",
        "authors": "Seeley, R.",
        "title": "Complex powers of an elliptic operator",
        "journal": "Proceedings of Symposia in Pure Mathematics",
        "volume": "10",
        "pages": "288-307",
        "year": "1967",
        "doi": "10.1090/pspum/010/0237943",
    },
    {
        "id": "gilkey-1984",
        "authors": "Gilkey, P. B.",
        "title": "Invariance Theory, the Heat Equation, and the Atiyah-Singer Index Theorem",
        "journal": "Publish or Perish",
        "year": "1984",
        "doi": "10.1201/9780203749791",
    },
    {
        "id": "dowker-critchley-1976",
        "authors": "Dowker, J. S. & Critchley, R.",
        "title": "Effective Lagrangian and energy-momentum tensor in de Sitter space",
        "journal": "Physical Review D",
        "volume": "13",
        "pages": "3224-3232",
        "year": "1976",
        "doi": "10.1103/PhysRevD.13.3224",
    },
    {
        "id": "ray-singer-1971",
        "authors": "Ray, D. B. & Singer, I. M.",
        "title": "R-torsion and the Laplacian on Riemannian manifolds",
        "journal": "Advances in Mathematics",
        "volume": "7",
        "pages": "145-210",
        "year": "1971",
        "doi": "10.1016/0001-8708(71)90045-4",
    },
    {
        "id": "selberg1956",
        "authors": "Selberg, A.",
        "title": "Harmonic analysis and discontinuous groups in weakly symmetric Riemannian spaces with applications to Dirichlet series",
        "year": 1956,
        "journal": "J. Indian Math. Soc.",
        "volume": "20",
        "pages": "47-87",
        "url": "https://www.mathnet.ru/eng/mat30",
        "notes": "No DOI is registered for the 1956 J. Indian Math. Soc. printing (doi.org returns 404 for the JIMS identifier). The linked Mathnet record indexes this paper and cites the original as J. Indian Math. Soc. 20 (1956) 47-87.",
    },
)


# ---------------------------------------------------------------- the appendix
class AppendixSSpectralResidueV19(SimulationBase):
    """
    Appendix S: Spectral Residue Methodology.

    States the established spectral theory of a closed 7-manifold and publishes
    the model's chosen normalisations. It computes no spectrum.
    """

    N_EIGENVALUES = text.ACTIVE  # an input, split by a chosen classification
    DIM_V7 = 7                   # Dimension of internal manifold
    M_PLANCK = 2.435e18          # Reduced Planck mass (GeV)
    K_GIMEL = text.K_GIMEL_AT_CALIBRATION  # fallback: CALIBRATED at b_3 = 24

    @property
    def metadata(self) -> SimulationMetadata:
        return SimulationMetadata(
            id="appendix_s_spectral_residue_v24_2",
            version="24.2",
            domain="appendices",
            title="Appendix S: Spectral Residue Methodology",
            description=(
                "Spectral theory of the Laplacian on a closed 7-manifold, and "
                "the model's chosen normalisations. No spectrum of Y_7 is "
                "computed."
            ),
            section_id="S",
            subsection_id="S.1",
            appendix=True
        )

    @property
    def required_inputs(self) -> List[str]:
        return ["geometry.elder_kads"]

    @property
    def output_params(self) -> List[str]:
        return [
            "spectral.n_eigenvalues",
            "spectral.zeta_pole_dim",
            "spectral.volume_residue",
            "spectral.curvature_residue",
            "spectral.euler_residue",
            "spectral.regularization_scale",
        ]

    @property
    def output_formulas(self) -> List[str]:
        return list(FORMULA_IDS)

    def run(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """Publish the count, the leading pole and the chosen normalisations."""
        live = text.live()
        chi = registry.get("topology.mephorash_chi", default=live.chi)
        b3 = registry.get("topology.elder_kads", default=live.b3)
        m_planck = registry.get("constants.M_PLANCK", default=self.M_PLANCK)
        k_gimel = registry.get("topology.k_gimel", default=self.K_GIMEL)
        return {
            "spectral.n_eigenvalues": self.N_EIGENVALUES,
            "spectral.zeta_pole_dim": self.DIM_V7 / 2.0,
            "spectral.volume_residue": float(text.volume_normalisation(chi)),
            "spectral.curvature_residue": float(
                text.curvature_normalisation(b3)),
            "spectral.euler_residue": float(text.euler_normalisation(chi)),
            "spectral.regularization_scale": float(k_gimel),
            "_chi_eff": chi,
            "_b3": b3,
            "_k_gimel": k_gimel,
            "_M_PLANCK": m_planck,
        }

    def run_eml(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """EML path: the same values."""
        return self.run(registry)

    def get_section_content(self) -> Optional[SectionContent]:
        s = text.live()
        formulas = _formulas(s)
        return SectionContent(
            section_id="S",
            subsection_id="S.1",
            appendix=True,
            title="Appendix S: Spectral Residue Methodology",
            abstract=text.abstract(),
            content_blocks=(
                _spectrum_blocks(s, formulas) + _residue_blocks(s, formulas)
                + _operator_blocks(s, formulas) + _summary_blocks()),
            formula_refs=list(FORMULA_IDS),
            param_refs=[
                "spectral.n_eigenvalues",
                "spectral.zeta_pole_dim",
                "spectral.volume_residue",
                "spectral.curvature_residue",
                "spectral.euler_residue",
                "topology.mephorash_chi",
                "topology.elder_kads",
            ]
        )

    def get_formulas(self) -> List[Formula]:
        return _formulas(text.live())

    def get_output_param_definitions(self) -> List[Parameter]:
        s = text.live()
        return (_count_parameters() + _residue_parameters(s)
                + [_scale_parameter(s)])

    # ── SSOT Protocol Methods ──────────────────────────────────────────

    def get_certificates(self) -> list:
        """Certificates on the seed in force; unevaluated ones do not pass."""
        return [
            _not_evaluated_certificate(
                "cert-zeta-regularization",
                "the pole structure is a theorem, and no zeta function of Y_7 "
                "is computed", "poles at s = 7/2 - k",
                "Minakshisundaram-Pleijel zeta function"),
            _not_evaluated_certificate(
                "cert-heat-kernel-expansion",
                "no heat coefficient of Y_7 is computed",
                "a_0 = Vol, a_1 = (1/6) int R",
                "Heat kernel expansion Seeley-DeWitt coefficients"),
            _k_gimel_certificate(text.live()),
        ]

    def get_learning_materials(self) -> list:
        return [dict(zip(("topic", "url", "relevance", "validation_hint"), row))
                for row in _LEARNING]

    def validate_self(self) -> dict:
        s = text.live()
        refs = len(self.get_references())
        founds = len(self.get_foundations())
        checks = [
            _check("k_gimel_value", s.k_gimel_at_calibration,
                   (12.318, 12.319, 1e-10),
                   "k_gimel at %s = %.15f, compared with 12 + 1/pi (CALIBRATED"
                   " at b_3 = 24, D-007)" % (text.seed_name(s), s.k_gimel)),
            _check("references_populated", refs >= 4, (4, 10, 0.0),
                   "%d references available" % refs),
            _check("foundations_populated", founds >= 3, (3, 10, 0.0),
                   "%d foundations available" % founds),
        ]
        return {"passed": all(c["passed"] for c in checks), "checks": checks}

    def get_gate_checks(self) -> list:
        """G70, G65 and G62 evaluate nothing, so none passes."""
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
        return [
            {"gate_id": gate_id, "simulation_id": self.metadata.id,
             "assertion": assertion, "result": False, "timestamp": ts}
            for gate_id, assertion in _GATES
        ]

    def get_references(self) -> List[Dict[str, str]]:
        """Bibliographic references for spectral residue methodology."""
        return [dict(row) for row in _REFERENCES]

    def get_foundations(self) -> List[Dict[str, str]]:
        """
        Return foundational concepts for this appendix.

        Returns:
            List of foundation dictionaries
        """
        return [
            {
                "id": "spectral-geometry",
                "title": "Spectral Geometry",
                "category": "mathematics",
                "description": "Study of manifolds through eigenvalues of geometric operators",
            },
            {
                "id": "zeta-regularization",
                "title": "Zeta Function Regularization",
                "category": "mathematics",
                "description": "Technique for assigning finite values to divergent sums",
            },
            {
                "id": "heat-kernel",
                "title": "Heat Kernel Methods",
                "category": "analysis",
                "description": "Fundamental solution of heat equation encoding spectral data",
            },
            {
                "id": "trace-formula",
                "title": "Selberg Trace Formula",
                "category": "harmonic_analysis",
                "description": "Relation between spectrum and closed geodesics on special spaces",
            },
            {
                "id": "laplacian-spectrum",
                "title": "Laplacian Spectrum",
                "category": "spectral_theory",
                "description": "Eigenvalues of the Laplace-Beltrami operator on manifolds",
            },
        ]
