"""Zero-mode counts against the textbook cases, and what is left unbuilt."""
import pytest

from metaphysica.actions.controls.g2_zero_modes import SUGRA_11D, zero_mode_rule
from metaphysica.modelspace import layout as L
from metaphysica.modelspace.reduction import reduce_layout

SUGRA = tuple(f.kind for f in SUGRA_11D)


def _layout(piece, fields=SUGRA, layout_id="L2", class_id=None):
    bulk = (3 + piece.dim, 1)
    return L.Layout(layout_id, bulk, (bulk,), (piece,), fields, "none", class_id, 1, ())


def _orbifold(betti):
    return L.Piece("T^7/Gamma", "flat_orbifold", 7,
                   None if betti is None else tuple(enumerate(betti)))


def test_joyce_matches_the_engine_rule():
    piece = L.Piece("Y_7", "g2_joyce", 7, ((2, 12), (3, 43)))
    got = reduce_layout(_layout(piece))
    want = zero_mode_rule({1: 0, 2: 12, 3: 43})
    assert got.counts["vector"] == want["u1_vector_multiplets"] == 12
    assert got.counts["scalar"] == 2 * want["chiral_multiplets"] == 86
    assert got.metric_moduli == 43 and got.counts["spinor"] == 1
    assert any("gravitino" in gap for gap in got.not_built)


def test_trivial_orbifold_is_the_torus_and_a_wrong_count_differs():
    trivial = reduce_layout(_layout(_orbifold((1, 7, 21, 35, 35, 21, 7, 1)),
                                    ("metric", "spinor"), "L4:1", "1"))
    torus = reduce_layout(_layout(L.Piece("T^7", "flat_torus", 7), ("metric", "spinor")))
    assert trivial.counts == torus.counts == {"metric": 1, "vector": 7, "scalar": 28,
                                              "spinor": 8}
    assert any("singular loci" in gap for gap in trivial.not_built)
    joyce = reduce_layout(_layout(L.Piece("Y_7", "g2_joyce", 7, ((2, 12), (3, 43))),
                                  ("metric", "spinor")))
    assert joyce.counts != torus.counts


def test_product_of_tori_counts_as_one_torus():
    t2, t1 = L.Piece("T^2", "flat_torus", 2), L.Piece("S^1", "flat_torus", 1)
    two = L.Layout("L1", (6, 1), ((6, 1),), (t2, t1), ("metric", "form:2"), "none", None, 1, ())
    one = _layout(L.Piece("T^3", "flat_torus", 3), ("metric", "form:2"))
    assert reduce_layout(two).counts == reduce_layout(one).counts


@pytest.mark.parametrize("piece", [_orbifold(None), L.Piece("S^2", "surface", 2)])
def test_uncomputable_is_said_not_filled(piece):
    got = reduce_layout(_layout(piece, ("metric",), "L4:1", "1"))
    assert got.counts is None and got.metric_moduli is None and got.missing


def test_record_of_another_class_is_refused():
    with pytest.raises(L.LayoutError):
        reduce_layout(_layout(_orbifold(None), ("metric",), "L4:1", "1"), {"class": 2})
