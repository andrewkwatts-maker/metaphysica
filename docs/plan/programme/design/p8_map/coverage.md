# P8 map: what the planned lanes cover for the model search

Read only; nothing run. Speculative, unvalidated model: no framework result is stated here. "Not checked"
marks what I did not open. Paths: `P/` = `docs/plan/programme/`, `S/` = `src/metaphysica/`. Sources:
`P/AUDIT_SUMMARY.md` (AS), `P/FIX_BRIEFS.md` (FB), `P/design/P9_PATH_BUILDS.md` (P9D), `P/WAVE_A_ROUND2.md`
(R2), `P/progress/*.md`, programme rows P3 to P9 (`P/PROGRAMME_2026-11-11.md:45-51`, search text `:97-143`).
Sibling map: `p8_map/actions.md` covers the actions package; not repeated here.

## 1. What the search needs (the yardstick)
Programme text `PROGRAMME_2026-11-11.md:97-143`: (a) a model spec as data (dim, signature, split, internal
space, fields, terms); (b) one script on every path, NOT_EVALUABLE where a check does not apply; (c) speed:
screen, cache, processes, then the simulation; (d) gates G1 to G6 and a tolerance written before scoring;
(e) a for-and-against record per candidate. The design file `design/P8_MODEL_SEARCH.md` named at `:45` and
`:143` does not exist in the tree (`ls design/`): not found.

## 2. Measured state of the engine today (facts, with place)
- Spec exists only for actions: `Action(id, dim, signature, fields, terms)` (`S/actions/model.py:97-103`);
  `check_action` takes any dim (`S/actions/dimensions.py:28`). The PM ladder imports it
  (`S/simulations/PM/gauge/master_ladder.py:19-23`). The ladder step `nonabelian_gauge_source` is at
  `master_ladder.py:178`, built in `master_ladder_zero.py:70`. The programme says the path stops there
  (`PROGRAMME:132`); I did not run it.
- Typed dimension literals survive outside actions: `D_TOTAL = 26`, `D_STRING = 10` in
  `S/simulations/PM/field_dynamics/thermal_time.py:291-292` (L4 files) and the same in
  `PM/paper/appendices/appendix_u_gamma_correction.py:102-103` (L8). AS section 5 lists more (26, 27D,
  "SO(24,1)", 8192; `AS:~200`). Seed literals: `B3 24, CHI_EFF 144, B2 4` (AS section 5 table).
- `bulk_signature` is a fork with options 26_2 and 25_1; 26_2 and 25_1 are declared-only (AS:182-200,
  `S/simulations/core/variants/catalogue/g2_forms.py:328`). `action_bulk_sectors` has four options, all
  declared-only (AS table). So no fork changes dimension in a run today.
- Path-valued missing data: `NotEvaluable(LookupError)` (`S/config/path_valued.py:24`); canonical rows
  carry `status NOT_EVALUABLE` (`S/simulations/core/canonical_values.py:139-146`). A toy theory exists
  (`S/theories/toy/{forks,model,pipeline,ranking}.py`); its dimensions and size: not checked.
- Parallelism: `--jobs` default 1 (`S/testground/sweep/commands.py:51`); `check_jobs` refuses jobs > 1 when
  the theory declares `shared_state` (`sweep/execute.py:31-38`); PM sets `shared_state=True`
  (`S/theories/pm/__init__.py:219`). The pool is a `ThreadPoolExecutor` (`runner/pool.py:25,169`). A run
  cache keyed (theory, digest, engine fingerprint) exists (`runner/cache.py:1-12`); `runner/screen.py:1-14`
  screens cheap signals in process. Per P9D, the cache only resumes an interrupted sweep and the
  fingerprint covers `*.py` only until W9 (P9D:111).
- Scoring: `rank.py` orders by (1) consistency, (2) ladder failures, (3) failing gates, (4) chi2 as
  tie-break only (`S/testground/rank.py:1-10`). Audit: 40 ranking rows, rank 1 is a validator-policy flip
  (AS:~198). No multiplicity correction found (not checked in code; programme asks for it, `:123-124`).

## 3. Lane table: what each lane changes for the search, leaves undone, owns
Ownership is from `FB` lane headers; "owned" means P8 must not edit the file but may ask the lane.

