# P8 proposal, search-first angle

Proposal, not code. Speculative, unvalidated model: no framework result here. A falsified candidate or withdrawn claim stays
listed as such; a no-go stays a no-go. Angle: the loop, the pre-registration record and the scoring come first; the catalogue
of mechanisms only decides which forks are built, and in what order. Paths are under `src/metaphysica/` unless stated.
`A` = assumption, `NC` = not checked. Sources: `docs/plan/programme/PROGRAMME_2026-11-11.md:97-142` and the nine files in
`design/p8_map/` (`actions.md`, `validation.md`, `coverage.md`, `forks.md`, `speed.md`, `scoring.md`, `gates.md`, `mechanisms.md`,
`history.md`). Literature named is `source_unverified` (no paper opened). Facts cited with file:line were read, not run.

Order of work: record and scoring first, then spec and check contract, gates, loop, screen, parallel, then mechanisms. The
existing code ranks paths (`testground/rank.py:47`) but has no wired tolerance (`validation.md` finding 6), no trials correction
(`scoring.md` section 4), and a pre-registration tool without tolerance or stop rule (`assessment/config.py:1-8`).
All new code is in `src/metaphysica/modelspace/` and `tests/modelspace/`, which no open lane owns (`coverage.md` section 5).
Owned files (L1 `core/**`, `testground/**`; L7 `PM/validation/**`; L4 `PM/gauge/**`, `theories/**`) are read or wrapped, never edited.

## 1. Model spec

What it holds (a frozen dataclass `ModelSpec`, plain data, no theory import, like `actions/model.py:1-8`):
- `id`, `family`, `status` (live, falsified, withdrawn, no_go; `actions.md` section 4 shows no status
  field exists), `origin` (ledger row id, mechanism id M1..M10, new combination).
- `action`: an `actions.model.Action` (dim, signature, fields, terms; `actions/model.py:97-103`). Reused
  as is: `Action` needs no change for another D (`actions.md` finding 1).
- `split`: parent (s, t); a list of shadows, each (s, t); map of times to shadows; shadow count.
  Today only `signature_change: bool` exists (`actions/reduction.py:36`).
- `internal`: dim, holonomy or structure group as data, parallel spinors by chirality, Ricci-flat flag,
  singular loci (type, count), Betti set, Euler number, Hodge numbers, torsion, flux quanta, moduli rule.
  Replaces the three-case string tag in `actions/zero_modes.py:29-31,70-76,133-135`.
- `gauge_source`: class (bulk_ym, isometry, singular_locus, brane, none), group as a root datum or
  algebra data, rank, representation content per generation, coupling map. Replaces
  `GAUGE_SOURCE_CLASS = None` (`PM/gauge/master_ladder_zero.py:21`).
- `chirality_source`: singular points, flux with bundle, branes, none (needed because of Witten 1983,
  `mechanisms.md` finding 4).
- `targets`: predicted rows (observable group, how computed from the spec), experiment, kill condition (G5 data).
- `declared_costs`: open obstructions printed with every result (D_crit withdrawn, no Bars ghost freedom, 24 - 2 = 6 mod 8;
  `history.md` section 1, `mechanisms.md` finding 6).

Where it lives: `modelspace/spec.py` (dataclasses, validation, hash), `specs/*.py` (one data-only factory per candidate),
`spec_io.py` (JSON). `specs/pm_in_force.py` builds the spec of the path in force from `PM/gauge/master_ladder.py:116-121,166-172`
and `core/active_path.py:49`; it is the control: `build_ladder` and the spec must agree (WP2 test).

How a selection of fork options yields a spec: a pure function `spec_from_selection` in `modelspace/from_selection.py`
maps each option of the existing forks (`bulk_signature`, `action_bulk_spinor`, `action_bulk_sectors`, `g2_construction`,
`b3_seed`; `forks.md`) to a delta on a base spec and refuses an unknown option. No fork changes a dimension today, so in R01
candidates are spec factories; a fork is built only after its spec runs the checks (a fork touches 4 to 6 files and two pinned
test counts, `forks.md`). It needs a STRUCTURAL `kind` (declared kinds are physics or policy): an ask to L1 (section 6).

