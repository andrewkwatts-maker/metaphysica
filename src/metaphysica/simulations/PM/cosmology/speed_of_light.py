"""
The speed-of-light chain of Section 5.8: a fit, not a prediction.

The chain is c = (18/b3)(10 + b3/10)(288/163)(153/135)((288-b3)/164) 10^7
(1 + 1/28800). Its integers were chosen so that it gives the SI value of c at
b3 = 24. The registry evaluates it at the b3 in force, where it need not give c.

It is fitted: five factors carry enough chosen integers to hit one number, and
no physical reading of them is established. c is exact in SI by definition, so
its number in m/s is a choice of units and no geometry can predict it.

Board item L3-10 retires these rows. The arithmetic and the wording are in
`speed_of_light_text.py`.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.

Dedicated To:
    My Wife: Elizabeth May Watts
    Our Messiah: Jesus Of Nazareth
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from metaphysica.simulations.base import (
    ContentBlock,
    Formula,
    Parameter,
    PMRegistry,
    SectionContent,
    SimulationBase,
    SimulationMetadata,
)
from metaphysica.simulations.core.triple_helpers import closed_form
from metaphysica.simulations.PM.cosmology import speed_of_light_text as text
from metaphysica.simulations.PM.paper.results_text import _registry

CODATA_C = text.CODATA_C
CODATA_C_SIGMA_EQUIVALENT = text.BAND
TITLE = "The Speed-of-Light Chain: a Fit, Not a Prediction"
FORMULA_REFS = [
    "speed-of-light-derivation",
    "pneuma-tensioner-z6",
    "decad3-projection",
    "speed-of-light-chain",
]


def _para(content: str) -> ContentBlock:
    return ContentBlock(type="paragraph", content=content)


def _head(content: str, level: int = 4) -> ContentBlock:
    return ContentBlock(type="heading", content=content, level=level)


def _eq(content: str, formula_id: str, label: str) -> ContentBlock:
    return ContentBlock(type="formula", content=content,
                        formula_id=formula_id, label=label)


def _opening_blocks() -> List[ContentBlock]:
    return [
        _head("What the chain is", 3),
        _para("The chain writes c as a product of five factors built from b₃ "
              "and a few integers, times 10⁷. " + text.calibration()),
        _para(text.not_a_prediction()),
        _para(text.chosen_integers()),
        _eq(r"c = \frac{18}{b_3} \cdot \mathcal{S}(Z_6) \cdot "
            r"\left(\frac{288}{163}\right)\left(\frac{153}{135}\right) \cdot "
            r"\frac{288 - b_3}{164} \cdot 10^7 \cdot P_{3D}",
            "speed-of-light-derivation", "(5.60)"),
    ]


def _factor_blocks() -> List[ContentBlock]:
    return [
        _head("Factor 1: cycle fraction"),
        _para(text.cycle_note()),
        _eq(text.cycle_tex(), "harmonic-cycle-fraction", "(5.60a)"),
        _head("Factor 2: the sum Z₆·b₃ + 1/Z₆"),
        _para(text.stretch_note()),
        _eq(text.z6_tex(), "pneuma-tensioner-z6", "(5.61)"),
        _head("Factor 3: integer ratios"),
        _para(text.bulk_note()),
        _eq(text.bulk_tex(), "bulk-metric-ratio", "(5.60b)"),
        _head("Factor 4: rescaling ratio"),
        _para(text.rescaling_note()),
        _eq(text.rescaling_tex(), "metric-conversion", "(5.60c)"),
        _head("Factor 5: the added correction"),
        _para(text.projection_note()),
        _eq(text.projection_tex(), "decad3-projection", "(5.62)"),
    ]


def _result_blocks() -> List[ContentBlock]:
    live = text.live_chain()
    callout = (
        f"**Chain value:** {live.c:,.2f} m/s at b₃ = {live.b3}\n\n"
        f"**SI value:** {CODATA_C:,} m/s (exact by definition)\n\n"
        f"**Difference:** {live.gap:,.2f} m/s, {text.band_place(live)} "
        f"the {text.BAND} m/s band")
    return [
        _head("Result", 3),
        _eq(text.assembly_tex(), "speed-of-light-chain", "(5.63)"),
        _para(f"{text.live_result()} {text.verdict()} {text.neighbours()}"),
        ContentBlock(type="callout",
                     callout_type="success" if live.inside else "warning",
                     title="Comparison with the SI value", content=callout),
    ]


def _derivation_steps() -> List[Dict[str, str]]:
    live = text.live_chain()
    rows = [
        ("Cycle fraction, with the fixed 18 over the b₃ in force",
         text.cycle_tex()),
        ("The ratio Z₆", text.z6_tex()),
        ("Second factor; the first term is 10 on every seed",
         text.stretch_tex()),
        ("Product of two chosen integer ratios", text.bulk_tex()),
        ("Third ratio; not a derived Weyl factor", text.rescaling_tex()),
        ("Correction added to close the gap at the fitted seed",
         text.projection_tex()),
        ("Product with the unit scale 10⁷", text.assembly_tex()),
        ("Difference from the exact SI value, %s the %d m/s band"
         % (text.band_place(live), text.BAND), text.comparison_tex()),
    ]
    return [{"description": d, "formula": f} for d, f in rows]


def _derivation_terms() -> Dict[str, Any]:
    live = text.live_chain()
    return {
        "c": f"Chain value ({live.c:,.2f} m/s)",
        "C_geo": f"Cycle fraction 18/b₃ = {live.c_geo:.4f}",
        "S_f": f"Z₆·b₃ + 1/Z₆ = {live.stretch:g}",
        "B_v": f"(288/163)·(153/135) = {live.bulk:.6f}",
        r"\chi_{gc}": f"(288 - b₃)/164 = {live.chi:.6f}",
        "P_3D": f"1 + 1/28800 = {live.proj:.10f}",
        r"b_3": {"description": "Third Betti number in force",
                 "value": live.b3},
        "N_root": {"description": "Chosen integer (not a root count)",
                   "value": text.N_ROOT},
        "Z_6": f"10/b₃ = {live.z6:.4f}",
    }


def _derivation_formula() -> Formula:
    live = text.live_chain()
    inputs = ["topology.elder_kads", "topology.ancestral_roots",
              "topology.hidden_supports"]
    return Formula(
        id="speed-of-light-derivation",
        value=float(live.c),
        **closed_form(
            ('mul', ('div', 18, 'b3'),
             ('mul', ('add', 10, ('div', 'b3', 10)),
              ('mul', ('mul', ('div', 288, 163), ('div', 153, 135)),
               ('mul', ('div', ('sub', 288, 'b3'), ('add', 163, 1)),
                ('mul', 10000000, ('add', 1, ('div', 1, 28800))))))),
        ),
        label="(5.60)",
        latex=r"c = \frac{\Delta_{\text{eff}}}{b_3} \cdot \mathcal{S}(Z_6) \cdot \frac{N_{\text{root}}}{N_{\text{bdy}}} \cdot \frac{N_{\text{shadow}}}{N_{\text{vis}}} \cdot \frac{N_{\text{root}} - b_3}{N_{\text{bdy}} + 1} \cdot 10^7 \cdot P_{3D}",
        plain_text="c = (Δ_eff/b₃) · S(Z₆) · (N_root/N_bdy)(N_shadow/N_vis) · (N_root-b₃)/(N_bdy+1) · 10⁷ · P_3D",
        category="FITTED",
        description=f"A fit, not a prediction. {text.calibration()} {text.live_result()}",
        eml_latex=(
            r"c = \mathrm{ops.mul}(C_{\text{geo}},\; \mathrm{ops.mul}(S_f,\; \mathrm{ops.mul}(B_v,\; "
            r"\mathrm{ops.mul}(\chi_{gc},\; \mathrm{ops.mul}(10^7,\; P_{3D})))))"
        ),
        eml_tree_str=(
            "# Speed of light chain in EML operator tree:\n"
            "# C_geo = ops.div(eml_scalar(18.0), b3_leaf())  # 18/b₃\n"
            "# S_f   = ops.add(eml_scalar(10.0), ops.div(b3_leaf(), eml_scalar(10.0)))  # Z₆·b₃ + 1/Z₆\n"
            "# B_v   = ops.mul(ops.div(eml_scalar(288.0), eml_scalar(163.0)), ops.div(eml_scalar(153.0), eml_scalar(135.0)))\n"
            "# chi_gc = ops.div(ops.sub(eml_scalar(288.0), b3_leaf()), ops.add(eml_scalar(163.0), eml_scalar(1.0)))\n"
            "# P_3D  = ops.add(eml_scalar(1.0), ops.inv(eml_scalar(28800.0)))\n"
            "# c = ops.mul(C_geo, ops.mul(S_f, ops.mul(B_v, ops.mul(chi_gc, ops.mul(eml_scalar(1e7), P_3D)))))"
        ),
        eml_description=(
            "EML: ops.mul(C_geo, ops.mul(S_f, ops.mul(B_v, ops.mul(chi_gc, "
            "ops.mul(1e7, P_3D))))) — a fitted product of five factors"
        ),
        inputParams=inputs,
        outputParams=["cosmology.speed_of_light_derived"],
        input_params=inputs,
        output_params=["cosmology.speed_of_light_derived"],
        derivation={
            "steps": _derivation_steps(),
            "references": [
                "SI: c = 299,792,458 m/s, exact by definition since 1983",
                text.live_result(),
            ],
            "method": "fitted_integer_product",
            "parentFormulas": ["pneuma-tensioner-z6", "decad3-projection"],
        },
        terms=_derivation_terms(),
    )


def _cycle_formula() -> Formula:
    live = text.live_chain()
    return Formula(
        id="harmonic-cycle-fraction",
        value=float(live.c_geo),
        **closed_form(('div', 18, 'b3')),
        label="(5.60a)",
        latex=text.cycle_tex(),
        plain_text=f"C_geo = 18/b₃ = 18/{live.b3} = {live.c_geo:.4f}",
        eml_tree_str="ops.div(eml_scalar(18.0), eml_vec('topology.elder_kads'))",
        eml_description=(
            "EML: ops.div(eml_scalar(18.0), eml_vec('topology.elder_kads')) "
            "— C_geo = 18/b3 with the chosen 18"),
        category="FITTED",
        description="A chosen 18 over b₃. " + text.cycle_note(),
        inputParams=["topology.elder_kads"],
        outputParams=[],
        input_params=["topology.elder_kads"],
        output_params=[],
        derivation={
            "steps": [
                {"description": "b₃ in force", "formula": rf"b_3 = {live.b3}"},
                {"description": "The 18 is 153 − 135, a chosen difference",
                 "formula": r"\Delta_{\text{eff}} = 153 - 135 = 18"},
                {"description": "Cycle fraction", "formula": text.cycle_tex()},
            ],
            "method": "fitted_integer_ratio",
        },
        terms={
            "C_geo": f"18/b₃ = {live.c_geo:.4f}",
            "b_3": {"description": "Third Betti number in force",
                    "value": live.b3},
        },
    )


def _bulk_formula() -> Formula:
    live = text.live_chain()
    return Formula(
        id="bulk-metric-ratio",
        value=float(live.bulk),
        **closed_form(('mul', ('div', 288, 163), ('div', 153, 135))),
        label="(5.60b)",
        latex=text.bulk_tex(),
        plain_text=f"B_v = (288/163)·(153/135) = {live.bulk:.5f}",
        eml_tree_str=(
            "ops.mul(ops.div(eml_vec('topology.ancestral_roots'), eml_vec('topology.hidden_supports')), ops.div(eml_scalar(153.0), eml_scalar(135.0)))"
        ),
        eml_description=(
            "EML: ops.mul(ops.div(eml_vec('topology.ancestral_roots'), eml_vec('topology.hidden_supports')), ops.div(eml_scalar(153.0), eml_scalar(135.0))) — B_v = (288/163)(153/135)"
        ),
        category="FITTED",
        description="Two chosen integer ratios. " + text.bulk_note() + " " + text.chosen_integers(),
        inputParams=["topology.ancestral_roots"],
        outputParams=[],
        input_params=["topology.ancestral_roots"],
        output_params=[],
        derivation={
            "steps": [
                {"description": "Chosen integers, with 288 = 135 + 153",
                 "formula": r"288,\; 163,\; 153,\; 135"},
                {"description": "First ratio",
                 "formula": r"288/163 = %.5f" % (288 / 163)},
                {"description": "Product", "formula": text.bulk_tex()},
            ],
            "method": "fitted_root_decomposition",
        },
        terms={
            "N_root": {"description": "Chosen integer", "value": text.N_ROOT},
            "N_bdy": {"description": "Chosen integer", "value": text.N_BDY},
            "N_shadow": {"description": "Chosen integer", "value": text.N_SHADOW},
            "N_vis": {"description": "Chosen integer", "value": text.N_VIS},
        },
    )


def _rescaling_formula() -> Formula:
    live = text.live_chain()
    top = text.N_ROOT - live.b3
    return Formula(
        id="metric-conversion",
        value=float(live.chi),
        **closed_form(('div', ('sub', 288, 'b3'), ('add', 163, 1))),
        label="(5.60c)",
        latex=text.rescaling_tex(),
        plain_text=f"χ_gc = (288-{live.b3})/(163+1) = {top}/164 = {live.chi:.5f}",
        eml_tree_str=(
            "ops.div(ops.sub(eml_vec('topology.ancestral_roots'), eml_vec('topology.elder_kads')), ops.add(eml_vec('topology.hidden_supports'), eml_scalar(1.0)))"
        ),
        eml_description=(
            "EML: ops.div(ops.sub(eml_vec('topology.ancestral_roots'), eml_vec('topology.elder_kads')), ops.add(eml_vec('topology.hidden_supports'), eml_scalar(1.0))) — chi_gc = (288-b3)/164"
        ),
        category="FITTED",
        description="A third chosen ratio. " + text.rescaling_note(),
        inputParams=["topology.ancestral_roots", "topology.elder_kads"],
        outputParams=[],
        input_params=["topology.ancestral_roots", "topology.elder_kads"],
        output_params=[],
        derivation={
            "steps": [
                {"description": "Numerator", "formula": rf"288 - {live.b3} = {top}"},
                {"description": "Denominator", "formula": r"163 + 1 = 164"},
                {"description": "Ratio", "formula": text.rescaling_tex()},
            ],
            "method": "fitted_integer_ratio",
        },
        terms={r"\chi_{gc}": f"{top}/164 = {live.chi:.5f}"},
    )


def _z6_formula() -> Formula:
    live = text.live_chain()
    return Formula(
        id="pneuma-tensioner-z6",
        value=float(live.z6),
        **closed_form(('div', 10, 'b3')),
        label="(5.61)",
        latex=text.z6_tex(),
        plain_text=f"Z₆ = 10/b₃ = 10/{live.b3} = {live.z6:.4f}",
        category="FITTED",
        description="A chosen 10 over b₃. " + text.stretch_note(),
        inputParams=["topology.elder_kads"],
        outputParams=[],
        input_params=["topology.elder_kads"],
        output_params=[],
        derivation={
            "steps": [
                {"description": "The chosen 10 over b₃ in force",
                 "formula": text.z6_tex()},
                {"description": "Its use in the second factor",
                 "formula": text.stretch_tex()},
            ],
            "method": "ratio_definition",
        },
        terms={"Z_6": f"10/b₃ = {live.z6:.4f}",
               "D_10": "Chosen integer 10"},
        eml_tree_str="ops.div(eml_scalar(10.0), eml_vec('b3'))",
        eml_description="EML: Z_6 = D_10 / b3 = 10 / b3, with a chosen D_10",
    )


def _projection_formula() -> Formula:
    live = text.live_chain()
    return Formula(
        id="decad3-projection",
        value=float(live.proj),
        **closed_form(('add', 1, ('div', 1, 28800))),
        label="(5.62)",
        latex=text.projection_tex(),
        plain_text=f"P_3D = 1 + 1/28800 = {live.proj:.10f}",
        category="FITTED",
        description="A correction added to close the gap. " + text.projection_note(),
        inputParams=["topology.ancestral_roots"],
        outputParams=["cosmology.spatial_projection"],
        input_params=["topology.ancestral_roots"],
        output_params=["cosmology.spatial_projection"],
        derivation={
            "steps": [
                {"description": "Chosen sum", "formula": r"135 + 153 = 288"},
                {"description": "Square of the chosen 10",
                 "formula": r"10^2 = 100"},
                {"description": "Denominator",
                 "formula": r"288 \times 100 = 28800"},
                {"description": "Factor", "formula": text.projection_tex()},
            ],
            "method": "added_correction",
            "parentFormulas": ["pneuma-tensioner-z6"],
        },
        terms={
            "P_3D": f"1 + 1/28800 = {live.proj:.10f}",
            "288": "Chosen integer",
            "D_10": "Chosen integer 10",
        },
        eml_tree_str=(
            "ops.add(eml_scalar(1.0), ops.inv(ops.mul(eml_vec('N_root'), ops.pow(eml_scalar(10.0), eml_scalar(2.0)))))"
        ),
        eml_description=(
            "EML: P_3D = 1 + 1/(N_root * D_10^2) = 1 + 1/(288 * 100)"
        ),
    )


def _chain_formula() -> Formula:
    live = text.live_chain()
    inputs = ["topology.elder_kads", "topology.ancestral_roots"]
    return Formula(
        id="speed-of-light-chain",
        label="(5.63)",
        latex=text.assembly_tex(),
        plain_text=f"c = {live.c:,.2f} m/s",
        category="FITTED",
        description=f"The chain evaluated. {text.live_result()} {text.verdict()}",
        inputParams=inputs,
        outputParams=["cosmology.speed_of_light_derived"],
        input_params=inputs,
        output_params=["cosmology.speed_of_light_derived"],
        derivation={
            "steps": [
                {"description": "First factor C_geo = 18/b₃",
                 "formula": rf"r_{{geo}} = \frac{{18}}{{b_3}} = {live.c_geo:.4f}"},
                {"description": "Second and third factors",
                 "formula": rf"f_{{stretch}} = {live.stretch:g}, \quad \eta_{{bulk}} = {live.bulk:.5f}"},
                {"description": "Product with the rescaling ratio, 10⁷ and P_3D",
                 "formula": r"c = r_{geo} \times f_{stretch} \times \eta_{bulk} \times \kappa \times 10^7 \times P_{spatial}"},
            ],
            "references": ["PM Section 5.8 - the speed-of-light chain"],
            "method": "fitted_integer_product",
            "parentFormulas": FORMULA_REFS[:3],
        },
        terms={
            "c": f"Chain value = {live.c:,.2f} m/s",
            "variance": f"Difference from the SI value = {live.gap:,.2f} m/s",
            "accuracy": f"Accuracy = {live.accuracy:.5f}%",
        },
        eml_tree_str=(
            "ops.mul(eml_vec('c_geo'), ops.mul(eml_vec('S_f'), ops.mul(eml_vec('B_v'), ops.mul(eml_vec('chi_gc'), ops.mul(eml_vec('scale_e7'), eml_vec('P_3D'))))))"
        ),
        eml_description=(
            "EML: c = c_geo * S_f * B_v * chi_gc * 10^7 * P_3D — the fitted product"
        ),
    )


def _speed_parameter() -> Parameter:
    return Parameter(
        path="cosmology.speed_of_light_derived",
        name="Derived Speed of Light",
        units="m/s",
        status="PREDICTED",
        description=(
            f"A fit, not a prediction. {text.calibration()} "
            f"{text.live_result()}"),
        derivation_formula="speed-of-light-derivation",
        experimental_bound=float(CODATA_C),
        bound_type="central_value",
        bound_source="CODATA2022",
        uncertainty=float(CODATA_C_SIGMA_EQUIVALENT),
        scoring_exclusion="UNIT_CHECK",
        scoring_exclusion_reason=(
            "D-027 ruling 3: c is exact in SI (299,792,458 m/s by "
            "definition since 1983), so this row checks unit "
            "consistency and is not a prediction."),
        eml_description=(
            "EML: ops.mul(eml_vec('C_geo'), ops.mul(eml_vec('S_f'), ops.mul(eml_vec('B_v'), ops.mul(eml_vec('chi_gc'), ops.mul(eml_scalar(1e7), eml_vec('P_3D')))))) — c = C_geo × S_f × B_v × chi_gc × 10⁷ × P_3D, a fitted product. "
            + text.calibration()),
    )


def _validation_parameters() -> List[Parameter]:
    live = text.live_chain()
    return [
        Parameter(
            path="cosmology.c_variance_ms",
            name="Speed of Light Variance",
            units="m/s",
            status="VALIDATION",
            description=(
                f"Absolute difference between the chain and the SI value of c: "
                f"{live.gap:,.2f} m/s."),
            no_experimental_value=True,
            eml_description="EML: ops.abs(ops.sub(eml_vec('cosmology.speed_of_light_derived'), eml_scalar(299792458.0))) — |c_derived − c_CODATA| in m/s"
        ),
        Parameter(
            path="cosmology.c_accuracy_percent",
            name="Speed of Light Accuracy",
            units="percent",
            status="VALIDATION",
            description=f"Chain value against the SI value: {live.accuracy:.5f}%.",
            no_experimental_value=True,
            eml_description="EML: ops.mul(ops.sub(eml_scalar(1.0), ops.div(eml_vec('cosmology.c_variance_ms'), eml_scalar(299792458.0))), eml_scalar(100.0)) — (1 − |Δc|/c_CODATA) × 100%"
        ),
        Parameter(
            path="cosmology.c_sigma_deviation",
            name="Speed of Light Sigma Deviation",
            units="sigma",
            status="VALIDATION",
            description=(
                f"The difference in units of this section's {text.BAND} m/s band "
                f"(a convention; c has no σ): {live.bands:,.2f}, "
                f"{text.band_place(live)} the band."),
            no_experimental_value=True,
            eml_description="EML: ops.div(eml_vec('cosmology.c_variance_ms'), eml_scalar(300.0)) — |Δc| / (300 m/s), the section's band"
        ),
        Parameter(
            path="cosmology.spatial_projection",
            name="Spatial Projection Factor P_3D",
            units="dimensionless",
            status="DERIVED",
            description=text.projection_note(),
            derivation_formula="decad3-projection",
            no_experimental_value=True,
            eml_description="EML: ops.add(eml_scalar(1.0), ops.inv(ops.mul(eml_scalar(288.0), ops.pow(eml_scalar(10.0), eml_scalar(2.0))))) — P_3D = 1 + 1/(N_root × D_10²) = 1 + 1/28800"
        ),
    ]


class SpeedOfLightV17(SimulationBase):
    """The fitted speed-of-light chain of Section 5.8."""

    def __init__(self):
        """Initialize speed of light simulation."""
        self.c_derived = None
        self.variance_ms = None
        self.accuracy_percent = None
        self.spatial_projection = None

    @property
    def metadata(self) -> SimulationMetadata:
        """Return simulation metadata."""
        return SimulationMetadata(
            id="speed_of_light_v17_2",
            version="17.2",
            domain="cosmology",
            title=TITLE,
            description=(
                f"A fitted chain, not a prediction. {text.calibration()} "
                f"{text.live_result()}"),
            section_id="5",
            subsection_id="5.8"
        )

    @property
    def required_inputs(self) -> List[str]:
        """The live b_3; its presence shows the geometric anchors are loaded."""
        return ["topology.elder_kads"]

    @property
    def output_params(self) -> List[str]:
        """Return output parameter paths."""
        return [
            "cosmology.speed_of_light_derived",  # Derived c in m/s
            "cosmology.c_variance_ms",           # Variance from CODATA in m/s
            "cosmology.c_accuracy_percent",      # Accuracy percentage
            "cosmology.c_sigma_deviation",       # Sigma-equivalent deviation
            "cosmology.spatial_projection",      # P_3D
        ]

    @property
    def output_formulas(self) -> List[str]:
        """Return formula IDs this simulation provides."""
        return list(FORMULA_REFS)

    def run(self, registry: PMRegistry) -> Dict[str, Any]:
        """Return the chain's values, read from the formulas registry."""
        self.validate_inputs(registry)
        source = _registry()
        self.c_derived = source.speed_of_light_derived
        self.spatial_projection = source.spatial_projection
        self.variance_ms = abs(self.c_derived - CODATA_C)
        self.accuracy_percent = (1 - self.variance_ms / CODATA_C) * 100
        return {
            "cosmology.speed_of_light_derived": self.c_derived,
            "cosmology.c_variance_ms": self.variance_ms,
            "cosmology.c_accuracy_percent": self.accuracy_percent,
            "cosmology.c_sigma_deviation":
                self.variance_ms / CODATA_C_SIGMA_EQUIVALENT,
            "cosmology.spatial_projection": self.spatial_projection,
        }

    def run_eml(self, registry: 'PMRegistry') -> Dict[str, Any]:
        """EML Math path: the same values as `run`."""
        return self.run(registry)

    def get_section_content(self) -> Optional[SectionContent]:
        """Return section content for the paper."""
        return SectionContent(
            section_id="5",
            subsection_id="5.8",
            title=TITLE,
            abstract=(
                f"A chain of five factors built from b₃ and chosen integers. "
                f"{text.calibration()} {text.live_result()} It is a fit, not "
                f"a prediction of c."),
            content_blocks=(
                _opening_blocks() + _factor_blocks() + _result_blocks()),
            formula_refs=list(FORMULA_REFS),
            param_refs=[
                "cosmology.speed_of_light_derived",
                "cosmology.c_variance_ms",
                "cosmology.c_sigma_deviation",
                "cosmology.spatial_projection",
            ]
        )

    def get_formulas(self) -> List[Formula]:
        """Return the formulas of the section."""
        return [
            _derivation_formula(),
            _cycle_formula(),
            _bulk_formula(),
            _rescaling_formula(),
            _z6_formula(),
            _projection_formula(),
            _chain_formula(),
        ]

    def get_output_param_definitions(self) -> List[Parameter]:
        """Return parameter definitions for outputs."""
        return [_speed_parameter()] + _validation_parameters()

    def get_foundations(self) -> List[Dict[str, str]]:
        """Return foundational concepts this simulation depends on."""
        live = text.live_chain()
        return [
            {
                "id": "gnostic-constants",
                "title": "The chain's chosen integers",
                "category": "topology",
                "description": text.chosen_integers()
            },
            {
                "id": "pneuma-tensioner",
                "title": "The ratio Z₆",
                "category": "topology",
                "description": f"Z₆ = 10/b₃ = 10/{live.b3}, with a chosen 10"
            },
            {
                "id": "decad3-engine",
                "title": "The correction P_3D",
                "category": "topology",
                "description": text.projection_note()
            },
            {
                "id": "speed-of-light-definition",
                "title": "Speed of Light (SI)",
                "category": "physics",
                "description": "c = 299,792,458 m/s exactly by definition (since 1983)"
            },
        ]

    def get_references(self) -> List[Dict[str, Any]]:
        """Return scientific references for this simulation."""
        return [
            {
                "id": "codata2022",
                "authors": "Mohr, P.J., Newell, D.B., Taylor, B.N., Tiesinga, E.",
                "title": "CODATA Recommended Values of the Fundamental Physical Constants: 2022",
                "year": 2025,
                "journal": "Rev. Mod. Phys.",
                "volume": "97",
                "pages": "025002",
                "doi": "10.1103/RevModPhys.97.025002",
                "url": "https://doi.org/10.1103/RevModPhys.97.025002",
                "notes": "c = 299,792,458 m/s (exact by SI definition since 1983; the 2019 revision kept it)",
            },
            {
                "id": "bipm2019",
                "authors": "BIPM",
                "title": "SI Brochure: The International System of Units (9th edition)",
                "publisher": "Bureau International des Poids et Mesures",
                "year": 2019,
                "url": "https://www.bipm.org/en/publications/si-brochure",
                "notes": "The 2019 revision; c was already exact from the 1983 definition of the metre"
            },
            {
                "id": "kaluza1921",
                "authors": "Kaluza, T.",
                "title": "Zum Unitaetsproblem der Physik",
                "journal": "Sitzungsberichte der Preussischen Akademie der Wissenschaften",
                "year": 1921,
                "url": "https://arxiv.org/abs/1803.08616",
                "notes": "Original Kaluza-Klein extra-dimension proposal (English translation)"
            },
            {
                "id": "joyce2000",
                "authors": "Joyce, D.D.",
                "title": "Compact Manifolds with Special Holonomy",
                "year": 2000,
                "publisher": "Oxford University Press",
                "doi": "10.1093/oso/9780198506010.001.0001",
                "url": "https://doi.org/10.1093/oso/9780198506010.001.0001",
                "notes": "Foundational text on G2 holonomy manifolds and compactification geometry",
            },
            {
                "id": "hamilton1982",
                "authors": "Hamilton, R.S.",
                "title": "Three-manifolds with positive Ricci curvature",
                "journal": "Journal of Differential Geometry",
                "volume": "17",
                "pages": "255-306",
                "year": 1982,
                "doi": "10.4310/jdg/1214436922",
                "notes": "Introduction of the Ricci flow; no Ricci flow is computed in this section"
            },
        ]

    def get_certificates(self) -> List[Dict[str, Any]]:
        """Return certificate assertions for the chain."""
        live = text.live_chain()
        place = f"{text.band_place(live)} the {text.BAND} m/s band"
        return [
            {
                "id": "CERT_C_ACCURACY_99999",
                "assertion": (
                    f"The chain gives c = {live.c:,.2f} m/s, {live.gap:,.2f} "
                    f"m/s from the SI value ({live.accuracy:.5f}%)"),
                "condition": f"abs({live.c:.0f} - {CODATA_C}) / {CODATA_C} < 0.0001",
                "tolerance": 0.0001,
                "status": "PASS" if live.accuracy > 99.99 else "FAIL",
                "wolfram_query": f"abs({live.c:.2f} - {CODATA_C}) / {CODATA_C}",
                "wolfram_result": f"{live.gap / CODATA_C:.8f}",
                "sector": "cosmology"
            },
            {
                "id": "CERT_C_SIGMA_EQUIV",
                "assertion": (
                    f"The difference is {live.bands:.2f} band units, {place} "
                    f"(a convention of this section; c has no σ)"),
                "condition": f"{live.bands:.4f} < 1.0",
                "tolerance": 1.0,
                "status": "PASS" if live.inside else "FAIL",
                "wolfram_query": f"abs({live.c:.2f} - {CODATA_C}) / {text.BAND}",
                "wolfram_result": f"{live.bands:.4f}",
                "sector": "cosmology"
            },
        ]

    def get_learning_materials(self) -> List[Dict[str, Any]]:
        """Return educational resources."""
        return [
            {
                "topic": "Speed of Light in Vacuum",
                "url": "https://en.wikipedia.org/wiki/Speed_of_light",
                "relevance": (
                    "c = 299,792,458 m/s is exact by SI definition. "
                    f"{text.calibration()} {text.neighbours()}"),
                "validation_hint": (
                    "Change b₃ by one in the chain and compare. A match at one "
                    "fitted value is not a prediction.")
            },
            {
                "topic": "SI Unit Redefinition (2019)",
                "url": "https://en.wikipedia.org/wiki/2019_redefinition_of_the_SI_base_units",
                "relevance": text.not_a_prediction(),
                "validation_hint": (
                    "Check that the metre has been defined from c and the second "
                    "since 1983, and that c has no measurement uncertainty.")
            },
        ]

    def validate_self(self) -> Dict[str, Any]:
        """Check the chain's value and its correction factor."""
        live = text.live_chain()
        order_ok = 2.9e8 < live.c < 3.1e8
        acc_ok = live.accuracy > 99.99
        sp_ok = abs(live.proj - 1.0) < 0.001
        checks = [
            _check("c in correct order of magnitude (2.9-3.1 x 10^8 m/s)",
                   order_ok, (2.9e8, 3.1e8, 0.0), "ERROR",
                   f"c_derived = {live.c:,.2f} m/s"),
            _check("Accuracy > 99.99%", acc_ok,
                   (CODATA_C - 300, CODATA_C + 300, live.bands), "WARNING",
                   f"Accuracy = {live.accuracy:.5f}%, variance = "
                   f"{live.gap:,.2f} m/s"),
            _check("Spatial projection factor P_3D near unity", sp_ok,
                   (0.999, 1.001, 0.0), "WARNING", f"P_3D = {live.proj:.10f}"),
        ]
        return {"passed": all(c["passed"] for c in checks), "checks": checks}

    def get_gate_checks(self) -> List[Dict[str, Any]]:
        """Return the gate check for the chain."""
        live = text.live_chain()
        return [
            {
                "gate_id": "G05_metric_continuity",
                "simulation_id": self.metadata.id,
                "assertion": (
                    f"Chain value c = {live.c:,.2f} m/s is "
                    f"{text.band_place(live)} the {text.BAND} m/s band "
                    f"({live.bands:.2f} band units)"),
                "result": "PASS" if live.inside else "FAIL",
                "timestamp": datetime.now().isoformat(),
                "details": {
                    "c_derived": live.c,
                    "c_codata": CODATA_C,
                    "variance_ms": live.gap,
                    "accuracy_percent": live.accuracy,
                    "sigma_equivalent": live.bands,
                }
            },
        ]


def _check(name: str, passed: bool, interval: tuple, bad: str,
           message: str) -> Dict[str, Any]:
    lower, upper, sig = interval
    return {
        "name": name,
        "passed": passed,
        "confidence_interval": {"lower": lower, "upper": upper, "sigma": sig},
        "log_level": "INFO" if passed else bad,
        "message": message,
    }


if __name__ == "__main__":
    print(text.calibration())
    print(text.live_result())
    print(text.verdict())
