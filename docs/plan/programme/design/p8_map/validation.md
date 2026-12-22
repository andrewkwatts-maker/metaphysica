# P8 map: validation and gate code (census, contract, the ten that matter)

Scope: `src/metaphysica/simulations/PM/validation/` (17 top-level modules, 7 certificate gate
files, 3 declarative strategies), 11 check modules of `src/metaphysica/simulations/core/`, and
`src/metaphysica/testground/constraints.py`: 39 modules. Paths below are relative to
`src/metaphysica/` unless they start with `simulations/`; `V` = `simulations/PM/validation`,
`C` = `simulations/core`. The model and the checks are speculative and unvalidated.

Method (measured): an AST pass listed integer literals 24, 26, 13, 12, 43, 144, 288 outside
comments and docstrings per file; a grep for `(24, 2)`; then the typed lines were read. Where a
class rests on the grep alone it says "grep only". The 39 module bodies were NOT read whole.

## Census (class per module)

GENERIC = reads inputs from the path in force or a model object, would run on any path.
PARAMETRIC = runs on any path of the present family once constants come from the registry, but
types the family structure. ONE_PATH = types a dimension, seed or topological number in the body.

| Module (file) | What it checks | Class | Typed value, file:line |
|---|---|---|---|
| V/de_plane_gate.py | DE verdict in the (w0, wa) plane, anchors read from the loader | GENERIC | none (:97 framework_point, :121 anchors read data) |
| V/statistical_rigor_validator.py | chi2, effective dof, p-value of the scored rows | GENERIC | none (grep only) |
| V/observables.py | one observable scored once (`partition_rows` :53) | GENERIC | none |
| V/consistency_beacons.py | 12+ textbook cross-checks, not framework predictions | GENERIC | none (grep only; some beacons name G2, E8) |
| V/certificate_gates/obsv.py | OBSV-043, 044 gates | GENERIC | none (grep only; body not read) |
| C/triple_validator.py | Arithma + EML + float agree (`triple_assert` :147) | GENERIC | none |
| C/closure_ledger.py | which parameters geometry can close (`classify_row` :246) | GENERIC | none in code (layer text only) |
| C/active_path.py | the seam: `topology(path)` :49 gives b3, b2, n_gen, chi_eff | GENERIC | none; no dimension or signature field (:30-37) |
| C/preferred_path.py | compares two switch states (`compare_states` :201) | GENERIC | none |
| C/eml_cross_check.py | EML tree against float | GENERIC | none (:59 is a comment; grep only) |
| testground/constraints.py | `Requires`/`Excludes` over a fork selection | GENERIC | none (:4 is docstring) |
| V/CERTIFICATES.py | driver of all gates (42+ certificates) | PARAMETRIC | :78 `pairs: int = 12` default |
| V/exterior_degree_gate.py | form degree vs domain dimension of an action term (`validate_action_term` :70) | PARAMETRIC | dims from config :150-151; terms typed :153+ |
| V/reflection_positivity_gate.py | reflection positivity of the bridge sector | PARAMETRIC | :90 `n_pairs: int = 12` |
| V/candidate_closure_gate.py | verdicts on proposed closed forms | PARAMETRIC | candidate values typed, e.g. :168 |
| V/falsification_oracle.py | distance to falsification per prediction | PARAMETRIC | rows typed by name; ALP row labelled INPUT_ANSATZ :130 |
| V/declarative_strategies/strategy_c_structural.py | certificate JSON self-consistency | PARAMETRIC | :209 sample gate ids (not a path number) |
| V/unity_identity.py | unity identity from registry values | PARAMETRIC | :42 reads `elder_kads` (comment "= 24") |
| C/demon_lock_guard.py | named constants against the SSoT | PARAMETRIC | :201 reads 288 roots from registry; :256 retired-seed text |
| C/seed_blindness.py | rows that claim b_3 but do not move | PARAMETRIC | two seed names typed (`rows_under_seed` :96) |
| C/identity_ledger.py | integer identities per (b3, b2, chi_eff) | PARAMETRIC | `evaluate_identity` :312 takes the state; claims typed :106 (288), :129 (12) |
| C/ruled_divergences.py | recorded triple-track divergences | PARAMETRIC | formula ids typed (data table) |
| V/certificate_gates/core.py | foundational gates C001..STAB-005 | ONE_PATH | :39, :45, :49 (`b3 == 24`) |
| V/certificate_gates/cosmo.py | COSMO-012..015 | ONE_PATH | :85, :205 (`b3 != 24`) |
| V/certificate_gates/g79_g80.py | G79, G80 | ONE_PATH | :79 (12 bridge matrices) |
| V/certificate_gates/g81_g85.py | G81..G85 | ONE_PATH | :334 (12), :378 (`coherence_time(12)`) |
| V/certificate_gates/lattice.py | lattice gates 050-055, 12-pair bridge | ONE_PATH | :92 (12, 24), :270 `(2, 2, 24, 26)` |
| V/certificate_gates/topo.py | TOPO-023, 024 | ONE_PATH | :40, :50 (`k == 24`), :58 |
| V/declarative_strategies/strategy_a_semantic.py | hand-written assertion per gate | ONE_PATH | :83 (288), :161 (24) |
| V/declarative_strategies/strategy_b_data_driven.py | gates bound to registry values | ONE_PATH | :66 (288), :109 (24, 288) |
| V/rigorous_validator.py | v16.1 comparison to observations | ONE_PATH | :359 `-23/24`, :1308 `-11/13` |
| V/unitary_filter.py | ghost-free check | ONE_PATH | :153 `DIM_GHOST = 26`, :311 `"b3": 24`, :347 fallback 24 |
| V/unitary_closure_checker.py | S-matrix unitarity | ONE_PATH | :54 `n_dimensions=26`, :68 `(24, 2)`, :115 |
| V/geometric_pipeline.py | end-to-end derivation chain | ONE_PATH | :221 (12), :252 `(24, 2)` |
| V/observer_integrator.py | measurement back-reaction model | ONE_PATH | :68 (26), :219 `psi[24]`, `psi[25]` |
| V/adversarial_axiom_tester.py | adversarial search on holonomy | ONE_PATH | :203 (24, 12), :268 (26); scaffold, :6-12 |
| V/information_bottleneck_distiller.py | MDL tally of seed code | ONE_PATH | text :19-20, :74 (27, 288/24/4 retired); no int literal; body not read; file has uncommitted edits |
| C/verify_sterility_report.py | sterility audit | ONE_PATH | :66 `MANIFOLD_BASE = 24` |
| C/free_variable_ledger.py | free-variable count | ONE_PATH | :920 `GeometricAnchors(24)` |

