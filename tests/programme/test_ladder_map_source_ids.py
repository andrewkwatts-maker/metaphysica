"""The ladder map covers the action formulas declared in the source, build or no build.

`master-action-26d` (D-029) was declared on 2026-11-01 but had no ladder mapping. The only
test of the map read a published build older than the rename, so it passed.
"""
from metaphysica.config import core_formulas
from metaphysica.simulations.PM.gauge import master_ladder_map as M

# Declared in core_formulas.py, not exported to formulas.json, and not classified in the
# map. Exact: classifying, exporting or deleting one of them must change this list.
UNMAPPED = {"lagrangian-13d-effective", "lagrangian-6d-bulk", "v21-bridge-action"}


def _declared_action_ids():
    ids = {f.id for f in vars(core_formulas.CoreFormulas).values()
           if isinstance(f, core_formulas.Formula)}
    return sorted(i for i in ids if M.PATTERN.search(i))


def test_every_declared_action_formula_is_mapped_or_listed():
    ids = _declared_action_ids()
    assert set(ids) - set(M.MAP) == UNMAPPED


def test_the_adopted_action_is_the_26d_step():
    kind, target, _ = M.MAP["master-action-26d"]
    assert (kind, target) == ("step", "26D")