| lane (state) | changes that the search needs | leaves undone | owns |
|---|---|---|---|
| L1 path-core (done, review rounds; `progress/path-core.md`) | seed values read from the path in force; `resolve()` raises on unknown fork; `output_effect` flag per option (AS:247); canonical rows with NOT_EVALUABLE; ranking confined; sterility audit | CP-19, 31, 36, 37 size splits (wave D); torsion_gate G53 types 1/24; CANON sum_mnu, M_GUT, MKK still typed (`path-core.md` Next round); `ranking.py:_consistent` swallows exceptions and ERRORED rows; XP-03 and XP-11 (TorsionClass, TCS #187 readers) waits for L2 and L5; R2-21 to R2-29 (symbol-table comments, demon_lock identities as warnings, `_run_scored` swallows errors) | `S/simulations/core/**`, `simulations/base/**`, `S/config/**`, `S/testground/**`, `generators/generate_path_ranking.py`, `generate_canonical_values.py`, `tests/testground/**` (FB:72-75) |
| L7 validation-data (done; review round) | dedup by observable (54 rows); asymmetric error toward prediction (DESI wa only); gates split executed vs declarative; `_require_param` raises on missing key; data entries with source labels; falsified rows kept as own rows | stellar g_agg bound not in a data file (R2 blocked table, XA-10); NuFIT IO and other asymmetric rows still use the mean (VD-21 partly); headline p-value still reads EDOF block until rebuild; `hard_certificate_audit.run_hard_audit` (189 lines) and VD-35 unsplit; data checksums pending (NuFIT 6.0, CKM unitarity) | `S/simulations/PM/validation/**`, `simulations/validation/**`, `simulations/data/**`, `generators/{headline_stats,generate_statistics,generate_72_certificates}.py` (FB:112-113) |
| P4a actions-generic (done) | six deliverables and XG-01..05: spinor bilinears, controls, established checks; no import of `metaphysica.simulations` (FB:139); generic by dim and signature | the ladder does not yet call `check_spinor_bilinears`; `bilinear="holomorphic"` on the A26 kinetic term (`actions-generic.md:56-57`); `can_fail` is hand-set (see `actions.md`) | `S/actions/**`, `tests/actions/**` (FB:139) |
| L6 algebra-portals-viz (done) | figures read registry rows; fallbacks removed; no b3 = 24 in section text | `appendix_clifford_algebra.py` still names a removed row (paper lane); `generators/all_plots.py:27` rename and `:21` plot list (R2 blocked, XA-04, XA-09); M_GUT ruling; figures need rebuild | `S/simulations/PM/{algebra,portals,consciousness,support,analysis}/**`, `simulations/{visualizations,Constants,support}/**` (FB:164) |
| L2 geometry (wave B, not started) | chi_eff = 48 n_gen at seeds 24 and 43; no catch-all in `g2_closure`; measured values as inputs; one alpha_inv row; spinor 4096; seed table into core (FB:174-176) | not stated in the brief: any alternative geometry class, any dimension other than the typed one; `critical_dim` in `modular_invariance.py` and `moduli_indexing` reading (`path-core.md` Needs) | `S/simulations/PM/geometry/**`, `variants/catalogue/{g2_forms,g2_metric,seed}.py` (FB:174) |
| L3 cosmology (wave B) | one `thawing_w0()`; Lambda row circular; `speed_of_light` rows retired; Re(T) one row that raises with no minimum; H0 text from value (FB:177-179) | dark_energy modules use live b3 while `dark_energy_betti` adopts frozen n = 24 (`path-core.md`); `compton_wavelength.py` 2018 value labelled 2022 | `S/simulations/PM/cosmology/**`, `variants/catalogue/cosmology.py` |
| L4 gauge-action with P4b (wave B) | forks `residual_space` (`flat_t2` in force), `second_time`, option `weyl_holomorphic`; m_W, m_Z, alpha_s, v as inputs; excluded rows take superseded status; binds the P4a deliverables in PM (FB:180-185) | P4b gives no fork for alternative gauge-source mechanisms (all four `action_bulk_sectors` options stay declared-only, AS); `D_TOTAL = 26` in `thermal_time.py:291` is in its files but not named in the brief: not checked whether it is in scope | `S/simulations/PM/{gauge,derivations,field_dynamics}/**`, `S/theories/**`, `variants/catalogue/action.py`, action readers in `variants/adopted.py` |
| L5 particle (wave B, after L4) | fork `neutrino_ordering` (`unruled` in force); m_h circular; theta_13 text from value; converts TorsionClass consumers (R2 blocked, XP-03) | qed kernels register manifest rows as DERIVED (`path-core.md`); `neutrino_mixing.py` divides a TCS #187 count by live b3 | `S/simulations/PM/{particle,susy,qed}/**`, `variants/catalogue/flavour.py` |
| L8 paper (wave C) | 59 rows; two named layers (action solution and ansatz scoreboard); one retired-claims ledger; section 6 as one registry-built table (FB:191-194) | nothing for the search; it consumes P8 output at P11 | `S/simulations/PM/paper/**` |
| L9 pipeline (wave C) | fresh build beats snapshot; unresolved ids fail the step; one rebuild (FB:195-197) | per-step timing and fork-read discipline are P9 W7, not L9 (see section 4); `run_all_simulations.py:1469-1483` `except Exception` over loaders (`path-core.md`) | `S/build.py`, `generators/**` (less L1, L7 files), `datasheets/**`, `run_all_simulations.py`, `S/data/**`, CLI modules |
| L10 website (wave C) | every number a `pm-value` binding; no numeric loader default (FB:198-200) | no search content | `S/website/**` |

## 4. P9 work packages (P9D:200-215; the plan, not code; nothing built yet: not checked in code)
P9 builds one path per directory and ranks them. For the search it gives: ids and `--named` (W1), per-step
reads and true timings (W7), common-row chi2 (W3), parallel runs (W8), a freshness gate (W9), no borrowing from
main (W12). It does not give a model spec, a dimension change, a new gate list, or a multiplicity correction.

| pkg | search value | leaves undone | files (owner of record: P9) |
|---|---|---|---|
| W0 | withholds borrowed values on the live site | no engine change | `website/js/pm-path-context.js`, `pm-constants-loader.js`, `tests/test_paths_site.py` (L10 overlap) |
| W1 | path ids, named paths `theories/pm/named_paths.json` (empty), `check_selection` split from `load_selection` | named paths hold fork options only, so a path cannot carry a dimension or spec | new `testground/results/path_ids.py`; `publish.py`; `rank.py` `load_entries`; `sweep/commands.py`; `variants/selection.py`; `named_paths.json` |
| W2 | publish schema `/2`, contract doc, `volatile_ops` | none for search | `publish.py`; `theories/pm/results.py`; `docs/plan/paths/contracts.md` |
| W3 | `chi2_common`, `n_common` over the same rows; `rows_unkeyed` (P9D:142) | tier 4 stays own-row chi2; no p-value, no multiplicity (P9D:142) | `rank.py`; `theories/pm/ranking.py`; `tests/testground/test_rank.py` |
| W4, W5 | switcher, formatters | site only | `pm-path-context.js`, `pm-header.js`, six formatter JS files |
| W6 | full builds for `c_` paths, PDF | cost at least 579 s per full build, plus PDF not measured (P9D:124) | `pm-plots-loader.js`; `theories/pm/__init__.py` pipeline; `generators/generate_pdf_paper.py` |
| W7 | time per step and per path; fork reads per process; answers "which forks are read" (19 of 26 read, P9D:108) | it is a measurement, not a screen; "no reuse" per path (P9D:108) | `build.py` (`_execute`, `_run`, `merge_fork_reads`); `variants/selection.py` `write_reads` |
| W8a-c | removes shared state in 49 files, `shared_state=False`, `--jobs` over 1 allowed (P9D:115) | parallel equals serial is tested (T10 offline); no parallelism inside one simulation | 49 `S/simulations/` files; `simulations/__init__.py:119-136`; `theories/pm/__init__.py:219` |
| W9 | fingerprint widened to `*.py/json/yaml/csv`; stale gate | none for search | `testground/runner/fingerprint.py`; `build.py`; `.github/workflows/ci.yml` |
| W10 | first real sweep and publish | serial 3.6 to 7.9 h (P9D:222) | `S/data/path_ranking.json`; site `AutoGenerated/paths/` |
| W11 | step-trace cache | deferred; only if still over budget and open question 3 allows (P9D:215,229) | new `buildtrace.py`, `runner/stepcache.py` |
| W12 | engine never borrows main's values; per-path check stage | cost not measured | audit of generators and simulations; `theories/pm/__init__.py`; `tests/programme/test_no_borrow_engine.py` |

## 5. File overlaps that a P8 package must avoid
- `S/testground/rank.py`, `theories/pm/ranking.py`: L1 owns (FB:72); P9 W3 edits them. P8 scoring work
  (gates, tolerance, multiplicity) must go after W3 or into a new file that W3 calls.
- `S/simulations/core/variants/selection.py`, `catalogue/*.py`, `adopted.py`: L1 owns `core/**`; the
  catalogue files are split among L2 (`g2_forms`, `g2_metric`, `seed`), L3, L4 (`action.py`), L5
  (`flavour.py`). A new fork must go in a new catalogue file or be requested from the owner lane.
  W1 and W7 also edit `selection.py`.
- `S/theories/pm/__init__.py`: L4 owns `theories/**`; P9 W6, W8, W12 edit it, in that order (P9D:220).
- `S/build.py`: L9 owns; W7 and W9 edit. `generators/all_plots.py`: L9.
- `S/testground/**`: L1 owns; W1, W9 edit `sweep/commands.py`, `runner/fingerprint.py`. A parallel-screen or
  search driver under `testground/` needs L1 and P9 agreement; `runner/screen.py` and `runner/cache.py`
  are the extension points and are not named by any P9 package.
- `S/actions/**`: P4a closed; P4b only binds in `PM/gauge/`. A generic check added to `actions/` is outside
  every open lane's files: free for P8 if tests live in `tests/actions/`. Not checked: any open claim there.
- `S/simulations/PM/validation/**`: L7 owns; the git status shows `information_bottleneck_distiller.py` modified
  and a `.tmp` file beside it (start of session), so someone is writing there: avoid.
- A new P8 directory (for example `S/search/` or `S/modelspace/`) conflicts with no lane in `FB`.

## 6. Findings that the design must use
1. No lane builds a model spec for the whole pipeline; only `actions.model.Action` carries dim and signature (`S/actions/model.py:97-103`). P3 and P8 own that, and P3 is unwritten (`design/P8_MODEL_SEARCH.md` missing).
2. No fork changes dimension today: `bulk_signature` options 26_2 and 25_1 and all four `action_bulk_sectors` options are declared-only (AS fork table), and L2 and L4 briefs do not add one.
3. Typed 26 and 10 remain in L4 and L8 files (`thermal_time.py:291`, `appendix_u_gamma_correction.py:102`); the generic check must read the spec, so those files need their owner lanes.
4. A NOT_EVALUABLE convention exists in L1 code (`config/path_valued.py:24`, `canonical_values.py:139`); reuse it for "check does not apply on this spec".
5. P9 W8 is the only parallel plan; it makes `--jobs` over 1 legal for PM (P9D:115) and keeps processes, not threads. The thread pool (`runner/pool.py:169`) does not give CPU speed-up; the serial sweep is 3.6 to 7.9 h (P9D:222), which is over the 30-minute budget (`PROGRAMME:112`).
6. `runner/screen.py` and `runner/cache.py` already exist as cheap-screen and cache points; no P9 package extends them, so a P8 screen has free ground there, but `testground/**` is L1's.
7. Ranking puts chi2 last (`rank.py:1-10`) and W3 adds common-row chi2 only; the search's gates G1 to G6, the 2 and 3 sigma rule and the multiplicity correction have no home yet.
8. Calibrated, input and circular rows must not count as agreement: L3, L4, L5, L7 each relabel rows (circular, input, superseded); G6 must read those statuses, and L7's falsified rows (gaugino_cabibbo_*, theta13_derived) stay scored and listed as falsified.

## 7. Gaps (what I could not determine)
1. Whether `design/P8_MODEL_SEARCH.md` is planned content or only a name; it is absent, so the P3 spec design is unseen.
2. Which of L2 to L5 wave B changes are already committed; I did not read their progress files (none exist yet) or git log for them.
3. Whether the toy theory (`S/theories/toy/`) runs with `shared_state` false and at which dimensions; not opened.
4. The full list of typed dimension literals; AS names a sample and I grepped only `D_TOTAL`.
5. How much of a sweep step is GIL-free (numpy, Rust core); not measured, so thread or process choice for in-run speed-up is open.
6. Whether any PM check already returns NOT_EVALUABLE for a dimension mismatch; only the data-path use was found.
7. The wall time of a screen versus a full build per candidate; P9 W7 measures it, none recorded yet (P9D:42 marks the scaling as assumed).
8. The P4c readmission candidate list and the P7 ideas ledger rows; `ACTION_SOLUTION_DESIGN.md` and `IDEAS_LEDGER.md` not read.
