# Closure search, round 2 (pre-registration)

Written 2026-12-23, before any candidate below was scored. Round 1 (`LAYOUT_GATES_1.md`) stays as it is.
Do not edit after the first score. A change means a new round with a new file.

Question: is there a geometry whose own action closes every step from the bulk to a 4D world like ours, with nothing
declared by hand? "No path closes" is a valid result. This round changes no default and no published number.

## What was already known when this was written

- Round 1: every layout fails G2, because no action gives the volume modulus a potential.
- `moduli_scaling_screen.py` allows a de Sitter window 1/4 < AC/B^2 < 9/35 for G4 flux, Casimir energy and
  seven-form flux on a Ricci-flat Y_7, and leaves it "undetermined" when Y_7 has several spin structures.
- Published, read through a page summary: Bento and Montero (arXiv:2510.18945) find no such minimum for d > 3, because
  axions cancel the seven-form flux once G4 flux is on. De Luca, Silverstein and Torroba (arXiv:2104.13380) propose a
  de Sitter minimum on a hyperbolic 7-manifold, without a full stability proof and without gauge or matter content.
  Acharya and others (hep-th/0606262) fix moduli by gaugino condensation on singular G2 spaces; without charged hidden
  matter their minima are AdS.
- A tally of the 740 D-028 records was looked at: 672 classes have two or more A-type loci with b_1 = 0; 139 have A1
  and A2 loci; the invariant b_3 is 3 (37 classes) or 5 (703); 220 classes have codimension-7 points.
  No homology class of a locus was looked at.
- So S1 and S2 below are expected to be mostly negative, and S3 is open.

## S1. Which sources can fix the volume (exact)

Geometric fact: at fixed shape every source is one power of the size L. For n internal dimensions, in the 4D Einstein
frame, V is a sum of c L^-a with
- a = n for a bulk cosmological constant; n + 2 for curvature, with sign minus that of the integrated curvature;
- a = n + 2q for internal q-form flux, positive; a = 2n - k for a 4D-filling brane wrapping k internal dimensions, with
  the sign of its tension; a = 2n + 4 for one-loop Casimir energy of massless fields, either sign.

Order the terms by a, with equal powers merged. L dV/dL has the same sign pattern, so critical points are at most the
number of sign changes. Hence a minimum with V > 0 needs + - + inside the pattern, and a minimum of any kind needs - +.
This is necessary for a vacuum at every shape, not sufficient.

Enumerated: actions `A26` per shadow (metric and spinor), the same in any D from 5 to 26, and 11D supergravity; curvature
sign -, 0, +; Casimir sign -, 0, +; each flux on or off. Sources absent from the action are listed separately as declared.
Would refute it: an explicit potential of these powers with a minimum the pattern forbids.

## S2. Seven-form flux against G4 flux

Geometric fact: on a closed oriented 7-manifold, H^3 and H^4 are dual under the cup product. If the free class of G4 is
not zero, some harmonic C3 shift changes the internal seven-form flux by any real amount, so the energy is lowest at
zero effective seven-form flux. Then the two fluxes never both hold up the volume. To check by exact computation.
Consequence to test: in 11D supergravity at this order, the only pattern left with V > 0 is negative curvature, negative
Casimir energy and seven-form flux, with G4 = 0.

## S3. Condensing loci on T^7/Gamma

Geometric fact: an A_{k-1} locus Q with b_1(Q) = 0 carries pure SU(k) gauge theory away from crossings, and its gauge
coupling is the volume of Q, a linear function f_Q on the invariant 3-forms. With superpotential W = sum A_Q exp(i b_Q f_Q)
a supersymmetric vacuum with W not 0 needs dK proportional to a combination of the f_Q. Since dK is proportional to the
class of *phi, the test is: *phi, at some phi in the moduli cone, lies in the span of the Poincare duals of the
condensing loci.

Recorded per class, for all 740: the vectors f_Q, their rank against the invariant b_3, whether the span condition has a
solution, and whether two loci with parallel f_Q have different k (the racetrack that allows weak coupling).
PASS needs the span condition, a racetrack pair, and SU(3) and SU(2) loci besides that pair. PROVISIONAL if PASS holds but
the loci cross, because matter at crossings is not classified and can stop condensation. A rank below b_3 leaves axions
massless, and is reported. The sign of the vacuum energy is negative unless hidden charged matter is shown.
Would refute it: a class where the f_Q computed from the lattice disagree with the direct volume of Q.

## S4. Are the master actions valid

Re-derived by code that imports nothing from `metaphysica.actions`:
1. Einstein equations with a scalar, by varying a reduced Lagrangian, against `field_equations`.
2. The kinetic matrix of 4D gravity plus the volume modulus after going to the Einstein frame, for n = 1 to 22: sign, and
   gamma = 1/(n + 1).
3. Anomaly sums of the declared matter: the six sums per generation, plus the Witten SU(2) count.
4. The scalar potential: minimum, positive mass matrix, and its value against the value used by the ladder.
5. Existence of the spinor kinetic term in (24,2) and (12,1), from explicit gamma matrices in low dimensions with the same
   signature mod 8, against `spinor_bilinears`.
Each check carries a control that must fail. A disagreement is reported before anything is changed.

## The closure table

A candidate is an action with an internal family. Steps, each PASS, FAIL, PROVISIONAL, NOT_EVALUABLE or HOLDS_BY_INPUT:

| Step | Question |
|---|---|
| K1 | Does the background solve the action's field equations, with the sources that fix its size included? |
| K2 | Is every dimension or time removed by the action? |
| K3 | Is the volume fixed by the action's own sources (S1 to S3)? |
| K4 | Is the vacuum energy not negative, with the internal size far below the 4D curvature radius? |
| K5 | Are all other shape moduli heavy? |
| K6 | Does the geometry give a group containing SU(3)xSU(2)xU(1)? |
| K7 | Does it give chiral matter with vanishing anomalies? |

Candidates: `L0`, `L1`, `L2`; 11D on a smooth hyperbolic 7-manifold; 11D on a positively curved Einstein 7-manifold with
seven-form flux; 11D on a flat T^7/Gamma with Casimir energy; and the T^7/Gamma classes grouped by S3 outcome.
A path is CLOSED only if K1 to K7 are all PASS. Evidence from a paper that the repo does not recompute is PROVISIONAL.
Every candidate is listed with its first failing step. None is dropped, and none is compared with measured particle data.

## Counting

Combinations tried are printed with the result: S1 patterns, S3 classes and closure candidates.
