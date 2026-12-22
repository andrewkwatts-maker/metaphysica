# P8 map: mechanisms that give gravity, gauge fields and chiral matter from geometry

Scope: catalogue from memory of the literature, mapped onto the project. Read-only, nothing run.
Speculative, unvalidated model: no framework result is stated as established. Every literature
item is `source_unverified` (no paper opened). Repo facts carry file:line; "not checked" marks
the rest. Gates G1-G6: `docs/plan/programme/PROGRAMME_2026-11-11.md:125-130`.

## Project facts used (read, not run)
- Bulk 26D (24,2), shadows 13D(12,1) x 2; `D_crit = 26` and the Bars ghost appeal withdrawn; the
  lattice obstruction (24-2 = 6 mod 8) unanswered; Sp(2,R) invoked, not derived;
  TCS obstruction (b2+b3 odd, (4,24) even) open (`docs/claude-context.md:33-40`).
- Internal Y_7 of holonomy G2: smooth gives U(1)^b2 only; `GAUGE_SOURCE_CLASS` is None;
  `nonabelian_gauge_source` fails (`src/metaphysica/simulations/PM/gauge/master_ladder_zero.py:17-24,70-82`).
- Engine: `Action` has dim, signature, fields, monomial terms (`actions/model.py:97-120`);
  `field_equations` refuses any term but R and one kinetic bilinear (`field_equations.py:59`, via
  `design/p8_map/actions.md` Finding 6); no gauge-group type (`actions.md` section 4).

## Catalogue
Format: input | gravity | gauge (reach) | chirality, generations | binding no-go | experiment can
rule out | engine can / cannot.

**M1 Kaluza-Klein isometries.** Smooth compact n-manifold | D-dim Einstein-Hilbert, G_N = 1/(M^(D-2) Vol)
(form used at `actions.md` section 5) | Killing vectors; group = isometry group; SM needs n >= 7
(Witten 1981, source_unverified) | none from smooth reduction; index needs a background field or
singularity | Witten 1983 no chirality; compact G2 holonomy has no continuous isometries
(source_unverified), so M1 excludes a smooth G2 Y_7 | extra gauge bosons, KK tower, varying
constants | can: Killing algebra of a named coset, KK masses; cannot: isometries of a general manifold.

**M2 G2 holonomy, ADE and conical singularities, 3-form.** Y_7 with singular loci | 11D sugra on Y_7
gives 4D N=1, b3 moduli; the project's 26D is not 11D, so this is an analogy | smooth: U(1)^b2
(Acharya; Atiyah-Witten, cited `master_ladder_zero.py:22-24`, source_unverified); A_(k-1) loci give
SU(k), D and E loci give SO and E groups; SU(3)xSU(2)xU(1) from A2, A1 loci plus U(1)s | isolated
conical points give chiral fermions (Acharya-Witten, source_unverified); generations = point count,
set by hand | smooth G2: no non-abelian, no chirality; Z2^3 with 12 A1 loci kept gives adjoint
chirals only, non-chiral (`master_ladder_zero.py:60-82`; result not rerun here) | moduli without
potential (fifth forces), no stabilisation | can: Betti, ADE group from a locus list, `chiral_index`;
cannot: metric on a singular G2 space, 3-form equations (refused by `field_equations`).

**M3 Heterotic-type lattices.** Even self-dual lattice; Frenkel-Kac; Niemeier (24 lattices, rank 24)
| from the string world-sheet, not a point-field action | Frenkel-Kac builds any ADE algebra from a
root lattice; E8xE8, SO(32) in 16D | CY3 bundle index gives generations (source_unverified) | even
self-dual needs n - n' = 0 mod 8, the project has 6 mod 8 (`claude-context.md:36-38`, unanswered);
Distler-Garibaldi: E8 cannot hold three generations (source_unverified) | proton decay, unification
scale, exotics | can: root count, theta series, sublattice counts; cannot: amplitudes, world-sheet
consistency. Lattice is input, so G3 "not typed in" fails.

