# P8 proposal, angle: smallest change

Design proposal, nothing built. Speculative, unvalidated model: no framework result is stated as
established. Angle: a first honest search round with the least new code; reuse the testground and
`actions/` as they are; convert only the checks the gates need.
Sources: programme section at `PROGRAMME_2026-11-11.md:97-143` and the nine files in `design/p8_map/`
(cited `map/<name>`). Paths are under `src/metaphysica/`. Measured = read or counted; assumed = not
measured; literature is `source_unverified`.

Measured (`map/validation`): 17 of 39 check modules type a seed, dimension or topological number,
and `actions/` already takes `dim` and `signature` from `Action` (`actions/model.py:97-120`). So the new
code goes in a new package beside `actions/`. No lane-owned file is edited.

## 0. Decisions that set the size
1. One new package `search/` (`src/metaphysica/search/`) and one new test directory
   `tests/search/`. `map/coverage` section 5: a new P8 directory conflicts with no lane.
2. No new fork in round 1. A fork needs 4 to 6 files in 3 packages owned by L1, L2, L4, L5 and two
   pinned test counts (`map/forks`, "Add a fork option today"). Round 1 candidates are spec records
   in `search/candidates.py`. This departs from programme step (2) ("each becomes a disabled option
   or a new fork"). The departure is on purpose. A candidate that survives G3 gets its fork in a
   later round, through the owner lane. Round 1 expects none to get that far.
3. No full build in round 1. Every gate check is a pure function of the spec, in process. The full
   build (about 181 s local, `map/speed` section 1) is for a path that passes G1 to G6 and then goes
   to P9 as a path in force. So round 1 needs no P9 W8 (shared state) and no L1 change.
4. No edit to `rank.py`, `ranking.py` or `tolerance_config.json` (not wired, `map/validation` finding 6).
   G6 is a new module over spec-level rows, not `validation_report.json`.

## 1. Model spec

What it holds (frozen dataclasses in `search/spec.py`, no import of `metaphysica.simulations`):
- `bulk`: `(space, time)` counts; `dim = space + time`. Built through `Action`, which checks
  `sum(signature) = dim` (`actions/model.py:105-120`).
- `split`: a list of shadows, each `(space, time)`, and the map of times to shadows. Today only
  `signature_change: bool` exists (`actions/reduction.py:36`) and 26 = 13 + 13 is prose plus
  `_product_check` (`map/actions` section 4).
- `internal`: `InternalClass(name, dim, ricci_flat, compact, betti, parallel_spinors=(n_plus, n_minus),
  moduli_rule, loci)`. `loci` is a list of `(Cartan type, count)` for singular loci. Each value
  carries a `source` of `computed:<fn>` or `declared:<ref>`. A declared value can enter a gate as
  data but is labelled.
- `action`: an `actions.model.Action` per level, built by one generic builder
  (`build_chain(spec)`) from the fields and terms the spec lists. It replaces the literal chain at
  `master_ladder_steps.py:114-139` for search use only. The PM ladder is not touched.
- `gauge_source`: `(class, algebra, origin)`. `class` in {none, kk_isometry, singular_locus,
  bulk_ym, lattice, brane}. `origin` is `computed:<fn>` or `declared`.
- `chirality_source`: `(class, index_fn)`, class in {none, parallel_spinors, conical_points, flux}.
- `predictions`: `{row_id, value_fn, sigma_theory, sigma_theory_citation, experiment, kill_window}`.
- `application`: a string naming the gates and rows in scope: `sm_forces` (default),
  `gravity_only`, `toy`. Assumption: the owner's word "application" means this. Not confirmed.
- `status`: `live`, `falsified:<ref>`, `withdrawn:<ref>`, `no_go:<theorem>`. `map/actions` section 4
  found no status field anywhere.

From selection to spec. `spec_from_selection(selection: Mapping[str, str]) -> ModelSpec` is a
table in `search/candidates.py`: a mapping of the existing option ids to spec fields
(`bulk_signature` 24_2, 26_2, 25_1; `action_bulk_spinor` weyl, dirac; `g2_construction`
joyce_orbifold). It takes plain data and does not call `resolve()`. So the three LABEL forks stay
LABEL and the pinned tests (`test_every_fork_accounted.py:37`) do not move. A candidate that has no
fork has `option_ids = []`. Both feed the same `ModelSpec`.

Dimension up or down: `dataclasses.replace` on `bulk`, with the shadow list and the internal
dimension re-derived by one rule, `internal.dim = bulk.dim - sum(shadow.dim)`. Spec construction
raises `ModelError` when that is negative or the shadows' times do not add up (fail early). This
makes three-shadow and four-shadow counting failures (`map/history` section 2) construction errors,
recorded as `REJECTED_AT_SPEC` with the reason, not scored.
Change of application: `replace(spec, application="gravity_only")`. Gates outside the application
report `NOT_REQUIRED`, never PASS.

## 2. Generic checks

Contract (`search/contract.py`, about 80 lines). It follows `map/validation` "Smallest contract":
```
SpecCheck(id, status, measured, detail, spec_id, control_id)   # status: PASS | FAIL | NOT_EVALUABLE
```
- Input: one `ModelSpec` and a `Tolerance`. No registry key typed, no global read, no subprocess.
- No integer 24, 26, 13, 12, 43, 144, 288 or `(24, 2)` in a `search/` body. A lint test greps
  `search/*.py` for those literals and fails on a hit (the same shape as `map/validation` rule 1).
- Every check names a `control_id`: a spec on which it FAILS. A test runs the control.
- `NOT_EVALUABLE` is returned only for a precondition the check states first, such as "needs
  `parallel_spinors`" or "defined for flat and G2 only". The check does not catch exceptions from
  `actions/` to produce it. An unknown exception propagates.
- Reuse the existing vocabulary: `Check` (`actions/model.py:51`), `NotEvaluable`
  (`config/path_valued.py:24`), row status NOT_EVALUABLE (`canonical_values.py:139-146`).

Converted first, because the gates need them (all adapters over existing code, no change to it):

| Check | Gate | Existing code reused as is |
|---|---|---|
| `dimension_balance` | G1 | `check_action` (`actions/dimensions.py:28`) |
| `spinor_bilinear` | G1 | `check_spinor_bilinears` (`actions/spinor_bilinears.py:167`), the signature-aware form, not `check_spinor_terms` (one time only, `spinors.py:65-73`) |
| `vacuum` | G1 | `vacuum_checks` (`actions/field_equations.py:180`) with `Factor`s built from `internal` |
| `reduction` | G1, G2 | `check_reduction` (`actions/reduction.py:87`) |
| `weak_field`, `waves` | G2 | `weak_field_compute`, `gravitational_wave_compute` (`established_gravity.py:161-209`), skipped above D = 13 (`:28`) |
| `zero_modes`, `chiral_index` | G4 | `actions/zero_modes.py:84,140` for the flat, G2, SU2 tags; otherwise the spec's declared `parallel_spinors` |
| `anomaly` | G4 | `anomaly_sums` (`established_gauge.py:89`), fed content derived from the spec, not `SM_GENERATION` |

Written new (about 60 lines each): `newton_from_volume` (G2), `gauge_algebra_from_source` (G3),
`generation_index` (G4), `prediction_named` (G5). Not converted: the 17 ONE_PATH modules, the seven
certificate-gate files, `exterior_degree_gate` (L7 owns it, no gate needs it), `falsification_oracle`
(six hand-coded limits, not generic), `statistical_rigor_validator` (L7). Consequence: the certificate
ladder does not run on a spec. A path that passes G1 to G6 still needs the full certificate build
before it is put to the owner. To keep a one-path gate from reading as a falsification on another
spec, `search/contract.py` has `one_path(check, spec_key)`: it wraps a named existing gate and returns
NOT_EVALUABLE with the reason when `spec.key != spec_key`. It does not edit the gate file. Round 1
wraps none (assumed not needed; it is there for later).
Test (`tests/search/test_checks_generic.py`): for every check in the registry, run it on
(a) the 26D spec, (b) a 13D spec (a different `bulk`), (c) a toy action, and assert: it returns a
`SpecCheck`, the status is not an exception, and the `control_id` spec returns FAIL. The toy theory
in `theories/toy/` has no dimension and no `Action` (`theories/toy/model.py:1-30`, measured: one
seed, two data rows), so it cannot be the toy spec. The toy spec is the 4D control
`actions/controls/four_d.py` plus the 5D `kaluza_klein.py` control (`map/actions`, controls). The toy
theory is used in the loop test (section 5), where its screen, cache and rank are exercised.

## 3. Gates G1 to G6 as code

`search/gates.py`: `GATES = (G1, ..., G6)`, each a tuple of check ids and a pass rule. A gate PASSES
when every check in it is PASS. All gates are evaluated on every candidate (they are cheap). A gate
whose inputs come from a failed or not-evaluable gate returns NOT_EVALUABLE with `blocked_by`. The
candidate's stop is the first gate that is not PASS. A failure records `(gate, check id, measured,
detail, spec id, engine fingerprint)`.

| Gate | Decided by | Exists today | Failure records |
|---|---|---|---|
| G1 action written, field equations hold on the vacuum | `dimension_balance`, `spinor_bilinear`, `vacuum`, `reduction` | all four exist; `vacuum_checks` is called by tests only, not by the ladder (`map/gates` G1) | the term or factor that failed; "open term" or "term class refused" (`field_equations.py:59`) is NOT_EVALUABLE with the term id |
| G2 4D gravity | `reduction`, `weak_field`, `waves`, `newton_from_volume` | first three exist; the volume has no value in PM (`map/gates` G2) | residual; or "volume undeclared" as NOT_EVALUABLE |
| G3 forces from the geometry | `gauge_algebra_from_source` | new; replaces the string match of `nonabelian_gauge_source` (`master_ladder_zero.py:70`) for search use | the computed algebra; FAIL if `origin = declared` ("typed in") |
| G4 chiral, three generations, anomaly-free | `chiral_index`, `generation_index`, `anomaly` | index exists for 3 tags; anomaly is typed SM content (`map/gates` G4) | index value, generation count, anomaly sums |
| G5 one prediction an experiment can rule out | `prediction_named` | none (label only, `map/gates` G5) | which rows are inputs, calibrated, fitted or ansatz |
| G6 agreement with data | `score.py` (section 4) | none (`map/gates` G6) | per-row sigma, chi2, p, corrected p |

`gauge_algebra_from_source` (G3): the algebra is computed from `gauge_source.class`: the Killing
algebra of a named coset, the Cartan types of `internal.loci` (ADE to a group), or the orbifold scan
`active_scan` for the PM path. It then tests, by simple-factor dimensions (8, 3) and at least one
abelian factor, that the algebra contains su(3) + su(2) + u(1). It matches on structure, not names.
`origin = declared` is a FAIL, which encodes "sourced by the action, not typed in". The `loci` list is
a geometric datum, like a Betti number, and is labelled; whether a Joyce orbifold with those loci
exists is not checked.

`generation_index` (G4): the count is `|index|` from the `chirality_source` function, never a ratio
to a typed divisor (`b3_path.py:208-233` types `n_faces = 4`; `map/gates` G4). `anomaly` uses the
content the zero modes give; with none given, NOT_EVALUABLE.

`prediction_named` (G5): at least one `prediction` whose `value_fn` takes the spec, whose status is
not in `NON_PREDICTION_STATUSES` (`simulations/PM/validation/observables.py:39-46`), and which names an
experiment and a kill window. An experiment not opened is marked `source_unverified`. Passing G5 on a
`source_unverified` experiment is allowed; it is printed.

Control: the PM adopted path (C01). The ladder fails `nonabelian_gauge_source` with "no source"
(`map/gates` G3, measured); the new G3 must give FAIL for the same spec.

## 4. The search loop

`search/loop.py` (`run_round`), about 120 lines, over the pieces below.

1. Candidates. From three lists: the ledger (`docs/plan/programme/ideas/`, via
   `map/history` section 7), the mechanism catalogue (`map/mechanisms`, M1 to M10), and combinations
   not tried. Each is a `ModelSpec` entry in `search/candidates.py`. Ideas that are no-go theorems
   are `status = no_go:<theorem>` and are listed in the report, not scored.
2. Pre-registration record. `docs/plan/programme/rounds/R<nn>/prereg.yaml`, fields as in
   `map/scoring` section 8: schema, round, `commit_before_scoring`, `engine_fingerprint`, candidates
   with spec hash, `n_candidates`, `n_prior_tried`, gates with check ids and pass rules, rows with
   `sigma_theory` and citation, `inputs_policy`, tolerance, experiments, `stop_rule`,
   `report_must_include`. Its sha256 (same method as `testground/assessment/config.py:149-152`) goes in
   the report and the decision log. It is a separate file, not `AssessmentConfig`, because that class
   refuses unknown fields (`config.py:10`). `run_round` refuses to score unless the file is tracked, has
   no uncommitted change (`git status --porcelain`, read only), and its commit is older than the
   result file. A score against another hash is void.
3. Screen. All six gates, in process, in dependency order, per candidate. No full build.
4. Build. Only for a candidate that passes G1 to G6: hand it to P9 as a named path. Round 1: none
   expected, so no build code is written now.
5. Scoring (`search/score.py`, about 90 lines). Rows are the candidate's `predictions` after the
   inputs policy: CALIBRATED, FITTED, ANSATZ and circular rows are inputs, never agreement
   (`map/scoring` section 7, item 2). `sigma = sqrt(sigma_exp^2 + sigma_theory^2)`; `sigma_theory`
   undeclared counts as 0, not a buffer. Tolerance default (the planner's, the owner may change it
   before the commit, never after): row agrees within 2 sigma; path agrees when no row is beyond 3
   sigma and chi2 over the predicted rows has p >= 0.01. dof = rows minus parameters fitted on them.
6. Paths tried and corrected p. `n_trials = n_prior_tried + n_candidates`, dropped and rejected
   branches included. `p_corrected = 1 - (1 - p)^n_trials` (Sidak). Floor of `n_prior_tried`
   (measured): the six tables of `map/history` sections 1 to 6 hold 61 candidate rows (my count of
   table rows). The mechanism catalogue adds 10 (M1 to M10). The prereg declares the exact number from
   a counting script; the true history count is larger than 61 and not known (not checked).
   Nothing in `testground/` or `V/` corrects a p today (`map/scoring` section 4).
7. Stop rule. Success: a candidate passes G1 to G6 and is put to the owner as a candidate for the path
   in force; nothing is adopted by the sweep. No fit: two rounds in a row add no new family of
   mechanism and no candidate gets further up the gates. "Gets further" = its first non-PASS gate
   number rises. An amendment to the prereg is a new file and a new round.
8. Report when nothing fits (`search/report.py`, about 90 lines, writes `rounds/R<nn>/report.md`).
   Generated: a candidate by gate table; per family, the gate where it stops and the check id;
   `n_trials` and corrected p where a candidate reached G6, else "no candidate scored at G6, no p
   computed"; the withdrawn, falsified and no-go lists kept as listed; the binding no-go per family;
   what would have to be added that is not geometry, as a field the planner fills from the table.
   The reflection (what the null result means) is written by the planner in
   `rounds/R<nn>/reflection.md`. The generator does not write it.

## 5. Speed

Measured (`map/speed`): full build 400.9 to 829.8 s over four logs; per path P9 local median 181 s,
CI 354 to 416 s; the pool already runs one process per build (`runner/pool.py:169`, `worker.py:268`);
PM has no SCREEN signal, so `screen()` decides nothing for PM (`theories/pm/__init__.py:174-181`);
`--jobs > 1` is refused (`sweep/execute.py:31-39`). Assumed: a spec screen takes 1 to 10 s; Schwarzschild
costs about 40 s at D = 13 and over 20 min at D = 26 (a code comment, `established_gravity.py:28`).

What the loop measures: `search/loop.py` writes wall time per candidate and per gate into
`rounds/R<nn>/timing.json`. Budgets (programme): a round over 30 min, or one simulation over 5 min, is
a finding and gets work, in this order:
1. Screen. Already the design: the six gates on a spec, no build. The gate that dominates the time is
   named in the timing file. If `weak_field` or `waves` dominate, the fix is to run them on the 4D
   child only (they already skip above D = 13).
2. Cache (`search/cache.py`, about 40 lines). Key = sha256 of `spec json` plus a fingerprint over
   `search/*.py` and `actions/*.py`, stored as one JSON per key under `$METAPHYSICA_RUNS_DIR/search/`
   (on D:, not C:). It is separate from `runner/cache.py` (keyed per theory, `*.py` only, L1 owns it).
   A code edit misses every entry (`map/speed` section 4); accepted, the screen is cheap.
3. Processes. `ProcessPoolExecutor` over candidates, `--jobs N`, default 1; safe as a check is a pure
   function of the spec (no registry write, no `AutoGenerated` link).
   Threads only where work releases the GIL; none in round 1.
4. The slow simulation. Not in round 1; P9 W8 and W11 for survivors (`map/speed` section 6). Measure
   first (`timing.json`, P9 W7), then a step-level fix.

Test (`tests/search/test_parallel_equals_serial.py`): run the round-1 candidate list serial and with
`jobs=4`, assert the gate-by-candidate table is equal, apart from the wall times. Run the same loop
on the toy theory's screen (`runner/screen.py`) to confirm the loop does not depend on PM. A control:
a deliberately order-dependent check (reads a module counter) makes the test fail.

## 6. Work packages

Each is one lane. "Files" are new files; none is owned by a lane in `map/coverage` section 3, and no
file appears twice. All tests go in `tests/search/`. Every package: functions of 60 lines or fewer; no typed 24, 26, 13, 12, 43, 144, 288.

| WP | Content | Files | Acceptance test (can fail) | Depends on |
|---|---|---|---|---|
| WP1 spec | `ModelSpec`, `Split`, `InternalClass`, `GaugeSource`, `Prediction`, `build_chain`, `spec_hash` | `search/__init__.py`, `search/spec.py`, `tests/search/__init__.py`, `tests/search/test_spec.py` | (a) a 26D and a 13D spec build; (b) a split whose spatial counts exceed the bulk raises `ModelError`; (c) `build_chain` on the C01 spec has the same field names and dims as `action_26` (`master_ladder_steps.py:97-114`); (d) `replace` to another bulk changes `spec_hash` | none |
| WP2 contract and adapters | `SpecCheck`, `Tolerance`, `one_path`, registry; adapters for `dimension_balance`, `spinor_bilinear`, `vacuum`, `reduction`, `weak_field`, `waves` | `search/contract.py`, `search/checks_actions.py`, `tests/search/test_checks_generic.py`, `tests/search/test_no_typed_numbers.py` | each adapter on 26D, 13D and the 4D and 5D controls; each control spec FAILS; the literal-lint fails on a planted `24` | WP1 |
| WP3 force checks | `internal.py` class table (flat, G2, SU2, T^7, CY3 x S1/Z2, coset), `gauge_algebra_from_source`, `generation_index`, `anomaly`, `newton_from_volume`, `prediction_named` | `search/internal.py`, `search/checks_forces.py`, `tests/search/test_checks_forces.py` | the algebra of A2 + A1 loci contains su(3) + su(2) + u(1); SU(2)^12 does not; a declared algebra FAILS G3; an `index = 0` spec FAILS G4; the control for `anomaly` (SM content minus e^c, as in `established_gauge.py` control) FAILS | WP2 |
| WP4 gates | `GATES`, `run_gates`, `GateReport`, stop rule per candidate | `search/gates.py`, `tests/search/test_gates.py` | C01 gives FAIL at G3, the same verdict as the ladder's `nonabelian_gauge_source`; a G1 NOT_EVALUABLE blocks G3 with `blocked_by`; `application = gravity_only` gives NOT_REQUIRED for G3 to G6 | WP2, WP3 |
| WP5 prereg and score | prereg writer and verifier, Sidak, `score_rows`, inputs policy | `search/prereg.py`, `search/score.py`, `tests/search/test_prereg_score.py` | a prereg edited after commit is refused; a row of status CALIBRATED never counts as agreement; one observable is scored once; `n_trials = 69` gives `p_corrected = 1 - (1 - p)^69`; a row at 3.1 sigma fails the path | WP1 |
| WP6 loop, cache, report | `run_round`, process pool, cache, timing, report | `search/loop.py`, `search/cache.py`, `search/report.py`, `tests/search/test_parallel_equals_serial.py`, `tests/search/test_report.py` | parallel equals serial; the cache returns a hit on an unchanged spec and a miss when `actions/*.py` changes; the report lists a falsified candidate as falsified; a round with no G6 candidate prints "no p computed" | WP4, WP5 |
| WP7 round 1 | candidates, prereg, no-go records, the round | `search/candidates.py`, `docs/plan/programme/rounds/R01/prereg.yaml`, `tests/search/test_candidates.py` | every candidate builds a spec or is `REJECTED_AT_SPEC` with a reason; every no-go has a theorem id and a `source_unverified` mark; prereg hash verifies; the planner commits prereg before the run | WP1 first, run after WP6 |

Order: WP1; WP2 and WP5 in parallel; WP3; WP4; WP6; WP7's candidate file in parallel from WP1, the run
last. No owner-lane agreement is needed for round 1. Later: `field_equations` for form, flux and gauge
terms (`field_equations.py:59`) sits in `actions/`, free of open lanes (any open claim not checked).

## 7. The first search round (R01)

Eight candidates and five recorded no-go. Expected gate = the first non-PASS gate predicted from the
maps. All expectations are assumed: no gate code exists, none was run. The control C01 is the only one
whose result is measured (the ladder).

| Id | Candidate | Expected first stop | Binding obstruction | Source |
|---|---|---|---|---|
| C01 | `pm_adopted`: 26D (24,2), two 13D shadows, Joyce Y7 with 12 A1 loci kept (control) | G3 FAIL | smooth G2 has no isometry; the orbifold scan gives SU(2)^12, `has_su3_su2 = False`, non-chiral; 9 open terms (`map/gates`, measured) | `master_ladder_zero.py:60-82` |
| C02 | `bulk_28_26_2`: 28D (26,2), 14D shadows | G2 FAIL (reduction: 14D down to 4D needs a 10D internal, G2 has 7) | shadow descent 14 - 7 = 7, not 4; and Weyl at two times has no hermitian mass term (`map/history` section 3) | `g2_forms.py:352-365` |
| C03 | `bulk_26_25_1`: 26D (25,1), one time | G3 FAIL, then G4 | odd-dimension Clifford algebra gives no chirality (`map/history` section 3); G3 as C01 | `g2_forms.py:365` |
| C04 | `y7_ade_a2_a1`: Y7 with A2 and A1 loci as the gauge source (M2, M9) | G4 FAIL or NOT_EVALUABLE | smooth loci give non-chiral matter; chirality needs conical points, whose count is declared, not computed; existence of such a Y7 not checked | `map/mechanisms` M2, `master_ladder_zero.py:22-24` |
| C05 | `t7_flat`: flat T^7 internal (control, passes G1 and G2) | G3 FAIL | isometry is U(1)^7, abelian; no chirality | `actions/zero_modes.py:29` (flat tag) |
| C06 | `cy3_s1_z2`: CY3 x S1/Z2 internal (7D) | G3 FAIL | smooth CY3 has no continuous isometry; gauge fields need a bundle; chirality from the boundary is `source_unverified`; zero-mode rule has no CY3 case today (`map/actions` section 3) | `map/history` section 4 |
| C07 | `coset_m111`: coset internal with SU(3) x SU(2) x U(1) isometry (M1) | G1 NOT_EVALUABLE; G3 may PASS; G4 FAIL | a non-Ricci-flat internal needs a flux term, and `field_equations` refuses it; Witten 1983 no chirality from smooth reduction (`source_unverified`) | `map/mechanisms` M1, M8 |
| C08 | `y7_modulus`: C01 plus a volume-modulus potential (the smallest addition to the minimal action) | G3 FAIL | as C01; the minimal action alone is excluded by Cassini, gamma 0.1 against 2.1e-5 (`map/history` section 5, E11-25) | `actions/controls/volume_modulus.py` |

Recorded no-go, listed and not scored: N1 even self-dual lattice with 24 - 2 = 6 mod 8, unanswered
(`g2_forms.py:344-346`); N2 graviweak or E8 unification (Coleman-Mandula, Weinberg-Witten,
Distler-Garibaldi, `source_unverified`, M6); N3 emergent or Berry connections (Weinberg-Witten,
`source_unverified`, M10); N4 TCS #187 (4,24), parity obstruction (`source_unverified`, withdrawn);
N5 three or four shadows at fixed G2 internal, FALSIFIED by counting (`map/history` section 2). Falsified items stay so
(sin2 theta_W 0.2319, minimal action alone, C3^F^F). Not run in R01: M3
(input group, cannot pass G3), M4, M5, M7 (need a gauge-group or form term the spec lacks).

Expected result, assumed: no candidate passes G4 and none reaches G6, so no p-value is computed and
`n_trials` is only recorded (69 as a floor: 61 + 8). One round does not meet the stop rule. Its value
is the table of where each family stops and which checks cannot yet evaluate.

Wall time (assumed, from the 1 to 10 s screen estimate): 8 candidates serial, 8 to 80 s plus
Schwarzschild on any 13D or smaller child (about 40 s each, a code comment). Bound, serial: under 10
min; `jobs=8`: under 2 min. The packages are the cost, not the run. `timing.json` replaces this.

## 8. Risks, and what I would not do

Risks:
1. The generic checks can pass trivially. G2's graviton mass follows from Ricci-flatness of a product,
   so it inherits G1. Mitigation: every check has a failing control; G2's report says it is inherited.
2. Gate results rest on declared data (`loci`, `parallel_spinors`, volume). A wrong declaration gives a
   false PASS. Mitigation: the `source` label is printed in every result; a `declared` G3 or G4 input
   is FAIL or labelled in the table, never PASS silently.
3. Round 1 skips programme step (2) (forks). If the owner insists, each survivor needs the fork work
   of `map/forks`, with L1, L2, L4 and L5 agreement.
4. G6 rows are few; correlated rows (mixing angles) need a covariance not designed (`map/scoring`
   section 7); until then one row per group, said in the report.
5. `anomaly_sums` takes content tuples (`established_gauge.py:89`); `Factor` fields beyond `dim` were not
   checked. WP2 and WP3 read them first.
6. The history count (61 rows) is a floor. A low `n_prior_tried` makes the corrected p too small.
   The prereg must state the count and its method; the owner may raise it, never lower it, after the
   commit.
7. Candidate order by "reach over cost" (`map/mechanisms`) is judgement, not measured.

What I would not do:
- Not edit `master_ladder*.py`, `rank.py`, `ranking.py`, `selection.py`, `catalogue/*` or `V/` files.
- Not make a dimension a fork before a candidate earns it: it reverses the rule at
  `variants/__init__.py:17-22` and needs the literals (`FormulasRegistry.py:1228`, `bridge.py:123`) readable.
- Not convert the 17 ONE_PATH modules. A gate that does not need them does not touch them.
- Not score CALIBRATED, FITTED or ANSATZ rows as agreement, tune a tolerance after the prereg commit, or
  drop a failed candidate from `n_trials`.
- Not state any literature claim as checked: every theorem and paper above is `source_unverified`.
