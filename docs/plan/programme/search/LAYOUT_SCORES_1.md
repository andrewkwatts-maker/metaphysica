# Layout gates, round 1: result

**The default stays `L0` because of a tie, not because it scored best.** `L0` passes 0 of 5 gates. `L1`, `L2` and five orbifold classes each pass 1.

Scored 2026-12-23 at commit `dbff9d3` with `scripts/score_layouts.py`, after the gates and both sets of readings were pinned. Every gate and reason for all 740 classes is in [LAYOUT_SCORES_1_FULL.md](LAYOUT_SCORES_1_FULL.md).

| Layout | G1 background | G2 gravity | G3 gauge group | G4 chiral matter | G5 prediction | Passes |
|---|---|---|---|---|---|---|
| `L0` 26D (24,2), smooth Y_7 (default) | FAIL | FAIL | FAIL | FAIL | FAIL | 0 |
| `L1` one time, smooth Y_7 | PASS | FAIL | FAIL | FAIL | FAIL | 1 |
| `L2` 11D, smooth Y_7 | PASS | FAIL | FAIL | FAIL | FAIL | 1 |
| `L3` two times, orbifold (740 classes) | FAIL | FAIL | not evaluable | 220 not evaluable, 520 FAIL | not evaluable | 0 |
| `L4` 11D, orbifold: 150, 152, 163, 388, 406 | not evaluable | FAIL | PASS | FAIL | not evaluable | 1 |
| `L4` other 735 classes | not evaluable | FAIL | FAIL or not evaluable | FAIL or not evaluable | not evaluable | 0 |

## How the tie was settled

The rule is: fewest declared inputs, then smallest order of Gamma, then class id. `L1` and `L2` both have order 8. The five `L4` classes have order 128 or 768. `L1` and `L2` have no class id, so nothing separates them, and reading 9 keeps `L0`. That reading was written before scoring and was not reopened afterwards.

## What the result shows

- **No layout gives correct 4D gravity from its own action.** Every layout fails G2 for the same reason: nothing gives the volume modulus a mass, so gamma is 1/10 or 1/8, which Cassini excludes. The default 4D action avoids this only through a declared mass.
- **Five orbifolds contain SU(3)xSU(2)xU(1) geometrically**: 163 and 388 through SU(3) and SU(2), and 150, 152 and 406 through SU(4) and SU(2). None of the five has a codimension-7 point, so none has chiral matter by the known mechanism. They are not a source for the Standard Model. The U(1) was not checked to be hypercharge.
- **Every class with codimension-7 points either fails G3 or has a stratum with no assigned group.** For those 220 classes G4 is open, because no code classifies their points.
- **The two-time layouts fail G1**, because the action does not remove the second time.
- **No layout makes a counted prediction.** No published quantity records a reference value for the Standard Model plus general relativity.

## Interpretation choices, all made before scoring

- A folded locus is credited with neither SU(3) nor SU(2). Crediting SU(2) changes no class.
- Ignoring folding altogether would add 20 classes to G3. They are not counted. The scan's own `has_su3_su2` field ignores folding, so it overstates.
- Under the looser reading of G5, `L1` and `L2` would pass it by predicting an excluded gamma. That is not counted.

## Open

1. Choosing between `L1` and `L2` needs an owner ruling or a further gate fixed in advance.
2. The fields at the singular loci are not reduced to 4D, so G1 is open for all of `L4`.
3. The codimension-7 points of 220 classes are unclassified.

Input: 740 records, sha256 `e1e0362fc3a9259018492d1adc2cb6c3b39bf9bafc5600087b9c49d92662e3b6`.
