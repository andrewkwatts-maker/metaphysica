# P8 design: generic checks, sweep speed and the model search

Status: design, no code written. Speculative, unvalidated model: no framework result is stated or implied. A falsified
candidate or withdrawn claim stays listed as such; a no-go stays a no-go; nothing is tuned to pass. Paths are under
`src/metaphysica/` (`S/`) unless stated. `T/` = `tests/`, `V/` = `S/simulations/PM/validation/`, `C/` =
`S/simulations/core/`, `M/` = `S/modelspace/` (new, no open lane owns it, `p8_map/coverage.md` s5). Map files:
`design/p8_map/{actions,validation,coverage,forks,speed,scoring,gates,mechanisms,history}.md`. Facts cite file:line.
"Measured" = read in a file or counted; I spot-checked the lines marked (v). "E" = estimate. "Forecast" = my reading, no
run. Literature named is `source_unverified`.

## 0. Decisions and what was dropped
Taken. (1) One frozen `ModelSpec`; checks read it; none types a dimension. (2) New files only: no lane-owned file is
edited, including `actions/zero_modes.py` and `actions/field_equations.py` (spec-first WP2 and WP6 dropped). (3) The PM
spec is derived from the forks and the ladder and is never stored as a file. (4) Round 1 builds nothing and scores
nothing; it screens G1 to G4 in process. (5) `ERROR` is a status. (6) Pre-registration is first, with three refusal
rules; the trials correction is a gate. (7) `NOT_EVALUABLE` by missing code is a work item, counted apart from
`NOT_EVALUABLE` by physics. Dropped. Sidak on a goodness-of-fit p; `origin = declared` at G3; a declared `ricci_flat` flag or volume passing;
`n_prior_tried` starting at 0; a stop on "no new family" alone; the unbounded cross; a cache key without data; 12
workers by default; the 1 to 10 s screen cost; a second chain builder.

## 1. What the owner asked, and what exists
The ask (`PROGRAMME_2026-11-11.md:97-142`) has three parts.

Part A, generic and configurable code (dimension up or down, application; one script, every path).
- `Action` takes `dim`, `signature`, fields, terms (`S/actions/model.py:97-120`); the `Check` type is at `:51` (v). Most
  `actions/` checks read them (`p8_map/actions.md` s5). No `status` field exists.
