"""Zero-mode counts against the textbook cases, and what is left unbuilt."""
import pytest

from metaphysica.actions.controls.g2_zero_modes import SUGRA_11D, zero_mode_rule
from metaphysica.modelspace import layout as L
from metaphysica.modelspace import reduction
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
    assert got.metric_moduli == 43 and got.counts["gravitino"] == 1
    assert got.counts["spinor"] == 12 + 43 and not got.not_built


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


#: (b1, b2, b3) of a 7D G2 structure: Joyce's (12,43), T^7/Z2^3 flat sector,
#: T^7/Z2 (N=4, b1 > 0) and T^7 itself.
CASES = [(0, 12, 43), (0, 0, 7), (3, 9, 19), (7, 21, 35)]


def _sugra_on(b1, b2, b3):
    betti = (1, b1, b2, b3, b3, b2, b1, 1)
    return reduce_layout(_layout(_orbifold(betti), SUGRA, "L4:1", "1")).counts


def _dof_gap(counts):
    """Bosonic minus fermionic on-shell degrees of freedom; a 4D 3-form carries none."""
    bose = 2 * counts["metric"] + 2 * counts.get("vector", 0) + counts.get("scalar", 0)
    return bose - 2 * (counts["gravitino"] + counts["spinor"])


@pytest.mark.parametrize("case", CASES)
def test_bosons_match_fermions(case):
    counts = _sugra_on(*case)
    assert _dof_gap(counts) == 0 and counts["gravitino"] == 1 + case[0]


@pytest.mark.parametrize("piece", [L.Piece("T^7", "flat_torus", 7),
                                   _orbifold((1, 7, 21, 35, 35, 21, 7, 1))])
def test_torus_gives_the_n8_multiplet(piece):
    ids = ("L4:1", "1") if piece.kind == "flat_orbifold" else ("L2", None)
    got = reduce_layout(_layout(piece, SUGRA, *ids))
    counts = {k: v for k, v in got.counts.items() if k != "form:3"}
    assert counts == {"metric": 1, "gravitino": 8, "vector": 28, "spinor": 56, "scalar": 70}


@pytest.mark.parametrize("wrong", [lambda b1, b2, b3: b2 + b3 - 1, lambda b1, b2, b3: b3,
                                   lambda b1, b2, b3: b2 + b3 - 1 - b1])
def test_a_wrong_count_is_caught(monkeypatch, wrong):
    def modes(space):
        return {"gravitino": space.spinors, "spinor": wrong(*space.betti[1:4])}

    monkeypatch.setattr(reduction, "_gravitino_modes", modes)
    with pytest.raises(AssertionError):
        test_bosons_match_fermions(CASES[0])


def test_gravitino_without_a_g2_structure_is_named():
    got = reduce_layout(_layout(L.Piece("T^8", "flat_torus", 8)))
    assert got.not_built == (reduction.GRAVITINO_GAP,) and "gravitino" in got.counts