Dimension up or down, and a change of application: both are edits of the spec, never of check code.
- Dimension: `spec.derive(bulk=(s, t), split=..., internal=...)` returns a new spec with a new id;
  `ModelSpec.validate` enforces sum(signature) = dim, parent minus internal = child dim, time counts add
  up (the rules of `actions/reduction.py:63-96`). The chain 26 -> 13 -> 6 -> 4 is built by
  `modelspace/chain.py` from the split and the internal dims, with the coefficient map generated from
  M_c^(Dc-2) = M^(D-2) Vol (`actions/established_matter.py:110`), not typed (`actions.md` section 3).
  Warped or fibred internals are `NC` (`actions.md` gap 6); they are `NOT_EVALUABLE`, not guessed.
- Application: a spec carries `application`: `physics_4d` (the default), or `toy`, or a control name.
  Only the target rows and the data snapshot change with it, not the checks. The toy theory
  (`theories/toy/`, 860 lines in 8 modules; its dimensions `NC`) is wrapped as `application="toy"`.

## 2. Generic checks

Contract (from `validation.md` "Smallest contract"). A generic check is a pure function
`check(spec, tol) -> CheckResult` where `CheckResult` extends `actions.model.Check`
(`actions/model.py:51-59`) with `status` in PASS, FAIL, NOT_EVALUABLE and `spec_id`. Rules, each tested:
1. No integer 24, 26, 13, 12, 43, 144, 288 and no `(24, 2)` in the body. A test scans the AST of every
   file in `modelspace/checks/` (the method of `validation.md` "Method").
2. NOT_EVALUABLE, never PASS or FAIL, when the spec lacks a field, when the check is defined for one
   internal class only (it names the class), or when an input is an open or typed value. Existing
   precedent: `actions/field_equations.py:185` (open term), `core/identity_ledger.py:318-319`,
   `config/path_valued.py:24` (`NotEvaluable`), `core/canonical_values.py:139-146`. One shared
   exception, `modelspace.NotEvaluable`, subclasses the first.
3. `can_fail` is computed: each check ships a control spec on which it FAILS (it is hand-set today, `actions.md` section 1).
4. No registry write, no subprocess, no global read. This excludes the pattern of
4. No registry write, no subprocess, no global read; this excludes the pattern of `core/seed_blindness.py:99-110`
   (`validation.md` finding 8) and is what lets paths run in parallel. The gate files answer FAILED on a wrong seed
   (`PM/validation/certificate_gates/core.py:45`); a generic check must not.
A one-path check reports NOT_EVALUABLE elsewhere through one decorator `@applies_to(predicate, why)` in
`modelspace/contract.py`; the predicate reads the spec (for example `internal.holonomy == "G2"`). An unevaluable gate result is
"not reached", never a pass, never a refutation.

Converted first (those that decide G1 to G6; `validation.md` "ten that matter"): `actions/field_equations.vacuum_checks` (G1),
`check_reduction` (G1, G2), the weak-field and wave checks of `established_gravity.py` (G2), `chiral_index` generalised to data
(G4), new `gauge_algebra_from_spec` (G3), a new anomaly sum over the spec's own zero-mode content (G4), `check_spinor_bilinears`
(`actions/spinor_bilinears.py:167`, not wired into the ladder, `actions.md` finding 7), the G5 check and the G6 scorer. The 17
ONE_PATH modules (`validation.md` census) are not converted: they stay one-path, labelled so, return NOT_EVALUABLE off the path
in force, and belong to L7.

The test `tests/modelspace/test_generic_checks.py`, parametrised over every registered check and three specs: the path in
force (26 chain), a spec of another dimension (the 28D (26,2) candidate, and the 4D spec of `actions/controls/four_d.py`), and
the toy theory spec. Each (check, spec) gives PASS, FAIL or NOT_EVALUABLE with a detail, never an exception. Each check's control
spec FAILS it (rule 3). A mutation test changes `spec.internal.dim` by one in a copy: the result must change or become
NOT_EVALUABLE; a check that still passes reads something typed, and fails the test. A check not in the registry fails the test.