- 39 check modules were censused (AST pass for 24, 26, 13, 12, 43, 144, 288, `(24, 2)`, then typed lines read; 4 of the
  11 GENERIC rest on grep only, `validation.md:22,24,25,30`; its text at `:61` says 3, a map slip not copied): GENERIC
  11, PARAMETRIC 11, ONE_PATH 17. About 25 gate methods sit in the ONE_PATH gate files (`validation.md:59-61`:
  5+4+2+5+7+2; an earlier 27 was not the map's total).
- The only spec seam is `simulations/core/active_path.py:30-37` (b3, b2, n_gen, chi_eff; no dimension).
- No fork changes a dimension, shadow or time count in a computed value; `bulk_signature` has no reader (`forks.md:82`);
  `_D_ancestral_total = 26` is a literal (`C/FormulasRegistry.py:1229`).
- The internal class is a three-case tag: flat, G2, SU2 (`actions/zero_modes.py:29-31,70-76`).
- G3 is false by a module constant and a string match: `GAUGE_SOURCE_CLASS = None`
  (`simulations/PM/gauge/master_ladder_zero.py:21`, v), `nonabelian_gauge_source` (`:70-82`).

Part B, speed (threads or processes when a sweep or simulation is slow).
- `--jobs > 1` is refused for PM (`testground/sweep/execute.py:31-39`, v; `theories/pm/__init__.py:219`). PM declares no
  SCREEN signal (`theories/pm/__init__.py:174-181`). The pool is a thread pool (`testground/runner/pool.py:169`) whose
  workers each start one subprocess per build (`worker.py:268`).
- Full build 400.9 to 829.8 s over four logs; a path build 181 s local median, 354 to 416 s CI (`speed.md` s1; via P9).
- A code comment gives Schwarzschild as about 40 s at D = 13 and over 20 min at D = 26, capped by `MAX_SCHWARZSCHILD_DIM
  = 13` (`S/actions/established_gravity.py:28`, v). A comment, not a timing.
- The half-hour simulation of the owner's example is not identified in the maps.

Part C, the search (keep adding options, A/B paths, a master action that fits or an honest null).
- Ranking counts paths and corrects nothing (`testground/rank.py:142`; tiebreak, `scoring.md` s4). Two chi2 sums
  disagree (`PM/validation/ranking.py:38-51` vs `observables.py:39-56`, per `scoring.md`). `V/tolerance_config.json` is
  read by no module (`validation.md` finding 6).
- A pre-registration tool exists without tolerance or stop rule (`testground/assessment/config.py:1-8`; hash check
  `:149-152`). The input filter is `NON_PREDICTION_STATUSES` (`simulations/PM/validation/observables.py:36-46`, v).
- Today the path in force stops at G3: 9 open terms, 3 failing checks (`nonabelian_gauge_source`, `owner_item_6`,
  `zero_modes:scalar`) (`gates.md`, one `report()` run).

## 2. Model spec
Lives in `M/spec.py` (frozen dataclasses, plain data, no theory import, as `actions/model.py:1-8`). Tests in
`T/modelspace/`. Fields:
- `bulk`: `(s, t)`. `dim` is derived, never stored. `action` is built from `bulk`, so the parent signature of the split
  is read from it, not held twice.
- `split`: shadows, each `(s, t)`, and the map of times to shadows. Rule: shadow signatures sum to the bulk signature,
  else `SpecError` (rule named). Today only `signature_change: bool` exists (`actions/reduction.py:38`).
- `visible`: observed `(s, t)`, normally `(3, 1)`.
- `internal`: a reference into the class table plus data: `dim`, `holonomy`, Betti set, `parallel_spinors` by chirality,
  `singular_loci`, `volume_symbol`, `moduli_rule`. No `ricci_flat` field: Ricci-flatness is a residual computed on an
  explicit metric (PASS possible) or a class-table certificate by holonomy tag (typed, `source_unverified`: G1
  PROVISIONAL at best). Neither: `NOT_EVALUABLE`. Rule: shadow dim minus visible dim equals internal dim, else
  `SpecError`.
- `gauge_source`: class (`none`, `isometry`, `singular_locus`, `brane`, `bulk_form`) and, for `singular_locus`, a group
  action `Gamma` (not a locus list). Loci are derived by code from `Gamma` (fixed-point enumeration). A typed locus list
  is allowed only as a labelled input and gives `sourced = False`. A group is a result of a check, never a field.
- `fields`, `terms`: `actions.model` `Field` and `Term`, reused unchanged.
- `application`: observer and target: `visible`, `target_group` (rank and dimension, not a name), `n_gen`, `rows` (the
  ids it predicts; G6 scores the fixed list of s6). Assumption: this is what the owner means by "application" (open
  question 4).
- `free_params`: the ledger of every number in the spec that is not a topological integer or a computed function. Each
  counts in dof (s6). A lint fails on an unlisted number.
- `status`: LIVE, FALSIFIED, WITHDRAWN, NOGO, with reason and reference. Never deleted.
- `declared_costs`: open obstructions printed with every result (withdrawn D_crit, no Bars ghost freedom, 24 - 2 = 6 mod
  8; `history.md` s1, `mechanisms.md` finding 6).
- `id`: `<name>-<8 hex of sha256 of canonical JSON>` held in the record, not in a file name.

Candidates outside the PM family are data records in `M/candidates_r<nn>.py` (Python, one factory each). One direction
only: the PM spec is read from the forks and the ladder (the ladder stays the authority for the path in force); no PM
value is typed into a candidate file. WP3 pins the PM spec against `PM/gauge/master_ladder_steps.py:97-135` on terms and
signatures at every level, and against `PM/geometry/b3_path.py:126-135` (`PATHS`) on (b2, b3).

From a selection. `spec_from_selection(selection) -> ModelSpec | NO_SPEC_EFFECT`, in `M/from_selection.py`, takes plain
data and does not call `resolve()`; the three LABEL forks stay LABEL and the pinned counts
(`T/test_every_fork_accounted.py:39`, `UNREAD_OK_PINNED_SIZE = 7`; `forks.md:71` cites :37, wrong) do not move. Each
option is a pure function `ModelSpec -> ModelSpec` with `requires` and `excludes`, pruned with the rule named (a pruned
candidate is recorded and counted in `n_trials`; pattern of `testground/constraints.py`, imported not edited). Test: for
every id in `option_ids()` (LABEL and no-go options included) the function gives a delta or the explicit marker
`NO_SPEC_EFFECT`; the default selection gives the PM spec; the count of ids is read from `option_ids()`, never typed (P9
says 69 singles, a P9 proposal says 50; neither is trusted).

Dimension up or down is the `bulk` option; `split` and `internal` follow by the two rules. `(24,2)` to `(26,2)` or
`(25,1)` is one change; a class of the wrong dimension is pruned `internal_dim_mismatch`. Change of application is the
`application` block. Registering structural options as forks is a later request to lane L1 (`_ORDER`,
`S/simulations/core/variants/catalogue/__init__.py:34-63`).

Class table (`M/internal.py`): flat torus, G2, SU(2) on K3, SU(3) on CY3, Spin(7), coset, product. Rows for SU(3),
Spin(7) and cosets are from memory: `source_unverified`, and a gate result that rests on one is `PROVISIONAL` and is
never cited as a no-go. The three old tags give the old answers in a regression test; `zero_modes.py` is not edited and
the table is read by new checks only.

## 3. Generic checks
Contract (`M/contract.py`): `GenericCheck(id, gate, needs, applies, run, control)`; `run(spec, tol) -> CheckResult` with
`status` in PASS, FAIL, NOT_EVALUABLE, ERROR, plus `spec_id`, `measured`, `detail`.
- `needs`: dotted spec fields; a missing or open field gives NOT_EVALUABLE. `NOT_EVALUABLE` carries a `cause`:
  `missing_code` (a work item) or `physics` (the check is not defined for this class).
- `applies(spec)` states the class with a reason ("holonomy G2 only"). A one-path check on another spec gives
  NOT_EVALUABLE, never FAIL (the gate files give FAILED on a wrong seed, `core.py:45`).
- Pure: no registry write, no subprocess, no global read. An exception from `actions/` is `ERROR` with type and message
  recorded, counted not-pass, reported apart. It never aborts a round, never swallowed silently (`ranking._consistent`
  swallows; not copied).
- Every check ships a `control`: a spec on which it FAILS.
- AST scan of every numeric literal above 2 and every group-name string in `M/` outside one named table file (allow-list
  0, 1, 2; docstrings and comments not scanned); a name imported from `S/actions` that is a constant is flagged; 24, 26,
  13, 12, 43, 144, 288, `(24, 2)`, a typed 3 and 'SU(3)' fail the lint.
- Mutation test: change one spec field (for example `internal.dim` by one); every check that reads it must change result
  or become NOT_EVALUABLE. A check that does not has read a typed number.
- Limits: no new file over about 500 lines, no function over 60 (a test counts both).

Census counts (measured, 39 modules): GENERIC 11, PARAMETRIC 11, ONE_PATH 17.
- GENERIC: run on any spec unchanged; wrapped, not rewritten.
- PARAMETRIC: run on any path of the present family once constants come from the registry; not spec-aware. A candidate
  outside the PM family gets NOT_EVALUABLE (`physics`).
- ONE_PATH (17: about 15 V/ files owned by L7, `coverage.md` s5, exact count not rechecked; 2 core files owned by L1,
  `validation.md:57-58`): not converted. `one_path_adapter(check, spec_key)` returns NOT_EVALUABLE with the reason when
  the spec is not the PM spec; it edits no gate file.

Order of conversion (all already read `dim` and `signature`, so each is a wrapper):
1. `check_action` (`actions/dimensions.py:28`); 2. `check_reduction` (`actions/reduction.py:87`);
3. `vacuum_checks` (`actions/field_equations.py:180`, called from tests only today); 4. weak-field and
wave checks (`established_gravity.py:161-209`; Schwarzschild on the 4D child or numeric, cached per dimension and
signature; above D = 13 that row is NOT_EVALUABLE `physics` with the cost reason);
5. `zero_modes`, `chirality_check` (`actions/zero_modes.py:84,151`; `chiral_index` is :140) for the three old tags, the
   class
table otherwise; 6. `check_spinor_bilinears` (`actions/spinor_bilinears.py:167`, correct at two times, not wired into
the ladder today); 7. new: gauge-algebra containment (G3), computed anomaly sums (G4), scoring (G6).
`field_equations.py:62` refuses mass, potential and flux terms; `M/fieldeq_forms.py` imports and extends it for form and
potential terms, and a test pins that both agree on terms both handle.

The two-spec test (`T/modelspace/test_generic_checks.py`), parametrised over every registered check and over four specs:
the PM spec (26D), a 28D `(26,2)` candidate, the 5D circle control (`actions/controls/kaluza_klein.py:30-61`) and the 4D
control (`actions/controls/four_d.py`). The toy theory (`theories/toy/model.py:1-30`) has no dimension and no `Action`,
so it is not a spec; it runs in the loop test (s8). Asserts: (a) a legal status and the spec id; (b) each GENERIC-class
check gives PASS or FAIL on at least two specs of different dimension; (c) each check FAILs on its control; (d) no
forbidden literal; (e) a deliberately impure check fails the purity test; (f) a check that raises gives ERROR and the
round continues; (g) the mutation test.

## 4. Gates G1 to G6 as code
A gate result is PASS, FAIL, NOT_EVALUABLE (with cause), ERROR, TIMEOUT or PROVISIONAL (cause `input` or
`source_unverified`). A candidate stops at the first gate that is not PASS. A stop at `missing_code`, ERROR, TIMEOUT or
PROVISIONAL is recorded (`missing:<field>`), is an engine gap, and is never read as a refutation or as a no-fit stop
(s7). Per-gate counts of NOT_EVALUABLE are reported as engine gaps.

Decided today by a typed value (measured): G3 (a module constant and a string match, `master_ladder_zero.py:21,70-82`);
G4 anomaly (reads the typed `SM_GENERATION`, `actions/established_gauge.py:28-29`; `anomaly_sums` is `:89` (v)) and
generation count (a ratio to a typed `n_faces = 4`, `b3_path.py:208-233`); G5 (a label only; `falsification_oracle` is
six typed checks, `V/falsification_oracle.py:293-308`); G6 (none). G1 is partly generic and G2 forms are reproduced on
A13, A6, A4 but no numeric G_N exists (`gates.md`).

| Gate | Deciding check | Exists | A failure records |
|---|---|---|---|
| G1 action written, equations hold on the vacuum | `g1_action`: `check_action` on every step, `check_spinor_bilinears`, `vacuum_checks` on a vacuum whose internal Ricci-flatness is a residual on an explicit metric; a class-tag certificate gives PROVISIONAL, never PASS | parts exist; the ladder never calls `vacuum_checks` | term or residual; a declared flag or refused term gives `NOT_EVALUABLE missing_code term:<id>` |
| G2 4D gravity | `g2_gravity`: reduction, weak-field G_N form, polarisation count D(D-3)/2, Planck relation from `volume_symbol`, moduli-mass and fifth-force check | forms exist; no volume value, no moduli-mass check | the failed relation; a massless modulus FAILS; a volume value is an input parameter, counted in dof and not agreement, and G2 with a typed value gives PROVISIONAL (cause `input`), not PASS; no value gives `NOT_EVALUABLE missing_code volume_value` |
| G3 forces from geometry | `g3_gauge`: algebra from `gauge_source` (Killing algebra of a coset; ADE from loci derived from `Gamma`; U(1)^b2 for a smooth G2); containment of the target by rank, dimension, structure constants, not by name; PASS needs an explicit embedding map found by code and the unbroken residual algebra listed; extra massless gauge fields are a recorded cost and give PROVISIONAL until a breaking mechanism is a gate step | none generic; fails on the PM spec today | the computed algebra and what is missing; `sourced = False` (typed loci) is not a PASS |
| G4 chiral, 3 generations, anomaly-free | `g4_chiral`: index from the class table; content from zero modes; `anomaly_sums` on that content; generation count as an index | index for 3 tags only | index, anomaly sum, count; a labelled input (a count from a typed ratio) gives PROVISIONAL (cause `input`) and stops the candidate; only an index computed from the class data gives PASS |
| G5 a prediction an experiment can rule out | `g5_falsifiable`: each `PredictedRow` computed by `value_fn` from the spec, with predicted value, the SM or GR baseline, the separation in `sigma_exp` of a named current or planned measurement and a numeric kill threshold, all fixed before scoring | none | which rows are inputs; no experiment is FAIL; FAIL if separation < 3 `sigma_exp` or the baseline equals the prediction; the experiment's sensitivity is a cited number, `source_unverified` until opened, giving PROVISIONAL, which cannot support a success |
| G6 agreement with data | `g6_data`: s6 on the fixed row list, plus the corrected claim | none | rows, sigmas, chi2, dof, p, `n_trials`, q, `P_chance`, rows beyond 3 sigma |

Notes. G2 inherits G1 for the graviton mass (Ricci-flat product); the report says so. The minimal action alone is
FALSIFIED against Cassini (gamma 0.1 against 2.1e-5, E11-25); a volume-modulus potential is a new family whose
parameters are counted and flagged, listed as a repair of a falsified action, not a result. G3 reads only computed loci,
so provenance is enforced by the code path, not a label; whether a smooth G2 or an orbifold with A2 loci exists is not
checked here (a smooth G2 has no isometries: `source_unverified`, programme P4 note). G5 and G6 need `value_fn` to be
data-blind: a test runs it with the data tables not importable and again with the data changed; the value must not
change. No package before WP12 computes a value, so until it lands G5 and G6 are `NOT_EVALUABLE missing_code` for every
candidate and the report says engine gap, not no fit.

## 5. Candidates of the first round (R01)
Forecasts, not findings: no gate code exists and none was run. Only the control is measured (the ladder stops at G3).
Fork column: "existing" means an option in `forks.md`; "proposed" is a later request to the named lane (a new option
needs 4 to 6 files in 3 packages and two pinned counts, `forks.md:75`). Round 1 builds no fork. Every candidate
(G1-stopped, pruned and capped-out included) gets a `tried.jsonl` record and a disabled option with status and reason,
in a named round; a test counts options against records and pins that no spec record is deleted (ids stable, count never
falls).

| Id | Candidate | Fork option | Forecast stop | Binding obstruction | Cost (E, screen only) |
|---|---|---|---|---|---|
| R01-C00 | `pm_in_force`: (24,2) = 2 x (12,1), Joyce Y7 seed 43 (control) | adopted selection | G3 (measured) | smooth G2 has no isometry, U(1)^12 only (`source_unverified`; measured detail `:70-82`); Z2^3 gives SU(2)^12, non-chiral (`master_ladder_zero.py:60-82`) | G1 and G2 timed first |
| R01-C01 | `z2cubed_a1_kept`: 12 A1 loci kept | existing `g2_construction` joyce_orbifold | G3 | `has_su3_su2 = False`, non-chiral (detail quoted by `gates.md`; scan not rerun) | as C00 |
| R01-C02 | `bulk_26_2`: (26,2) = 2 x (13,1), G2 x T^3 internal (planner choice) | existing `bulk_signature` 26_2 | G2 (14 - 7 = 7, not 4) or G3 | passes mod 8; shadow descent breaks (`g2_forms.py:352-365`, v) | screen; D = 28 weak-field cost not checked |
| R01-C03 | `bulk_25_1`: one time, G2 x T^14 (planner choice) | existing `bulk_signature` 25_1 | G3, then G4 | abandons the two-time reading; odd-dimension Clifford gives no chirality (`history.md` s3) | screen |
| R01-C04 | `weyl_t_parity`: C00 and C02 with hermitian and holomorphic kinetic form | existing `action_bulk_spinor`; proposed `kinetic_form` | G1 | hermitian bilinear exists iff t odd (E11-16, via `history.md`); separates a code bug from a no-go | screen |
| R01-C05 | `g2_orbifold_a2_a1`: Joyce-type orbifold, A2 and A1 loci from a `Gamma` scan | proposed `g2_construction` option | G3, or `NOT_EVALUABLE missing_code metric:singular` | the active Gamma gives 12 A1 only; other Gamma not checked; chirality needs conical points (Acharya-Witten, `source_unverified`) | scan size set in prereg |
| R01-C06 | `coset_cp2_s2_s1`: homogeneous coset, isometry SU(3) x SU(2) x U(1) (M1) | proposed internal-class fork | G1 `NOT_EVALUABLE missing_code term:flux` | Witten 1983, no chirality (`source_unverified`) binds G4; excludes smooth G2 (`mechanisms.md` F2) | screen |
| R01-C07 | `y7_volume_modulus`: C00 plus a potential for the volume (M8, partly) | proposed `action_potential` option | G1 `NOT_EVALUABLE missing_code term:V` until `fieldeq_forms` lands; then G2 | a repair of a falsified action; its parameter counts in dof; a massless scalar FAILS G2 | screen |

Recorded NOGO, listed and not scored (all `source_unverified`): `graviweak_e8` (Coleman-Mandula, Weinberg-Witten,
Distler-Garibaldi, M6); `emergent_berry` (Weinberg-Witten, M10); `niemeier_e8x3` (M3, G3 by input only; the 6 mod 8
obstruction recorded). Kept FALSIFIED and listed: three shadows (24,3) and `(8,6,6,6)` by counting (`history.md` s2),
TCS #187 (withdrawn), sin2 theta_W 0.2319, C3^F^F. Deferred: M4, M5, M7, three and four shadows with another internal.
R01 n_trials is at least the prereg count (s6) plus 8.

## 6. Scoring and tolerance
Pre-registration record (`docs/plan/programme/search/rounds/R<nn>/prereg.yaml`, written by `M/prereg.py`, fields as
`scoring.md` s8): candidates with spec ids, gates with check ids and per-gate numeric thresholds (G1 residual, Cassini
gamma bound, moduli-mass limit, containment, G5 separation), control spec ids, the fixed row list with data snapshot id,
minimum coverage, the equivalence-class table, the prior hash, rows with `sigma_theory`, `inputs_policy`, tolerance,
experiments and kill conditions, stop rule, `n_candidates`, `n_prior_tried`, the counting script and its output,
`max_rounds`, `max_trials`, `p_chance_threshold`. Three refusal rules, each with a test that fails if the rule is
removed: (a) scoring against another sha256 raises (method of `assessment/config.py:149-152`); (b) the file is committed
and its commit precedes the first result file, through an injected ancestor function (shallow clones and a dirty tree
make a raw git call unsafe), and it covers every ledger write, the G1 to G4 screen included: a line whose threshold hash
is not in the prereg is refused; (c) the engine fingerprint matches. Results are append-only, never overwritten. An
amendment is a new file and a new round.

Row classes. A row is a prediction only if its value is computed from the spec by a data-blind `value_fn`. Inputs, never
agreement: registry statuses in `NON_PREDICTION_STATUSES` (`observables.py:39-46`: ESTABLISHED, ANCHORED, SYSTEM,
FITTED, FITTED_COMPOSITE, RETRODICTED_VARIANT, CALIBRATED, ANSATZ) and the verdicts INPUT, CIRCULAR, IDENTITY,
UNIT_CHECK; also any `free_params` entry and any volume value. One scorer filter, pinned by a test against both existing
filters. G6 scores one fixed row list shared by all candidates; one row per equivalence class of quantities (same
quantity, ratio or derived pair; the audited double count `electromagnetic.alpha_inv` and `geometry.alpha_inverse`,
programme 'Known before the audit', must be one class: a test). Covariance is not designed here: until it is, G6 is
`NOT_EVALUABLE missing_code` when two rows share an input or a spec parameter.

Sigma rule (planner default; the owner may change it before the prereg commit, never after). `sigma = sqrt(sigma_exp^2 +
sigma_theory^2)`. `sigma_theory` undeclared is 0. A declared value needs a citation and is bounded by a computed
truncation error or one global pre-registered cap (a fixed fraction of `sigma_exp`, not per row); a row counts only if
`sigma_exp` is below the spread of the declared prior for it; a row whose `sigma_theory` exceeds its `sigma_exp` is
reported uninformative and does not count toward agreement. A row agrees within 2 sigma. A path agrees when no predicted
row is beyond 3 sigma and the chi2 over predicted rows has p >= 0.01. G6 needs at least `N_min` independent predicted
rows (default 3), coverage (predicted rows over listed rows, printed) at least the prereg minimum, and dof >= 1, else G6
is NOT_EVALUABLE; zero rows is not a pass. Dof = rows minus the count of the whole `free_params` ledger, fitted or not;
a row whose `value_fn` reads a ledger entry is an input row; a parameter added after any scoring file exists makes a new
spec id and a new trial. Chi2 is never used to choose before G5; rank by gate reached, then failing checks, then data
(the D-019 order, `assessment/score.py:42`).

Paths tried, and the corrected claim. The raw gate p is a goodness-of-fit upper-tail p (high is good), so Sidak on it
eases the gate as n grows and is not used. The claim is "at least one of `n_trials` paths passes the pre-registered gate
by chance". Method: q is the chance that one path drawn from the prior passes the gate (no row beyond 3 sigma and p >=
0.01), by a prior-predictive simulation with the fixed row list and sigmas. The prior is set by rule: observables drawn
from the spec family's own free-parameter and moduli range, plus a null case (SM values perturbed by their own theory
spread). q is also computed empirically, as the fraction of all screened and scored paths that pass the same G6 test;
the larger q is used. The prior hash is pinned in the prereg and a q below the empirical floor is refused. Then
`P_chance = 1 - (1 - q)^n_trials`. Without a prior the claim is NOT_EVALUABLE and no success can be stated. The `p_low`
lower-tail value is an over-fit detector, printed as a diagnostic, not used as the correction. Tests: at fixed raw p and
fixed q, the verdict gets stricter as `n_trials` rises; q equals a closed form on a two-row toy; a deliberately broad
prior is refused.

