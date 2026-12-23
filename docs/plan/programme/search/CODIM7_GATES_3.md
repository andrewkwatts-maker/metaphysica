# Closure search, round 3: codimension-7 points (pre-registration)

Written 2026-12-23, before any stabiliser at a codimension-7 point was computed for this round. Rounds 1 and 2 stay as they are.
Do not edit after the first score. A change means a new round with a new file.

Question: can any flat orbifold T^7/Gamma of the D-028 class carry chiral matter at its codimension-7 points, next to
unfolded SU(3) and SU(2) loci? "No" is a valid result. This round changes no default and no published number.

## What was already known when this was written

- 220 of the 740 classes have codimension-7 points. 35 of them also have unfolded SU(3) and SU(2) loci.
- The records give only the orbit size and the order of the stabiliser of each point. One record (class 240) was printed
  while its format was being read. No stabiliser, character or set of loci at a point was looked at.
- The argument below was found before the scan and does not depend on the class. The expected result is therefore FAIL
  for every point, and the scan tests the premises instead of searching for a winner.

## The geometric reason

Notation: P is a codimension-7 point, H in G2 is its finite stabiliser, and the space near P is R^7/H. K = Z_k in H fixes a
3-plane W, whose normal space is C^2/Z_k and carries SU(k).

- C1. The map s: x -> -x commutes with H, so it is an isometry of R^7/H. It reverses orientation, because 7 is odd.
- C2. Reflecting an odd number of directions together with C -> -C is a symmetry of M-theory. Applied to s it does not move
  the four large dimensions. It is a unitary internal symmetry, so it keeps the 4D chirality of a massless fermion.
- C3. The SU(k) gauge field is A = integral of C over the exceptional spheres of C^2/Z_k. An orientation-preserving map of
  C^2 that commutes with Z_k fixes the classes of the spheres; one that inverts Z_k acts on them as -1, up to the Weyl
  group. s acts on C^2 as -1, which commutes with Z_k. So the spheres stay, C changes sign, and A -> -A: charge conjugation,
  for every locus through P at once.
- C4. Hence the left-handed massless matter at P is a representation R equal to its own conjugate. Its net chirality is zero
  for the whole gauge group.
- C5. A second argument, for k >= 3. The SU(k)^3 anomaly of the matter at P equals the flux, through the sphere around P
  in W, of the U(1) curvature of the normal bundle (Witten, hep-th/0108165). The flat orbifold has no curvature, so it is zero.

Known chiral points (Atiyah and Witten, hep-th/0107177; Acharya and Witten, hep-th/0109152) escape C1 to C4 because they are
curved cones: there the known orientation-reversing map inverts Z_k, so A -> +A. This is the control.

## What is computed for each class

For the 35 classes, and for the others among the 220 if the time allows, for each orbit of codimension-7 points:
1. H from the lattice, its order, and whether it matches the record.
2. That every element of H preserves the 3-form, and that H fixes no vector.
3. The A-type loci through P: k, and whether some element of H inverts Z_k (folded at P).
4. The action of s on Z_k for each of them (C3), and the outcome for A.
5. Whether an SU(3) and an SU(2) locus, both unfolded at P, meet there.

## Verdicts

| Verdict | Condition |
|---|---|
| FAIL | s normalises H and gives A -> -A on every A-type locus through P, with the C field at P equal to its own negative |
| OPEN | some premise of the FAIL row does not hold at P |
| NOT_EVALUABLE | H from the lattice does not match the record |

A class FAILS K7 if every point fails. PASS cannot be given by this round: it has no index computation.

Would refute it: a map in the scan for which s does not commute with H; a published flat point R^7/H with C = 0 and chiral
matter; or a non-zero SU(k)^3 anomaly at a flat point.

## Limits fixed in advance

- C2 is a property of M-theory that is taken from the literature. C1 and C3 are computed.
- A discrete C field at P that differs from its negative (a torsion class of order above 2 on S^6/H) is not covered.
  D-028 declares none. It is a declared choice, and it is listed as open.
- The argument is for flat points. Deforming T^7/Gamma to a curved space with conical points is not covered.
- Loci with b_1 > 0 and circle strata give matter in conjugate pairs; they are not scored here.

## Counting

Classes, points and distinct pairs (order of H, list of loci) looked at are printed with the result.