## 3. Gates G1 to G6 as code

One module per gate in `modelspace/gates/`, each exposing `decide(spec, tol) -> GateResult`
(`status`, `check_ids`, `record`). A gate is reached only if the earlier gates PASS. What a failure
records, always: spec id, gate, check id, `measured`, the pass rule, the detail string, the engine
fingerprint, and `declared_costs`. It is written to the round's `results/<spec_id>.json`. Nothing is
removed from the record later; a later claim cannot overwrite it.

| Gate | Decided by | State | A failure records |
|---|---|---|---|
| G1 action written, field equations hold on the vacuum | `vacuum_checks` (`actions/field_equations.py:180`) plus `field_equations` for each term; ladder step to call them | exists, but only tests call it (`gates.md` G1); it refuses mass, potential, flux and gauge terms (`field_equations.py:59`). To write: vacuum object in the spec with a computed Ricci-flat certificate; extension for form and potential terms (`WP4`). | the term refused, or the vacuum residual |
| G2 4D gravity: massless graviton, Newton's constant from the volume | weak-field and wave checks (`established_gravity.py:161-209`), `check_reduction` Planck relation | form checks exist and reproduced on A13, A6, A4 (`gates.md` G2). To write: lowest graviton mode zero with a gap to the tower; G_N as a number from the internal volume (volumes are free symbols today). | which of massless, G_N, tower gap failed |
| G3 forces from geometry, SU(3) x SU(2) x U(1), sourced by the action | to write: `gauge_algebra_from_spec`, then a structural test that the algebra contains su(3)+su(2)+u(1) | `nonabelian_gauge_source` (`PM/gauge/master_ladder_zero.py:70`) exists, FAILS today, and is decided by a `None` constant and a string match (`gates.md` G3). It stays as the path-in-force check and is wrapped, not edited. | algebra found, rank, the missing factor, and whether the source is typed in |
| G4 chiral fermions, three generations, anomaly-free | to write: family index of the spec's own internal space and bundle; anomaly sums over the spec's zero-mode content | `chiral_index` (`zero_modes.py:140`) gives 0 for G2; `anomaly_sums` (`established_gauge.py:89`) tests typed `SM_GENERATION`, so it cannot fail for a candidate (`validation.md` finding 5). | index value, generation count and how it was obtained (computed or ratio of typed numbers) |
| G5 a prediction an experiment can rule out | to write: check that every `spec.targets` row is computed from the spec, not input, calibrated, fitted or ansatz, and names an experiment and a kill condition | `FalsificationOracle` (`PM/validation/falsification_oracle.py:60`) is six hand-coded limit checks on the path in force (`scoring.md` section 6); used as a reference, not converted (L7). | rows rejected and why; experiment named `source_unverified` if not opened |
| G6 agreement with data within tolerance | to write: `modelspace/scoring.py` (section 4) over the pre-registered rows | no tolerance is wired; two chi2 sums disagree (`scoring.md` section 1) | rows beyond 2 and 3 sigma, chi2, p, corrected p, `n_trials` |

A gate that is `NOT_EVALUABLE` stops the spec there as "unevaluable at G<n>" with the reason: a finding about code, not
a refutation. A family unevaluable at the same gate in every spec means code is missing. Today on the path in force (not rerun
by me): G1 is not called by the ladder, G2 form checks reproduce, G3 fails, G4 and G5 are labels; a rerun is the R01 baseline.

## 4. The search loop

Round `R<nn>`, directory `docs/plan/programme/search/R<nn>/` (records, small) and results on D: (large).
All steps are code in `modelspace/loop.py`; each writes a file; the next step reads it.

1. Candidates. Three sources: (a) the ideas ledger rows (`docs/plan/programme/ideas/`, row ids as in
   `history.md`; the P7 ledger `IDEAS_LEDGER.md` was `NC`), (b) the mechanism catalogue M1..M10
   (`mechanisms.md`), (c) combinations not yet tried: the loop crosses each mechanism with each
   bulk, split and internal class that `ModelSpec.validate` accepts, and drops the ones whose
   `(mechanism, bulk, internal)` hash was tried before (a ledger file `search/tried.json`).
   Each candidate is a spec factory plus an origin. Retired claims are candidates only through the
   readmission rule: definition, coefficient source and a failing check (`history.md` finding on MAS:48).