`n_trials` counts every `(mechanism, bulk, internal class, gauge source, spinor)` tuple screened, including those
pruned, capped out or dropped before the prereg, earlier sweeps, the b3 seed scan that led to seed 43, retired claims
and ranking rows. `M/count_prior.py` reads named sources (testground sweep run directories, b3 seed-scan logs,
`history.md` rows, P7 ledger rows, `tried.jsonl`), prints each count and refuses an empty source; one it cannot count is
printed 'unknown, taken as the max of the others'. Floor: 61 candidate rows (`history.md` s1 to s6, my table-row count)
+ 10 mechanisms (M1 to M10) = 71; the counting script states the exact figure; the larger of the two is used; the owner
may raise it, never lower it; it carries across rounds and never resets. A skipped re-tried hash still adds
1. Failed and dropped candidates stay in it.

What counts as agreement: a path passes G6 only when all of these hold: N_min and dof met, no row beyond 3 sigma, p >=
0.01, no input counted, `P_chance <= p_chance_threshold` (default 0.05), and no PROVISIONAL input. Otherwise it is
reported "passes the raw gate, not significant after n_trials", or "not evaluable", not as a fit. Free parameters from
the ledger are printed with every result.

## 7. The search loop
Round files in `docs/plan/programme/search/rounds/R<nn>/`; code in `M/search.py`.
1. Candidates. Three origins, each recorded: the ideas ledger (P7 rows, `history.md` s7), the mechanism catalogue M1 to
   M10, and untried combinations. Retired claims are readmitted only with a stated definition, coefficient source and
   failing check. Cap per round: 40 candidates; the cross-product size is counted in the prereg; pruned and capped-out
   candidates are recorded in `tried.jsonl` and count in `n_trials`. The history of hashes is an append-only, hashed
   `tried.jsonl`.
