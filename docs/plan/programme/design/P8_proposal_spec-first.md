# P8 proposal, spec-first: the model spec is the centre

Angle: every check and every generator reads one `ModelSpec`. Dimension up or down is an ordinary
option of the spec. Speculative, unvalidated model: no framework result is stated or implied here.
Paths are under `src/metaphysica/` (`S/`). Facts cite file:line from the nine maps in
`docs/plan/programme/design/p8_map/` (M-actions, M-validation, M-coverage, M-forks, M-speed,
M-scoring, M-gates, M-mechanisms, M-history). I opened the maps and the programme section, not the
source files. "E" marks an estimate. Literature named below is `source_unverified`.

## 0. Basis
Measured by the maps (reading, plus one `report()` run in M-gates):
- `Action` already holds dim, signature, fields, terms (`S/actions/model.py:97-120`); most
  `actions/` checks read them (M-actions s5). Only `C/active_path.py:30-37` is a spec seam, with b3,
  b2, n_gen, chi_eff and no dimension (M-validation).
- 17 of 39 check modules type a seed, dimension or Betti number (M-validation census); the six
  certificate gate files except obsv are among them (`V/certificate_gates/core.py:45`).
- No fork changes a dimension, shadow or time count in a computed value (M-forks); `bulk_signature`
  has no reader; `_D_ancestral_total = 26` is a literal (`core/FormulasRegistry.py:1228`).
- The internal class is a three-case tag: flat, G2, SU2 (`actions/zero_modes.py:29-31,70-76`).
- G3 is false by a module constant `GAUGE_SOURCE_CLASS = None` and a string match
  (`PM/gauge/master_ladder_zero.py:20,48-59,70-82`). Path in force: 9 open terms, 3 failing checks
  (`nonabelian_gauge_source`, `owner_item_6`, `zero_modes:scalar`) (M-gates).
- Nothing corrects a p-value for paths tried (`testground/rank.py:142`, `tiebreak.py:69-72` count
  only). `V/tolerance_config.json` is named by no module (M-validation f6).
- `--jobs > 1` is refused for PM (`testground/sweep/execute.py:31-39`; `theories/pm/__init__.py:219`).
  PM declares no SCREEN signal (`theories/pm/__init__.py:174-181`).

Assumed (not measured): screen cost 1 to 10 s per spec; survivor rate; linear scaling over
processes; the toy theory's dimensions (`theories/toy/` not opened); the class-table data of s1.

## 1. The model spec
Where it lives: a new package `S/modelspace/` (no lane owns it; M-coverage s5 last bullet). Tests in
`tests/modelspace/`. Candidate specs are JSON files in `S/modelspace/specs/`, one per id.

What it holds (frozen dataclasses, no theory imports, as `actions/model.py:1-8`):
- `bulk`: `(s, t)`; dim is derived, never stored twice.
- `split`: `k` shadows, each `(s, t)`, and the map of times to shadows. Rule: the shadow signatures
  sum to the bulk signature, else `SpecError`. The adopted bulk is `(24,2) = 2 x (12,1)`; the
  `26_2` option is `(26,2) = 2 x (13,1)` (both arithmetic only, M-history s1-2).
- `visible`: the observed `(s, t)`, normally `(3,1)`.
- `internal`: an `InternalClass` reference plus data: `dim`, `holonomy`, `ricci_flat`, Betti set,
  `parallel_spinors` by chirality, `singular_loci` (kind, count), `volume_symbol`, and a moduli
  rule. Rule: shadow dim minus visible dim equals internal dim, else `SpecError`.
- `gauge_source`: class (`none`, `isometry`, `singular_locus`, `brane`, `bulk_form`), and for
  `singular_locus` the locus list. A group is a result of a check, never a field.
- `fields`, `terms`: the `actions.model` `Field` and `Term` types, reused unchanged.
- `application`: the observer and its data target: `visible`, `target_group` (a Lie-algebra
  description by rank and dimension, not a name), `n_gen`, `rows` (observable-group ids for G6).
- `status`: LIVE, FALSIFIED, WITHDRAWN or NOGO, with reason and reference. M-actions s4 found no
  such field. A falsified spec stays in the record and is never deleted.
- `id`: `<name>-<8 hex of sha256 of the canonical JSON>`. Equal specs have equal ids.

