# Generalized seeds, descents and formulas, with an A/B guard

Status: proposal, 2026-12-23. The owner asked for a range of seeds, branching paths, tests of all options, different dimensional descents at different scales as switches (each tested for positives and negatives), and generalized formulas and simulations that do not regress. Nothing here is built.

## What exists

| Asked for | Today |
|---|---|
| Range of seeds | `b3_seed`: 7, 19, 31, 43 (default) and 24 |
| Branching paths | 31 forks, 98 options; a selection can combine them (`variants.forced`) |
| Testing all options | One fork at a time: `core/fork_implications.py`. Combinations: `core/switch_search.py`, `testground/sweep` |
| Different descents | `layout`: 10 options over 26D two-time, one-time, 11D and orbifold layouts. They carry gate results only: every published number still comes from `L0` |
| Different scales | No switch found |
| Positive and negative controls | Some in `tests/modelspace`; not required of every check |
| A/B guard | Text only: section dumps before and after an edit. No numeric guard was found |

## Work, in order

1. **Numeric A/B guard.** Save every published value and gate result for the default and each seed. A comparison test names each value that moved. A generalized formula must equal the old one at the old inputs: exactly for integers and fractions, within a tolerance declared beforehand for floats. A correction that moves a value goes in its own commit with a before and after table, never inside a generalization.
2. **Generalize one formula at a time**, starting with those that type 24, 26, 13, 12 or 43. Dimensions, signature and Betti numbers become arguments, read from the selection. Outside its valid range a formula returns "not evaluable" with a reason. The old version stays in the test as the A side.
3. **Generalize the simulations.** Each reads one specification (bulk, split, internal space, scales) instead of module constants. `modelspace/layout.py` is the starting point.
4. **Descents that compute.** A layout gets its own published numbers only when its chain runs from the bulk to 4D. Until then its record says "gates only".
5. **Scales as a switch.** Each step of a descent gets a compactification scale. A scale is a free parameter unless derived, so it counts in the degrees of freedom.
6. **Controls.** Every check ships one case that must pass (for example the 5D circle, or 11D on a flat torus) and one that must fail (for example a wrong internal dimension). A check that cannot fail is not used.
7. **Combinations.** Prune by consistency rules first, then run the rest. Results state how many combinations were tried.

## Rule on choosing

Gates, tolerances and the choice rule are fixed before any candidate is scored, as in layout round 1. A path is never chosen by its fit to data alone. Failed options stay listed with their reason.

## Owner decisions

1. Order. Recommended: step 1 now, because it also protects Phase 3; steps 2 to 7 after release R1.
2. What "scales" means. Assumed here: the energy or radius at which each step of the descent compactifies.
3. `L1` or `L2`: they tie, and the default stays `L0` until this is ruled on.
