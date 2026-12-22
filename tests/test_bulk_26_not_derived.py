"""The bulk's 26 is a ruled choice (fork bulk_signature), not derived.

Guards the places that claimed it followed from Virasoro anomaly cancellation or
the bosonic critical dimension (signature ruling 2026-08-31).
"""
import re
from pathlib import Path

import metaphysica
from metaphysica.config.core_formulas import CoreFormulas

SRC = Path(metaphysica.__file__).parent

WITHDRAWN = (
    r"fixes critical dimension to 26",
    r"D_crit = 26 is the critical string dimension",
    r"26D bulk \(critical bosonic string dimension\)",
    r"suppression from bosonic string critical dimension",
    r"Critical dimension \(26 for bosonic string\)",
    r"Bosonic string critical dimension \(24,2\)",
    r"Take the critical dimension as the starting space",
    r"derivation of the critical \W*dimension D = 26",
    r"\"This preserves Virasoro anomaly cancellation",
    r"requires D = 26\",",
    r"\"Critical dimension D = \{D_crit\}",
)

CORRECTED = (
    "config/core_formulas.py",
    "simulations/PM/cosmology/cosmological_constant.py",
    "simulations/PM/cosmology/dark_energy.py",
    "simulations/PM/derivations/gr_spacetime.py",
    "simulations/PM/geometry/modular_invariance.py",
    "simulations/PM/paper/appendices/appendix_a_math.py",
    "simulations/PM/paper/physics_chain.py",
)


def withdrawn_claims(source: str) -> list:
    """Patterns of the withdrawn claim present, ignoring Python string joins."""
    joined = re.sub(r"(?<=\s)\"\s*\n\s*\"", "", source)
    return [p for p in WITHDRAWN if re.search(p, joined)]


def test_no_corrected_place_claims_26_is_derived():
    for name in CORRECTED:
        source = (SRC / name).read_text(encoding="utf-8")
        assert withdrawn_claims(source) == [], name


def test_control_detector_fires_on_the_old_wording():
    old = (
        'description="Virasoro anomaly cancellation fixes critical dimension to 26",\n'
        '"derivation of the critical "\n    "dimension D = 26 from"\n'
    )
    assert len(withdrawn_claims(old)) == 2


def test_virasoro_formula_is_retired_with_its_value_unchanged():
    formula = {f.id: f for f in CoreFormulas.get_all_formulas()}["virasoro-anomaly"]
    assert formula.status.startswith("RETIRED")
    assert formula.category == "SPECULATIVE"
    assert "not derived" in formula.description
    assert formula.computed_value == 26


def test_the_retired_weyl_count_is_not_labelled_derived():
    for name in ("simulations/PM/validation/unitary_filter.py",
                 "simulations/validation/unitary_filter_legacy.py"):
        source = (SRC / name).read_text(encoding="utf-8")
        block = source.split('id="weyl-anomaly-cancellation"')[1][:700]
        assert 'category="SPECULATIVE"' in block and "RETIRED" in block, name