How a selection yields a spec. `spec_from_selection(selection, base) -> ModelSpec`, in
`from_selection.py`. A selection is a map axis -> option id. Axes: `bulk`, `split`, `internal`,
`gauge_source`, `spinor`, `kinetic_form`, `application`. Each option is a pure function
`ModelSpec -> ModelSpec` with `requires` and `excludes`. Pruning reuses the pattern of
`testground/constraints.py` (`Requires`/`Excludes`, `violations` :69; imported, not edited). A
combination that breaks a dimension rule is pruned with the rule named, as the sweep prunes
(`testground/configurations/enumerate.py`, M-forks).

Relation to PM forks. A fork is a view over a value held elsewhere (`variants/__init__.py:17-22`);
a dimension fork would reverse that rule (M-forks). I do not reverse it. In round 1 the spec is the
single source for the search only. For the PM family the spec is read from the forks:
`bulk_signature` (`catalogue/g2_forms.py:329`), `action_bulk_spinor`, `action_planck_exponent`,
`action_sign_convention`, `g2_construction`, `b3_seed` map to spec options, and Betti numbers come
from `b3_path.seed_values` (`PM/geometry/b3_path.py:145`). A test pins that
`spec_from_selection(PM adopted)` has the same (b2, b3) as `b3_path`. Registering the structural
options as forks is a later request to lane L1 (`_ORDER` in `catalogue/__init__.py:37`).

Dimension up or down. It is the `bulk` option (and `split`, `internal` follow by the rules above).
Moving from `(24,2)` to `(26,2)` or `(25,1)` is one option change; the sweep then needs an internal
class of the matching dimension, or the combination is pruned with `internal_dim_mismatch`. No code
types 26, 24, 13, 7 or a Betti number outside the option tables and the class table.

Change of application. Same bulk, other `application` block: another visible signature, target
group or row set. A 5D circle reduction with target U(1) is an application; the SM target is
another. Checks read `application`, so a check on "gauge content contains the target" works on both.

Class table. `internal.py` holds data rows (flat torus, holonomy G2, SU(2) on K3, SU(3) on CY3,
Spin(7), homogeneous coset, product), each with dim, parallel spinors by chirality and moduli rule.
`actions/zero_modes.py` reads the table; the three old tags give unchanged results (regression).
Assumption: row data for SU(3), Spin(7) and cosets come from memory; they carry `source_unverified`
until someone opens Joyce or the equivalent. A wrong row fails a control (WP2).

## 2. Generic checks
Contract (from M-validation, narrowed). A check is `GenericCheck(id, gate, needs, applies, run)`.
- `needs`: dotted spec fields it reads. A missing or OPEN field gives NOT_EVALUABLE.
- `applies(spec)`: a predicate with a reason string, such as "holonomy G2 only".
- `run(spec, tol) -> CheckResult`: wraps `actions.model.Check` (`model.py:51-59`) with
  `status` in PASS, FAIL, NOT_EVALUABLE, ERROR, and the `spec_id`.
- Pure function of the spec: no registry write, no subprocess, no global read. (`C/seed_blindness.py:
  99-110` uses a subprocess because the registry is a singleton; such code is not converted.)
- An exception is ERROR and counts as not-pass. It is never swallowed (`ranking._consistent` does
  swallow, M-coverage L1 row; not copied).
- No literal 24, 26, 13, 12, 43, 144, 288 or `(24, 2)` in a check body: a test scans the AST.
- `can_fail`: each check ships a control spec on which it returns FAIL.

NOT_EVALUABLE elsewhere. A one-path check says which class it is defined for in `applies`. On any
other spec it returns NOT_EVALUABLE with that reason, never FAIL and never PASS. This is the rule the
gate files break today (they answer FAILED on a wrong seed, `core.py:45`, `cosmo.py:85-87`). The
vocabulary exists: `NotEvaluable` (`config/path_valued.py:24`), row status
(`core/canonical_values.py:139-146`). I import it. The round report counts NOT_EVALUABLE per gate: a
gate where every candidate is NOT_EVALUABLE is reported as an engine gap, not as a pass.

