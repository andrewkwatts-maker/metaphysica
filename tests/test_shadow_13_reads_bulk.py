"""D-018 OT18: the 13D shadow's 13 counts bulk directions, not b_3/2 + 1."""
from metaphysica.generators._dependency_walk_common import B3_LEAF_FUNCTIONS
from metaphysica.simulations.core.FormulasRegistry import get_registry
from metaphysica.simulations.PM.paper.appendices import appendix_c_gauge_matrices as c

SHADOW_FORMULAS = (
    "dimensional-projection-matrix",
    "gauge-unitarity-condition",
    "symmetry-shattering-rule",
)


def reads_b3(tree: str) -> bool:
    return any(f"{name}(" in tree for name in B3_LEAF_FUNCTIONS) or "elder_kads" in tree


def _trees():
    sim = next(cls for cls in vars(c).values()
               if isinstance(cls, type) and cls.__module__ == c.__name__
               and hasattr(cls, "get_formulas"))()
    return {f.id: f.eml_tree_str for f in sim.get_formulas()}


def test_the_shadow_formulas_read_the_bulk():
    trees = _trees()
    for formula_id in SHADOW_FORMULAS:
        assert not reads_b3(trees[formula_id]), formula_id
        assert "eml_vec('geometry.D_shadow_space')" in trees[formula_id], formula_id


def test_half_the_bulk_space_plus_one_time_is_thirteen():
    reg = get_registry()
    assert reg.D_space_24 / 2 + 1 == reg.D_shadow_total == 13


def test_control_the_old_tree_is_caught():
    assert reads_b3("ops.add(ops.div(b3_leaf(), eml_scalar(2.0)), eml_scalar(1.0))")
