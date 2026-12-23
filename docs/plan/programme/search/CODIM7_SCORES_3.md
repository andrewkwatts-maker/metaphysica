# Closure search, round 3: result

**No target class has chiral matter at its codimension-7 points.** All 35 classes FAIL, at all 944 points (orbits under Gamma).

Scored 2026-12-23 against [CODIM7_GATES_3.md](CODIM7_GATES_3.md), which was committed first. Code: `src/metaphysica/modelspace/codim7_points.py`, scan `scripts/scan_codim7_points.py`. No default and no published number changed.

## Counts

| Type of point | Points | Classes | SU(k) loci through the point | Unfolded SU(3) and SU(2) meet | Verdict |
|---|---|---|---|---|---|
| stabiliser of order 8 | 648 | 35 | 7 of SU(2) | no | FAIL |
| stabiliser of order 24 | 296 | 35 | 7 of SU(2), 4 of SU(3) | yes | FAIL |

- Every class has points of both types. No locus through a point is folded there, and none has a D or E type group.
- Every locus through a point is mapped to itself by some element that moves it, so the point is also a singular point of the locus.
- The points reproduce the D-028 records (orbit sizes and stabiliser orders) in every class. For 19 classes a slower search over all pairs of loci gave the same points.

## Why

The gauge groups do meet at a point, in all 35 classes. What fails is chirality. A flat point R^7/H always has the symmetry
x -> -x. With C -> -C it is a symmetry of M-theory, it leaves the four large dimensions alone, and it turns every SU(k) at the
point into its conjugate. So the left-handed matter equals its own conjugate.

This reason does not depend on the class. It would hold for any finite H, not only for the two types found.

## What this rests on

- Computed: the stabilisers, the loci through each point, and that x -> -x keeps the exceptional spheres of each. The control, a
  map that inverts Z_k as in the known curved cones, is not failed by the same code.
- From the literature: that the reflection with C -> -C is a symmetry of M-theory.
- Assumed, as in D-028: no discrete C field at the points.

## Consequence for the closure table

For flat T^7/Gamma, step K7 was "not evaluable" in round 2. By this round's rule it is FAIL for the 35 classes scanned. 520 of the 740 classes have
no codimension-7 point, which already fails. The remaining 185 classes were not scanned; the reason above applies to them, but
their premises were not checked by computer. The round 2 files stay as they were.

So a flat orbifold cannot be the end point of a closed path unless one of the open cases below changes the argument.

## Open, not scored

1. A discrete C field at a point that differs from its own negative (a torsion class of order above 2 on S^6/H).
2. Curved spaces with conical points, reached by deforming T^7/Gamma or built directly. The known chiral cones are of this kind.
3. Hyperbolic 7-spaces with singular loci (lead 1 of round 2). A point there is locally R^7/H as well, so the same reflection acts near it.
   Chirality would again need a C field, or a curved cone. This is an expectation, not a result.
