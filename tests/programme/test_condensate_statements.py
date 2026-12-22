"""Published statements about the Pneuma condensate and the 26D bulk term.

Gamma_[MN] is antisymmetric and the symmetrised Gamma_M Gamma_N is g_MN times the identity,
so no spinor bilinear of this form gives the metric: that idea is OPEN. The gap equation
rests on couplings the adopted 26D action does not have.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from pathlib import Path

import pytest

import metaphysica
from metaphysica.simulations.PM.field_dynamics.pneuma_mechanism import PneumaMechanismV16

SRC = Path(metaphysica.__file__).parent
ASSUMPTION = "an illustration under an added assumption, with illustrative parameters"
NOT_CONSEQUENCE = "not a consequence of the adopted 26D action"


def _read(name: str) -> str:
    return (SRC / name).read_text(encoding="utf-8")


def test_dirac_page_does_not_give_a_metric_from_the_bivector_condensate():
    page = _read("website/foundations/dirac-equation.html")
    assert "Γ<sub>(MN)</sub>" not in page
    assert "bivector condensate" not in page
    assert page.count("condensate is OPEN") == 2


def test_gap_equation_section_opens_with_the_added_assumption():
    blocks = PneumaMechanismV16().get_section_content().content_blocks
    start = next(i for i, b in enumerate(blocks)
                 if str(b.content).startswith("Condensate Gap Equation"))
    first = blocks[start + 1].content
    assert ASSUMPTION in first and NOT_CONSEQUENCE in first


def test_theory_derivations_labels_the_gap_equation():
    script = _read("website/js/theory-derivations.js")
    block = script.split("condensateGapEquation: {")[1].split("},")[0]
    assert ASSUMPTION in block and NOT_CONSEQUENCE in block


@pytest.mark.parametrize("stale", ["(iΓ^M D_M - m)", "Ψ̄_P (iΓ^M"])
def test_g2_geometry_does_not_state_the_barred_massive_bulk_term(stale):
    assert stale not in _read("simulations/PM/geometry/g2_geometry.py")


def test_g2_geometry_states_the_holomorphic_bulk_term():
    source = _read("simulations/PM/geometry/g2_geometry.py")
    assert "(1/2)(Ψ_P^T C Γ^M D_M Ψ_P + h.c.)" in source


@pytest.mark.parametrize("stale", [
    "1 timelike", "One timelike", "geometry emerges from its condensate. Key",
    "emerge from spinor bilinears</li>", "where geometry emerges from",
    "from which geometry emerges", "geometry emerges from condensate",
    "Geometry Emergent</h4>", "(geometry emerges)", "Spinor Condensate</a>",
])
def test_dirac_page_states_emergence_as_open_and_two_times(stale):
    assert stale not in _read("website/foundations/dirac-equation.html")


@pytest.mark.parametrize("stale", [
    "&Gamma;<sub>mn</sub> Ψ<sub>P</sub>&rang", "The stable condensate forms",
    'content="&Delta; &gt; 0 establishes',
])
def test_pneuma_does_not_derive_geometry_from_the_condensate(stale):
    assert stale not in _read("simulations/PM/field_dynamics/pneuma_mechanism.py")


@pytest.mark.parametrize("stale", ["[M_*^24 R_26", "ℒ_OR", "L<sub>OR</sub>"])
def test_g2_action_has_halved_gravity_and_no_or_term(stale):
    assert stale not in _read("simulations/PM/geometry/g2_geometry.py")
