# Closure search, round 2: result

**No path closes.** None of the 8 candidates passes all seven steps, and each one has at least one outright failure.

Scored 2026-12-23 against [CLOSURE_GATES_2.md](CLOSURE_GATES_2.md), which was fixed first. The table is computed by `src/metaphysica/modelspace/closure_table.py`, and a test compares this file with it. No default and no published number changed.

- K1: the background solves the equations. K2: the action removes every extra dimension or time. K3: the volume is fixed.
- K4: the vacuum energy is not negative and the internal space is small. K5: the other shapes are heavy.
- K6: the group contains SU(3)xSU(2)xU(1). K7: chiral matter without anomalies.
- "Provisional" means that it rests on a paper or on a necessary condition only. For a family of orbifolds, each entry is the best class for that step, so two good entries need not belong to one class.

## Table

| Path | K1 | K2 | K3 | K4 | K5 | K6 | K7 | First failure |
|---|---|---|---|---|---|---|---|---|
| `L0` 26D (24,2), smooth Y_7 (default) | PASS | FAIL | FAIL | not evaluable | FAIL | FAIL | FAIL | K2 |
| `L1` one time, smooth Y_7 | PASS | PASS | FAIL | not evaluable | FAIL | FAIL | FAIL | K3 |
| `L2` 11D, smooth Y_7 | PASS | PASS | FAIL | not evaluable | FAIL | FAIL | FAIL | K3 |
| 11D, smooth hyperbolic 7-manifold | provisional | provisional | provisional | provisional | not evaluable | FAIL | FAIL | K6 |
| 11D, positively curved Einstein 7-manifold with seven-form flux | PASS | PASS | PASS | FAIL | not evaluable | provisional | FAIL | K4 |
| 11D, flat T^7/Gamma with Casimir energy (740 classes) | not evaluable | PASS | provisional | FAIL | not evaluable | PASS | not evaluable | K4 |
| T^7/Gamma, condensation fails S3 (729 classes) | not evaluable | PASS | FAIL | not evaluable | not evaluable | PASS | not evaluable | K3 |
| T^7/Gamma, span condition and racetrack pair (11 classes) | not evaluable | PASS | provisional | FAIL | provisional | not evaluable | not evaluable | K4 |

**`L0` 26D (24,2), smooth Y_7 (default)**

- K1: the Ricci-flat background solves the equations; no source fixes its size.
- K2: the action does not remove the second time.
- K3: Ricci-flat: Casimir energy is the only source, and one source has no minimum.
- K4: no volume minimum, so no vacuum to judge.
- K5: the shape moduli of Y_7 have no potential.
- K6: no singular locus: abelian group only.
- K7: smooth space: no codimension-7 point (round 1, reading 17).

**`L1` one time, smooth Y_7**

- K1: the Ricci-flat background solves the equations; no source fixes its size.
- K2: one time; every step down follows (round 1, G1).
- K3: Ricci-flat: Casimir energy is the only source, and one source has no minimum.
- K4: no volume minimum, so no vacuum to judge.
- K5: the shape moduli of Y_7 have no potential.
- K6: no singular locus: abelian group only.
- K7: smooth space: no codimension-7 point (round 1, reading 17).

**`L2` 11D, smooth Y_7**

- K1: the Ricci-flat background solves the equations; no source fixes its size.
- K2: one time; every step down follows (round 1, G1).
- K3: one spin structure, so no leading Casimir term; both fluxes push the same way.
- K4: no volume minimum, so no vacuum to judge.
- K5: the shape moduli of Y_7 have no potential.
- K6: no singular locus: abelian group only.
- K7: smooth space: no codimension-7 point (round 1, reading 17).

**11D, smooth hyperbolic 7-manifold**

- K1: De Luca, Silverstein, Torroba (arXiv:2104.13380); not recomputed.
- K2: one time; the split into 4 + 7 rests on the same paper.
- K3: the signs allow a minimum (S1, S2); the minimum itself is from the paper.
- K4: De Luca, Silverstein, Torroba (arXiv:2104.13380); not recomputed.
- K5: no full stability matrix found in the paper.
- K6: a closed hyperbolic space has a finite symmetry group and, being smooth, no singular locus: abelian group only.
- K7: smooth space: no codimension-7 point (round 1, reading 17).

**11D, positively curved Einstein 7-manifold with seven-form flux**