**M4 F-theory, S-theory, two-time physics with Sp(2,R).** Elliptic CY4 with 7-brane loci; (d,2) space
with gauged Sp(2,R) | IIB sugra with varying coupling; in 2T the 4D physics is a gauge-fixed shadow
(Bars, source_unverified) | F: ADE from the Kodaira type; SU(5), SO(10), E-type; 2T: group chosen by
hand | F: matter curves, generations from flux | two times give ghosts and closed timelike curves
unless Sp(2,R) is gauged; project withdrew the ghost appeal (`claude-context.md:36-37`); F-theory has
no 12D Lagrangian; S-theory is a proposal | GUT proton decay, exotics | can: Kodaira type to group,
Euler number, flux count, signature-aware spinor count (`actions.md` Finding 7); cannot: 12D action,
BRST constraint.

**M5 Brane stacks.** N coincident, intersecting or magnetised branes, singularity C^3/Z_n | closed
sector; G_N from volume and warp | U(N) per stack; SM-like quivers; Sp, SO with orientifolds | intersection
numbers count chiral bifundamentals; generations = intersection number | tadpole cancellation; U(1)
anomalies (Green-Schwarz) (source_unverified) | Z' bosons, low string scale | can: intersection
numbers, quiver anomaly integers; cannot: brane dynamics. Brane data are input unless the action
sources them.

**M6 Gauge fields from extended gravity (graviweak, E8 unification).** Larger connection, frame bundle
(Lisi-style E8, source_unverified) | MacDowell-Mansouri or Plebanski with larger group | part of the
connection is the gauge field | fermions in a rep of the large group | Coleman-Mandula; Weinberg-Witten;
Distler-Garibaldi (all source_unverified) | extra gauge fields absent in data | can: branching and
anomaly check; cannot: evade Coleman-Mandula. Reach G3 on paper, G4 blocked.

**M7 Spectral action (noncommutative geometry).** Spectral triple (A, H, D), finite algebra A_F | Tr f(D^2/L^2)
expands to Einstein-Hilbert, Weyl-squared, cosmological terms | unitary group of A_F; SM from
M_3(C)+H+C with a Higgs (source_unverified) | grading of the finite triple; three generations typed in |
early Higgs-mass prediction was off and needed an extra scalar (source_unverified); unification-scale
couplings are inputs | coupling relations, Higgs mass | can: heat-kernel coefficients, group from algebra;
cannot: derive A_F from the 26D geometry.

**M8 Flux compactification, Freund-Rubin, exceptional field theory.** Form flux F_q on the internal space;
AdS_p x S^q; E7 or E8 covariant sugra (source_unverified) | AdS_p x S^q from flux and curvature balance;
4D needs uplift | sphere isometry, e.g. SO(8) on S^7 | none from spheres | Maldacena-Nunez: no 4D de Sitter
or Minkowski with warped flux and compact space without sources violating the energy condition
(source_unverified) | AdS sign of dark energy | can: flux and curvature balance (needs a form term);
cannot: decay stability. Reach G1, G2.

**M9 Orbifolds with fixed points.** T^n/Gamma, Z2^3, twisted sectors | bulk on the quotient; fixed loci localise |
ADE singularities as M2; Wilson lines break the group | chiral modes at fixed points; heterotic
orbifolds count generations by fixed points (source_unverified) | modular invariance, fixed-point
anomalies; repo Z2^3 is non-chiral (`master_ladder_zero.py:60-82`) | exotics | can: fixed-point count,
`betti_with_keep`, group closure (`master_ladder_zero.py`, `o.close_group`, `o.analyse`); cannot:
twisted spectrum.

**M10 Emergent and Berry connections.** State family over moduli; composite gauge field of a sigma model |
induced (Sakharov), not derived | emergent U(1) or SU(N) | Chern numbers (condensed-matter analogy,
source_unverified) | Weinberg-Witten bars composite massless spin-2 and charged spin-1 with a covariant
current (source_unverified) | Lorentz violation | can: Berry phase and Chern number given a Hamiltonian;
cannot: make the connection a force of the action.

**M11 Twisted torus with plane tension and flux (not tried).** Nilmanifold with negative curvature,
negative-tension planes, G4 flux, antiperiodic fermions | 11D sugra; our 26D is not 11D | E8 wall |
three-family variants claimed at leading order only | negative tension is the declared cost that avoids
Maldacena-Nunez; needs curvature, so it excludes a Ricci-flat G2 Y_7 | sign of dark energy, light moduli |
can: scaling powers and window; cannot: planes, warping, KK stability. Reach G1 at most.
Source read in part: arXiv:2612.30255, not peer reviewed; see `PREPRINT_REVIEW_2026-12.md`.