2. Pre-register (s6), commit, then run.
3. Screen. G1 to G4 on every candidate in process, as pure functions, no build, no write under `AutoGenerated`. One
   ledger line per (candidate, gate): status, cause, measured, detail, spec id, fingerprint, wall time,
   `declared_costs`.
4. Build. Only survivors of G4; at most K per round (top by gate depth), a PM-family survivor through P9 (one directory
   per path); a spec outside the family has no build and its rows are computed from the spec (WP12 values only) or
   NOT_EVALUABLE. `M/handoff.py` writes a named path file for P9 for each survivor. No survivor is expected in R01.
5. Score G5 then G6 (s6).
6. Record. For and against per candidate; FALSIFIED and WITHDRAWN stay listed with reason.
7. Rank by gate reached, failing checks, data. What moved is a finding.

Stop rule. Success: a path passes G1 to G6 including the corrected claim. It is put to the owner as a candidate for the
path in force; the search adopts nothing. `NO_FIT` needs every catalogue family (M1 to M10, deferred M4, M5, M7 and
multi-shadow combinations included) to have a FAIL, not PROVISIONAL, at a named gate, or to be a recorded NOGO, and then
one of: two rounds in a row with no new family and no candidate past a gate an earlier one reached; `max_rounds`
(default 6) used; `max_trials` (default 400) reached. If any family ends at `missing_code`, ERROR, TIMEOUT or
PROVISIONAL, the verdict is `INCONCLUSIVE_ENGINE_GAP` and the missing work is the next round's packages. A budget stop
with any M-id untried is `BUDGET_EXHAUSTED`, not no fit; the report prints catalogue coverage (M-ids tried of listed). A
new family is a new M-id or a new bulk class that is not an (s,t) shift of a tried one, listed in the prereg;
relabelling adds none. A tolerance change after a result is not a family: it voids the prereg, opens a new round and
counts every earlier trial. The prereg prints the trials already used by the counting script; one with less headroom
than one round's cap (40) under `max_trials` is refused.

