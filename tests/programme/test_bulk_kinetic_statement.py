"""Published statements of the 26D bulk kinetic term use the holomorphic form.

With two times Psi-bar Gamma^M D_M Psi vanishes for one Weyl spinor of Cl(24,2), and no
bulk mass has a coefficient source. Retired and superseded entries are history and are
skipped. A capital index (Gamma^M, Gamma^A) marks a bulk term; 13D and 4D terms use
lower-case or Greek indices. `master_action.py` and the g2_geometry section are not
scanned here.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

import html
import re
from dataclasses import asdict, is_dataclass
from pathlib import Path

import pytest

import metaphysica
from metaphysica.config.core_formulas import CoreFormulas
from metaphysica.simulations.PM.derivations.lagrangian_master import LagrangianMasterDerivation
from metaphysica.simulations.PM.field_dynamics.pneuma_mechanism import PneumaMechanismV16
from metaphysica.simulations.PM.gauge.master_ladder_render import formula_latex
from metaphysica.simulations.PM.gauge.master_ladder_steps import HOLOMORPHIC_KINETIC_LATEX

SRC = Path(metaphysica.__file__).parent
OVERLINE = re.compile(r'<span style="text-decoration: ?overline;">\s*(?:Ψ|&Psi;)\s*</span>')
BARRED = re.compile(
    r"(?:Ψ̄|barPsi|Psi-?bar)[P0-9₂₆ₚ]*\s*\(?\s*i?\*?\s*(?:Gamma|Γ)\s*(?:[MA]|ᴹ|ᴬ|·D|D(?!\u0338))")
# An 11D M-theory starting action quoted in a derivation step: not the 26D bulk.
ELEVEN_D = "S_11 = integral d^11x"
MASS_PROSE = "fundamental mass parameter m"
RETIRED = ("RETIRED", "SUPERSEDED")
CODE_FILES = (
    "config/parameters/master_action.py",
    "simulations/PM/derivations/lagrangian_master.py",
)
# Still barred: next step is the website files. Remove each name when its file is fixed.
WEB_FILES_STILL_BARRED = (
    "website/index.html",
    "website/foundations/dirac-equation.html",
    "website/js/formula-registry.js",
    "website/js/formula-definitions.js",
    "website/js/formula-database.js",
    "website/js/theory-derivations.js",
    "website/js/theory-eom-beta.js",
)
NEXT_STEP = pytest.mark.xfail(strict=True, reason="next step: website / g2_geometry")
# Entries labelled 13D or superseded inside the files above.
NOT_BULK = (r"\mathcal{L}_{Pneuma} = ", r"\\mathcal{L}_{Pneuma} = ",
            "ℒ<sub>Pneuma</sub> = ",
            # superseded master-action-26d-full and two-layer entries
            "Include the Dirac fermion sector", "Psi_bar Gamma D Psi - K")


def _plain(text: str) -> str:
    text = OVERLINE.sub("Ψ̄", text)
    text = re.sub(r"<[^>]+>", "", html.unescape(text))
    text = text.replace("\\bar", "bar")
    return re.sub(r"[\\^{}_]", "", text).replace("Ψ̅", "Ψ̄")


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _strings(item)
    elif is_dataclass(value):
        yield from _strings(asdict(value))


def _statements(formula):
    for name in ("html", "latex", "plain_text", "eml_latex", "derivation", "terms"):
        yield from _strings(getattr(formula, name, None))


def _formulas():
    found = list(CoreFormulas.get_all_formulas())
    found += LagrangianMasterDerivation().get_formulas()
    found += PneumaMechanismV16().get_formulas()
    return [f for f in found if not (f.description or "").startswith(RETIRED)]


def _barred(strings):
    return [s for s in strings if BARRED.search(_plain(s))]


@pytest.mark.parametrize("sample", [
    r"\bar{\Psi}\Gamma^M D_M\Psi", r"\bar{\Psi}_{26}(i\Gamma^A \nabla_A - M)",
    "Psi-bar_P (i*Gamma^M*D_M - m)", "Ψ̄ iΓᴹD_M Ψ",
    "&Psi;&#772;<sub>P</sub> (i&Gamma;<sup>M</sup>", "Ψ̄(iΓ·D - m)Ψ", "Ψ̄(iΓD - m)Ψ",
])
def test_detector_sees_the_barred_bulk_forms(sample):
    assert _barred([sample])


def test_detector_leaves_lower_dimensional_terms_alone():
    assert not _barred([r"\bar{\Psi}_{64} (i\gamma^\mu \nabla_\mu)", "Ψ̄(iΓ<sup>μ</sup>D"])


def test_no_live_formula_states_the_barred_bulk_term():
    bad = {f.id: _barred(s for s in _statements(f) if ELEVEN_D not in s)
           for f in _formulas()}
    assert {k: v for k, v in bad.items() if v} == {}


def test_no_pneuma_section_states_the_barred_bulk_term_or_a_bulk_mass():
    section = PneumaMechanismV16().get_section_content()
    strings = [s for block in section.content_blocks for s in _strings(block)]
    assert _barred(strings) == []
    assert not [s for s in strings if MASS_PROSE in s or r"- m_P" in s]


@pytest.mark.parametrize("name", CODE_FILES + tuple(
    pytest.param(path, marks=NEXT_STEP) for path in WEB_FILES_STILL_BARRED))
def test_file_does_not_state_the_barred_bulk_term(name):
    lines = (SRC / name).read_text(encoding="utf-8").splitlines()
    live = [line for line in lines if not any(mark in line for mark in NOT_BULK)]
    assert _barred(live) == []


def test_core_and_simulation_agree_on_the_master_action():
    core = CoreFormulas.MASTER_ACTION_26D
    assert core.latex == formula_latex("master-action-26d")
    assert HOLOMORPHIC_KINETIC_LATEX in core.latex
    assert "Psi^T C Gamma^M D_M Psi + h.c." in core.plain_text


@pytest.mark.parametrize("formula_id", ["dirac-26d", "lagrangian-hierarchy-complete"])
def test_other_bulk_formulas_carry_the_holomorphic_latex(formula_id):
    formula = next(f for f in _formulas() if f.id == formula_id)
    assert HOLOMORPHIC_KINETIC_LATEX in formula.latex