Converted first (all already read dim and signature, so conversion is a wrapper, not a rewrite):
1. `check_action` (`actions/dimensions.py:28`), 2. `check_reduction` (`reduction.py:87`),
3. `vacuum_checks` (`field_equations.py:180`; called only from tests today, M-gates G1),
4. weak-field and wave checks (`established_gravity.py:161-209`; Schwarzschild capped at D = 13,
`:28`, so above 13 that row is NOT_EVALUABLE with the cost reason), 5. `zero_modes` and
`chirality_check` (`zero_modes.py:84,140`), 6. `check_spinor_bilinears` (`spinor_bilinears.py:167`),
which is correct at two times and is not wired into the ladder today (M-actions F7).
New: gauge-algebra containment (G3), computed anomaly sums (G4), scoring (G6).
Not converted: the 17 ONE_PATH modules under `V/` (owned by L7, M-coverage). They stay as they are.
An adapter, `one_path_adapter`, returns NOT_EVALUABLE for any spec whose id is not the PM adopted id.

The test (`tests/modelspace/test_generic_checks.py`). Parametrised over every registered check and
over three specs: PM adopted (26D), a 28D `(26,2)` candidate, and the toy: a 5D circle spec built
from `actions/controls/kaluza_klein.py:30-61` (4+1), plus a spec from the toy theory's own fork
selection (`theories/toy/forks.py`; its dimensions: not checked). It asserts:
(a) every result has a legal status and the spec id;
(b) each generic check gives PASS or FAIL, not NOT_EVALUABLE, on at least two specs of different
dimension;
(c) each check FAILs on its control spec;
(d) no forbidden literal in `modelspace/checks/*.py`;
(e) a deliberately impure check (writes a global) fails a purity test.

## 3. Gates G1 to G6 as code
Status of each gate result: PASS, FAIL, NOT_EVALUABLE, ERROR. A candidate stops at the first gate
that is not PASS. A stop at NOT_EVALUABLE is recorded as `missing:<field>`, apart from a stop at FAIL.

| Gate | Check that decides it | Today | A failure records |
|---|---|---|---|
| G1 action written, equations hold on the vacuum | `g1_action`: `check_action` on every step, then `vacuum_checks` on the spec's vacuum (internal Ricci-flat by certificate from the class, or explicit metric) | parts exist and are generic (M-gates G1); the ladder never calls `vacuum_checks`; `field_equations` refuses mass, potential, flux terms (`field_equations.py:59`) | the term or the residual; for a refused term, `NOT_EVALUABLE term:<id>` |
| G2 4D gravity, massless graviton, G_N from volume | `g2_gravity`: weak-field G_N form, polarisation count D(D-3)/2, Planck relation `M_c^(Dc-2)=M^(D-2)Vol` with the map generated from `volume_symbol` | forms REPRODUCED on A13, A6, A4; volumes have no values, so no numeric G_N (M-gates G2); no KK-gap check | the relation that failed; `NOT_EVALUABLE volume_value` where no value; the KK gap is a separate row, not claimed |
| G3 forces from geometry, SU(3) x SU(2) x U(1), sourced | `g3_gauge`: build the algebra from `gauge_source` (Killing algebra of a named coset; ADE from the locus list; U(1)^b2 for smooth G2); test containment of the target by rank, dimension and structure constants, not by name | `nonabelian_gauge_source` is a constant and a string match (`master_ladder_zero.py:70-82`); fails today; cannot pass on any spec | the computed algebra and what is missing; whether the sources were derived or typed (a typed locus list sets `sourced=False`, which is not a pass) |
| G4 chiral, three generations, anomaly-free | `g4_chiral`: `chiral_index` from the class table; content per representation from zero modes; `anomaly_sums` (`established_gauge.py:89`) on that computed content; generation count as an index | `chirality_check` only in tests; anomaly check reads the typed `SM_GENERATION` (`:28-29`), so it cannot fail for a candidate | index value, anomaly sum, count; `n_gen` from a typed ratio (`b3_path.py:208-233`) is labelled input, not a pass |
| G5 a prediction an experiment can rule out | `g5_falsifiable`: each `PredictedRow` is computed from the spec (not input, calibrated, fitted, ansatz), carries a named experiment and a kill condition | none; `falsification_oracle` is six typed checks on the registry (`V/falsification_oracle.py:293-308`) | which rows are inputs; a row with no experiment is FAIL; an experiment I did not open is `source_unverified` |
| G6 agreement within tolerance | `g6_data`: s4 scoring on the common prediction rows | two chi2 sums disagree (`ranking.py:38-51` vs `observables.py:39-56`); no trials term | the rows, sigmas, chi2, dof, p, `n_trials`, `p_luck`, rows beyond 3 sigma |