Report when nothing fits (`M/report.py`, a fixed template generated from the ledger): the verdict, catalogue coverage,
the gate where each family stops, with check id and measured detail; the binding no-go per family (all
`source_unverified`); NOT_EVALUABLE counts per gate, `missing_code` apart from `physics`; `n_trials`, q and `P_chance`
where G6 was reached, else "no candidate scored at G6"; what would have to be added that is not geometry, generated from
the free-parameter ledger (typed gauge group, typed generation count, input potential, volume value, with the count of
typed inputs per candidate); PROVISIONAL stops listed apart and not cited as no-gos. The reflection (what the null
result means) is written by the planner in `reflection.md`; the generator does not write it. A generated
ledger-vs-reflection check requires every gate stop and no-go the reflection names to appear in the report; a fail
blocks the commit of the reflection. P11 carries the report. Nothing is tuned to pass.

## 8. Speed
Measured: full build 400.9 to 829.8 s; path build 181 s local median, 354 to 416 s CI (`speed.md`). Today builds are
serial: 60 survivors x 181 s is about 3.0 h and x 400 s about 6.7 h (arithmetic from those figures). About 43 MB per
run, so 300 paths is about 13 GB (E), on D:, survivors only. Not measured: screen cost per spec, memory per sympy
worker, spawn import time on Windows, the half-hour simulation.

