# build-fresh (XB) progress

## Close-out

| id | what was done | commit | test |
|---|---|---|---|
| XB-01 | `canonical_values`: H0 computed at access by `dependency_resolver._h0_local` (FormulasRegistry.calculate_h0_local), NOT_EVALUABLE off the path in force, form text built from the registry; tau_p read only from the output directory's artifact, NOT_EVALUABLE with no artifact, raises on missing seed or tau_p rows; `get(symbol)` builds that entry only | 0348545 | `tests/programme/test_build_fresh_canon.py` |
| XB-02 | `generate_statistics --pre-rigor` (build step "Build validation statistics"): gate counts only via `headline_stats.pre_rigor_headline`, fit and sigma keys NOT_AVAILABLE, no rigor report opened; default pass reads sigma only from this output directory's `statistical_rigor_report.json` scored rows, FileNotFoundError when missing, ValueError with no scored rows; `load_json_file` raises; gates / parameter-certificate / parameters.json sigma extractors removed; `run_all_simulations` drops its statistics block and prints one line naming the two build steps | bc63bb4 | `tests/programme/test_build_fresh_statistics.py` |
| XB-03 | `statistical_rigor_validator`: `_require_scored_rows` raises ValueError naming the validation report and "no scored prediction rows" first in `calculate_p_value_with_edof` and `generate_report`, which divided chi^2 by N = 0 (ZeroDivisionError) | 2eb361f | `tests/programme/test_build_fresh_rigor.py` |
| XB-04 | stale 137dd42 `data/path_ranking.json` (fails the wave A contract: `verdict`, `unranked`, `not_evaluated`, `option_effects`) moved by `git mv` to `docs/plan/programme/stale/path_ranking_137dd42.json` (kept, not published; its scores predate the wave A scoring fixes; a fresh ranking comes from `python -m metaphysica.testground rank` over a sweep); "Publish the path ranking" now skips with its logged line and exits 0, a present invalid file still raises; generator docstring says so. No test or package-data line pinned the file. Regeneration is wave D (P3) | f09ebed | `tests/programme/test_build_fresh_path_ranking.py` |
| XB-05 | "Report executable forks" exited 1 ("9 fork(s) could not be checked against their source") because the source readers import `CANON`; it followed XB-01. Confirmed by the planner's third rebuild at 8aebd1f: the step passes. No edit | none (confirmed at 8aebd1f) | none (build step) |
| XB-06 | `test_canon_h0_is_read_from_the_artifact` renamed `test_canon_h0_is_computed_by_the_registry_with_no_stored_artifact`; it and `test_h0_is_not_topology_first` set `METAPHYSICA_OUT` to an empty temporary directory and compare with `FormulasRegistry().h0_local`, not a stored `parameters.json` | b99e32e | `tests/programme/test_path_core_topology.py`, `tests/test_canonical_values.py` |
| XB-07 | `parameter_ledger.LABEL_CLASS`: `DIAGNOSTIC` -> `CONVENTION` (bookkeeping, never a prediction; fixes `UnknownLabel` on `neutrino.sum_masses`). The six preserved statuses no exported row carries (COMPUTATIONAL, INPUT, PLAUSIBLE, TABULATED, TARGET, VALIDATED) are named, unclassed, in `UNCLASSED_PRESERVED_LABELS`; a row carrying one still raises. Test reads `PRESERVED_PARAMETER_STATUSES` with ast (no import of run_all_simulations). `tests/test_derivation_chains.py` has 3 failures before and after (real-data chains, kill switch); not caused by XB | 64000da | `tests/programme/test_build_fresh_ledger_labels.py` |
| XB-08 | `generate_statistics._registered`: a row whose value is NOT_AVAILABLE ("not available in this build") is written with status NOT_EVALUABLE and a note, not COMPUTED (pre-rigor `validation.total_predictions`, `success_rate` and the `framework_statistics` fit rows); gate-count rows stay COMPUTED; `_write_back_parameters` docstring updated. Review (65c6524): a note per row (`formulas_checked_ok` names the GATES_CERTIFICATES.json summary), `eml_description` dropped on NOT_EVALUABLE rows; the value stays the NOT_AVAILABLE text (canonical_values uses None), reason in the `_registered` docstring: the JS loader has no NOT_EVALUABLE branch | bbfb1b2, 65c6524 | `tests/programme/test_build_fresh_pre_rigor_status.py` |
| XB-09 | `generate_statistics` module docstring gives the computed dof; the note no longer cites CERTIFICATES_v16_2_FINAL.json; the empty-report return of the extractor (which now holds the scored-rows check), the empty branch of `compute_statistics` and the zero-total branch of `_success_rate` raise. Review (65c6524): docstring says dof = all_scoring_rows n and p_value = summary.p_value_n_dof (no effective_dof); explicit isinstance check replaces `(report_data or {})`; `compute_statistics` returns only the four counts | c6923e1, 65c6524 | `tests/programme/test_build_fresh_statistics_text.py` (7 of 10 fail on the old code) |
| XB-10 | `statistical_rigor_validator.main()` calls new `remove_stale_report()` before it constructs the validator, so a run that raises leaves no `statistical_rigor_report.json`; `save_report` and the remover share `report_path()`. Review (bab79c6): when run as `__main__` the report is removed at module top, before the observables and fit_partition imports | 1cbb37d, bab79c6 | `tests/programme/test_build_fresh_stale_report.py` |