- K1: exact solution, computed for the round S^7.
- K2: one time; the 4 + 7 split is a solution of the action.
- K3: curvature against seven-form flux: one minimum.
- K4: negative energy, and the S^7 radius is twice the AdS radius.
- K5: shape spectrum not computed.
- K6: spaces with this symmetry group are known in the literature; not computed.
- K7: smooth space: no codimension-7 point (round 1, reading 17).

**11D, flat T^7/Gamma with Casimir energy (740 classes)**

- K1: the shape equations with Casimir energy are not solved.
- K2: one time (round 1).
- K3: the signs allow a minimum at fixed shape; coefficients not computed.
- K4: the only minimum allowed has negative energy (S1, S2).
- K5: shape potential not computed.
- K6: 5 of 740 classes (round 1, G3).
- K7: 220 classes have unclassified codimension-7 points; none is among those 5.

**T^7/Gamma, condensation fails S3 (729 classes)**

- K1: fields at the singular loci are not reduced to 4D (round 1).
- K2: one time (round 1).
- K3: 629 classes miss the span condition; 100 meet it with no racetrack pair.
- K4: no volume minimum, so no vacuum to judge.
- K5: follows the volume step.
- K6: 5 classes (round 1, G3).
- K7: codimension-7 points not classified.

**T^7/Gamma, span condition and racetrack pair (11 classes)**

- K1: fields at the singular loci are not reduced to 4D (round 1).
- K2: one time (round 1).
- K3: every pair crosses other loci, and its larger group is folded.
- K4: negative energy unless hidden charged matter is shown, and none is.
- K5: the loci span all five moduli; no mass matrix computed.
- K6: some strata have no assigned group, and every locus above SU(2) is folded.
- K7: codimension-7 points not classified.

## What the result shows

- **The default path fails at the second time, and also at the volume.** Changing to one time or to 11D removes only the first problem.
- **Ricci-flat spaces cannot give a positive vacuum energy from these sources.** With G4 flux on, the axions cancel the seven-form flux. With it off, only a negative minimum is left.
- **The hyperbolic 7-manifold goes furthest without a failure, up to K5.** That rests on one paper that proposes the vacuum and that we have not recomputed. A smooth hyperbolic space then gives no SU(3) or SU(2).
- **Condensing loci do not close the gap.** Nine classes meet the S3 rule provisionally as written, but only through loci where a symmetry folds the local group. Under round 1's reading 11 (the group is the 4D one) none qualifies.
- **No class is known to have both the gauge group and chiral matter.** The 5 classes that pass the gauge step have no codimension-7 points.

## Combinations tried

| Search | Tried | Outcome |
|---|---|---|
| S1, sources in the actions | 234 | V >= 0 is possible only in 11D supergravity |
| S1, with declared extra sources | 576 | listed separately, not counted as the action's own |
| S3, orbifold classes | 740 | 111 meet the span condition, 48 have a racetrack pair, 11 have both |
| Closure candidates | 8 | none closed |

## The master actions (S4)

The equations were derived again by separate code, in `tests/actions_independent/`. The Einstein and scalar equations, the volume kinetic term, gamma = 1/(n + 1), the anomaly sums, the Higgs masses and the spinor terms all agree. Three problems remain:

1. **The Higgs vacuum energy is missing from the expansion history.** The declared potential gives about -10^8 GeV^4 at its minimum, about 55 orders of magnitude above dark energy, and no cancelling constant is declared.
2. **No 4D term is derived from 26D or 13D.** The Standard Model and the two scalars are declared. The design table calls `R` and `psi_kin` reductions, while the engine labels them declared.
3. **The gamma check uses a coupling of the volume scalar to matter that the 4D action does not contain.**

## Limits

- Leading order, fixed shape, no warping. Membrane instantons and flux-induced Casimir energy are not covered.
- "G4 flux off" means that its free class is zero. Torsion classes do not cancel the seven-form flux.
- The sign rule is necessary for a minimum. It does not show that one exists.
- The papers were read partly through page summaries.

## Leads for a round 3, not scored

A new round needs its own rules, fixed first.

1. **Hyperbolic 7-spaces with singular loci.** Negative curvature is the only sign pattern left with positive energy, and singular loci are the only known source here of SU(3) and SU(2). No example has been looked for. Without G2 holonomy there is no supersymmetry to control the corrections.
2. **Codimension-7 points.** 35 classes have unfolded SU(3) and SU(2) loci together with such points. Classifying those points decides whether any orbifold has both the group and chiral matter.