Count per class (39 modules): GENERIC 11, PARAMETRIC 11, ONE_PATH 17. Of the 11 GENERIC, 3
rest on grep only (statistical_rigor_validator, consistency_beacons, obsv). Gate count inside
the ONE_PATH gate files: about 27 methods (core 5, cosmo 4, g79_g80 2, g81_g85 5, lattice 7,
topo 2, by a `def cert_|gate|check|verify|validate` grep).

Not in the 39 but read for the contract: `actions/` (`Check` at `actions/model.py:51`,
`vacuum_checks` `actions/field_equations.py:180`, `check_reduction` `actions/reduction.py:87`,
`zero_modes` `actions/zero_modes.py:84`). That package takes `dim` and `signature` from the
`Action`; it is the closest thing to a generic check seam today.

## Smallest contract of a generic check

Inputs: one `ModelSpec` or `Action` (dim, signature, internal-space class, topological numbers,
fields, terms), plus a tolerance object. Nothing else: no registry key typed, no global read
except through the spec of the path in force (`C/active_path.py:49` is the only reader today).
Outputs: one `Check` (`actions/model.py:51`: id, measured, holds, can_fail, source, detail)
with `status` in PASS, FAIL, NOT_EVALUABLE, plus the spec id it ran on. Rules:
1. No integer 24, 26, 13, 12, 43, 144, 288 or `(24, 2)` in the body; a number comes from the spec.
2. Return NOT_EVALUABLE (never PASS, never FAIL) when the spec lacks a field the check needs,
   when the check is defined for one internal-space class only (say which), or when an input is
   an open or typed value. `actions/field_equations.py:185` already treats an open term as not
   evaluable; `C/identity_ledger.py:318-319` does the same for chi_eff.
3. `can_fail` must be true: a test pins one spec where the check fails (a control).
4. Pure function of the spec: no registry write, no subprocess (`C/seed_blindness.py:99-110`
   uses a subprocess because the registry is a per-process singleton; that blocks parallel runs).
5. Tested on two specs of different dimension (programme rule).
Existing NOT_EVALUABLE vocabulary: `generators/generate_statistics.py:218-230` (row status),
`config/parameters/fermion.py:191` (status text). The gate files use LOCKED/FAILED instead, and
a wrong seed gives FAILED, not NOT_EVALUABLE (`V/certificate_gates/core.py:45`, `cosmo.py:85-87`).

