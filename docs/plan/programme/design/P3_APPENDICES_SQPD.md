# Phase 3 item 2: appendices S, Q, P, D (alignment)

One module per task. Each appendix must describe the path in force and say plainly which statements are
established mathematics, computed here, posited, fitted, or not evaluated. Correct what is false below;
do not add new claims about the framework.

## Shape of the work (same for each)

- Pattern: `appendix_h_text.py`, `appendix_h_288_roots.py`, `tests/test_appendix_h_follows_path.py`
  (commit `23415cd`). New `appendix_<x>_text.py`: a frozen dataclass of the live numbers plus wording
  functions, read from the forks on every call. Appendix module stays slim. Functions are 60 lines or fewer.
- Reuse `results_text` (`live_b3`, `chi_eff`, `w0_against_desi`, `h0_*`), `cosmology_intro_text`
  (`chirality_status`, `construction_in_force`, `frozen_seed`, `bridges`), `introduction_text`
  (`n_singular`, `is_reachable`, `generations_status`), `geometry_narration` (`render`, `generation_route`,
  `holonomy_claim`), `triple_helpers.closed_form`. No `get_registry()` or module-level registry: it keeps
  the first seed.
- Unchanged: `run()` values, formula ids, labels, order, parameter paths, certificate ids, check names,
  gate ids, section id. Formula LaTeX may change where it is false; category and value must be honest.
- Certificates, checks and gates are computed for the selection in force. One that evaluates nothing must
  say "not evaluated" and must not report a pass; use the convention appendix H uses.
- Test file `tests/test_appendix_<x>_follows_path.py`: expected values typed per seed for the default,
  `seed_24`, `seed_7_joyce`, `seed_19_joyce`, plus one test per false claim removed, plus `run()` unchanged.
- "Before" dumps: `D:\ClaudeScratch\metaphysica\p3app\<module>\before`. Make "after" with the same script
  (`D:\ClaudeScratch\metaphysica\sec_dump.py`) into `...\after` and explain every difference.
- Certificate status is one of PASS, FAIL, OFFLINE, STRUCTURAL, WITHDRAWN; not evaluated is OFFLINE. A gate that
  is not evaluated has result False and says so. Every formula has 3 or more `derivation.steps`. A chosen
  number has parameter status ANSATZ, not DERIVED. Check with `test_ssot_full_compliance.py` (over 5 minutes);
  `D:\ClaudeScratch\metaphysica\p3app\rules.py` runs its nine rules on the named modules only.
- Progress: P, Q and S are done. D and `foundations` are not started; their "before" dumps exist.
- A bare 144, 288, 125, 163 or 137.036 in a text module fails `tests/test_value_context_audit.py`.

## S, spectral residue

- No Laplacian spectrum of Y_7 has been computed. The 125 is an input (`registry.node_count`) and the split
  12+1+36+18+27+31 is a chosen classification, so remove "bijective", "emerge", "not a coincidence" and
  "no free parameters".
- K(t) ~ (4 pi t)^(-7/2) sum a_k t^k. The zeta poles are at s = 7/2 - k with residue
  a_k / ((4 pi)^(7/2) Gamma(7/2 - k)). a_0 = Vol. a_1 = (1/6) int R = 0 on a Ricci-flat metric, so the
  residue at 5/2 is 0, not b3/(4 pi)^2. On a Ricci-flat metric a_2 = (1/180) int |Riem|^2, at s = 3/2;
  it is not an Euler number.
- The published volume, curvature and Euler "residues" are normalisations the model chose: the first puts
  chi_eff where Vol belongs. Keep the numbers, name them so. chi(Y_7) = 0 (closed, odd dimension).
- Zeta sum and determinant leave out the zero mode. The spectrum does not determine the shape in general.
- Selberg's identity is for special spaces such as hyperbolic surfaces. A general closed manifold has only
  the wave-trace singularities (Duistermaat-Guillemin). Geodesics are not shown to be gauge fields.
- m^2 = lambda/L^2 gives Kaluza-Klein masses near the compactification scale. Standard Model particles would
  be zero modes. The published expression for L is dimensionally inconsistent.
- k_gimel = b3/2 + 1/pi on the live seed; 12 + 1/pi is the b3 = 24 value.

## Q, index theorem

- An elliptic differential operator on a closed odd-dimensional manifold has index 0. On Y_7 this is also
  visible directly: A-hat and ch have only even-degree parts, so the integrand has no degree-7 part. So
  "not yet computed" is wrong: the index on smooth Y_7 is computed, and it is zero for every bundle.
  A 4D chiral spectrum in M-theory needs singularities (codimension 7), so chirality stays OPEN (D-011).
- A-hat does not "simplify for G2"; its p_1 term is there, but nothing of degree 7 is.
- ch(E) has even degree and does not couple to the 3-form phi.
- Q.6: with ch written in Chern classes (Q.5) the factors of 2 pi are already inside; drop the prefactor.
- Q.7: int d*j_5 = 2 ind(D), up to sign convention, for one Dirac fermion on a closed 4-manifold. A local
  density cannot equal (1/16 pi^2) ind(D), an integer. This is a statement about 4D, not Y_7.
