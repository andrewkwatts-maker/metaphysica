# Review of two AI-assisted preprints (December 2026): lessons for our model

Reviewed 2026-12-22 at the owner's request: learn, copy nothing, cite only what is new to us and used.
Neither paper is peer reviewed. The introduction, mechanism, potential, stability summary and outlook
were read; the supplements, code and proofs were not checked. Our model stays speculative and unvalidated.

## The papers
1. De Luca, Silverstein, Torroba, "A Frontier de Sitter model in M theory", arXiv:2612.30255.
   M theory on a seven-dimensional twisted torus (nilmanifold) with four negative-tension OM5 planes, an E8
   wall, quantised flux and Casimir energy. It reports a metastable de Sitter minimum with
   V = 7.02e-35 M4^4. The authors call their control numerical rather than parametric, and it depends on
   assumptions about matching at the local sources. The internal space does not have G2 holonomy. The
   Standard Model is not obtained: three-family variants exist at leading order, with gauge couplings
   the authors call unrealistically weak and unbroken electroweak symmetry.
2. Craig, "Hamiltonian Formulation of Chiral Lattice Gauge Theories". Unwanted mirror fermions are
   given a mass by a fluctuating pairing field that keeps the gauge symmetry. Three generations of SU(5)
   10 + 5bar are put in by hand. No Higgs or Yukawa couplings.

Neither derives our numbers, supports our model or competes with it. The news headline "Standard Model
explained" is stronger than either paper.

## Compared with what we have tried
| Idea in the papers | Our record | Verdict |
|---|---|---|
| Volume runaway without extra terms | Same power: our V ~ lambda^-5 is their G4 flux term L^-15 with L = lambda^(1/3) (`flux_vacuum.py`) | agrees with ours |
| Horava-Witten wall | E10-32, refuted for our bulk | already tried |
| Casimir energy in the potential | 12b-96, stated as an argument with R^-8, never computed | tried weakly; see below |
| Antiperiodic fermions (Scherk-Schwarz) | not tried | new to us; closed on the adopted path, see below |
| Curvature, plane tension and flux as a perfect square | not tried | new to us; needs curvature, so it excludes a Ricci-flat Y_7 |
| Mirror fermions gapped by a pairing field | not tried | new to us; does not help our present spectrum |

## Our own result from the comparison
Derived here for a Ricci-flat Y_7 at fixed shape, by 11D counting (an analogy: our bulk is 26D).
In the 4D Einstein frame a source with energy density L^-p gives V ~ L^(-7-p), and Vol ~ lambda^(7/3):

- G4 flux: +A lambda^-5. Casimir: -B lambda^-6. Seven-form flux: +C lambda^-7. Curvature: absent.
- With x = 1/lambda, V = x^5 (A - B x + C x^2). A positive local minimum exists if and only if
  **1/4 < A C / B^2 < 9/35**. Below 1/4 the minimum is negative; above 9/35 there is none.
  Correction, 2026-12-23: Y_7 cannot reach this window. With G4 flux on, the C3 axions cancel the seven-form
  flux (C = 0); with it off, A = 0. See `search/CLOSURE_SCORES_2.md`.
- For powers n, n+1, n+2 the upper end is (n+1)^2 / (4 n (n+2)). At n = 6 this gives 49/192, the
  published value for the other geometry, which checks the formula. At n = 5 it gives ours.
- **On the adopted path B = 0 at leading order.** Spin structures are counted by Hom(H_1(Y_7), Z_2).
  `fundamental_group.py` gives pi_1(Y_7) = 1, so there is exactly one, and it carries the parallel
  spinor. Fermions cannot be made antiperiodic, and the one-loop Casimir energy of the
  supersymmetric background cancels. With B = 0 every term is positive and falling: no minimum.

So this route does not close moduli stabilisation. It is a no-go on the adopted path, and it agrees
with decision-log entry C2. Not covered: Casimir energy induced after flux breaks supersymmetry,
membrane instantons, and members of the family with infinite pi_1. Those members do allow other spin
structures, but they do not have full G2 holonomy.

Mirror gapping: our kept-A1 spectrum is SU(2)^12 with adjoint chirals. The adjoint is a real
representation, so a left-handed adjoint is its own mirror. Gapping mirrors would leave no
chiral matter. It becomes relevant only if a path first supplies complex representations.

## Lessons for how we work
1. A volume minimum is not stability. Test shape moduli, axions, KK modes and the warp constraint too,
   and list flat directions by name. They report three.
2. Count scaling powers before searching. A positive minimum with a runaway to zero needs signs +, -, +
   in at least three different powers. This screen costs nothing and rejects most candidates.
3. State the price of a negative-energy source. Orientifold planes, or similar, are how such models
   get round the Maldacena-Nunez theorem; adopting one is a declared cost, not a detail.
4. Test how large an omitted correction must be to destroy a minimum, and publish that number.
5. A narrow window is tuning. Ours spans 2.9 per cent in AC/B^2, so fluxes chosen to land in it
   count as FITTED.
6. Record which steps an AI produced and which were checked independently, and by what.

## Actions
- Add the scaling screen and spin-structure count as a tested module, `moduli_scaling_screen.py`.
- P8 catalogue: M11 (curvature, plane and flux square) and M12 (mirror gapping), both not tried.
- No reference is added to the site: nothing published there uses either paper. If M11 or M12 is ever
  adopted, cite the paper and the earlier work it builds on (Giddings-Kachru-Polchinski for the square,
  Kitaev and Wen for the gapping), after opening those sources.