Two budget figures, never one. Screen-only round now (no builds): `N x s / w`, with `s` measured in round 1, not
assumed. Build round after P9 W8: `N_surv x b / w_b`, with `w_b = 1` until W8c lands (`--jobs > 1` refused today,
`execute.py:31-39`). When the estimate passes 30 minutes, cut by the survivor cap (top K by gate depth) or defer builds
to the next round, and name the cut in `timing.json`. Schwarzschild at about 40 s (D = 13, a comment) makes any spec
reaching the weak-field gate 4 to 40 times a 1 to 10 s guess; so the first act of WP9 is to time G1 and G2 per spec,
then plan N.

Order of work (programme order): 1. Screen: pure in-process G1 to G4, no build, so no W8; Schwarzschild on the 4D child
or numeric, sympy result cached per dimension and signature. 2. Cache: key = sha256(spec id, check ids, fingerprint of
the transitive import closure of each check (each declares its read paths; a test fails on an import outside them) over
`*.py`, `*.json`, `*.yaml`, `*.csv` read by checks, data snapshot id, tolerance and prereg hash); stored under the runs
directory on D:; a data change or prereg change misses (test). `testground/runner/cache.py` is not edited (L1). 3.
Processes: `ProcessPoolExecutor`, start at 4 workers; record peak RSS and import time per worker and raise only after
the measurement; a worker initialiser; a per-spec timeout that yields `TIMEOUT`, not PASS (a worker timeout exists,
`testground/runner/worker.py:255`); results are returned values written by the parent only. Threads only where work
releases the GIL (numpy, the Rust core); none was found in the slow files except `adversarial_axiom_tester.py` (34 numpy
hits, not profiled; `speed.md:90`; no `allow_threads` in `rust/`; `speed.md` s5). 4. The slow simulation: profile first,
then a numeric form or a derivation cache per term set, only for a step over 5 min.

