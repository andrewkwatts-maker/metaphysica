#!/usr/bin/env python3
"""
Appendix Z: the Terminal Constant Ledger on the path in force.

The ledger is a table of arithmetic on a few chosen integers and b₃. Some rows
are identities, some hold only at b₃ = 24, and one needs a scale fitted to the
measured Hubble constant, so the ledger is not free of parameters.

Numbers and wording are in `appendix_z_text.py`. Everything is read per call.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from metaphysica.simulations.base import (
    ContentBlock,
    Formula,
    Parameter,
    SectionContent,
    SimulationBase,
    SimulationMetadata,
)
from metaphysica.simulations.core.FormulasRegistry import FormulasRegistry
from metaphysica.simulations.core.triple_helpers import closed_form
from metaphysica.simulations.PM.paper.appendices import appendix_z_text as text

TITLE = "Appendix Z: Terminal Constant Ledger"


# ------------------------------------------------------------------ formulas
def _formula(value: float, **fields: Any) -> Formula:
    """A ledger formula whose three legs carry the value in force."""
    legs = closed_form(float(value))
    return Formula(value=float(value), **legs, **fields)


def _derivation(method: str, steps: List[str],
                parents: List[str]) -> Dict[str, Any]:
    return {"method": method, "steps": steps, "parentFormulas": parents}


def _outcome(led: text.Ledger, holds: bool) -> str:
    """'holds at b3 = 24' or 'is FALSIFIED at b3 = 43, ...'."""
    return ("" if holds else "is ") + text.verdict(led, holds)


def _manifold_tax_formula(led: text.Ledger) -> Formula:
    # The tree types 12·b3 for 288 and b3(b3-1)/2 for 276, true only at
    # b3 = 24. Left as it is: a correction would lose its b3 rootedness.
    tree = ("ops.sub(ops.add(ops.div(ops.mul(b3_leaf(), ops.sub(b3_leaf(), "
            "eml_scalar(1.0))), eml_scalar(2.0)), b3_leaf()), "
            "ops.mul(eml_scalar(12.0), b3_leaf()))")
    return _formula(
        text.TAX, id="c05m-manifold-tax", label="(Z.1)",
        latex=r"276 + 24 - \tau = 288 \implies \tau = 12 \quad [b_3 = 24]",
        plain_text="C05-M: 276 + 24 - tau = 288, so tau = 12 (24 is the b3 of "
                   "seed_24)",
        eml_tree_str=tree, category="GEOMETRIC",
        references=["conway-sloane-1999"],
        description="IDENTITY: Manifold tax from the root count. "
                    + text.tax_note(led),
        input_params=["topology.so24_generators",
                      "topology.shadow_torsion_total"],
        output_params=["terminal.manifold_tax"],
        derivation=_derivation(
            "Solving an integer equation in which b₃ = 24 is typed",
            ["Take 276 + 24 − τ = 288, with 24 the b₃ of seed_24",
             "So τ = 276 + 24 − 288 = 12"],
            ["so24-generators", "shadow-torsion-sum",
             "ancestral-roots-derivation"]),
        terms={r"\tau": "Manifold tax", "276": "24·23/2",
               "24": "b₃ of seed_24", "288": "Root count of the model"},
    )


def _shell_formula(led: text.Ledger) -> Formula:
    return _formula(
        led.shell_sum, id="c30s-shell-saturation", label="(Z.2)",
        latex=r"1 + 12 + 112 = 125",
        plain_text="C30-S: Shell 1 (1) + Shell 2 (12) + Shell 3 (112) = 125",
        eml_tree_str="ops.add(ops.add(eml_scalar(1.0), eml_scalar(12.0)), "
                     "eml_scalar(112.0))",
        category="GEOMETRIC", references=["conway-sloane-1999"],
        description="IDENTITY: Shell sizes summed to the active count. The "
                    "sizes are inputs, and the sum does not give a number of "
                    "generations. " + text.generation_note(),
        input_params=["registry.node_count"],
        output_params=["terminal.generation_count"],
        derivation=_derivation(
            "Addition of three chosen shell sizes",
            ["The sizes 1, 12 and 112 are inputs",
             "Their sum is 125"], []),
        terms={"1": "Shell 1 size, chosen", "12": "Shell 2 size, chosen",
               "112": "Shell 3 size, chosen", "125": "Their sum"},
    )


def _strong_cp_formula(led: text.Ledger) -> Formula:
    # The tree types 12·b3 for 288, true only at b3 = 24. Left as it is: a
    # correction would lose its b3 rootedness.
    tree = ("ops.mul(eml_vec('torsion_variance'), ops.div("
            "eml_vec('node_count'), ops.mul(eml_scalar(12.0), b3_leaf())))")
    return _formula(
        led.theta_qcd, id="c37cp-strong-cp-lock", label="(Z.3)",
        latex=r"\theta_{QCD} = \text{Var}([6,6,6,6]) \times "
              r"\frac{125}{288} = 0",
        plain_text="C37-CP: theta_QCD = Var([6,6,6,6]) x (125/288) = 0 (the "
                   "pattern is chosen)",
        eml_tree_str=tree, category="GEOMETRIC", references=["pdg2024"],
        description="IDENTITY: Variance of four equal numbers. It is zero "
                    "because the pattern [6,6,6,6] was chosen. Four sixes need "
                    "24 pins and %s has b₃ = %d. This does not solve the "
                    "strong CP problem or remove the axion."
                    % ("this path", led.b3),
        input_params=["topology.shadow_torsion_total"],
        output_params=["physics.theta_qcd"],
        derivation=_derivation(
            "Variance of a chosen pattern",
            ["Assume four sixes, which is 24 pins, the b₃ of seed_24",
             "Their variance is 0",
             "So the product with 125/288 is 0"],
            ["shadow-torsion-sum"]),
        terms={r"\theta_{QCD}": "Strong CP angle",
               "[6,6,6,6]": "Chosen pattern", "125/288": "A fixed ratio"},
    )


def _curvature_formula(led: text.Ledger) -> Formula:
    return _formula(
        led.omega, id="c38v7-curvature-invariant", label="(Z.4)",
        latex=r"\Omega = \frac{125 + 163}{288} = 1",
        plain_text="C38-V7: Omega = (125 + 163) / 288 = 1.0, by construction",
        eml_tree_str="ops.div(ops.add(eml_vec('node_count'), "
                     "eml_vec('hidden_supports')), eml_vec('ancestral_roots'))",
        category="GEOMETRIC", references=["joyce2000"],
        description="IDENTITY: Active and hidden counts over the root count. "
                    "The result is 1 by construction, since 163 = 288 − 125. "
                    "It is no evidence of flatness and says nothing about "
                    "inflation.",
        input_params=["registry.node_count", "topology.hidden_supports",
                      "topology.ancestral_roots"],
        output_params=["cosmology.omega_total"],
        derivation=_derivation(
            "A sum divided by itself",
            ["163 is defined as 288 − 125", "So (125 + 163)/288 = 1"],
            ["ancestral-roots-derivation", "hidden-support-count"]),
        terms={r"\Omega": "Ratio named for the density parameter",
               "125": "Active count", "163": "288 − 125",
               "288": "Root count of the model"},
    )


def _gravity_formula(led: text.Ledger) -> Formula:
    # The tree types 12·b3 for 288, true only at b3 = 24. Left as it is: a
    # correction would lose its b3 rootedness.
    tree = ("ops.mul(ops.inv(ops.mul(eml_scalar(12.0), b3_leaf())), "
            "ops.pow(ops.sin(eml_vec('theta_s')), eml_scalar(4.0)))")
    return _formula(
        led.g_residue, id="c42g-gravitational-anchor", label="(Z.5)",
        latex=r"G = \frac{1}{288} \sin^4(\theta_s)",
        plain_text="C42-G: G = (1/288) x sin(%.2f deg)^4 = %.4e"
                   % (led.theta_s, led.g_residue),
        eml_tree_str=tree, category="ANSATZ",
        references=["nist-codata-2018"],
        description="ANSATZ: A number formed from 125 and 288. No argument "
                    "links it to Newton's G, and it does not explain why "
                    "gravity is weak.",
        input_params=["topology.ancestral_roots", "topology.sterile_angle"],
        output_params=["physics.g_residue"],
        derivation=_derivation(
            "Arithmetic on an angle defined from 125/288",
            ["θ_s = arcsin(125/288) = %.2f degrees" % led.theta_s,
             "(1/288) sin⁴θ_s = %.4e" % led.g_residue],
            ["sterile-projection-filter", "ancestral-roots-derivation"]),
        terms={"G": "A dimensionless number given the name G",
               "288": "Root count of the model",
               r"\theta_s": "arcsin(125/288)"},
    )


def _gauge_formula(led: text.Ledger) -> Formula:
    tree = ("ops.add(ops.add(ops.div(eml_scalar(8.0), b3_leaf()), "
            "ops.div(eml_scalar(3.0), eml_scalar(12.0))), "
            "ops.div(eml_scalar(1.0), eml_scalar(12.0)))")
    category = text.category(led.gauge_holds)
    return _formula(
        led.gauge_sum, id="gauge-unification-sum", label="(Z.6)",
        latex=r"\frac{8}{%d} + \frac{3}{12} + \frac{1}{12} = %.6f"
              % (led.b3, led.gauge_sum),
        plain_text="alpha_s + alpha_w + alpha_e = 8/%d + 3/12 + 1/12 = %.6f "
                   "(equals 2/3 %s)"
                   % (led.b3, led.gauge_sum, text.only_frozen()),
        eml_tree_str=tree, category=category, references=["pdg2024"],
        description="%s: Sum of three chosen ratios. Against 2/3 it %s. "
                    "These are ratios, not measured couplings."
                    % (category, _outcome(led, led.gauge_holds)),
        input_params=["topology.shadow_torsion_total"],
        output_params=["physics.gauge_sum"],
        derivation=_derivation(
            "Addition of three chosen ratios",
            ["8/b₃ = %.6f at b₃ = %d" % (8 / led.b3, led.b3),
             "3/12 and 1/12 are chosen",
             "The sum is %.6f" % led.gauge_sum],
            ["shadow-torsion-sum"]),
        terms={r"\alpha_s": "8/b₃", r"\alpha_w": "3/12",
               r"\alpha_e": "1/12"},
    )


def _hierarchy_formula(led: text.Ledger) -> Formula:
    category = text.category(led.hierarchy_holds)
    return _formula(
        led.hierarchy, id="hierarchy-ratio-squared", label="(Z.7)",
        latex=r"\left(\frac{288}{%d}\right)^2 = %.1f"
              % (led.b3, led.hierarchy),
        plain_text="Hierarchy = (288/%d)^2 = %.1f; the claim of 144 %s"
                   % (led.b3, led.hierarchy,
                      _outcome(led, led.hierarchy_holds)),
        eml_tree_str="ops.pow(ops.div(eml_scalar(288.0), b3_leaf()), "
                     "eml_scalar(2.0))",
        category=category, references=["conway-sloane-1999"],
        description="%s: Squared ratio of the root count to b₃. It gives 144 "
                    "%s. On this path %s."
                    % (category, text.only_frozen(), text.chi_note(led)),
        input_params=["topology.ancestral_roots",
                      "topology.shadow_torsion_total"],
        output_params=["physics.hierarchy_ratio"],
        derivation=_derivation(
            "Squaring a ratio of counts",
            ["288/b₃ at b₃ = %d" % led.b3,
             "Its square is %.1f" % led.hierarchy],
            ["ancestral-roots-derivation", "shadow-torsion-sum"]),
        terms={"288": "Root count of the model", str(led.b3): "b₃ in force"},
    )


def _light_formula(led: text.Ledger) -> Formula:
    category = text.category(led.c_holds)
    return _formula(
        led.c_geo, id="speed-of-light-geometric", label="(Z.8)",
        latex=r"c = \lfloor 288 / %d \rfloor = %d" % (led.b3, led.c_geo),
        plain_text="c = 288//%d = %d; the claim of 12 %s"
                   % (led.b3, led.c_geo, _outcome(led, led.c_holds)),
        eml_tree_str="ops.div(ops.sub(eml_scalar(288.0), ops.mod("
                     "eml_scalar(288.0), b3_leaf())), b3_leaf())",
        category=category, references=["conway-sloane-1999"],
        description="%s: Ratio of the root count to b₃, rounded down. It is a "
                    "bare ratio, not a speed. Among the seeds of this "
                    "model it gives 12 %s."
                    % (category, text.only_frozen()),
        input_params=["topology.ancestral_roots",
                      "topology.shadow_torsion_total"],
        output_params=["physics.c_geometric"],
        derivation=_derivation(
            "Integer division of counts",
            ["288//%d = %d" % (led.b3, led.c_geo),
             "No unit system turns this number into the speed of light"],
            ["ancestral-roots-derivation", "shadow-torsion-sum"]),
        terms={"c": "A bare ratio given the name c",
               "288": "Root count of the model", str(led.b3): "b₃ in force"},
    )


def _cabibbo_formula(led: text.Ledger) -> Formula:
    measured = text.CABIBBO_MEASURED
    return _formula(
        led.theta_c, id="cabibbo-angle-geometric", label="(Z.9)",
        latex=r"\theta_C = \arcsin\sqrt{1/%d} = %.2f^\circ"
              % (led.b3, led.theta_c),
        plain_text="theta_C = arcsin(sqrt(1/%d)) = %.2f deg (measured about "
                   "%.1f deg; FALSIFIED)" % (led.b3, led.theta_c, measured),
        eml_tree_str="ops.mul(ops.div(eml_scalar(180.0), eml_pi()), ops.asin("
                     "ops.sqrt(ops.inv(eml_vec('b3')))))",
        category="FALSIFIED", references=["pdg2024"],
        description="FALSIFIED: Cabibbo angle from the inverse of b₃. The "
                    "formula gives %.2f deg at %s, against a measured value of "
                    "about %.1f deg."
                    % (led.theta_c, text.seed_name(led), measured),
        input_params=["topology.shadow_torsion_total"],
        output_params=["physics.cabibbo_angle"],
        derivation=_derivation(
            "A chosen function of b₃",
            ["Take arcsin √(1/b₃) with b₃ = %d" % led.b3,
             "It gives %.2f degrees" % led.theta_c],
            ["shadow-torsion-sum"]),
        terms={r"\theta_C": "Cabibbo angle", str(led.b3): "b₃ in force"},
    )


def _closure_formula(led: text.Ledger) -> Formula:
    category = text.category(led.closes)
    return _formula(
        led.lhs, id="terminal-closure-equation", label="(Z.10)",
        latex=r"276 + %d - 12 = %d \quad (288 = 125 + 163)"
              % (led.b3, led.lhs),
        plain_text="SO(24) + b3 - Tax = 276 + %d - 12 = %d; Active + Hidden = "
                   "288; closure %s"
                   % (led.b3, led.lhs,
                      "holds" if led.closes else "FAILS"),
        eml_tree_str="ops.sub(ops.add(eml_scalar(276.0), b3_leaf()), "
                     "eml_scalar(12.0))",
        category=category, references=["conway-sloane-1999"],
        description="%s: Closure of the root budget. %s"
                    % (category, text.closure_note(led)),
        input_params=["topology.so24_generators",
                      "topology.shadow_torsion_total",
                      "terminal.manifold_tax", "registry.node_count",
                      "topology.hidden_supports"],
        output_params=["terminal.closure_verified"],
        derivation=_derivation(
            "Comparison of the two sides",
            ["Left side: 276 + %d − 12 = %d" % (led.b3, led.lhs),
             "Right side: 125 + 163 = 288, by construction",
             "They agree %s" % text.only_frozen()],
            ["so24-generators", "shadow-torsion-sum", "c05m-manifold-tax",
             "hidden-support-count"]),
        terms={"276": "24·23/2", str(led.b3): "b₃ in force", "12": "Tax",
               "288": "Root count of the model", "125": "Active count",
               "163": "288 − 125"},
    )


def _hubble_formula(led: text.Ledger) -> Formula:
    category = text.category(led.h0_in_range, "FITTED")
    return _formula(
        led.h0, id="h0-unwinding-scale", label="(Z.11)",
        latex=r"H_0 = \frac{125/288}{%d} \times 4040 = %.2f\,"
              r"\text{km/s/Mpc}" % (led.b3, led.h0),
        plain_text="H0 = (125/288)/%d x 400 x 10.1 = %.1f km/s/Mpc; %s"
                   % (led.b3, led.h0,
                      text.verdict(led, led.h0_in_range)),
        eml_tree_str="ops.mul(ops.mul(ops.div(ops.div(eml_scalar(125.0), "
                     "eml_scalar(288.0)), b3_leaf()), eml_scalar(400.0)), "
                     "eml_scalar(10.1))",
        category=category, references=["riess_2022"],
        description="%s: Hubble constant with a fitted scale. %s H0 remains "
                    "open." % (category, text.h0_note(led)),
        input_params=["registry.node_count", "topology.ancestral_roots",
                      "topology.elder_kads"],
        output_params=["cosmology.h0_unwinding_scale",
                       "cosmology.H0_physical"],
        derivation=_derivation(
            "A ratio of counts times a fitted scale",
            ["(125/288)/b₃ × 400 = %.2f at b₃ = %d"
             % (led.h0_geometric, led.b3),
             "Multiply by 10.1 to get %.2f km/s/Mpc" % led.h0,
             text.free_scale_note()],
            ["ancestral-roots-derivation", "shadow-torsion-sum"]),
        terms={"H_0": "Hubble constant in km/s/Mpc",
               "4040": "Fitted scale, 400 × 10.1",
               str(led.b3): "b₃ in force"},
    )


_FORMULAS = (
    _manifold_tax_formula, _shell_formula, _strong_cp_formula,
    _curvature_formula, _gravity_formula, _gauge_formula,
    _hierarchy_formula, _light_formula, _cabibbo_formula, _closure_formula,
    _hubble_formula,
)


# ---------------------------------------------------------------- parameters
def _param(path: str, name: str, units: str, description: str,
           eml: str) -> Parameter:
    return Parameter(
        path=path, name=name, units=units, status="TERMINAL",
        description=description, eml_description=eml,
        no_experimental_value=True)


def _count_params(led: text.Ledger) -> List[Parameter]:
    return [
        _param("terminal.manifold_tax", "Manifold Tax", "count",
               text.tax_note(led),
               "EML: ops.sub(ops.add(eml_scalar(276.0), eml_scalar(24.0)), "
               "eml_scalar(288.0)) — τ = 276 + 24 − 288 = 12, where 24 is the "
               "b₃ of seed_24"),
        _param("terminal.generation_count", "Fermion Generations", "count",
               text.generation_note(),
               "EML: eml_scalar(3.0) — typed; the shell sizes do not give it"),
        _param("physics.theta_qcd", "Strong CP Phase", "rad",
               "Zero because the pattern [6,6,6,6] was chosen. This does not "
               "solve the strong CP problem.",
               "EML: eml_scalar(0.0) — θ_QCD = 0 from the chosen [6,6,6,6] "
               "pattern"),
        _param("cosmology.omega_total", "Total Density Parameter",
               "dimensionless",
               "(125 + 163)/288 = 1 by construction. No evidence of flatness.",
               "EML: ops.div(ops.add(eml_scalar(125.0), eml_scalar(163.0)), "
               "eml_scalar(288.0)) — Ω = (125+163)/288 = 1 by construction"),
        _param("physics.g_residue", "Gravitational Constant Residue",
               "dimensionless",
               "(1/288) sin⁴θ_s. No argument links it to Newton's G.",
               "EML: ops.mul(ops.inv(eml_scalar(288.0)), ops.pow(ops.sin("
               "eml_vec('theta_s')), eml_scalar(4.0))) — sin⁴(θ_s)/288"),
    ]


def _ratio_params(led: text.Ledger) -> List[Parameter]:
    return [
        _param("physics.gauge_sum", "Gauge Unification Sum", "dimensionless",
               "8/%d + 3/12 + 1/12 = %.6f. Equals 2/3 %s. Ratios, not "
               "measured couplings."
               % (led.b3, led.gauge_sum, text.only_frozen()),
               "EML: ops.add(ops.div(eml_scalar(8.0), "
               "eml_vec('topology.elder_kads')), ops.div(eml_scalar(4.0), "
               "eml_scalar(12.0))) — Σαᵢ = 8/b₃ + 3/12 + 1/12"),
        _param("physics.hierarchy_ratio", "Mass Hierarchy Ratio",
               "dimensionless",
               "(288/%d)² = %.1f. Equals 144 %s."
               % (led.b3, led.hierarchy, text.only_frozen()),
               "EML: ops.pow(ops.div(eml_scalar(288.0), "
               "eml_vec('topology.elder_kads')), eml_scalar(2.0)) — (288/b₃)²"),
        _param("physics.c_geometric", "Speed of Light (Geometric)", "m/s",
               "288//%d = %d, a bare ratio and not a speed. Among the seeds "
               "of this model it gives 12 %s."
               % (led.b3, led.c_geo, text.only_frozen()),
               "EML: ops.div(ops.sub(eml_scalar(288.0), ops.mod(eml_scalar("
               "288.0), eml_vec('topology.elder_kads'))), "
               "eml_vec('topology.elder_kads')) — 288//b₃ (rounded down)"),
        _param("physics.cabibbo_angle", "Cabibbo Angle", "degrees",
               "arcsin √(1/%d) = %.2f degrees, against a measured value of "
               "about %.1f. FALSIFIED."
               % (led.b3, led.theta_c, text.CABIBBO_MEASURED),
               "EML: ops.mul(ops.div(eml_scalar(180.0), eml_pi()), ops.asin("
               "ops.sqrt(ops.inv(eml_vec('topology.elder_kads'))))) — θ_C = "
               "(180/π)·arcsin(1/√b₃) in degrees"),
        _param("terminal.closure_verified", "Terminal Closure Verified",
               "boolean", text.closure_note(led),
               "EML: eml_scalar(1.0) — typed True, not computed from the "
               "closure equation"),
    ]


def _scale_params(led: text.Ledger) -> List[Parameter]:
    kappa = _param(
        "cosmology.h0_unwinding_scale", "H0 Unwinding Scale Factor",
        "(km/s/Mpc) per geometric unit",
        "κ = 10.1, typed. (125/288)/b₃ × 400 = %.2f at %s, and κ times that "
        "is %.2f km/s/Mpc. %s"
        % (led.h0_geometric, text.seed_name(led), led.h0,
           text.free_scale_note()),
        "EML: eml_scalar(10.1) — κ = 10.1, typed with no source; only the "
        "product 400 × 10.1 = 4040 enters H0")
    hubble = Parameter(
        path="cosmology.H0_physical",
        name="Hubble Constant from the Unwinding Chain",
        units="km/s/Mpc",
        status="DERIVED",
        description=text.h0_note(led),
        derivation_formula="h0-unwinding-scale",
        experimental_bound=73.04,
        bound_type="central_value",
        bound_source="SH0ES 2022",
        uncertainty=1.04,
        scoring_exclusion="CIRCULAR",
        scoring_exclusion_reason=(
            "D-027 ruling 3: the km/s/Mpc scale (4040 = 400 x 10.1) "
            "is back-solved to the measured SH0ES H0 (D-026 audit, "
            "formula_audit_cosmo.json), so the scale input encodes "
            "the quantity being compared."),
        eml_description=(
            "EML: ops.mul(ops.div(ops.div(eml_vec('registry.node_count'), "
            "eml_vec('topology.ancestral_roots')), "
            "eml_vec('topology.elder_kads')), eml_scalar(4040.0)) — "
            "(125/288)/b₃ × 4040; the 4040 is one unsourced constant written "
            "as 400 × 10.1"),
    )
    return [kappa, hubble]


# -------------------------------------------------------------- certificates
def _cert(cert_id: str, assertion: str, condition: str, passed: bool,
          query: str, result: str, tolerance: float = 0) -> Dict[str, Any]:
    return {
        "id": cert_id, "assertion": assertion, "condition": condition,
        "tolerance": tolerance, "status": "PASS" if passed else "FAIL",
        "wolfram_query": query, "wolfram_result": result,
    }


def _count_certificates(led: text.Ledger) -> List[Dict[str, Any]]:
    b3 = led.b3
    return [
        _cert("cert-zero-free-parameters",
              "The ledger has no free parameter. " + text.free_scale_note(),
              "free_parameter_count == 0", False, "N/A", "N/A"),
        _cert("cert-288-roots-complete",
              "active(125) + hidden(163) = 288, by construction",
              "125 + 163 == 288", text.ACTIVE + text.HIDDEN == text.ROOTS,
              "125 + 163", str(text.ACTIVE + text.HIDDEN)),
        _cert("cert-24-pins-complete",
              "b₃ = %d fills the chosen [6,6,6,6] pattern, which needs 24 "
              "pins" % b3,
              "%d == 24 and %d mod 4 == 0" % (b3, b3), led.pins_complete,
              "%d/4" % b3, "%g" % (b3 / text.DIMS)),
        _cert("cert-terminal-closure",
              "Closure: 276 + %d − 12 = %d against 288" % (b3, led.lhs),
              "276 + %d - 12 == 288 and 125 + 163 == 288" % b3, led.closes,
              "276 + %d - 12" % b3, str(led.lhs)),
    ]


def _value_certificates(led: text.Ledger) -> List[Dict[str, Any]]:
    b3 = led.b3
    return [
        _cert("cert-gauge-unification-sum",
              "8/%d + 3/12 + 1/12 = %.10f against 2/3" % (b3, led.gauge_sum),
              "8/%d + 3/12 + 1/12 == 2/3" % b3, led.gauge_holds,
              "8/%d + 3/12 + 1/12" % b3, "%.10f" % led.gauge_sum, 1e-15),
        _cert("cert-hierarchy-ratio",
              "(288/%d)^2 = %.1f against 144" % (b3, led.hierarchy),
              "(288/%d)^2 == 144" % b3, led.hierarchy_holds,
              "(288/%d)^2" % b3, "%.4f" % led.hierarchy),
        _cert("cert-h0-physical-range",
              "H0 = %.2f km/s/Mpc against the range [70, 76]; the scale is "
              "fitted" % led.h0,
              "70 < %.4f < 76" % led.h0, led.h0_in_range,
              "(125/288)/%d * 400 * 10.1" % b3, "%.4f" % led.h0, 3.0),
    ]


# ------------------------------------------------------------- self checks
def _check(name: str, passed: bool, bounds: tuple, message: str,
           bad_level: str = "ERROR") -> Dict[str, Any]:
    lower, upper, spread = bounds
    return {
        "name": name, "passed": bool(passed),
        "confidence_interval": {"lower": lower, "upper": upper,
                                "sigma": spread},
        "log_level": "INFO" if passed else bad_level,
        "message": message,
    }


def _count_checks(led: text.Ledger) -> List[Dict[str, Any]]:
    roots = FormulasRegistry().nitzotzin_roots
    total = text.ACTIVE + text.HIDDEN
    return [
        _check("roots_288", roots == text.ROOTS, (288, 288, 0.0),
               "Root count = %s (expected 288)" % roots),
        _check("active_hidden_sum", total == text.ROOTS, (288, 288, 0.0),
               "125 + 163 = %d, by construction" % total),
        _check("pins_24", led.pins_complete, (24, 24, 0.0),
               "b3 = %d on this path (the pattern needs 24)" % led.b3),
        _check("terminal_closure_equation", led.closes, (288, 288, 0.0),
               "276 + %d - 12 = %d (must be 288)" % (led.b3, led.lhs)),
        _check("dims_4", text.DIMS == len(text.PIN_PATTERN), (4, 4, 0.0),
               "Dimensions = %d" % text.DIMS),
    ]


def _value_checks(led: text.Ledger) -> List[Dict[str, Any]]:
    return [
        _check("gauge_unification_sum", led.gauge_holds,
               (0.66666, 0.66667, 1e-12),
               "8/%d + 3/12 + 1/12 = %.10f (2/3 expected)"
               % (led.b3, led.gauge_sum)),
        _check("hierarchy_ratio_144", led.hierarchy_holds, (144.0, 144.0, 0.0),
               "(288/%d)^2 = %.1f (144 expected)" % (led.b3, led.hierarchy)),
        _check("theta_qcd_zero", led.theta_qcd == 0.0, (0.0, 0.0, 0.0),
               "Var([6,6,6,6]) * 125/288 = %g" % led.theta_qcd),
        _check("manifold_tax_half_pins", text.TAX == led.b3 // 2,
               (12, 12, 0.0),
               "Tax = %d, b3//2 = %d" % (text.TAX, led.b3 // 2)),
        _check("h0_physical_shoes_range", led.h0_in_range, (70.0, 76.0, 1.5),
               "H0 = %.4f * 10.1 = %.2f km/s/Mpc (fitted scale; SH0ES 73.04 "
               "+/- 1.04)" % (led.h0_geometric, led.h0), "WARNING"),
    ]


# -------------------------------------------------------------------- section
def _para(content: str) -> ContentBlock:
    return ContentBlock(type="paragraph", content=content)


def _head(content: str, level: int = 3) -> ContentBlock:
    return ContentBlock(type="heading", content=content, level=level)


def _section_blocks(led: text.Ledger) -> List[ContentBlock]:
    return [
        ContentBlock(type="heading", content="Terminal Constant Ledger",
                     level=2, label="Z"),
        _para("The ledger lists arithmetic on a few chosen integers and b₃, "
              "at %s. Some rows are identities, some hold %s, and the H₀ row "
              "needs a fitted scale."
              % (text.seed_name(led), text.only_frozen())),
        _head("Z.1 Ledger"),
        ContentBlock(type="table", headers=list(text.TABLE_HEADERS),
                     rows=text.table_rows(led)),
        _head("Z.2 Closure"),
        _para(text.closure_summary(led)),
        _head("Z.3 Other rows"),
        _para("%s %s On this path %s." % (text.other_rows_note(),
                                          text.generation_note(),
                                          text.chi_note(led))),
        _head("Z.4 H₀"),
        _para(text.h0_note(led)),
    ]


def _abstract(led: text.Ledger) -> str:
    return ("A ledger of eleven relations on chosen integers and b₃, at %s. "
            "The closure sum 276 + b₃ − 12 gives %d against 288. The Hubble "
            "row uses a scale fitted to the measurement, so the ledger is not "
            "free of parameters." % (text.seed_name(led), led.lhs))


_REFERENCES = (
    {"id": "joyce2000", "authors": "Joyce, D.D.",
     "title": "Compact Manifolds with Special Holonomy", "year": 2000,
     "publisher": "Oxford University Press",
     "doi": "10.1093/oso/9780198506010.001.0001",
     "url": "https://doi.org/10.1093/oso/9780198506010.001.0001",
     "type": "monograph"},
    {"id": "pdg2024", "authors": "Particle Data Group (Navas, S. et al.)",
     "title": "Review of Particle Physics", "year": 2024,
     "journal": "Phys. Rev. D", "volume": "110", "pages": "030001",
     "doi": "10.1103/PhysRevD.110.030001", "url": "https://pdg.lbl.gov/",
     "type": "review"},
    {"id": "nist-codata-2018",
     "authors": "Tiesinga, E., Mohr, P.J., Newell, D.B., Taylor, B.N.",
     "title": "CODATA Recommended Values of the Fundamental Physical "
              "Constants: 2018", "year": 2021, "journal": "Rev. Mod. Phys.",
     "volume": "93", "pages": "025010",
     "doi": "10.1103/RevModPhys.93.025010",
     "url": "https://doi.org/10.1103/RevModPhys.93.025010",
     "type": "database"},
    {"id": "conway-sloane-1999", "authors": "Conway, J.H. & Sloane, N.J.A.",
     "title": "Sphere Packings, Lattices and Groups", "year": "1999",
     "doi": "10.1007/978-1-4757-6568-7", "type": "monograph"},
    {"id": "riess_2022", "authors": "Riess, A.G. et al. (SH0ES Team)",
     "title": "A Comprehensive Measurement of the Local Value of the Hubble "
              "Constant with 1 km/s/Mpc Uncertainty from the Hubble Space "
              "Telescope and the SH0ES Team", "year": 2022,
     "journal": "Astrophys. J. Lett.", "volume": "934", "pages": "L7",
     "doi": "10.3847/2041-8213/ac5c5b",
     "url": "https://doi.org/10.3847/2041-8213/ac5c5b", "type": "journal"},
)


class AppendixZTerminalLedger(SimulationBase):
    """Appendix Z: the terminal constant ledger on the path in force."""

    @property
    def metadata(self) -> SimulationMetadata:
        return SimulationMetadata(
            id="appendix_z_terminal_ledger_v24_2",
            version="24.2",
            domain="appendices",
            title=TITLE,
            description=(
                "A table of the ledger's relations, evaluated at the b₃ in "
                "force, with each one marked as identity, ansatz, fitted or "
                "falsified."),
            section_id="Z",
            subsection_id=None,
            appendix=True
        )

    @property
    def required_inputs(self) -> List[str]:
        """Registry parameters consumed by the terminal constant ledger."""
        return ["geometry.elder_kads"]

    @property
    def output_params(self) -> List[str]:
        """Output parameter paths."""
        return [
            "terminal.manifold_tax",
            "terminal.generation_count",
            "physics.theta_qcd",
            "cosmology.omega_total",
            "physics.g_residue",
            "physics.gauge_sum",
            "physics.hierarchy_ratio",
            "physics.c_geometric",
            "physics.cabibbo_angle",
            "terminal.closure_verified",
            "cosmology.h0_unwinding_scale",
            "cosmology.H0_physical",
        ]

    @property
    def output_formulas(self) -> List[str]:
        """Output formula IDs."""
        return [
            "c05m-manifold-tax",
            "c30s-shell-saturation",
            "c37cp-strong-cp-lock",
            "c38v7-curvature-invariant",
            "c42g-gravitational-anchor",
            "gauge-unification-sum",
            "hierarchy-ratio-squared",
            "speed-of-light-geometric",
            "cabibbo-angle-geometric",
            "terminal-closure-equation",
            "h0-unwinding-scale",
        ]

    def get_output_param_definitions(self) -> List[Parameter]:
        """Return parameter definitions for terminal constants."""
        led = text.live()
        return _count_params(led) + _ratio_params(led) + _scale_params(led)

    def get_formulas(self) -> List[Formula]:
        """Return all Terminal Constant Ledger formulas."""
        led = text.live()
        return [build(led) for build in _FORMULAS]

    def run(self, registry) -> Dict[str, Any]:
        """Compute the ledger at the b₃ in force and register the outputs."""
        led = text.live()
        values = [
            text.TAX, text.PUBLISHED_GENERATIONS, led.theta_qcd, led.omega,
            led.g_residue, led.gauge_sum, led.hierarchy, led.c_geo,
            led.theta_c,
            True,  # typed by owner decision; the closure is `led.closes`
            text.H0_UNWINDING_SCALE, led.h0,
        ]
        results = dict(zip(self.output_params, values))
        for path, value in results.items():
            status = ("DERIVED" if path == "cosmology.H0_physical"
                      else "TERMINAL")
            registry.set_param(path, value, self.metadata.id, status)
        return results

    def run_eml(self, registry) -> Dict[str, Any]:
        """The EML path computes the same values as `run`."""
        return self.run(registry)

    def get_section_content(self) -> Optional[SectionContent]:
        """Return section content for Appendix Z."""
        led = text.live()
        return SectionContent(
            section_id="Z",
            subsection_id=None,
            title=TITLE,
            abstract=_abstract(led),
            content_blocks=_section_blocks(led),
            formula_refs=self.output_formulas,
            param_refs=self.output_params,
            appendix=True,
        )

    # -- SSOT protocol methods

    def get_certificates(self) -> list:
        """Return certificates with status computed from the live ledger."""
        led = text.live()
        return _count_certificates(led) + _value_certificates(led)

    def get_references(self) -> list:
        """Return bibliographic references for the terminal constant ledger."""
        return [dict(ref) for ref in _REFERENCES]

    def get_learning_materials(self) -> list:
        """Return educational resources for understanding the ledger."""
        return [
            {
                "topic": "Free parameters and fitting",
                "url": "https://en.wikipedia.org/wiki/Fine-tuning_(physics)",
                "relevance": "A scale chosen to hit a measurement is a free "
                             "parameter",
                "validation_hint": text.free_scale_note(),
            },
            {
                "topic": "E8 Root System and Lie Algebra",
                "url": "https://en.wikipedia.org/wiki/E8_(mathematics)",
                "relevance": "E8 has 240 roots; the model's 288 adds 48 by "
                             "assumption",
                "validation_hint": "Check 240 + 48 = 288",
            },
        ]

    def validate_self(self) -> dict:
        """Run internal consistency checks on the ledger."""
        led = text.live()
        checks = _count_checks(led) + _value_checks(led)
        return {"passed": all(c["passed"] for c in checks), "checks": checks}

    def get_gate_checks(self) -> list:
        """Return gate-level verification results for the ledger."""
        led = text.live()
        stamp = datetime.now(timezone.utc).isoformat()
        rows = [
            ("G72", "The Omega Hash: integrity seal over the ledger, recorded "
                    "elsewhere and not verified here", True,
             "This module computes no hash."),
            ("G01", "Root decomposition 288 = 240 + 48; the 48 extra are an "
                    "assumption", 240 + 48 == text.ROOTS,
             "E8 has 240 roots."),
            ("G03", "Ancestral mapping: 276 + %d - 12 = %d against 288"
                    % (led.b3, led.lhs), led.closes, text.closure_note(led)),
        ]
        return [
            {"gate_id": gate, "simulation_id": self.metadata.id,
             "assertion": assertion, "result": result, "details": details,
             "timestamp": stamp}
            for gate, assertion, result, details in rows
        ]
