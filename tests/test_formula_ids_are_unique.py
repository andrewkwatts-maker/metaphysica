"""One formula id, one statement.

Two simulations defined `fermion-generations-v19`: the ruled n_gen = b_2/4 and
the abandoned b_3/8. The second overwrote the first, so the site published the
abandoned route, as PREDICTED, and hid the ruled one.
"""
from collections import defaultdict

import pytest

from metaphysica.simulations.PM.derivations.matter_sector_complete import (
    MatterSectorCompleteDerivations,
)
from metaphysica.simulations.PM.paper.appendices.appendix_p_g2_holonomy import (
    AppendixPG2Holonomy,
)
from metaphysica.simulations.run_all_simulations import SimulationRunner

#: No id is shared. Give a second statement its own id instead of adding here.
KNOWN_SHARED = frozenset()


def _simulations(node, seen):
    if id(node) in seen:
        return
    seen.add(id(node))
    if hasattr(node, "get_formulas") and not isinstance(node, type):
        yield node
        return
    children = ()
    if isinstance(node, dict):
        children = node.values()
    elif isinstance(node, (list, tuple)):
        children = node
    elif hasattr(node, "__dict__") and type(node).__module__.startswith("metaphysica"):
        children = vars(node).values()
    for child in children:
        yield from _simulations(child, seen)


def shared_ids(simulations):
    """ids given to two or more formulas whose LaTeX differs."""
    statements = defaultdict(set)
    for simulation in simulations:
        for formula in simulation.get_formulas() or []:
            statements[formula.id].add(formula.latex)
    return {key for key, latex in statements.items() if len(latex) > 1}


@pytest.fixture(scope="module")
def simulations():
    return list(_simulations(SimulationRunner(verbose=False).phases, set()))


def test_no_new_formula_id_carries_two_statements(simulations):
    assert len(simulations) > 80
    assert shared_ids(simulations) <= KNOWN_SHARED


def test_the_generation_routes_have_their_own_ids():
    ruled = {f.id: f for f in MatterSectorCompleteDerivations().get_formulas()}
    retired = {f.id: f for f in AppendixPG2Holonomy().get_formulas()}
    assert ruled["fermion-generations-v19"].category == "DERIVED"
    assert "fermion-generations-v19" not in retired
    row = retired["generations-b3-over-8-abandoned"]
    assert row.category == "FALSIFIED" and row.value == 5.375


def test_control_two_statements_under_one_id_are_caught():
    class Fake:
        def __init__(self, latex):
            self.latex, self.id = latex, "x"

        def get_formulas(self):
            return [self]

    assert shared_ids([Fake("a"), Fake("b")]) == {"x"}


def test_pairs_faces_variance_reduction_is_triple_checked():
    """The row its shared id used to hide carries a value and both trees."""
    from metaphysica.simulations.PM.cosmology.dark_energy_thawing import (
        DarkEnergyEvolution)
    from metaphysica.simulations.core.FormulasRegistry import get_registry
    formula = next(f for f in DarkEnergyEvolution().get_formulas()
                   if f.id == "breathing-variance-reduction-pairs-faces")
    pairs = int(get_registry().elder_kads) // 2
    assert abs(formula.value - (4 * pairs) ** -0.5) < 1e-12
    assert abs(formula.eml.tension() - formula.value) < 1e-12
    assert formula.arithma is not None
