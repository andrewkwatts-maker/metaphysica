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