A NOT_EVALUABLE caused by a missing engine capability (flux term, numeric volume, singular-space
metric) is never a PASS and never a FAIL of the physics. It is a work item.

## 4. The search loop
Candidates come from three places, each recorded as `origin`: the ideas ledger (P7 rows, M-history s7
lists the re-runs worth doing), the mechanism catalogue M1 to M10 (M-mechanisms), and untried
combinations of the spec axes (the sweep enumerates bulk x internal x gauge source x spinor, pruned).

A round (all in `search.py`; round files in `docs/plan/programme/search/rounds/R<nn>/`):
1. Pre-register. Write `prereg.yaml` (fields as M-scoring s8): candidates with spec ids and hashes,
gates with check ids, rows with `sigma_theory` and citation, tolerance, experiments per candidate,
stop rule, `n_candidates`, `n_prior_tried`. Commit it. Its sha256 goes in the ledger and the decision
log (`decisions/log.py:3-12`). A score against another hash raises (as `assessment/config.py:149-152`).
The commit sha must be an ancestor of the scoring run. Amending is a new file and a new round.
2. Screen. Run G1 to G4 on every candidate, in process, as pure functions (no build). Output: one
`ledger.jsonl` line per (candidate, gate): status, measured, detail, wall time.
3. Build. Only candidates that reach G3 or beyond. A PM-family candidate gets a path build
(P9, one directory per path). A spec outside the PM family has no build; its rows come from the
spec or are NOT_EVALUABLE (see s7).
4. Score. G5 then G6 on the survivors. Chi2 is never used to choose before G5 (M-scoring: chi2 is
last, `rank.py:1-10`).
5. Record. For and against per candidate, in the ledger and the report. Status stays: a FALSIFIED or
WITHDRAWN candidate is listed with its reason (M-history keeps: three shadows, `(8,6,6,6)`, minimal
action against Cassini, sin2 theta_W 0.2319, C3^F^F, TCS #187).
6. Rank by gate reached, then failing checks, then data (the D-019 order, `assessment/score.py:11-15`).

Tolerance (planner default, the owner may change it before the commit of a round, never after).
Row sigma = experimental error and declared theory error in quadrature. Undeclared theory error is 0,
not a buffer. A row agrees within 2 sigma. A path agrees when no predicted row is beyond 3 sigma and
the chi2 over predicted rows has `p >= 0.01`. Calibrated, fitted and ansatz rows are inputs and never
count. One id per observable (`observables.py:53`). The default lives in `modelspace/tolerance.py`
and is loaded from the pre-registered file; `V/tolerance_config.json` is not used (version 24.1,
referenced by nothing).

Dof is the number of common predicted rows minus the parameters fitted on them. Count of paths tried:
`n_trials = n_prior_tried + n_candidates`, with screened-out and dropped candidates included.
Correction. A goodness-of-fit upper-tail p is high for a good fit, so the look-elsewhere quantity is
`p_luck = 1 - (1 - p_low)^n_trials`, where `p_low` is the lower-tail chance of a chi2 as small as the
one observed. Every claim prints `n_trials`, the raw p and `p_luck`. Whether `p_luck` is a gate or only
printed is a question for the owner (assumption: printed in round 1). Correlated rows (mixing angles
from one seed) need a covariance or a declared reduction; not designed here, and the report says so.

Stop rule. Success: a path passes G1 to G6 with the listed numbers; it goes to the owner as a
candidate for the path in force, with `n_trials` and `p_luck`; nothing is adopted by the search.
No fit: two rounds in a row add no new mechanism family and no candidate gets past a gate that an
earlier candidate reached (the programme's rule). Families are M1 to M10 plus bulk-class variants.
Round 1 opens M1, M2, M9, M8 (partly); a new family in each of rounds 2 and 3 is likely (M5, M4, M7;
M3, M6, M10 as no-go records), so the earliest "no fit" is after round 5 (E from the catalogue).

Report when nothing fits (`report.py`, a fixed template, generated from the ledger): the gate where
each family stops, with the check id and the measured detail; the binding no-go per family
(Witten 1983, Weinberg-Witten, Coleman-Mandula, Distler-Garibaldi, Maldacena-Nunez, all
`source_unverified`); the count of NOT_EVALUABLE per gate (engine gaps); `n_trials`; what would have to
be added that is not geometry (a typed gauge group, a typed generation count, an input potential); and
a reflection paragraph written by the planner, not generated. Nothing is tuned to pass. A no-go stays
a no-go. P11 carries the report.

## 5. Speed
Measured, always: wall time per gate per candidate (`timing.py`, written into the ledger line), and
per step and per path from P9 W7 for builds. Resource use per worker (memory, disk): `not checked`
today; the driver records peak RSS from the OS and output bytes per path. The reference numbers: a
full PM build `--fast` 400 to 830 s (M-speed s1); a path build 181 s local median, 354 to 416 s CI
(P9, via M-speed); about 43 MB per run, so 300 paths is about 13 GB (E), on D:, survivors only.

Budgets (programme): a round over 30 minutes, or one simulation over 5 minutes, is a finding and
gets work. The driver checks the ledger totals after each round and writes the finding.

Order of work, as the programme says:
1. Screen. Spec-level G1 to G4 take no build and write no `AutoGenerated` file, so they are free of
the shared-state refusal. E: 1 to 10 s per spec. The screen is measured in round 1 before it is trusted.
2. Cache. A new cache key for specs: sha256(spec id, check ids, engine fingerprint of `modelspace/`
and `actions/` over `*.py`, data snapshot id). The data snapshot is in the key, which fixes the
stale-hit hole of the PM cache (it fingerprints `*.py` only until P9 W9, M-speed s4). The PM cache
(`runner/cache.py`) is not edited (L1 owns `testground/**`).
3. Processes. `ProcessPoolExecutor` over specs; spec screens are pure, so no W8 is needed. PM path
builds wait for P9 W8 (49 files, `shared_state=False`, M-speed s6). Threads only where a step releases
the GIL; none was found (0 numpy hits in the slow files; no `allow_threads` in `rust/`; M-speed s5).
4. The slow simulation. Profile first (not done; the half-hour simulation of the owner's example is
not identified in the maps). Then the choice: numeric form for the Schwarzschild check above D = 13
(symbolic cost note `established_gravity.py:28`, a comment, not measured), or a reduced check.

Test that parallel equals serial (`tests/modelspace/test_parallel_equals_serial.py`): run the 8
round-1 specs plus 4 controls serial and with 4 workers; sort by spec id and gate; the JSON of
status, measured and detail must be byte-equal (wall times excluded). A control: a check that reads
a global counter makes the test fail. 
## 6. Work packages
Each is one lane. "Files" are created unless marked `edit`. None is in a lane's list (M-coverage
s3, s5); `actions/**` is free because P4a is closed (open claims there: not checked). `T/` =
`tests/`, `M/` = `S/modelspace/`.

| WP | Content | Files | Acceptance test that can fail | Needs |
|---|---|---|---|---|
| 1 | Spec types, canonical JSON, id, validation | `M/__init__.py`, `M/spec.py`, `M/canonical.py`, `T/modelspace/test_spec.py` | shadow sum mismatch raises `SpecError`; internal dim mismatch raises; id stable under key order and changes with one term | none |
| 2 | Class table, data-driven zero modes | `M/internal.py`, `S/actions/zero_modes.py` (edit), `T/actions/test_zero_modes_table.py` | old flat, G2, SU2 results equal the recorded current values; G2 with n = 6 raises; a CY3 row gives the table's parallel spinors | 1 |
| 3 | Options, `spec_from_selection`, PM mapping | `M/options.py`, `M/from_selection.py`, `T/modelspace/test_from_selection.py` | `26_2` with a G2-only internal is pruned `internal_dim_mismatch`; PM adopted gives (b2, b3) of `b3_path.seed_values` | 1, 2 |
| 4 | Contract, registry, NOT_EVALUABLE, AST scan | `M/contract.py`, `M/registry.py`, `T/modelspace/test_contract.py` | a check with literal 26 fails the scan; an impure check fails; a one-path check on another spec is NOT_EVALUABLE, not FAIL | 1 |
| 5 | Chain builder: spec to `Action`, `Reduction`, `Ladder`; coefficient map from `volume_symbol` | `M/chain.py`, `T/modelspace/test_chain.py` | PM adopted chain matches `master_ladder_steps` on dims, signatures, term ids; 28D chain passes `check_action`; a wrong volume symbol fails `check_reduction` | 1, 2 |
| 6 | Field-equation terms: potential and form flux | `S/actions/field_equations.py` (edit), `T/actions/test_field_equations_flux.py` | a scalar potential term gives its equation (was refused at `:59`); a Freund-Rubin balance control holds; an unbalanced one fails | none |
| 7 | G1 and G2 checks | `M/checks/g1_action.py`, `M/checks/g2_gravity.py`, `T/modelspace/test_g1_g2.py` | a non-Ricci-flat internal control FAILs G1; the weak-field control with a wrong sign FAILs G2; D = 26 Schwarzschild is NOT_EVALUABLE with the cost reason | 4, 5 |
| 8 | Gauge algebra and G3 | `M/gauge.py`, `M/checks/g3_gauge.py`, `T/modelspace/test_g3.py` | smooth G2 gives U(1)^b2 and FAILs; SU(2)^12 FAILs containment; the CP2 x S2 x S1 isometry algebra is detected by structure, not name; a typed locus list gives `sourced=False` | 2, 4 |
| 9 | G4 chiral content and anomaly | `M/checks/g4_chiral.py`, `T/modelspace/test_g4.py` | G2 smooth has index 0 and FAILs; SM content control passes anomaly; the missing-e_c control fails; generation count from a typed ratio is labelled input | 8 |
| 10 | G5, G6, tolerance, trials | `M/predictions.py`, `M/tolerance.py`, `M/scoring.py`, `T/modelspace/test_scoring.py` | a duplicate observable counts once; a calibrated row never counts; a row at 3.1 sigma fails the path; `p_luck` for `n_trials` = 10 equals the closed form | 4 |
| 11 | Pre-registration and ledger | `M/prereg.py`, `M/ledger.py`, `T/modelspace/test_prereg.py` | scoring with a changed hash raises; a ledger line cannot be rewritten; a commit not an ancestor of the run is refused (ancestor test injected) | 1 |
| 12 | Screen, cache, parallel, timing | `M/screen.py`, `M/cache.py`, `M/parallel.py`, `M/timing.py`, `T/modelspace/test_parallel_equals_serial.py` | s5 test; a cache hit needs equal data snapshot id; a changed data id misses | 4, 7 |
| 13 | Search driver and report | `M/search.py`, `M/report.py`, `T/modelspace/test_search_stop.py` | two synthetic rounds with no new family and no advance give the NO_FIT report listing every stop gate; a round with a G6 pass gives the success text with `n_trials`; all-NOT_EVALUABLE gate is reported as an engine gap | 9, 10, 11, 12 |
| 14 | Round 1 candidates and pre-registration | `M/specs/*.json` (8), `M/candidates_r01.py`, `docs/plan/programme/search/rounds/R01/prereg.yaml`, `T/modelspace/test_r01_candidates.py` | each candidate has an experiment field and an obstruction field; a candidate without one fails; ids equal file hashes | 3 |

WP 6 and WP 1 start at once. WP 7 to WP 9 are three lanes after WP 4 and 5. WP 12 can start after
WP 7 on G1 and G2 alone. No lane edits `V/`, `testground/`, `catalogue/`, `master_ladder*.py` or
`theories/`. Requests to owners (not work packages): L1, register the structural options as forks;
L4, call `g3_gauge` instead of the `GAUGE_SOURCE_CLASS` constant; L7, adapters for the ONE_PATH gates.

## 7. The first search round (R01)
Gate expected = my reading of the maps, not a run. Wall time = E: screen only. All G5 and G6 cells
depend on rows computed from a spec: none exist outside the PM family, so those candidates stop
before G5 unless the row set grows (a work item for round 2).

| Candidate | Spec | Expected stop | Binding obstruction (reference) |
|---|---|---|---|
| `pm_adopted_24_2` (control) | `(24,2) = 2 x (12,1)`, Joyce Y7 seed 43, Weyl | G3 | smooth G2 has no isometry and gives U(1)^12 only; `nonabelian_gauge_source` fails today (`master_ladder_zero.py:70-82`; M-gates) |
| `pm_z2cubed_kept_a1` | same, Z2^3 with 12 A1 loci kept | G3 | scan gives SU(2)^12, adjoint chirals, `has_su3_su2 = False`, non-chiral (check detail quoted by M-gates; scan not rerun) |
| `bulk_28d_26_2` | `(26,2) = 2 x (13,1)`, internal G2 x T^3 (planner choice, assumed) | G3 | passes mod 8 (`g2_forms.py:352-361`); the shadow descent break (14 - 7 = 7) is the recorded cost; same smooth-G2 gauge obstruction, T^3 adds U(1)^3 only |
| `bulk_25_1_one_time` | `(25,1)`, one time, internal G2 x T^14 (planner choice, assumed) | G3 | same gauge obstruction; abandons the two-time reading (`g2_forms.py:365`); the sampling of the internal class is arbitrary, so any pass here is weak |
| `weyl_kinetic_form_rerun` | candidates 1 and 3 with `kinetic_form` hermitian and holomorphic | G1 | Hermitian bilinear exists iff t odd (E11-16, via M-history); separates a code bug from a no-go; expected FAIL for hermitian at t = 2 |
| `minimal_plus_volume_modulus` | `pm_adopted` plus a potential term for the volume modulus | G1, `NOT_EVALUABLE term:V` until WP 6 | the minimal action is FALSIFIED against Cassini (gamma 0.1 vs 2.1e-5, E11-25); a potential must remove that without a typed value; the fifth-force row is the G5 candidate |
| `coset_cp2_s2_s1` | internal homogeneous coset of dim 7, isometry SU(3) x SU(2) x U(1) (Witten 1981, `source_unverified`) | G1 (not Ricci-flat; needs flux, WP 6) | Witten 1983 no chirality (`source_unverified`) binds G4; a smooth G2 Y7 and this coset exclude each other (M-mechanisms F2) |
| `g2_orbifold_a2_a1_loci` | Joyce-type orbifold with A2 and A1 loci from a group action Gamma | G3 or `NOT_EVALUABLE metric:singular` | exists only if some Gamma gives A2 loci (the active one has 12 A1 only; other Gamma: not checked); no metric on a singular space in the engine; chirality needs conical points (Acharya-Witten, `source_unverified`) |
Recorded as NOGO, not scored: `graviweak_e8` (Coleman-Mandula, Weinberg-Witten, Distler-Garibaldi),
`emergent_berry` (Weinberg-Witten); all `source_unverified`. Kept FALSIFIED and listed: three
shadows `(24,3)`, `(8,6,6,6)`, TCS #187. Deferred to round 2: M5 and M4 integer counts, M7 spectral,
M3 lattice sector, three and four shadows with another internal (M-history s7 item 4).
Wall time of R01 (E): screen 8 specs at 1 to 10 s each is at most 80 s serial, under 30 s on 4
processes. No full build is needed for a candidate that stops at G3 or before; `pm_adopted` already has
build rows (181 s local or 400 s, M-speed s7). Round total, with pre-registration and report, under
10 minutes of machine time; the work is the code, not the run. Expected result of R01: no candidate passes G3, so the
round advances nothing and round 2 opens new families. This is a forecast, not a finding.

## 8. Risks, and what I would not do
Risks.
- Two truths: spec and PM forks diverge. Mitigation: the consistency test of s1, and a rule that the
  spec for the PM family is read from the forks, never typed.
- Everything returns NOT_EVALUABLE and nothing is learned. Mitigation: the per-gate count in the
  report; WP 6, WP 7 and WP 8 are first because they remove the commonest reasons.
- The class table and the coset and orbifold rows rest on memory of the literature (`source_unverified`).
  A wrong row gives a wrong stop. Mitigation: each row carries its reference status and a control.
- G3 passing on a typed locus list. Mitigation: `sourced=False` is not a pass, and the report says so.
- Symbolic cost at D = 26 and 28 (Schwarzschild cap 13). The weak-field cost at D = 28: not checked.
- Multiplicity: `n_trials` is only as honest as the list of dropped candidates. A candidate dropped
  before pre-registration is invisible; the rule is that the ledger records every spec screened.

I would not:
- convert the 17 ONE_PATH check modules, or edit `V/`, `testground/`, `catalogue/` or the ladder;
- make the PM forks read the spec in this programme;
- tune a tolerance, a row list or a candidate after the first score, or fit a parameter to pass;
- adopt a path by search; success is put to the owner;
- score chi2 before G5, or let a calibrated, fitted or ansatz row count as agreement;
- use threads for CPU work, or build a parallel layer before the profile of the slow simulation;
- read a wrong-seed or off-class result as a falsification;
- delete a falsified, withdrawn or no-go candidate, or state any literature item as verified.