2. Pre-registration record. File `search/R<nn>/prereg.yaml`, schema `p8_round_prereg/1`, fields as in
   `scoring.md` section 8: candidates with spec hash, `n_candidates`, `n_prior_tried`, `n_trials`
   (sum), gates with check ids and pass rules, rows with observable group, `sigma_exp_source`,
   `sigma_theory` and its citation, `common_rows_rule`, `inputs_policy`, `tolerance`, `experiments` for
   G5, `stop_rule`, `report_must_include`, `engine_fingerprint`, `data_snapshot` sha256. Its sha256 is
   written by `modelspace/prereg.py` on the hashing of `testground/assessment/config.py:149-152` and the decision log
   (`decisions/log.py:3-12`). The loop refuses to score unless (a) the file is committed (git sha compared with the file hash), (b) the
   commit time precedes the first result file, (c) the engine fingerprint equals the recorded one. A different hash voids the round.
   An amendment is a new file and a new round. This closes the gap that tolerance, rows, candidate count and stop rule are not
   covered today (`scoring.md` section 5).
3. Screen. In memory, per spec, no `AutoGenerated` write: spec validation, then the cheap G1 to G4 checks (Betti and index counts,
   algebra from a locus list, dimension and spinor arithmetic, Planck relation form). PM declares no SCREEN signal (`speed.md`
   section 3), so this is `modelspace/screen.py`, not the L1 signal screen `testground/runner/screen.py`.
4. Build. A full build only for a spec that passes the screen through G4 (A: few). It is the existing per-path build (`build.py`,
   P9; 181 s local median, `speed.md` section 1). A spec of another dimension cannot use the PM build (26 is typed in many places,
   `coverage.md` section 2); for it the build is the gate chain plus the G5 and G6 scorers on its own targets. Whether such a spec
   has any rows to score is the first thing R01 finds out.