**M12 Mirror fermions gapped by a pairing field (not tried).** Vectorlike lattice spectrum plus a rotor field |
none | group is an input | leaves chiral matter only if the spectrum has complex representations;
generations are an input | our kept-A1 spectrum has SU(2) adjoints only, which are real, so nothing chiral
is left | mirror states at the cutoff | can: check that representations are complex and anomaly-free;
cannot: show the gap. Cannot pass G3; see `PREPRINT_REVIEW_2026-12.md`.

## Mapping onto the project (options; none built)
Project: 26D (24,2) bulk, two 13D shadows, Y_7 internal.
- M1: option "internal class = coset"; excludes smooth G2.
- M2: the project's line; set `GAUGE_SOURCE_CLASS` (`master_ladder_zero.py:21`) to a D-028 class; add conical points.
- M3: option "lattice sector" testing sub-lattices; the 6 mod 8 obstruction is recorded as the result.
- M4: Sp(2,R) gauging as an alternative to the shadow split (documented, `config/constants.py:33,42`); needs a ghost count.
- M5: source term type "brane stack on locus". M6: needs a gauge-group type; run as no-go records.
- M7: spec field "finite algebra"; needs operator-tree terms. M8: needs a form-flux term in `field_equations`.
- M9: Z2^3 is already in code; add other Gamma. M10: low priority.
Needed by every row (`actions.md` Findings 1-8): gauge-group type, source class, form term,
observable-with-tolerance type, status field for no-go paths.

## First ordering (reach over cost; judgement from reading, not measured)
1. M2 + M9: code exists, reach G3, G4 only with conical points; cost low; non-chiral so far.
2. M5 counting: integer checks, reach G4 on counts; cost low; sources are inputs.
3. M4 Kodaira and flux counting: reach G4; cost medium; no 12D action.
4. M8 flux term: reach G1, G2; cost medium.
5. M7 finite algebra: reach G3 with input; cost medium.
6. M3 lattice sector: reach G3 by input; cost medium; use as a test of the obstruction.
7. M1 coset: reach G3, not G4; cost low; excludes smooth G2.
8. M6, M10: no-go family; run last as recorded no-go checks.

## Findings that the design must use
1. G3 says "sourced by the action, not typed in"; M3, M5, M7 take the group as input and cannot pass it unless the action carries the source.
2. A smooth compact G2 Y_7 has no isometries, so M1 and the project's Y_7 exclude each other; non-abelian groups need singular loci (M2, M9) (`master_ladder_zero.py:22-24`).
3. The only mechanism in code is M2/M9 (Z2^3, kept A1 loci); it gives adjoint chirals only (`master_ladder_zero.py:60-82`).
4. Witten 1983 means every path needs singular loci, flux with a bundle, or branes for G4; the spec needs a chirality-source field.
5. Weinberg-Witten, Coleman-Mandula, Distler-Garibaldi bind M6 and M10; store them as no-go records, not scores.
6. The ruled bulk carries three open costs (D_crit, ghosts, 6 mod 8) (`claude-context.md:33-40`); M3 and M4 are where they bite, so those paths must print them.
7. `field_equations` refuses form, mass and gauge terms (`actions.md` Finding 6); M8 and the G2 3-form need that extension first.
8. Several rows reduce to integer counts (index, Betti, intersection number, fixed points): cheap screens before a full build.

## Gaps
1. No literature item was opened; every reference is source_unverified and from memory.
2. Not checked: whether the b3_24 census files hold lattice data usable for M3.
3. Not checked: the output of `active_scan` (has_su3_su2, b1) for Z2^3; only code was read.
4. Not determined: whether the 26 -> 13 + 13 split can be written as an Sp(2,R) gauge fixing in the engine.
5. Not determined: which D-028 class the owner would adopt for `GAUGE_SOURCE_CLASS`.
6. Not determined: cost of each option; the ordering is judgement only.
7. Not checked: whether any 12D S-theory action exists; named only as a proposal.
8. Not checked: exact conditions of Maldacena-Nunez and Weinberg-Witten, or their reach on a (24,2) bulk.
