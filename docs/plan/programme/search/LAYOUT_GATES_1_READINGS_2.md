# Layout gates, round 1: how G3, G4 and G5 are read

Written 2026-12-23, before any code for G3, G4 or G5 existed and before any orbifold layout was scored.
The gates file and the first readings are unchanged. This file is hashed and pinned with them, and none is edited after the first score.

## What was known when this was written

- G1 and G2 had been evaluated on `L0`, `L1` and `L2` while they were being built: `L0` fails both, `L1` and `L2` pass G1 and fail G2 (gamma = 1/10 and 1/8).
- A synthetic `L4` record gives G1 NOT_EVALUABLE, because the fields at the singular loci are not reduced to 4D yet.
- All 740 scan records exist. Two were opened to learn their field names (classes 314 and 240). Both have many crossing loci and strata that are not of A type. The number of classes that would pass any gate below had not been counted.

As before, where two readings were possible the literal one was taken, even where it is harder to pass.

## G3

11. **The group is the 4D one.** An A_{k-1} locus gives SU(k) in 4D only if no loop around it acts on the local group by the outer automorphism. The scan labels a locus by its local type and does not check this. The record shows it: the locus keeps SU(k) only if its number of invariant exceptional classes is k - 1. If it is smaller, the locus counts as the folded group and does not supply SU(3). SU(2) has no outer automorphism.
12. **"From different loci."** Two different orbits of loci under Gamma.
13. **"A U(1) is computed."** Either the space has b_2 > 0 with its other loci resolved (only when the resolution formula applies to the record), or a third locus orbit, different from the two used, supplies a group of rank at least 1. The gate asks for containment and nothing more. It does not ask that this U(1) act as hypercharge. That is printed next to the result.
14. **"Every stratum has an assigned type."** Only A-type strata of codimension 4 have a group assigned by the scan. Any other stratum makes the class NOT_EVALUABLE, even if SU(3) and SU(2) are found elsewhere. Codimension-7 points belong to G4 and do not count here.
15. **When it is a FAIL.** Every stratum is assigned and the group does not contain SU(3)xSU(2)xU(1). `L0`, `L1` and `L2` have no singular loci and an abelian group: FAIL.
16. **`L3`** is NOT_EVALUABLE, as the gates file says.

## G4

17. **Smooth spaces** have no codimension-7 point: FAIL.
18. **Flat points.** A point R^7/G with finite G counts as classified only if code matches it to a model on the published list: the cones over CP^3, SU(3)/U(1)^2 and S^3 x S^3 (Atiyah and Witten), or the unfoldings of ADE singularities (Acharya and Witten). With no match it is unclassified, and the class is NOT_EVALUABLE. A class with no codimension-7 point is a FAIL.
19. **The generation count is not looked at** when deciding the result.

## G5

20. **"Published quantity"** means a quantity that already has an id in the published parameter set. The looser reading would admit anything the gates compute. Under it, gamma = 1/10 or 1/8 for an unstabilised volume modulus would pass G5 for the one-time layouts, because the gates file lets an excluded prediction pass. The literal reading is harder and is used. The result under the looser reading is printed next to the score and does not count.
21. **The chain is read from the build's own provenance.** One step of a barred status anywhere in it is enough to stop a quantity. A quantity with no recorded chain or no status does not pass.
22. **"Differs from the Standard Model plus general relativity"** needs a recorded reference value for that theory. A measured value is not one. Where no reference is recorded, the quantity does not pass.
23. **Layouts with no build.** The published quantities are computed for `L0` only. `L1` and `L2` share its internal space, so a quantity that depends on that space alone can be read for them. For `L3` and `L4` the quantities have not been computed: NOT_EVALUABLE, missing code.

## Reporting

24. The full five-gate table is published for every layout, with the winning margin. If the default changes on a single PASS, the report says so in its first line.