5. Scoring (G5, G6), over the rows frozen in the pre-registration:
   - One row id per observable group (the group primary of `PM/validation/observables.py:53`), so
     `alpha_inv` is scored once (`PROGRAMME:146-148`).
   - A row counts as a prediction only if the spec computes it. CALIBRATED, FITTED, ANSATZ, CIRCULAR,
     INPUT, IDENTITY, UNIT_CHECK rows are inputs and are listed, never agreement
     (statuses of `observables.py:39-52`). The prediction filter is keyed on the ledger class with
     CHAIN resolved per path (`scoring.md` section 7); the existing filters disagree
     (`ranking.py:38-51` against `observables.py:39-56`), so the scorer owns one filter and a test
     pins it against both.
   - sigma_total = sqrt(sigma_exp^2 + sigma_theory^2). `sigma_theory` is declared and cited in the
     pre-registration; undeclared means 0, never a buffer (`scoring.md` section 7).
   - Tolerance default (the planner's; the owner may change it before the commit, never after):
     row agrees at 2 sigma; path agrees if no predicted row is beyond 3 sigma and chi2 over the
     predicted rows has p >= 0.01, with dof = N common rows minus parameters fitted on them.
     Correlated rows (mixing angles from one seed) need a covariance or a declared reduction; without
     one, the scorer marks the group as one row. A full covariance model is `NC` and not designed.
   - Count of paths tried and corrected p: `n_trials` = prior tried plus this round's candidates,
     dropped branches included. Corrected p = 1 - (1 - p)^n_trials (Sidak); Bonferroni is also
     written. Every claim line prints `n_trials`, p and corrected p together. Today only counts exist
     (`rank.py:142`, `tiebreak.py:69-72`); nothing corrects (`scoring.md` section 4). A test: the same
     p with `n_trials` 1 and 50 gives different verdicts at p >= 0.01 where it should.
6. Record per candidate: `for_and_against.md`, written by `modelspace/report.py` from the gate records:
   what passed, where it stopped, the binding no-go (from a no-go table `modelspace/nogo.py`: Witten
   1983, Weinberg-Witten, Coleman-Mandula, Distler-Garibaldi, Maldacena-Nunez, Nahm; all
   `source_unverified`), costs declared, status (live, falsified, withdrawn, no_go).
7. Ranking: deepest gate reached, then consistency, then corrected p; chi2 last (`rank.py:47`, D-019, `scoring.md` section 1).
   What moved against the previous round is a finding.

Stop rule (the programme's, `PROGRAMME:137-141`). Success: a path passes G1 to G6; it is put to the owner
as a candidate for the path in force, with `n_trials` and corrected p. It does not replace the path
in force by itself. No fit: two rounds in a row add no new family of mechanism and no spec gets a gate
deeper than before. Then that is the result. The loop writes `search/NO_FIT_REPORT.md` and P11 carries it.

Report when nothing fits (from records): the gate where each family stops, as a table; the binding no-go for each;
unevaluable stops (missing code) apart from physical failures; `n_trials`; what would have to be added that is not geometry
(typed gauge group, generation count, chirality source) and how many rows become inputs; withdrawn and falsified candidates
still listed; no candidate was tuned. The reflection is the owner's to read; I would not pre-write its conclusion.

## 5. Speed

What is measured: every build and screen writes wall time per step and per spec (`modelspace/timing.py`;
for builds P9 W7 already plans per-step timing, `coverage.md` section 4). Measured so far, from
`speed.md` section 1: a `--fast` build is 400.9 to 829.8 s over four logs; ten steps are 40 % of it
(329 of 830 s); per-path local median 181 s, CI 354 to 416 s. Not measured: screen cost, survivor rate,
memory and disk per worker. Disk is about 43 MB per full run (P9), so keep survivors only, on D:.

Budgets (the programme's): a round over 30 minutes or one simulation over 5 minutes is a finding and gets work, in this order:
1. Screen first (WP6), estimate A: 1 to 10 s per spec. It removes builds (181 s each) before any parallel work.
2. Cache. The run cache key is (theory, digest, `*.py` fingerprint) (`testground/runner/cache.py:76-99`); it resumes an interrupted
   sweep and gives nothing for new paths (`speed.md` section 4). The screen gets its own key (spec hash, fingerprint over `actions/`
   and `modelspace/`, covering `*.py`, `*.json`, `*.yaml`, `*.csv`) in `modelspace/screen_cache.py`.
3. Processes. `--jobs` is refused for PM (output junction, 30 files that ignore `METAPHYSICA_OUT`; `speed.md` section 2; P9 W8).
   The screen is a pure function of the spec (rule 4), so `modelspace/parallel.py` runs it in a `ProcessPoolExecutor` of up to 12
   workers now; PM builds wait for W8c. Threads only where work releases the GIL: the Rust core has no `allow_threads`
   (`speed.md` section 5) and the slow steps look pure Python (A, file shape, no profile), so processes.
4. The slow simulation. Profile first (cProfile, per step, on D:). Suspects: `master_ladder` (67.7 s, sympy), the free-variable
   ledger (51.9 s), the racetrack enumeration (45.2 s). Fix by caching sympy derivations per term set and splitting independent
   solves across processes, only for a step over 5 minutes in a profile.

Round wall time (A): `N*s/w + f*N*b/w`. N = 300, s = 10 s, f = 0.2, b = 181 s, w = 12 gives 250 s + 905 s, about 19 min. Serial
without a screen: 300 x 181 s = 15.1 h (`speed.md` section 7). Every term but b is an assumption until WP6 measures it.

Test that parallel equals serial: `tests/modelspace/test_parallel_equals_serial.py` runs the screen on 12 fixed specs with 1
worker and with 4 and compares the result records (canonical JSON, timing fields removed) byte for byte. A control, a deliberately
order-dependent function (shared counter), goes through the same harness and the test must fail on it. P9's T10 covers builds.

## 6. Work packages

Each is one lane. "Owns" lists new files only; no file appears twice; none is in a lane's list of
`coverage.md` section 3. Tests live in `tests/modelspace/`. Common rule: run only the tests the lane
touches (the full suite is the planner's, `PROGRAMME:157-159`). Scratch in `D:\ClaudeScratch\metaphysica`.

| WP | What | Owns (new) | Acceptance test (can fail) | Depends on |
|---|---|---|---|---|
| WP1 | Pre-registration record and loader; hash; the three refusal rules; decision-log entry | `modelspace/prereg.py`, `modelspace/prereg_schema.py`, `tests/modelspace/test_prereg.py` | Scoring is refused if the file hash differs, if the commit is missing, or if the fingerprint differs: three tests, each fails if the rule is removed | none |
| WP2 | `ModelSpec`, validation, JSON, `pm_in_force` spec, `spec_from_selection` | `modelspace/spec.py`, `spec_io.py`, `from_selection.py`, `specs/pm_in_force.py`, `chain.py`, tests | The generated chain equals `build_ladder` dims, signatures and Betti (26, 13, 6, 4); a spec with sum(signature) != dim is refused; an unknown option is refused | none |
| WP3 | Check contract, `NotEvaluable`, decorator, registry, AST scan, the cross-spec test | `modelspace/contract.py`, `checks/__init__.py`, `tests/modelspace/test_generic_checks.py` | Section 2 test: three specs of two dimensions plus the toy; the mutation test fails on a check that reads a typed number | WP2 |
| WP4 | Wrap and generalise G1 and G2: vacuum object, form-term extension of field equations (new file, not editing `actions/field_equations.py`), graviton mode and G_N from volume | `modelspace/checks/vacuum.py`, `checks/gravity.py`, `checks/fieldeq_forms.py`, tests | A Ricci-flat control passes; a curved control fails; a spec with a flux term is evaluated (not refused) on the Freund-Rubin control; G_N = 1/(2 pi L) equals `actions/controls/kaluza_klein.py:123` on the circle | WP3 |
| WP5 | G3 and G4 checks: `gauge_algebra_from_spec`, structural su(3)+su(2)+u(1) containment, family index and anomaly sums over spec content, holonomy as data | `modelspace/checks/gauge.py`, `checks/chirality.py`, `checks/holonomy.py`, tests | Control: an SU(5)-like spec contains the SM algebra and a typed-in source is flagged `typed`; the PM spec FAILS G3 with the same verdict as `nonabelian_gauge_source`; K3 gives index 2 as `zero_modes.py:131-156`; removing e^c from the content fails anomaly | WP3 |
| WP6 | Screen (in memory), screen cache, timing, `parallel.py` | `modelspace/screen.py`, `screen_cache.py`, `timing.py`, `parallel.py`, `tests/modelspace/test_parallel_equals_serial.py`, `test_screen.py` | Parallel equals serial (section 5), with the failing control; a screen writes no file under `AutoGenerated` (directory listing before and after) | WP3 (any check), WP4 and WP5 for full coverage |
| WP7 | Scoring: prediction filter, one row per group, sigma total, tolerance, dof, covariance reduction, Sidak and Bonferroni, `n_trials` | `modelspace/scoring.py`, `modelspace/rows.py`, `modelspace/nogo.py`, tests | `alpha_inv` scored once; a CALIBRATED row never counts as agreement; same p passes at `n_trials`=1 and fails at 50; filter agrees with `observables.py` on a fixed 20-row table or the difference is listed | WP1 |
| WP8 | G5 experiments table and check; G6 gate; gate chain `decide` and the per-gate records | `modelspace/gates/*.py`, `modelspace/experiments.py`, tests | A row computed from an input is rejected at G5; a spec with no named experiment stops at G5; stop at the first unreached gate | WP3, WP7 |
| WP9 | Loop driver, `tried.json` ledger, candidate crossing, for-and-against and `NO_FIT_REPORT` writers, stop rule | `modelspace/loop.py`, `candidates.py`, `report.py`, `search/` templates, tests | Two synthetic rounds with no new family and no deeper gate produce `NO_FIT_REPORT`; one synthetic spec that passes a stubbed G1 to G6 produces the success note; a re-tried hash is skipped | WP1, WP6, WP7, WP8 |
| WP10 | Mechanism spec factories M1, M2, M9, M5 counting, M8, M3 test, no-go records for M6, M7, M10 | `modelspace/specs/m*.py`, `tests/modelspace/test_specs_mechanisms.py` | Each factory validates; each carries its declared costs and no-go ids; M1 coset excludes smooth G2 (test on the holonomy data) | WP2, WP5 |
| WP11 | First-round candidates (section 7) and its pre-registration file | `modelspace/specs/r01_*.py`, `search/R01/prereg.yaml` | The file validates against the schema and the loop refuses to start it uncommitted | WP1, WP9, WP10 |

Asks to other lanes: (a) L1: a `STRUCTURAL` kind on `Fork` (`testground/switches/model.py:182`) and a new
catalogue file for the first structural forks (`coverage.md` section 5). (b) L4 and L2: read `D_TOTAL = 26`
(`PM/field_dynamics/thermal_time.py:291`) and the registry dims (`core/FormulasRegistry.py:1228,1242,1244`,
`config/constants.py:43`) from the spec, if a candidate is to run the PM pipeline. (c) P9 W8, for parallel builds. (d) L7, for any
certificate gate conversion. Lane order: WP1 and WP2; then WP3 and WP7; then WP4, WP5, WP8; then WP6, WP9, WP10; then WP11.
At most three lanes at a time.

## 7. The first search round, R01

The mechanism catalogue decides which have a spec factory first (`mechanisms.md` "First ordering", judgement, not measured).
Every expected gate and wall time is an assumption (A): screen 1 to 10 s; a build is 181 s only for a PM-family spec.

| Id | Candidate (origin) | Expected deepest gate | Binding obstruction | Wall time (A) |
|---|---|---|---|---|
| C00 | Path in force: 26D (24,2), two 13D shadows, Joyce (12,43) (`history.md` sections 1, 4) | G2 reached; stops at G3 (measured: `nonabelian_gauge_source` fails, `gates.md` G3) | Smooth G2 has no isometries, no chirality (Witten 1983, `source_unverified`); Z2^3 gives SU(2)^12, non-chiral; 24 - 2 = 6 mod 8 open | screen 10 s; baseline only, no build |
| C01 | 28D (26,2) with 14D shadows (E10-11; fork `bulk_signature` 26_2, never run end to end, `history.md` section 7.1) | G1; G2 unevaluable if the 14 - 7 descent has no internal class | "14D shadows need a 7 -> 4 reduction that does not exist" (cdc47b5); breaks 26 = b3 + 2 | 10 s |
| C02 | 26D (25,1), one time (E10-12; fork 25_1) | G2; stops at G3 | abandons the two-time reading; shadow split of (25,1) not defined (NC); gauge source still open | 10 s |
| C03 | Even-t Weyl action across bulk signatures (E11-16, E11-17, history item 2) | G1 (separates a computed no-go from a bug) | Hermitian bilinear exists iff t odd (`history.md` section 3); a result, not a pass | 5 s |
| C04 | Z2^3 orbifold with conical points (M2 and M9; `master_ladder_zero.py:60-82`) | G3 possible; G4 needs conical points | each conical point count is typed by hand; Z2^3 as measured is non-chiral | 10 s; build only if G4 passes |
| C05 | Coset internal (M1, with a named coset) | G3 possible; G4 no | Witten 1983 no chirality; excludes smooth G2 | 10 s |
| C06 | Brane-stack counting (M5), intersection numbers as integers | G4 on counts; fails G3 as "not typed in" if the group is input | tadpole cancellation; sources are inputs | 5 s |
| C07 | Flux term with Freund-Rubin type balance (M8) | G1 and G2 once WP4 lands; else unevaluable | Maldacena-Nunez no-go on 4D de Sitter or Minkowski (`source_unverified`); 4D needs uplift | 10 s |
| C08 | Minimal action plus a volume-modulus potential (history item 7) | G1; G6 expected to fail | the minimal action alone is FALSIFIED (gamma 0.1 against Cassini 2.1e-5, E11-25); a potential is the smallest addition, and is a new parameter | 10 s |
| C09 | Even self-dual lattice sector test (M3), `niemeier_e8x3` | G3 by input only, so not passed as "sourced" | 6 mod 8 obstruction recorded as the result; Distler-Garibaldi (E8, three generations) | 5 s |

Not scored, kept as no-go records: M6 (graviweak, E8 unification: Coleman-Mandula, Weinberg-Witten),
M10 (emergent connections: Weinberg-Witten), the three-shadow and four-shadow counts, `(8,6,6,6)` clustering,
TCS "#187" (4,24), cross-shadow C3 F A F (`history.md` "Keep as no-go"). Items kept falsified and
listed: minimal action (Cassini), sin2 theta_W 0.2319, Re(T) = 1.833.

R01 total wall time (A): 10 specs x at most 10 s = under 2 minutes serial for the screen; 1 to 3 builds of
PM-family survivors at 181 s = at most 10 minutes serial. Expected: no build, since no candidate is expected
past G3. The honest first result may be a table of "stops at G3" and "unevaluable at G1 or G2 (code missing)".
`n_trials` for R01 is 10 plus the prior count; the prior count is read from the ledger, and the pre-registration
states what it is. Prior paths tried are `NC`: I did not count the 40 ranking rows or the earlier sweeps as trials.

## 8. Risks, and what I would not do

Risks:
1. Unevaluable everywhere: if `field_equations` refuses most candidates' terms, R01 measures missing code, not
   physics. WP4 comes before R01, and the two counts are reported apart.
2. A spec outside the PM family may predict nothing the registry has; it stops at G5 and no row is invented.
3. G3 and G4 become tests of my own algebra code. The history has bug-caused rejections (E11-16, the sign check,
   the vacuous reflection gate; `history.md`). Each check gets a control that must pass and one that must fail.
4. A trials count that is too low hides earlier sweeps. The prior count and its source are recorded; undercount is flagged.
5. Schwarzschild is capped at D = 13 (`established_gravity.py:28`; the 40 s and 20 min figures are a comment, `NC`), so
   D = 26 and 28 are unevaluable there and weak-field and wave checks carry G2.
6. Parallel PM builds before W8 may corrupt the output junction (`speed.md` section 2); only the pure screen runs earlier.
   Disk: 300 builds are about 13 GB on D: (A); keep survivors only.
7. The planner's tolerance matches neither live band set (`scoring.md` section 3); the owner may change it before a commit only.
8. `PM/validation/` had uncommitted edits and a `.tmp` file at session start (`validation.md` gap 3); I read none of it.

What I would not do:
- Edit L1, L2, L4 or L7 files from the search lanes, add forks before the spec runs the checks, or convert the 17
  ONE_PATH validation modules (wrap or label them).
- Score before the pre-registration is committed, amend one in place, or rerun a failed candidate with a changed
  tolerance. A change is a new round with a new hash.
- Count CALIBRATED, FITTED, ANSATZ or typed rows as agreement, let a typed gauge group pass G3, treat NOT_EVALUABLE as a
  pass, or call a candidate refuted because code was missing.
- Optimise a slow simulation before a profile shows the step is over budget, or add options to chase a fit. "Nothing
  fits" is a result and a no-go stays a no-go.
- State a literature claim as checked: M1..M10 and the no-go theorems are `source_unverified` until a paper is opened.

## 9. Measured facts and assumptions

Measured by reading (file:line above): `Action` carries dim and signature and most checks read them; no fork changes a
dimension in a computed value; the PM ladder stops at G3 (`gates.md`, programme); 17 of 39 validation modules type a
dimension or seed; no trials correction or tolerance is wired; PM has no SCREEN signal; `--jobs` over 1 is refused for PM;
no lane owns `modelspace/` or `tests/modelspace/`; `design/P8_MODEL_SEARCH.md` does not exist. I ran only `ls` and `grep`;
no gate, build, test or sweep.
Assumptions: screen cost, survivor rate, linear scaling, memory and disk per worker, the expected gate per candidate, the toy
theory's dimensions and `shared_state`, the cost above D = 13, and the prior trial count.