Tests (`T/modelspace/test_parallel_equals_serial.py`): the R01 specs plus 4 controls serial and with 4 workers; sort by
spec id and gate; the JSON of status, cause, measured and detail is byte-equal (wall times excluded); a check that reads
a module counter must make the test fail. The same loop runs on the toy theory's screen (`testground/runner/screen.py`)
to show it does not depend on PM. A check that raises must not stop the pool.

## 9. Work packages
All files are new. None is in a lane's list (`coverage.md` s3, s5); `actions/**` and `V/**`, `testground/**`,
`catalogue/**`, `master_ladder*.py`, `theories/**` are read, not edited. Every package: new file at most about 500
lines, function at most 60, no forbidden literal (tests). At most 3 lanes at once. Wave B lanes: no file is shared with
them; requests to L1 (structural forks), L4 (call `g3_gauge` in place of `GAUGE_SOURCE_CLASS`), L7 (adapters for
ONE_PATH gates) are not packages. P7: R01 candidates read the ideas ledger (`docs/plan/programme/ideas/`). P9: builds
for survivors wait for P9 W8.

| WP | Title | Owned files | Acceptance test that can fail | Depends |
|---|---|---|---|---|
| WP1 | Spec, canonical JSON, id | `M/__init__.py`, `M/spec.py`, `M/canonical.py`, `T/modelspace/test_spec.py` | shadow-sum mismatch raises `SpecError`; internal-dim mismatch raises; id stable under key order, changes with one term; a spec with an unlisted number fails the lint | none |
| WP2 | Contract, registry, lint | `M/contract.py`, `M/registry.py`, `M/astlint.py`, `T/modelspace/test_contract.py`, `T/modelspace/test_no_typed_numbers.py` | planted literals 26 and 3 and the string 'SU(3)' fail; an imported actions constant is flagged; impure check fails; one-path check on another spec is NOT_EVALUABLE; a raising check gives ERROR and the round continues; mutation test | WP1 |
| WP3 | Class table, options, PM spec | `M/internal.py`, `M/options.py`, `M/from_selection.py`, `M/pm_spec.py`, `T/modelspace/test_from_selection.py` | every id of `option_ids()` gives a delta or `NO_SPEC_EFFECT`; default selection equals PM spec on terms and signatures at every ladder level; `26_2` with a G2-only internal pruned `internal_dim_mismatch`; old three tags equal recorded `zero_modes` outputs; no file edited | WP1 |
| WP4 | G1, G2 checks, form terms | `M/fieldeq_forms.py`, `M/checks/g1_action.py`, `M/checks/g2_gravity.py`, `T/modelspace/test_g1_g2.py` | a non-Ricci-flat control FAILS G1; a declared Ricci-flat flag gives NOT_EVALUABLE; `holonomy` set to a non-Ricci-flat class with no metric does not PASS G1; wrong-sign weak-field control FAILS G2; a massless modulus FAILS G2; Schwarzschild above 13 is NOT_EVALUABLE with reason; `fieldeq_forms` agrees with `field_equations` on shared terms | WP2, WP3 |
| WP5 | Gauge algebra, G3 | `M/group_action.py`, `M/gauge.py`, `M/checks/g3_gauge.py`, `T/modelspace/test_g3.py` | PM spec gives FAIL at G3 like `nonabelian_gauge_source`; smooth G2 gives U(1)^b2 and FAILS; SU(2)^12 FAILS containment; a typed locus list gives `sourced = False` and no PASS; a large algebra with extra massless fields is PROVISIONAL; the algebra of a coset is found by structure, not name | WP2, WP3 |
| WP6 | G4 chiral, anomaly | `M/checks/g4_chiral.py`, `T/modelspace/test_g4.py` | smooth G2 index 0 FAILS; SM content control passes anomaly, missing-e_c control fails; a count from a typed ratio gives PROVISIONAL, not PASS; a `source_unverified` class row gives PROVISIONAL | WP5 |
| WP7 | G5, G6, tolerance, chance | `M/predictions.py`, `M/tolerance.py`, `M/scoring.py`, `M/chance.py`, `T/modelspace/test_scoring.py` | the alpha_inv pair counts once; a prediction equal to the baseline FAILS G5; coverage below the minimum or `sigma_exp` above the prior spread does not count; a broad prior is refused; a calibrated or FITTED row never counts; a row at 3.1 sigma fails; fewer than `N_min` rows or dof < 1 is NOT_EVALUABLE; `value_fn` changes when data changes fails; verdict stricter as `n_trials` rises; q equals closed form on a toy; sigma_theory above sigma_exp is uninformative | WP2 |
| WP8 | Prereg, ledger, count | `M/prereg.py`, `M/ledger.py`, `M/count_prior.py`, `T/modelspace/test_prereg.py` | changed hash raises; ledger line cannot be rewritten; fingerprint mismatch refuses; injected non-ancestor refused; counting script returns at least the 71 floor, lists every source and refuses an empty one; a lowered count is refused; a ledger line with an unknown threshold hash is refused; headroom under one round is refused | WP1 |
| WP9 | Measure, screen, cache, parallel | `M/timing.py`, `M/screen.py`, `M/cache.py`, `M/parallel.py`, `T/modelspace/test_parallel_equals_serial.py`, `T/modelspace/test_cache.py` | first task: wall time of G1 and G2 per spec written to `timing.json`; parallel equals serial; order-dependent control fails; a changed data file misses the cache; a hung spec gives TIMEOUT | WP2, WP4 |
| WP10 | Driver, report, hand-off | `M/search.py`, `M/report.py`, `M/handoff.py`, `T/modelspace/test_search_stop.py` | two synthetic rounds with no new family and no advance give NO_FIT only if every family has a FAIL at a named gate, else `INCONCLUSIVE_ENGINE_GAP` (also for `missing_code`, ERROR, TIMEOUT, PROVISIONAL); `max_rounds` with an untried M-id gives `BUDGET_EXHAUSTED`; a reflection naming a stop absent from the report is refused; a G6 pass without the corrected claim reads "not significant after n_trials"; an all-NOT_EVALUABLE gate is reported as an engine gap; handoff names a P9 path | WP6, WP7, WP8, WP9, WP12 |
| WP12 | First predicted rows | `M/values/*.py`, `T/modelspace/test_values.py` | relations, not results: alpha_s and sin2 theta_W from the gauge algebra and embedding, a volume-based G_N relation, a generation count; each `value_fn` is data-blind (data tables not importable, data changed: same value); a typed ratio is refused | WP5, WP6 |
| WP11 | R01 candidates, prereg, run | `M/candidates_r01.py`, `docs/plan/programme/search/rounds/R01/prereg.yaml`, `T/modelspace/test_r01_candidates.py` | each candidate has experiment, obstruction and `declared_costs`; no falsified record is deleted; prereg hash verifies; the planner commits prereg before the run | WP3 first; run after WP10 |