- Q.8: the numerical index of a Fredholm family is constant on a connected parameter space. The family index
  is a K-theory class whose Chern character is a cohomology class on the parameter space, not an integral
  over it. b3/8 is not a family index.
- Q.9: phi ^ *phi = 7 vol, so its integral is 7 Vol(Y_7), which scales with the metric. It is not chi_eff.
  chi_eff/48 restates n (K3 reading, D-015), and only where the seed has singular involutions.
- "Anomaly cancellation verified via the Fujikawa method", the zero-mode gate and the chiral-orthogonality
  gate evaluate nothing. b3/8 = 3 only at b3 = 24.

## P, G2 holonomy

- Ricci-flat with a parallel spinor is not unique to G2 in 7D: the subgroups SU(3), SU(2) and 1 also have it.
  G2 is the only irreducible (Berger) case, and gives exactly one parallel spinor, so N = 1 in 4D. A closed
  torsion-free G2-manifold has holonomy exactly G2 if and only if pi_1 is finite (Joyce).
- A Ricci-flat internal space does not solve the 4D cosmological-constant problem.
- so(7) = g2 + R^7, and SO(7)/G2 = RP^7. Remove the "fibres of the unit sphere bundle" explanation.
- phi alone fixes the metric and orientation, through (u . phi) ^ (v . phi) ^ phi = 6 g(u,v) vol, and hence
  psi. The quadratic contraction uses g to raise its indices, so it is an identity, not a definition.
- Aut(O) gives phi on flat R^7. It does not derive phi on Y_7 from E8: the torsion-free form on the
  resolution is Joyce's existence theorem. nabla phi = 0 iff d phi = 0 and d*phi = 0 (Fernandez-Gray).
- Under `g2_form_convention=all_plus_one` the form is split G2*; use `holonomy_claim()`.
- H^2 on a holonomy-G2 manifold lies wholly in Lambda^2_14, because b_1 = 0.
- P.7: an M2 on an associative 3-cycle is an instanton; an M5 on an associative 3-cycle is a domain wall and
  on a coassociative 4-cycle a string. None carries a 4D gauge field. Abelian fields come from C along
  harmonic 2-forms; non-abelian ones from codimension-4 ADE singularities. The loci of the orbifold here are
  A1, which give SU(2) only, so the model has no SU(3) source. chi(Sigma^4) = 2 supports nothing.
- b3 = chi_eff/2 holds nowhere (144/2 is 72, not 24); b3/8 = 3 only at b3 = 24. Four certificates and three gates type PASS.

## D, alignment

- D.2 types 0.02 sigma. Its own query, |-0.9583 + 0.95|/0.04, is 0.21. Compute distances with
  `results_text`; "precisely within the 1 sigma contour" goes, and both DESI comparisons are given.
- "DESI Y5" is wrong: DR2 is the first three years.
- The global fit totals are typed. Read them from `statistical_rigor_report.json` if the module can do so
  safely and it belongs to the selection in force; otherwise date them and name the path they belong to.
- `sigma_below_1` and `validation.alignment_status` test a typed 0.48. The published value stays; the check
  must not pass as evidence. "No parameters to move" is false: the model has fitted inputs.
- Formula (D.3) says 70.42 in the registry and 71.55 in the section. Say which is which.

For the totals in D.1, `conclusions.load_fit_summary()` already reads the report and says when it is
absent. Reuse it or its pattern. The report on disk may come from an earlier build or another path.

## Foundations (`paper/foundations.py`)

Most of the text already labels postulates. What remains:

- Text typed for the default seed that must follow the path: (b2, b3) = (12, 43) in 1.3, 1.3.3 and the
  descent summary; pi_1 = 1 and full holonomy in 1.3.1; "three singular involutions" and the arc in
  1.1.1a (CG.8); the chirality reason in 1.4.1; "selected and certified" in the summary; the n_gen
  formula, certificate and check. Statements citing a CG row hold only where that row holds.
- 1.2.2: the tensor product of twelve 2x2 rotations acts on a 4096-dimensional space and squares to
  (-1)^12 = 1. On the 24 coordinates the operator is the direct sum, and that squares to -1. The text
  uses both as if they were one. "Returns to identity" is true of the tensor product only.
- `euclidean-bridge` still writes one time (T^1); the bulk has two.
- The category DERIVED on `26d-signature`, `euclidean-bridge`, `central-sampler-formula` (retired) and
  `calabi-yau-projection` (off-path) contradicts the text, which calls them postulates or retired. Use the
  categories the repo already allows; do not invent one.
- Certificates, checks and the gate only count formulas and blocks or restate 24/8 = 3. Say what they
  test. The gate must not read as evidence for the descent.