## XB-02 handoff (findings; done in bc63bb4)
- Steps between the two passes (build.py 194 and 373) that read `framework_statistics`: none by
  name. Generic parameter copiers there (generate_js_constants maps a fixed list without
  statistics; interactive_html, named_constants, validation_certificates, eml_param_crosscheck)
  already tolerate string rows (`status`, `open_gate_ids`). No step needs a fit key.
- Plan: `headline_stats.pre_rigor_headline(certs_path)` (gate counts, fit keys = NOT_AVAILABLE,
  never reads the rigor report); `generate_statistics(pre_rigor=False)` + `--pre-rigor` flag on
  the build.py 194 step; the post pass reads only `statistical_rigor_report.json` scored rows
  (keep the name `_collect_sigmas`, a writeback test greps it), raising when missing or empty;
  `load_json_file` raises; drop the gates/param-cert/parameters sigma extractors.
- Existing tests to edit: `tests/test_statistics_fail_early.py` expects RuntimeError "earlier
  build step failed" from the fallback chain; becomes FileNotFoundError naming the rigor report.
- Needs other lane: `simulations/run_all_simulations.py:3863` calls `generate_statistics()`
  (post pass) before the rigor report exists and swallows the raise as [WARN]; it should call
  the pre-rigor pass or drop the call.

## Existing tests edited
- `tests/test_statistics_fail_early.py::test_empty_inputs_raise_a_clear_error`: asserted RuntimeError
  "earlier build step failed" from the four-source fallback (removed by XB-02); now asserts
  FileNotFoundError naming `statistical_rigor_report.json`. Added `test_report_without_scored_rows_raises`.
- `tests/programme/test_path_core_review.py::test_artifact_seed_rows_missing_raise`: asserted
  that H0 reads the artifact seed rows (the defect XB-01 removes); now asserts the same raise on
  tau_p, the artifact-backed entry, with an artifact in a temporary output directory.

## Downstream
- `tests/test_de_plane_gate.py`: 5 failures (wa/w0 plane chi2 values). It reads only `B3` from
  `canonical_values`, which XB-01 does not change; not caused by XB.
- `tests/test_free_variable_ledger.py`: 2 failures (published count 70 vs fresh sweep 92;
  `AutoGenerated/free_variables.json` is stale). XB-03 only adds a guard on N = 0; not caused by XB.

## Review
| defect | action | commit |
|---|---|---|
| `docs/plan/programme/stale/README.md` (added in f09ebed) is outside the XB owned set; XB-04 grants only the `git mv` | README removed (`git rm`); its text (origin 137dd42, failed contract keys, pre-wave-A scores, publish step skips, regeneration by `python -m metaphysica.testground rank`, wave D P3) carried into the XB-04 row above. Doc only, no code or test reads it; `tests/programme/test_build_fresh_path_ranking.py` unchanged and re-run | fcffa04 |
| XB-08 note blamed the rigor report for `formulas_checked_ok`; `eml_description` on NOT_EVALUABLE rows; text vs None value | note per row; description dropped; text kept with the reason recorded | 65c6524 |
| XB-09 docstring named effective_dof after XV-02; `(report_data or {})`; dead `compute_statistics` keys | docstring restated; explicit raise; four counts only | 65c6524 |
| XB-10 stale report survived an import failure before `main()` | removed at module top when run as `__main__` | bab79c6 |

## Characterization tests
These pass on b8cf83e as well, so they guard the fixed behaviour rather than prove the fix:
`tests/programme/test_build_fresh_canon.py::test_tau_p_missing_seed_rows_raise`,
`tests/programme/test_build_fresh_statistics.py::test_default_pass_reads_the_fit_from_the_report`,
`tests/programme/test_build_fresh_path_ranking.py::test_present_invalid_file_raises`,
`tests/programme/test_build_fresh_path_ranking.py::test_stale_ranking_is_kept_and_fails_the_contract`.
Also three of the ten tests of `tests/programme/test_build_fresh_statistics_text.py` (XB-09).

## Needs other lane
- L1 path-core (owner of `simulations/core/**`): `canonical_values` creates `<out>/AutoGenerated`
  at import time; importing it should not write to the output directory.
- XP lane: `tests/programme/test_path_core_review.py::test_artifact_seed_rows_missing_raise` was
  edited in 0348545 (see "Existing tests edited"); the XP lane owns that file and is told here.
- L10 website: `pm-constants-loader.js` has no NOT_EVALUABLE branch (XB-08 keeps the text value).

## Data to confirm
None: XB changes no data value. The committed `AutoGenerated` reports predate XV-03 and XB-10 and
need the rebuild.

## Next round
- XB-10: `build.py` unlinks `statistical_rigor_report.json` before the validator step, so a
  failure in a package `__init__` (which precedes the module-top removal) leaves no stale report.
- XB-08: one convention for the value of a NOT_EVALUABLE row (text or None), with the JS loader.
- Planner rebuild in the clone after the close-out commits.