## The ten checks that matter for G1 to G6

| # | Check | Gate | Class today | Note |
|---|---|---|---|---|
| 1 | `actions/field_equations.py:180` `vacuum_checks` | G1 | GENERIC (takes `Action`) | Ricci-flat factors, matter zero; open term is not evaluable |
| 2 | `actions/reduction.py:87` `check_reduction` | G1, G2 | GENERIC | dim = parent - internal; time count; coefficient map |
| 3 | `actions/controls/kaluza_klein.py:123` `newton_constant_residual` | G2 | circle only | G_4 = G_5/(2 pi L); no G2 volume version read; a massless-graviton check not found |
| 4 | `simulations/PM/gauge/master_ladder_zero.py:70` `nonabelian_gauge_source` | G3 | PARAMETRIC | fails today (programme); `holds` :79 |
| 5 | `V/exterior_degree_gate.py:70` `validate_action_term` | G3 | PARAMETRIC | rejects terms that cannot integrate over their domain |
| 6 | `actions/zero_modes.py:84` and `:140` `chiral_index` | G4 | PARAMETRIC | holonomy flat or G2 only (`:29`) |
| 7 | `actions/established_gauge.py:89` `anomaly_sums` | G4 | typed content | tests the Standard Model generation (`SM_GENERATION`, :101), not the path's fermions |
| 8 | `V/falsification_oracle.py:60` `FalsificationOracle` | G5 | PARAMETRIC | experiment windows; ALP row is an ansatz (:130) |
| 9 | `V/statistical_rigor_validator.py:66` with `V/observables.py:53` | G6 | GENERIC | one observable once; chi2 and p; no trials correction found |
| 10 | `C/seed_blindness.py:158` and `C/identity_ledger.py:341` | G6 guard | PARAMETRIC | frozen rows cannot count as agreement; claims evaluated per state |

Also needed and not in the ten: `V/de_plane_gate.py:193` (G6 for DE, two-sigma-sensitive
verdict) and `testground/constraints.py:69` `violations` (which selections are paths at all).

## Findings that the design must use

1. 17 of 39 check modules type a seed, dimension or topological number in the body; all 6
   certificate gate files except obsv are among them (`certificate_gates/core.py:45`,
   `cosmo.py:85`, `topo.py:50`, `lattice.py:270`). The certificate ladder cannot run on a
   dimension-changed spec as it stands.
2. The generic seam exists but is thin: `C/active_path.py:30-37` carries b3, b2, n_gen, chi_eff
   only. No dimension, signature, internal-space class or field list; `ModelSpec` must add them.
3. `actions/` (Action, Check, vacuum, reduction, zero modes) is already generic in dim and
   signature; G1 and G2 checks should live there, not in `V/`.
4. Gate files answer FAILED on the wrong seed (`core.py:45`). A generic gate must answer
   NOT_EVALUABLE where it does not apply, or every off-path spec shows as a falsification.
5. G4's anomaly check tests the typed Standard Model content (`established_gauge.py:101`), so
   it cannot fail for a candidate path; G4 needs a check on the path's own zero-mode content.
6. `V/tolerance_config.json` exists (version 24.1) but no module in `V/` or `C/` names it
   (grep for `tolerance_config`, no hit): the programme's tolerance is not wired anywhere found.
7. Trials factor exists in `C/shape_search.py` (:1, :189) but no scoring code in `V/` or `C/`
   corrects a p-value for paths tried (grep for bonferroni, n_paths: no hit). G6 needs it.
8. `C/seed_blindness.py:99-110` and the per-process registry singleton block in-process
   parallel path runs; checks must take the spec as an argument (ties to P9 W8).

## Gaps

1. Bodies of 39 modules were not read whole; classes rest on typed-literal lines plus names.
2. Obsv, consistency_beacons and statistical_rigor_validator are GENERIC by grep only.
3. `V/information_bottleneck_distiller.py` has uncommitted edits and a stray `.tmp` file; the
   census used the working-tree copy.
4. Literals other than the listed seven (for example 27, 22, 11, 7) were not searched.
5. No check was run: which gates pass or fail on the seed-43 path today was not measured.
6. Whether a massless-graviton check (G2) exists anywhere outside `V/falsification_oracle.py:444`
   (`_kk_graviton_risk`, not read) was not determined.
7. `cert_c002_three_generations` (`certificate_gates/core.py:72`) and the beacons were not read
   for how they obtain the generation count.
8. Use of `tolerance_config.json` outside `V/` and `C/` was not checked.
