#!/usr/bin/env python3
"""
Appendix H: the 288-root count on the path in force.

SO(24) has 276 generators and E8 has 240 roots (theorems). The count
276 + 24 - 12 = 288 is a chosen balance. The build passes b_3, not the bulk's
24, to n(n-1)/2 (ruling D-018 waits for an owner decision), so it publishes
other numbers off b_3 = 24.

Numbers and wording are in `appendix_h_text.py`. Everything is read per call.

DOI: 10.5281/zenodo.18079602

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import numpy as np

from metaphysica.simulations.base import (
    ContentBlock,
    Formula,
    Parameter,
    SectionContent,
    SimulationBase,
    SimulationMetadata,
)
from metaphysica.simulations.core.triple_helpers import closed_form
from metaphysica.simulations.PM.paper.appendices import appendix_h_text as text
from metaphysica.simulations.PM.paper.appendices.appendix_h_text import (
    E8_ROOT_COUNT,
    E8_TILDE_COMPACTIFIED_ROOTS,
    MANIFOLD_PROJECTION_COST,
    TORSION_PER_SHADOW,
)
from metaphysica.simulations.PM.paper.results_text import live_b3

TITLE = "Appendix H: The 288-Root Basis (Ancestral Symmetry Architecture)"


def _live_budget() -> Dict[str, Any]:
    """The budget of the seed in force. A failure to read the seed raises."""
    return root_budget(live_b3())


def root_budget(n_transverse: int) -> Dict[str, Any]:
    """The counts for n passed to n(n-1)/2, with labels made from n."""
    b = text.budget(int(n_transverse))
    return {
        "n_transverse": b.n,
        "so_generators": b.generators,
        "shadow_torsion_total": b.torsion,
        "manifold_cost": b.cost,
        "ancestral_roots": b.roots,
        "group_label": "SO(%d)" % b.n,
        "budget_label": "%d + %d - %d = %d" % (
            b.generators, b.torsion, b.cost, b.roots),
        "so24_reading_holds": b.so24_holds,
        "reading_note": text.reading_note(b),
    }


# ------------------------------------------------------------------ formulas
def _derivation(method: str, steps: List[str],
                parents: List[str]) -> Dict[str, Any]:
    return {"method": method, "steps": steps, "parentFormulas": parents}


def _so24_formula(b: text.Budget) -> Formula:
    return Formula(
        id="so24-generators",
        value=276.0,
        **closed_form(('div', ('mul', 24, 23), 2)),
        label="(H.1)",
        latex=r"\text{dim}(SO(24)) = \frac{24 \times 23}{2} = 276",
        plain_text="dim(SO(24)) = 24*23/2 = 276",
        eml_tree_str="ops.mul(eml_vec('b3'), ops.sub(eml_vec('b3'), eml_scalar(1.0)))",
        category="GEOMETRIC",
        description="SO(24) generator count. " + text.reading_note(b),
        input_params=["topology.elder_kads"],
        output_params=["topology.so24_generators"],
        derivation=_derivation(
            "Lie algebra dimension formula for SO(n)",
            ["The bulk has 24 space directions and 2 times",
             "dim(SO(n)) = n(n-1)/2",
             "dim(SO(24)) = 276"],
            ["26d-bosonic-string-transverse"]),
        terms={
            "SO(24)": "Rotation group of the bulk's 24 space directions",
            "n": "Number of bulk space directions (n = 24)",
            "276": "Number of generators",
            "26D": "The bulk, signature (24,2)",
        },
    )


def _torsion_formula(b: text.Budget) -> Formula:
    return Formula(
        id="shadow-torsion-sum",
        value=24.0,
        **closed_form(('add', 12, 12)),
        label="(H.2)",
        latex=r"\tau_{\text{total}} = \tau_A + \tau_B = 12 + 12 = 24",
        plain_text="tau_total = 12 + 12 = 24",
        # T4 (b): this tree writes the pins as b3/2 + b3/2, true only at the
        # off-path seed. The pins are a bulk count, not b3.
        eml_tree_str="ops.add(ops.div(b3_leaf(), eml_scalar(2.0)), ops.div(b3_leaf(), eml_scalar(2.0)))",
        category="ANSATZ",
        description="Torsion pins on the two shadows. " + text.pins_note(),
        input_params=["topology.torsion_per_shadow"],
        output_params=["topology.shadow_torsion_total"],
        derivation=_derivation(
            "Sum of two posited counts",
            ["Posit 12 pins on Shadow A and 12 on Shadow B",
             "Their sum is 24"],
            ["26d-dual-shadow-architecture"]),
        terms={
            r"\tau_A": "Pins on Shadow A (posited)",
            r"\tau_B": "Pins on Shadow B (posited)",
            r"\tau_{\text{total}}": "Total pin count (24)",
            "13D": "Dimension of each shadow",
            "26D": "Dimension of the bulk",
        },
    )


def _ancestral_formula(b: text.Budget) -> Formula:
    return Formula(
        id="ancestral-roots-derivation",
        value=288.0,
        **closed_form(('sub', ('add', 276, 24), 12)),
        label="(H.3)",
        latex=r"R_{\text{ancestral}} = 276 + 24 - 12 = 288",
        plain_text="R_ancestral = 276 + 24 - 12 = 288",
        # T4 (b): this tree writes 276, 24 and 12 in b3, true only at the
        # off-path seed.
        eml_tree_str="ops.sub(ops.add(ops.div(ops.mul(b3_leaf(), ops.sub(b3_leaf(), eml_scalar(1.0))), eml_scalar(2.0)), b3_leaf()), ops.div(b3_leaf(), eml_scalar(2.0)))",
        category="ANSATZ",
        description="Chosen balance for the root count. " + text.balance_note(b),
        input_params=["topology.so24_generators", "topology.shadow_torsion_total", "terminal.manifold_tax"],
        output_params=["topology.ancestral_roots"],
        derivation=_derivation(
            "A chosen balance of three counts",
            ["Take the 276 generators of SO(24)",
             "Add the 24 posited pins",
             "Subtract 12, a term with no derivation (D-012)",
             "276 + 24 - 12 = 288"],
            ["so24-generators", "shadow-torsion-sum"]),
        terms={
            "R_{\\text{ancestral}}": "Root count of the model",
            "276": "SO(24) generators",
            "24": "Torsion pins",
            "12": "Subtracted term (chosen)",
            "288": "Root count",
        },
    )


def _filter_formula(b: text.Budget) -> Formula:
    return Formula(
        id="sterile-projection-filter",
        value=125.0 / 288.0,
        **closed_form(('div', 125, 288)),
        label="(H.4)",
        latex=r"\theta_{\text{sterile}} = \arcsin\left(\frac{125}{288}\right) \approx 25.72°",
        plain_text="theta_sterile = arcsin(125/288) ≈ 25.72°",
        eml_tree_str="ops.div(eml_vec('node_count'), eml_vec('ancestral_roots'))",
        category="ANSATZ",
        description="Arcsine of a ratio of two counts. " + text.filter_note(b),
        input_params=["registry.node_count", "topology.ancestral_roots"],
        output_params=["topology.sterile_angle"],
        derivation=_derivation(
            "Arcsine of a ratio of two counts",
            ["Take the input count 125 and the chosen count 288",
             "theta = arcsin(125/288), about 25.72 deg"],
            ["ancestral-roots-derivation"]),
        terms={
            r"\theta_{\text{sterile}}": "Angle whose sine is the ratio",
            "125": "Active count (input)",
            "288": "Root count",
        },
    )


def _hidden_formula(b: text.Budget) -> Formula:
    return Formula(
        id="hidden-support-count",
        # 288 is the chosen count of roots at n = 24; 125 is an input count.
        value=163.0,
        **closed_form(('sub', 288, 125)),
        label="(H.5)",
        latex=r"N_{\text{hidden}} = 288 - 125 = 163",
        plain_text="N_hidden = 288 - 125 = 163",
        # T4 (b): this tree writes 288 = 12·b3, true only at the off-path seed
        # (D-007 finds no object for it, FR08).
        eml_tree_str="ops.sub(ops.mul(eml_scalar(12.0), b3_leaf()), eml_vec('node_count'))",
        category="ANSATZ",
        description="Hidden count by subtraction. " + text.hidden_note(b),
        input_params=["topology.ancestral_roots", "registry.node_count"],
        output_params=["topology.hidden_supports"],
        derivation=_derivation(
            "Subtraction of the input count from the chosen count",
            ["Take the root count 288", "Subtract the input 125",
             "163 remain"],
            ["ancestral-roots-derivation"]),
        terms={
            "N_{\\text{hidden}}": "Roots minus active count",
            "288": "Root count",
            "125": "Active count (input)",
            "163": "The difference",
        },
    )


def _e8_formula(b: text.Budget) -> Formula:
    return Formula(
        id="e8xe8-root-decomposition",
        # 240 roots of E8 (theorem) plus 48, defined as 288 - 240.
        value=288.0,
        **closed_form(('add', 240, 48)),
        label="(H.6)",
        latex=r"R_{\text{ancestral}} = |E_8| + |\tilde{E}_8| = 240 + 48 = 288",
        plain_text="R_ancestral = |E8| + |E8_tilde| = 240 + 48 = 288",
        # T4 (b): this tree writes 240 = 10·b3 and 48 = 2·b3, true only at the
        # off-path seed. 240 is the E8 root count, not a multiple of b3.
        eml_tree_str="ops.add(ops.mul(eml_scalar(10.0), b3_leaf()), ops.mul(eml_scalar(2.0), b3_leaf()))",
        category="ANSATZ",
        description="Split of the root count against E8. " + text.e8_note(b),
        input_params=["topology.e8_root_count", "topology.e8_tilde_compactified_roots"],
        output_params=["topology.ancestral_roots"],
        derivation=_derivation(
            "Remainder after removing the E8 roots",
            ["E8 has 240 roots", "48 is defined as 288 - 240",
             "So 240 + 48 = 288 restates the definition"],
            ["ancestral-roots-derivation"]),
        terms={
            "E_8": "The E8 root system (240 roots)",
            r"\tilde{E}_8": "Label for the remainder; no root system",
            "240": "Number of roots of E8",
            "48": "288 - 240",
            "288": "Root count",
        },
    )


def _pressure_formula(b: text.Budget) -> Formula:
    value = float(b.pressure)
    return Formula(
        id="pressure-divisor-formula",
        value=value,
        **closed_form(('div', ('pow', 'b3', 2), 4), {"b3": float(b.n)}),
        label="(H.7)",
        latex=r"\chi_{\text{pressure}} = \frac{b_3^2}{4} = \frac{%d^2}{4} = %g" % (b.n, value),
        plain_text="chi_pressure = b3^2 / 4 = %d^2 / 4 = %g" % (b.n, value),
        eml_tree_str="ops.div(ops.pow(eml_vec('b3'), eml_scalar(2.0)), eml_scalar(4.0))",
        category="ANSATZ" if b.pressure_holds else "FALSIFIED",
        description="Square of b₃ over four. " + text.pressure_note(b),
        input_params=["topology.elder_kads"],
        output_params=["topology.mephorash_chi"],
        derivation=_derivation(
            "A ratio compared with the effective index",
            ["Square b3 and divide by 4; the 4 is chosen",
             "Compare with chi_eff of the path in force"],
            ["g2-holonomy-metric"]),
        terms={
            r"\chi_{\text{pressure}}": "b3^2/4",
            "b_3": "Third Betti number of the seed in force",
            "4": "Chosen divisor",
        },
    )


_FORMULAS = (_so24_formula, _torsion_formula, _ancestral_formula,
             _filter_formula, _hidden_formula, _e8_formula,
             _pressure_formula)


# ------------------------------------------------------------------- section
def _head(title: str) -> ContentBlock:
    return ContentBlock(type="heading", content=title, level=3)


def _para(body: str) -> ContentBlock:
    return ContentBlock(type="paragraph", content=body)


def _numbered(title: str, formula: Formula, note: str) -> List[ContentBlock]:
    """A heading, its formula block and its note."""
    return [
        _head(title),
        ContentBlock(type="formula", content=formula.latex,
                     formula_id=formula.id, label=formula.label),
        _para(note),
    ]


def _blocks(b: text.Budget) -> List[ContentBlock]:
    notes = [
        ("H.1 SO(24) generators", text.reading_note(b)),
        ("H.2 Torsion pins", text.pins_note()),
        ("H.3 The root count", text.balance_note(b)),
        ("H.4 Active count and angle", text.filter_note(b)),
        ("H.5 Hidden count", text.hidden_note(b)),
        ("H.6 E8 and the number 48", text.e8_note(b)),
        ("H.7 b₃²/4 and the index", text.pressure_note(b)),
    ]
    blocks = [
        ContentBlock(type="heading", level=2, label="H",
                     content="The 288-Root Basis (Ancestral Symmetry Architecture)"),
        _para(text.status_note(b)),
        ContentBlock(type="table", headers=list(text.TABLE_HEADERS),
                     rows=text.table_rows(b)),
    ]
    for (title, note), build in zip(notes, _FORMULAS):
        blocks += _numbered(title, build(b), note)
    return blocks + [_head("H.8 The 4 × 6 split"), _para(text.split_note())]


# ---------------------------------------------------------------- parameters
def _parameter(path: str, name: str, status: str, description: str,
               eml: str, units: str = "count", **extra: Any) -> Parameter:
    return Parameter(path=path, name=name, units=units, status=status,
                     description=description, no_experimental_value=True,
                     eml_description=eml, **extra)


def _count_parameters(b: text.Budget) -> List[Parameter]:
    return [
        _parameter(
            "topology.ancestral_roots", "Ancestral Root Count", "FOUNDATIONAL",
            text.balance_note(b),
            "EML: eml_scalar(288.0) — total ancestral root count = 276 + 24 - 12 = 288 (SO(24) generators + shadow torsion - manifold cost)"),
        _parameter(
            "topology.torsion_per_shadow", "Torsion Pins per Shadow Brane", "FOUNDATIONAL",
            text.pins_note(),
            "EML: ops.div(eml_vec('topology.shadow_torsion_total'), eml_scalar(2.0)) — 24 pins over 2 shadow branes",
            derivation_formula="shadow-torsion-sum"),
        _parameter(
            "topology.sterile_angle", "Sterile Projection Angle", "DERIVED",
            text.filter_note(b),
            "EML: ops.mul(ops.asin(ops.div(eml_vec('registry.node_count'), eml_vec('topology.ancestral_roots'))), ops.div(eml_scalar(180.0), eml_pi())) — theta_sterile = arcsin(125/288) in degrees",
            units="degrees",
            derivation_formula="sterile-projection-filter"),
        _parameter(
            "topology.e8_root_count", "E8 Root Count", "ESTABLISHED",
            "Number of roots of the E8 root system: 240 (theorem).",
            "EML: eml_scalar(240.0) — |E8| = 240, the root count of the E8 lattice",
            derivation_formula="e8xe8-root-decomposition"),
    ]


def _derived_parameters(b: text.Budget) -> List[Parameter]:
    return [
        _parameter(
            "topology.e8_tilde_compactified_roots", "Compactified E8-tilde Roots", "DERIVED",
            text.e8_note(b),
            "EML: ops.sub(eml_vec('topology.ancestral_roots'), eml_vec('topology.e8_root_count')) — 288 - 240 = 48 compactified roots",
            derivation_formula="e8xe8-root-decomposition"),
        _parameter(
            "topology.so24_generators", "SO(24) Generators", "FOUNDATIONAL",
            text.reading_note(b),
            "EML: ops.div(ops.mul(eml_scalar(24.0), ops.sub(eml_scalar(24.0), eml_scalar(1.0))), eml_scalar(2.0)) — SO(24) generators = 24×23/2 = 276"),
        _parameter(
            "topology.shadow_torsion_total", "Total Shadow Torsion", "FOUNDATIONAL",
            "Sum of the two posited pin counts, 24. " + text.pins_note(),
            "EML: ops.add(eml_scalar(12.0), eml_scalar(12.0)) — total shadow torsion = tau_A + tau_B = 12 + 12 = 24 (12 pins per 13D shadow brane)"),
        _parameter(
            "topology.hidden_supports", "Hidden Structural Supports", "DERIVED",
            text.hidden_note(b),
            "EML: ops.sub(eml_scalar(288.0), eml_scalar(125.0)) — hidden structural supports = ancestral_roots - active_residues = 288 - 125 = 163"),
        _parameter(
            "topology.sterile_ratio", "Sterile Saturation Ratio", "DERIVED",
            "Active count over root count. " + text.filter_note(b),
            "EML: ops.div(eml_scalar(125.0), eml_scalar(288.0)) — sterile saturation ratio = active_residues / ancestral_roots = 125/288 ≈ 0.4340",
            units="dimensionless"),
    ]


# ----------------------------------------------- certificates, checks and gates
def _certificate(cert_id: str, holds: bool, assertion: str, condition: str,
                 query: str, result: Any) -> Dict[str, Any]:
    return {"id": cert_id, "assertion": assertion, "condition": condition,
            "tolerance": 0, "status": "PASS" if holds else "FAIL",
            "wolfram_query": query, "wolfram_result": str(result)}


def _certificates(b: text.Budget) -> List[Dict[str, Any]]:
    at = text.seed_name(b)
    return [
        _certificate(
            "cert-288-decomposition", b.roots == text.E8_SUM,
            "At %s, the live root count is %d, compared with 240 + 48 = 288"
            % (at, b.roots), "%d == 240 + 48" % b.roots,
            "Number of roots of E8", E8_ROOT_COUNT),
        _certificate(
            "cert-so24-generators", True,
            "SO(24) has 276 generators (theorem). At %s, the build passes "
            "n = %d and publishes %d" % (at, b.n, b.generators),
            "24 * 23 // 2 == 276", "Dimension of SO(24)", 276),
        _certificate(
            "cert-288-formula", b.closes,
            "At %s: %d + %d - %d = %d, compared with 288"
            % (at, b.generators, b.torsion, b.cost, b.roots),
            "%d + 24 - 12 == 288" % b.generators,
            "%d + 24 - 12" % b.generators, b.roots),
        _certificate(
            "cert-active-hidden-split", b.active + b.hidden == b.roots,
            "At %s: %d + %d = %d, by construction"
            % (at, b.active, b.hidden, b.roots),
            "%d + %d == %d" % (b.active, b.hidden, b.roots),
            "%d + %d" % (b.active, b.hidden), b.roots),
    ]


def _check(name: str, passed: bool, bounds: tuple,
           message: str) -> Dict[str, Any]:
    lower, upper, spread = bounds
    return {
        "name": name, "passed": bool(passed),
        "confidence_interval": {"lower": lower, "upper": upper,
                                "sigma": spread},
        "log_level": "INFO" if passed else "ERROR", "message": message,
    }


def _count_checks(b: text.Budget) -> List[Dict[str, Any]]:
    exact = (288, 288, 0.0)
    return [
        _check("root_count_288_e8", b.roots == 288, exact,
               "Live root count %d (E8 240 + 48 = 288)" % b.roots),
        _check("so24_dimension_276", b.generators == 276, (276, 276, 0.0),
               "Live generator count n(n-1)/2 = %d with n = %d (SO(24) has "
               "276)" % (b.generators, b.n)),
        _check("active_hidden_partition", b.active + b.hidden == b.roots,
               (b.roots, b.roots, 0.0),
               "%d active + %d hidden = %d, by construction"
               % (b.active, b.hidden, b.roots)),
        _check("sterile_saturation_ratio", abs(b.ratio - 0.4340) < 0.0005,
               (0.4335, 0.4345, 0.0005),
               "Live ratio %.6f (125/288 = 0.4340)" % b.ratio),
    ]


def _other_checks(b: text.Budget) -> List[Dict[str, Any]]:
    half = b.torsion // 2
    per_dim = b.torsion // 4
    return [
        _check("sterile_angle_consistency", abs(b.angle - 25.72) < 0.01,
               (25.71, 25.73, 0.01),
               "Live %s (25.72 deg at 288)" % text.angle_clause(b)),
        _check("manifold_cost_torsion_half", b.cost == half, (12, 12, 0.0),
               "Subtracted term %d = pins/2 = %d (two chosen numbers)"
               % (b.cost, half)),
        _check("root_budget_equation", b.roots == 288, (288, 288, 0.0),
               "%d + %d - %d = %d (compared with 288)"
               % (b.generators, b.torsion, b.cost, b.roots)),
        _check("torsion_isotropy_check",
               b.torsion % 4 == 0 and per_dim == 6, (6, 6, 0.0),
               "%d pins / 4 = %d, a chosen split" % (b.torsion, per_dim)),
    ]


def _gates(b: text.Budget) -> List[tuple]:
    """(gate id, assertion, result)."""
    at = text.seed_name(b)
    return [
        ("G03", "Ancestral mapping at %s: %d + 24 - 12 = %d, compared with "
         "288" % (at, b.generators, b.roots), b.closes),
        ("G06", "Shadow A/B parity: not evaluated. The 48 is a remainder and "
         "no 24/24 split is computed", False),
        ("G08", "Sterile ratio at %s: %.4f, compared with 125/288"
         % (at, b.ratio), b.ratio == text.ACTIVE / text.ROOTS),
    ]


_REFERENCES = (
    ("conway-sloane-1999", "Conway, J.H. & Sloane, N.J.A.",
     "Sphere Packings, Lattices and Groups", "1999",
     "10.1007/978-1-4757-6568-7"),
    ("adams-1996", "Adams, J.F.", "Lectures on Exceptional Lie Groups",
     "1996", "10.7208/chicago/9780226009520.001.0001"),
    ("lusztig-1993", "Lusztig, G.", "Introduction to Quantum Groups", "1993",
     "10.1007/978-0-8176-4717-9"),
    ("humphreys-1972", "Humphreys, J.E.",
     "Introduction to Lie Algebras and Representation Theory", "1972",
     "10.1007/978-1-4612-6398-2"),
)

_LEARNING = (
    ("E8 Root System", "https://en.wikipedia.org/wiki/E8_(mathematics)",
     "E8 has 240 roots. The model's 48 is defined as 288 - 240",
     "Verify |E8 roots| = 240 and rank(E8) = 8"),
    ("SO(N) Lie Group Dimensions",
     "https://en.wikipedia.org/wiki/Orthogonal_group",
     "SO(24) has 276 generators",
     "Check dim(SO(n)) = n(n-1)/2, so SO(24) = 276"),
    ("Leech Lattice and Sporadic Groups",
     "https://en.wikipedia.org/wiki/Leech_lattice",
     "Its dimension 24 matches the pin count by coincidence",
     "Leech lattice has kissing number 196560 in 24 dimensions"),
)


class AppendixH288Roots(SimulationBase):
    """
    Appendix H: the 288-root count.

    Publishes n(n-1)/2 + 24 - 12 with n = b_3, the 125 input count, and the
    difference, ratio and angle that follow. 288 is a chosen balance at n = 24.
    """

    FORMULA_REFS = [
        "so24-generators",
        "shadow-torsion-sum",
        "ancestral-roots-derivation",
        "sterile-projection-filter",
        "hidden-support-count",
        "e8xe8-root-decomposition",
        "pressure-divisor-formula",
    ]

    PARAM_REFS = [
        "topology.elder_kads",
        "topology.so24_generators",
        "topology.torsion_per_shadow",
        "topology.shadow_torsion_total",
        "topology.manifold_cost",
        "topology.ancestral_roots",
        "topology.hidden_supports",
        "registry.node_count",
    ]

    @property
    def metadata(self) -> SimulationMetadata:
        return SimulationMetadata(
            id="appendix_h_288_roots_v24_2",
            version="24.2",
            domain="appendices",
            title=TITLE,
            description=(
                "The 288-root count: what is a theorem, what is chosen, and "
                "what the build publishes on the path in force."
            ),
            section_id="H",
            subsection_id=None,
            appendix=True
        )

    @property
    def required_inputs(self) -> List[str]:
        """Registry parameters consumed by the 288-root analysis."""
        return ["geometry.elder_kads"]

    @property
    def output_params(self) -> List[str]:
        return [
            "topology.ancestral_roots",
            "topology.so24_generators",
            "topology.shadow_torsion_total",
            "topology.hidden_supports",
            "topology.sterile_ratio",
            "topology.sterile_angle",
            "topology.torsion_per_shadow",
            "topology.e8_root_count",
            "topology.e8_tilde_compactified_roots",
        ]

    @property
    def output_formulas(self) -> List[str]:
        return self.FORMULA_REFS

    def run(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """Compute the counts from the seed and the input active count."""
        n_transverse = registry.get("topology.elder_kads", default=24)
        active_residues = registry.get("registry.node_count")
        budget = root_budget(int(n_transverse))
        ancestral_roots = budget["ancestral_roots"]
        sterile_ratio = active_residues / ancestral_roots
        sterile_angle_deg = np.degrees(
            np.arcsin(active_residues / ancestral_roots))

        return {
            "topology.ancestral_roots": ancestral_roots,
            "topology.so24_generators": budget["so_generators"],
            "topology.shadow_torsion_total": budget["shadow_torsion_total"],
            "topology.hidden_supports": ancestral_roots - active_residues,
            "topology.sterile_ratio": sterile_ratio,
            "topology.sterile_angle": sterile_angle_deg,
            "topology.torsion_per_shadow": float(TORSION_PER_SHADOW),
            "topology.e8_root_count": float(E8_ROOT_COUNT),
            "topology.e8_tilde_compactified_roots": float(
                E8_TILDE_COMPACTIFIED_ROOTS),
            # Compared with the literal 288, so that it can fail.
            "validation.288_root_verified": ancestral_roots == 288,
            "topology.ancestral_group_label": budget["group_label"],
            "topology.ancestral_budget_label": budget["budget_label"],
            "validation.so24_reading_holds": budget["so24_reading_holds"],
            "topology.ancestral_reading_note": budget["reading_note"],
        }

    def run_eml(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """The EML path gives the same values."""
        return self.run(registry)

    def get_section_content(self) -> Optional[SectionContent]:
        """Return section content for Appendix H."""
        b = text.live()
        return SectionContent(
            section_id="H",
            subsection_id=None,
            title=TITLE,
            abstract=(
                "What is a theorem, what is chosen and what the build "
                "publishes in the 288-root count. " + text.reading_note(b)
            ),
            content_blocks=_blocks(b),
            formula_refs=self.FORMULA_REFS,
            param_refs=self.PARAM_REFS,
            appendix=True,
        )

    def get_formulas(self) -> List[Formula]:
        """Return formula definitions for the 288-root count."""
        b = text.live()
        return [build(b) for build in _FORMULAS]

    def get_output_param_definitions(self) -> List[Parameter]:
        """Return parameter definitions for the 288-root count."""
        b = text.live()
        return _count_parameters(b) + _derived_parameters(b)

    # -- SSOT protocol methods

    def get_certificates(self) -> list:
        """Return certificates computed on the seed in force."""
        return _certificates(text.live())

    def get_references(self) -> list:
        """Return bibliographic references."""
        keys = ("id", "authors", "title", "year", "doi")
        return [dict(zip(keys, row), type="monograph") for row in _REFERENCES]

    def get_learning_materials(self) -> list:
        """Return educational resources."""
        keys = ("topic", "url", "relevance", "validation_hint")
        return [dict(zip(keys, row)) for row in _LEARNING]

    def validate_self(self) -> dict:
        """Check the live counts against the written ones."""
        b = text.live()
        checks = _count_checks(b) + _other_checks(b)
        return {"passed": all(c["passed"] for c in checks), "checks": checks}

    def get_gate_checks(self) -> list:
        """Return gate results on the seed in force."""
        ts = datetime.now(timezone.utc).isoformat()
        return [
            {"gate_id": gate, "simulation_id": self.metadata.id,
             "assertion": assertion, "result": bool(result), "timestamp": ts}
            for gate, assertion, result in _gates(text.live())
        ]


if __name__ == "__main__":
    from metaphysica.simulations.base import PMRegistry
    registry = PMRegistry()
    sim = AppendixH288Roots()
    print(f"Simulation: {sim.metadata.title}")
    results = sim.run(registry)
    print("\n--- 288-root counts ---")
    for key, value in results.items():
        print(f"{key}: {value}")
    content = sim.get_section_content()
    if content:
        print(f"\nContent blocks: {len(content.content_blocks)}")
        print(f"Formula refs: {content.formula_refs}")