Order: WP1; then WP2, WP3, WP8 in parallel (three lanes); then WP4, WP5, WP7; then WP6, WP9 and WP12 (three lanes); then
WP10; the WP11 candidate file can start after WP3 and the run is last. WP9's measurement can start after WP4 on G1 and
G2 alone. Deferred, not in this design: forks for survivors (L1, a later round), the build step beyond the hand-off
file.

## 10. Open questions for the owner
Each default is what the planner takes if the owner says nothing.
1. Tolerance (2 sigma per row, none beyond 3 sigma, p >= 0.01, `N_min` = 3). Default: as written; any change before the
   prereg commit opens a new family.
2. Is `P_chance` a gate for success? Default: yes, threshold 0.05, in the prereg.
3. Round and trial budget. Default: `max_rounds` 6, `max_trials` 400, 40 candidates per round.
4. Meaning of "application". Default: the observer block (visible signature, target group, rows).
5. Forks in round 1. Default: none built; a disabled fork for every candidate, all gates, in a named later round.
6. May a volume-modulus potential family (R01-C07) be admitted as a repair of a falsified action? Default: yes, flagged,
   parameters counted, never listed as a result.
7. Worker count and memory cap. Default: 4 workers, raised only after RSS is measured.
8. Floor for prior trials. Default: the larger of the counting script and 71; the owner may raise it.
9. Opening literature for the `source_unverified` class rows and no-go theorems. Default: not opened; dependent results
   stay PROVISIONAL.
10. Whether survivors go to P9 builds before W8c lands. Default: no; wait for W8c.
