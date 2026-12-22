"""Which geometry.* rows move with the anchor is measured, not asserted."""

import math

import pytest

from metaphysica.simulations.PM.geometry.anchor_free_rows import (
    ANCHOR_FREE_DERIVATIONS,
)
from metaphysica.simulations.PM.geometry.geometric_anchors import (
    ANCHOR_FIT,
    GeometricAnchorsSimulation,
)
from metaphysica.simulations.PM.geometry.geometric_anchors_core import (
    GeometricAnchors,
)
from metaphysica.simulations.base.registry import PMRegistry


@pytest.fixture(scope="module")
def rows():
    registry = PMRegistry()
    GeometricAnchorsSimulation().run(registry)
    return {name: registry.get_entry("geometry.%s" % name)
            for name in GeometricAnchors(b3=ANCHOR_FIT).get_all_anchors()
            if registry.has_param("geometry.%s" % name)}


def test_the_anchor_free_rows_are_exactly_the_ones_that_do_not_move(rows):
    fitted = GeometricAnchors(b3=ANCHOR_FIT).get_all_anchors()
    moved = GeometricAnchors(b3=43).get_all_anchors()
    unmoved = {name for name, entry in rows.items()
               if fitted[name] == moved[name] and entry.status != "MEASURED"}
    assert unmoved == set(ANCHOR_FREE_DERIVATIONS)


def test_no_anchor_free_row_claims_to_be_computed_at_the_anchor(rows):
    for name, text in ANCHOR_FREE_DERIVATIONS.items():
        assert rows[name].metadata["derivation"] == text
        assert "ANCHOR_FIT" not in text


def test_omega_lambda_is_its_cap():
    for b3 in (ANCHOR_FIT, 43):
        anchors = GeometricAnchors(b3=b3)
        bare = anchors.D_shadow / anchors.D_bulk * (1 + 1 / b3)
        assert bare * math.sqrt(b3 / (2 * math.pi)) > 0.7
        assert anchors.Omega_Lambda == 0.7


def test_the_eml_text_names_the_anchor_row_in_full(rows):
    """The bare name is two rows (43 live, 24 anchor), so it never resolves."""
    for name, entry in rows.items():
        text = entry.metadata.get("eml_description", "")
        assert "eml_vec('elder_kads')" not in text, name
