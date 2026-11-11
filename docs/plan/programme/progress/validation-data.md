# validation-data (L7) progress, rounds 1-5

| id | state | note |
|---|---|---|
| VD-01,03,14,15,26,38 | fixed | one scored row per observable (observables.py, fit_partition.py); tuned rows unscored; three fit numbers from rows |
| VD-07,16,28,29,30 | fixed | gate_summary from registry; counts share chi2 N; stale literals gone |
| VD-21,22,05 | partly (VD-21 fixed in close-out XV-01, 6ae034d) | loader raises on missing error, keeps asymmetric errors; NuFIT flagged source_unverified. Correction: the scored row `cosmology.wa_derived` (dark_energy.py) kept a typed 0.22 until 6ae034d |
| VD-25 | partly | sigma nulled in report block; source row is in generate_validation_certificates |
| VD-02,13,24 | blocked | other lane owns the file |

| VD-04 | falsification_oracle.py | fixed | round 2 | test_validation_data_oracle.py; ALP prose built from rows, row_status INPUT_ANSATZ, "FALSIFIED" note dropped, CAST 6.6e-11 flag (value to confirm) |
| VD-17,18,20 | falsification_oracle.py | fixed | round 2 | version from registry, nm verdict with units, 1e-4 strength literal removed, b3 = 24 text removed |
| VD-19 | falsification_oracle.py | partly | round 2 | verdicts say benchmark; registry status of geometry.m_KK_central is another lane |
| VD-09 | CERTIFICATES.py C003 | fixed | round 2 | chi_eff = 48 (b2/4) from seed_values; 6*b3 dropped |
| VD-10 | consistency_beacons.py | fixed | round 2 | pure Cl(24,2) check |
| VD-31 | geometric_pipeline.py | fixed | round 2 | observables stage and its tests deleted (tests/test_geometric_pipeline.py edited: asserted the defect) |
| VD-32 | information_bottleneck_distiller.py | fixed | round 2 | DERIVED strings replaced by "retired off-path reading" |
| VD-33 | adversarial_axiom_tester.py | fixed | round 2 | b3 from seed_values(resolve_path()); k_geometric_base 0.9514 stays labelled tuned |
| pipeline-13 | generate_72_certificates.py | fixed | round 2 | registry load raises |
| VD-06,08,11,12 | report rows | blocked | | rows are made by generate_validation_certificates / simulations (not owned) |

| pipeline-12 | generate_72_certificates.py | fixed | round 3 | test_validation_data_gate_certificates.py; registry-tier result text built from the checks, `result_basis` field, G12 0.68 sigma text removed |
| pipeline-14 | generate_72_certificates.py | fixed | round 3 | anchors read via new ExperimentalDataLoader.get_value; only CKM row-1 unitarity stays literal, flagged source_unverified |
| VD-23 | codata_2022.json, pdg_2024_values.json | partly | round 3 | three M_Pl errors flagged source_unverified (values not edited) |
| VD-36 | nine dead modules | fixed | round 3 | deleted after grep (no importer; run_all_simulations globs simulations/v16 only); test_dead_modules_are_gone |
| VD-37 | GATES_CERTIFICATES.json | refuted | round 3 | stamp is VERSION_SHORT from config; only the artifact is old, a rebuild (not allowed here) refreshes it |
| VD-35 | unitary_filter(_legacy) | blocked | round 3 | run_all_simulations.py (not owned) imports unitary_filter_legacy |
| VD-27 | generate_statistics.py | partly | round 3 | write-back to parameters.json extracted, `except Exception` removed (raises); the split of the 1100-line validator and moving the write-back to another generator not done |

| VD-27 | generate_statistics.py | fixed | round 4 | test_validation_data_statistics_writeback.py; write-back is a table (_parameter_rows), generate_statistics split (_collect_sigmas, _build_statistics), every function <= 60 lines; rigor-validator class split still open |
| pipeline-39 | generate_statistics.py | fixed | round 4 | no "72" in EML text or print, totals from the headline tally; declarative MAJORITY_VERIFIED status block removed (it was overwritten by the headline verdict) |
| pipeline-11 | generate_statistics.py | fixed | round 4 | one sigma source chosen in _collect_sigmas, N shared with chi2; no declarative status |
| VD-34 | CERTIFICATES.py | partly | round 4 | test_validation_data_certificate_split.py; 2070 lines split into 7 mixins in PM/validation/certificate_gates/ (gate bodies unchanged); gate functions of 60+ lines (g81 145) not yet shortened |

| VD-34 | certificate_gates/*, CERTIFICATES.py, generate_72_certificates.py | fixed | round 5 | test_validation_data_gate_functions.py; every gate function and the generator's create_certificate, main <= 60 lines (verdict/result helpers, shared honesty constants, table-driven run_all _SECTOR_RUN_ORDER, G72 seal and summary builders); create_certificate output identical for all 72 gates; docstring retirement history trimmed in the gates touched |
| VD-27 | statistical_rigor_validator.py | fixed | round 5 | file is 442 lines, Jacobian/correlation code gone (round 1), rows -> chi2 -> p-value -> report methods separate; no further split needed |

Downstream: tests/test_derivation_chains.py (3 failures) are data/parameters.json vs derivation_chain/parameter_ledger/kill_switch_rows, none owned here; gates 12,19,26,48 now read COMPUTED_FAIL with data-file anchors (sigmas changed: 12 is 22.83, 48 uses DESI DR2 -0.752, 19 and 27 use NuFIT IO); results.py STOCHASTIC refers to removed "/jacobian_analysis"; AutoGenerated/statistical_rigor_report.json lacks scored_rows until rebuilt.
Needs other lane: constraints_count literal (abstract.py, JS loader).
Data to confirm: CKM row-1 unitarity 0.9985+/-0.0007 (no data file); NuFIT IO theta_13 8.63 vs old literal 8.58 (that was the NO value); M_Pl uncertainties; primary row choice for n_s, w_eff, PMNS theta_13 groups; NuFIT 6.0 source; DESI thawing w0 957 source.
Next round: hard_certificate_audit.run_hard_audit (189 lines, simulations/validation/audit), VD-35 via run_all_simulations owner, VD-02,13,24 and VD-06,08,11,12 (rows made outside this lane). Lane is otherwise complete.

## Review
| defect | action | commit | test |
|---|---|---|---|
| critical: falsified gaugino_cabibbo_* and theta13_derived grouped as duplicates | removed from OBSERVABLE_GROUPS; they are scored rows of their own, so all and excluding-falsified differ and withdrawn_rows lists them; live-report duplicate test now allows a shared reference only for FALSIFIED rows | review round | test_falsified_candidates_are_not_grouped_as_duplicates |
| high: constraints_count literal 1 in _build_statistics | key removed from generate_statistics (its meaning, one Higgs constraint, is abstract.py/JS loader, another lane) | review round | test_no_constraints_count_literal_in_statistics |
| high: tally_gates counted unexecuted gates as locked/open | locked/open count executed gates only; unexecuted go to new `not_run` (headline `gates_not_run`, framework_statistics `not_run_count`); test_gate_summary edited (asserted the defect) | review round | test_unexecuted_gates_are_not_run_not_locked |
| high: G79 ImportError fallback returned LOCKED | fallback removed, ImportError raises | review round | test_g79_has_no_import_fallback_that_locks |
| high: `or default` for geometry.elder_kads (24) and sum_m_nu_upper (0.12) | new `_require_param` raises KeyError; used in core, cosmo, lattice; gate test supplies the key | review round | test_gates_have_no_default_for_missing_registry_keys |
| high: VD-21 asymmetric error used only in the anchor helper | dark_energy_thawing scoring (run and parameter definitions) uses ExperimentalValue.uncertainty_toward via loader; only DESI wa is asymmetric (0.23/0.20). Other asymmetric sources (NuFIT rows built in established.py via .uncertainty) still use the mean: VD-21 stays partly | review round | test_asymmetric_error_is_taken_on_the_prediction_side |
| high: ALP status IMMINENT_TEST above CAST bound | status EXCLUDED_BY_CURRENT_BOUND when mass in window and coupling >= CAST; projected status kept as projected_sensitivity_status | review round | test_alp_status_follows_the_current_bound_not_the_projection |
| high: test_edof_is_labelled_ansatz passes on base | kept as a label test; behaviour change tested instead: report summary.status (and headline verdict) now come from the row-count p-value, EDOF verdict is status_edof_ansatz; fails on base (no such key) | review round | test_headline_verdict_is_not_the_edof_ansatz |

Review notes: headline p_value and dof still read the EDOF block (the stale AutoGenerated artifact lacks summary.p_value_n_dof); a rebuild plus switching p_value to summary.p_value_n_dof is next round. Artifacts need a rebuild (not allowed here) for headline verdict, withdrawn rows and not_run to appear.

## Close-out
| id | file | state | commit | test and note |
|---|---|---|---|---|
| XV-01 | PM/cosmology/dark_energy.py `_wa_derived_param` | fixed | 6ae034d, 64ace06 | tests/programme/test_validation_data_closeout_wa_row.py; `cosmology.wa_derived` target and sigma from `get_desi('wa')`, uncertainty `uncertainty_toward(pred)` (0.23, not the typed 0.22); description built from the loaded value and the computed deviation. Review: the certificate and `validate_self` share `_desi_wa_anchor`; w0 rows split out (`_w0_derived_param`, `_w0_deviation_param`, `_w0_validation_param`), each 60 lines or fewer; line 7 above corrected |
| XV-02 | generators/headline_stats.py `_fit` | fixed | e0c49d8, 968f740 | tests/programme/test_validation_data_closeout_headline_p_value.py; p_value from `summary.p_value_n_dof`, dof = scored rows n; a missing key raises. Review: dof and `dof_is_ansatz` read from the rigor summary; raises if `summary.dof` differs from `all_scoring_rows.n` |
| XV-03 | PM/validation/statistical_rigor_validator.py `_summary`, EDOF block | partly | ebd520e, bab79c6 | tests/programme/test_validation_data_closeout_verdict_source.py; the summary carries `p_value` (dof = N), `p_value_basis`, `dof`; `edof_analysis` is a labelled side figure (`is_verdict` False); band edges defined once (`P_CREDIBLE_LOW/HIGH`, `P_MARGINAL_LOW`); EDOF text formatted from `calculate_effective_dof()`. Figure 4 still plots the EDOF p as the verdict (Needs other lane) |
| XV-04 | statistical_rigor_validator.py docstrings | fixed | cf0a53f, bab79c6 | tests/programme/test_validation_data_closeout_validator_text.py; each docstring says what the method returns; references to deleted functions and the "ONLY fitted parameter" quote removed. Review: the FileNotFoundError message no longer quotes 0.23, DoF = 25, TOO_GOOD |
| XV-05a | statistical_rigor_validator.py `calculate_p_value_with_edof` | fixed | b6f2856, bab79c6 | tests/programme/test_validation_data_closeout_edof_split.py; already 40 lines after ebd520e (helpers `_edof_justification`, `_dof_comparison`), so a guard test only; the review made it assert content with `free_variable_count` monkeypatched |
| XV-05b | PM/validation/falsification_oracle.py `evaluate_risk_profile` | fixed | 105dd38 | tests/programme/test_validation_data_closeout_oracle_split.py; 182 lines split into `evaluate_risk_profile` plus eight per-test helpers, each 60 lines or fewer; output byte-identical (key order included) on 16 stub inputs. The commit message says XV-05 |
| XV-06 | falsification_oracle.py:106, information_bottleneck_distiller.py | fixed | e3a1940, 970dd88 | tests/programme/test_validation_data_closeout_status_wording.py; no "M27 topology" or "M₂₇ bulk"; integrity conclusion and interpretation built by `integrity_conclusion` and `mdl_interpretation`. Review: the MDL status is computed by `mdl_status_from_tally` (FAILS_AS_TALLIED or HOLDS_AS_TALLIED); `overall_status` and `mdl_holds` follow it; the seed ratio moved to the side figure `data_compression_under_seed_accounting`; bit counts formatted from the tally |
| XV-07 | falsification_oracle.py BabyIAXO entries | fixed | e05b67e, 7fb32ab | tests/programme/test_validation_data_closeout_unconfirmed_dates.py; BabyIAXO limits and timeline entries carry `source_unverified`; the kill-switch text reads the years through `_alp_planned_years`. Review: every timeline year is read from the limits table; ALPS-II entries flagged `source_unverified` |
| XV-08 | generators/generate_statistics.py sigma source | fixed | done in XB-01 and XB-02: 0348545, bc63bb4 | tests/programme/test_build_fresh_statistics.py, tests/test_statistics_fail_early.py (see progress/build-fresh.md) |
| XV-09 | certificate_gates/core.py C002, C003 | fixed | d338d94, 70b61bf | tests/programme/test_validation_data_closeout_gate_expected_values.py; n_gen from `b3_path.n_gen_report()`, divisor `N_GEN_DIVISOR` through `_path_generation_count`; no literals 3, 48, 144; C002 no longer reads `geometry.elder_kads`. Review: C002 locks only an integral n_gen; integral counts reported as int |
| XV-10 | commit a08c652 (tests) | fixed | 31a297a | tests/test_rigor_validator_honesty.py (3 tests added, nothing removed); list below |
| XV-11 | statistical_rigor_validator.py `_adapt_validation_rows` | fixed | 02cf51d, bab79c6 | tests/programme/test_validation_data_closeout_adapt_rows.py; method removed, its tests go through the constructor's `_adapt_report_rows` + `partition_rows`. Review: the test-only `NON_SCORING_VERDICTS` removed; tests assert against `SCORING_VERDICTS` |
| XV-12 | headline_stats.py `gate_summary` | fixed | 1353417 | tests/programme/test_validation_data_closeout_gate_formula_text.py; `formula` built by `gate_formula()` from the tally; `tally_gates` also returns `executed_axiom` (headline key `gates_executed_axiom`) |
| XV-13 | adversarial_axiom_tester.py:217, generate_72_certificates.py:48,766 | fixed | 3175adb, fbb9cee | tests/programme/test_validation_data_closeout_stale_comments.py; the bridge comment states b3/12; the G12 wl_code names the registry and PDG keys; the MATHEMATICAL note drops the 288-root manifold. Review: G18, G70, G45, G62 reasons drop 288; `spectral_loss` reads the bridge count from `bridge_params.shape[0]` |
| XV-14 | tests/programme test_c003, consistency_beacons.py `beacon_two_time_bulk_accounting` | fixed | 0281f8c, 86c80ca | tests/programme/test_validation_data_closeout_c003_and_beacon.py; test_c003 varies b2 through `forced()`; the beacon takes the signatures and the spinor size as inputs and can FAIL. Review: spinor size from the `action_bulk_spinor` fork, `PNEUMA_WEYL_COMPONENTS` removed; a C003 case under a forced n_gen source |
| XV-15 | theories/pm/results.py STOCHASTIC | fixed | aae3cf6, c1ef845 | tests/programme/test_validation_data_closeout_stochastic_key.py; STOCHASTIC is `{}` (no `/jacobian_analysis`); review: each declared pointer must resolve in a generated rigor report. The file is outside the L7 set (grant: Needs other lane) |
| XV-16 | PM/validation/de_plane_gate.py `framework_point` | fixed | 9476104, 0bb4b46 | tests/programme/test_validation_data_closeout_de_plane_gate.py, tests/test_de_plane_gate.py. Decision: the gate side was wrong. Evidence: 12db48f (path-valued canonical names) made B3 read the live seed 43, so the gate's own w0 = -(B3-1)/B3 became -42/43, while the registered CANON w0 is -(n-1)/n from the `dark_energy_betti` fork (b3_24: -23/24, INPUT). Fix: read CANON w0 and wa. Review: anchors from the loader with the side error; the plane is scored only when CANON w0 is PREDICTED, otherwise the verdict is INPUT_CONDITIONED and wa 1D is scored; note, kill condition and docstring built from computed values |

### Existing tests edited in the close-out
- tests/testground/test_results_publish.py::test_declared_stochastic_subtree_is_volatile_when_twins_agree (aae3cf6): imported PM STOCHASTIC and asserted the removed `/jacobian_analysis` key; it declares its own mask now.
- tests/programme/test_build_fresh_statistics.py::test_default_pass_reads_the_fit_from_the_report (e0c49d8): asserted the EDOF dof 3 and p 0.026 (the defect); now dof = N = 2 and the row-count p.
- tests/test_headline_stats.py::test_appendix_f_text_has_no_stale_literals (968f740): read the stale on-disk rigor report; `find_headline` is monkeypatched to a fixture report.
- tests/test_artifact_freshness.py, three tests (02cf51d): called the removed `_adapt_validation_rows`; they go through the constructor and `_adapt_report_rows`. bab79c6 added PASS rows with uncertainty None and 0 to test_rows_without_an_uncertainty_are_dropped_not_zero_filled.
- tests/test_dimensionful_rows.py, tests/test_rigor_validator_honesty.py (bab79c6): imported the removed `NON_SCORING_VERDICTS`; they assert against `SCORING_VERDICTS`.
- tests/programme/test_validation_data_closeout_validator_text.py (02cf51d): dropped the `_adapt_validation_rows` case (method removed).
- tests/programme/test_validation_data_report.py::test_gate_summary_separates_executed_from_declarative (1353417): compared the whole dict, which lacked the formula text; it pops and checks `formula` first.
- tests/test_de_plane_gate.py (9476104, 0bb4b46): test_point_is_derived_from_b3 renamed test_point_is_the_registered_point (it asserted w0 at the live b3; now checked against the fork and seed readers); the marginals, scan minimum (argmin rho pinned), rho robustness, correlation and gate_can_fail tests take exact values computed from the registered inputs and loaded anchors instead of the typed 3.620, 3.051, 13.11, 3.19, 3.41, 4.35; report_schema verdict computed; docstring numbers removed.
- tests/programme/test_validation_data_oracle.py::test_c003_follows_b2_not_b3 (0281f8c, 86c80ca): typed 48 * (b2 // 4) on the active path only; it forces another Joyce path through `forced()` and adds a path-table b2/4 check.
- tests/programme/test_validation_data_closeout_c003_and_beacon.py::test_beacon_fails_on_a_wrong_declared_spinor (86c80ca): used the removed constant.

Characterization tests (also pass on the old code): the band test of test_validation_data_closeout_verdict_source (kept as a guard; bab79c6 added one that fails on the old code), test_validation_data_closeout_edof_split, test_constructor_scores_only_two_sided_rows, three of test_build_fresh_statistics_text, the ten branch tests of the oracle split, the original C003 cases of test_validation_data_closeout_c003_and_beacon, the XV-04 0.23/DoF = 25 docstring checks.

### XV-10: tests a08c652 removed or edited
| id | test | change in a08c652 | asserted a defect? | restored | commit |
|---|---|---|---|---|---|
| XV-10 | tests/test_headline_stats.py::test_tally_skips_not_applicable_and_reports_open | fixture rigor dict gained effective_dof_is_ansatz: True; no assertion removed or edited | no (input only) | none | - |
| XV-10 | tests/test_paths_b_forks.py::test_jacobian_stub_is_reproducible | removed: asserted generate_jacobian_matrix returned the same random matrix whatever the global numpy seed | partly: it pinned the random-Jacobian stub (sim-validation-data-26), whose absence is pinned in tests/programme/test_validation_data_report.py:50; the reproducibility half is not a defect | adapted as tests/test_rigor_validator_honesty.py::test_report_does_not_depend_on_the_global_random_state | 31a297a |
| XV-10 | tests/test_rigor_validator_honesty.py::test_theory_uncertainty_recalculation_sees_the_failures_too | removed with recalculate_with_theory_uncertainty | no: the method was the defect (sim-validation-data-14), the assertion was not | adapted as ::test_every_reported_statistic_sees_the_failures | 31a297a |
| XV-10 | tests/test_rigor_validator_honesty.py::test_a_bad_fit_is_not_reported_as_a_suspiciously_perfect_one | removed | no: it asserted the fix of the inverted tail (pipeline-02) | adapted as ::test_status_follows_the_upper_tail_used[4.0] | 31a297a |
| XV-10 | tests/test_rigor_validator_honesty.py::test_interpretation_follows_the_tail_actually_used | removed | partly: `use_lower_tail is True` pinned the defect flag; the tail-follows-data half is not a defect | adapted as ::test_status_follows_the_upper_tail_used[0.01]; flag check not restored | 31a297a |

### Review
| chain | defect | action | commit |
|---|---|---|---|
| results | XV-15 results.py and test_results_publish.py outside the L7 set and the XV grant | Needs other lane (planner grant) | - |
| results | no Close-out XV-15 row; edited test unlisted | this section | - |
| results | XV-15 test checked only the absent key and fixed phrases | each STOCHASTIC pointer must resolve in a generated rigor report | c1ef845 |
| results | statistical_rigor_validator.py:241 named the deleted generate_jacobian_matrix | gone at HEAD (grep finds no match) | - |
| validator | XV-03 high: figure 4 plots the EDOF p as 'PM Result (CREDIBLE)' | Needs other lane (L6); band constants exported | - |
| validator | XB-10 stale report survives an import failure before main() | removed at module top when run as __main__, before the project imports; package-init failures still precede it (Next round) | bab79c6 |
| validator | XV-11 NON_SCORING_VERDICTS test-only, comment stale | removed; tests use SCORING_VERDICTS | bab79c6 |
| validator | no Close-out rows; XV-04 reported with e0c49d8 | this section; the XV-04 commit is cf0a53f | - |
| validator | XV-04 FileNotFoundError quotes 0.23, DoF = 25, TOO_GOOD | message names only the missing file and the step that writes it | bab79c6 |
| validator | XV-02 typed dof_is_ansatz; dof unchecked against summary.dof | read from the summary; raises on mismatch | 968f740 |
| validator | XV-02 test_appendix_f reads the stale local report | fixture report | 968f740 |
| validator | XV-11 uncertainty test confounded by verdicts | PASS rows with uncertainty None and 0 added | bab79c6 |
| validator | XV-03 band edges typed twice; 'EDOF = 3' typed | constants defined once; text formatted from calculate_effective_dof() | bab79c6 |
| validator | XV-05a test tautological, reads build output | asserts content; free_variable_count monkeypatched | bab79c6 |
| validator | XV-03 band test is a characterization test | kept; test_band_edges_are_defined_once_and_drive_status_and_text added | bab79c6 |
| statistics | XB-09 docstring names effective_dof | states dof = all_scoring_rows n, p_value = summary.p_value_n_dof | 65c6524 |
| statistics | XB-08 formulas_checked_ok note blames the rigor report | note per row; names the GATES_CERTIFICATES.json summary | 65c6524 |
| statistics | XB-08 NOT_EVALUABLE value is text, canonical_values uses None | text kept; reason in the `_registered` docstring (the JS loader has no NOT_EVALUABLE branch) | 65c6524 |
| statistics | XB-08 eml_description on NOT_EVALUABLE rows | dropped on those rows | 65c6524 |
| statistics | XB-09 `(report_data or {})` | explicit isinstance check that raises | 65c6524 |
| statistics | XB-09 dead compute_statistics output | returns only the four counts | 65c6524 |
| oracle | XV-06 overall_status 'MDL SATISFIED' while the status is FAILS | `overall_status` and `mdl_holds` from the MDL status; seed ratio a labelled side figure | 970dd88 |
| oracle | XV-06 overclaims (M₂₇, 'proves PM satisfies MDL', 'MDL encoding', typed 32,640) | reworded from the tally; whole-report search test | 970dd88 |
| oracle | XV-06 MDL status a typed literal; typed 69 and 64 bits | `mdl_status_from_tally`; text from the compression dict | 970dd88 |
| oracle | XV-06 integrity_conclusion non-FAILS branch untested | explicit verdict map; an unknown status raises | 970dd88 |
| oracle | XV-06 module docstring states Algorithmic Symmetry as framework | reworded as an interpretation | 970dd88 |
| oracle | XV-07 timeline types 2025 apart from the limits table; ALPS-II unverified | years read from the table; ALPS-II flagged | 7fb32ab |
| oracle | XV-07 no Data to confirm line | added below | - |
| oracle | XV-05b commit labelled XV-05 | row XV-05b above names 105dd38 | - |
| dark_energy | XV-01 line 7 and close-out row missing | line 7 corrected; row above | - |
| dark_energy | XV-16 decision and evidence not recorded | row XV-16 above | - |
| dark_energy | XV-16 gate scored an INPUT w0 (rule 4) | plane scored only for a PREDICTED w0, else INPUT_CONDITIONED | 0bb4b46 |
| dark_energy | XV-16 typed note, kill condition and docstring sigmas; typed 0.215 | built from computed values; anchors from the loader | 0bb4b46 |
| dark_energy | XV-16 loose or mirrored tests; b3_live test passed on the old code | exact computed values, argmin rho pinned; seed-forced b3_live tests | 0bb4b46 |
| dark_energy | XV-01 certificate and validate_self typed -0.86/0.22; header sigmas | shared `_desi_wa_anchor`; text untyped | 64ace06 |
| dark_energy | XV-01 get_output_param_definitions about 95 lines, typed w0 anchor | split; w0 anchor from the CANON comparison | 64ace06 |
| dark_energy | XV-01 description test satisfied by the errors string | exact substring asserted | 64ace06 |
| gates | XV-09 C002 locked a non-integer n_gen | locks only when n_gen_report is_integer | 70b61bf |
| gates | XV-09 forced-source test passed the active chi under a guard | chi = N_GEN_DIVISOR * forced n_gen, unconditional FAILED | 70b61bf |
| gates | XV-09 float counts, two integrality rules | is_integer for both; `_as_count` | 70b61bf |
| gates | XV-14 typed 4096 ignores the action_bulk_spinor fork | `_bulk_spinor_components` from the fork | 86c80ca |
| gates | XV-14 C003 tests characterization only; oracle test mirrored the gate | forced n_gen source case; path-table b2/4 check | 86c80ca |
| gates | XV-14 docstring claimed one time per shadow | says bulk time twice the shadow time | 86c80ca |
| gates | XV-14 spinor size not registered | Needs other lane (FormulasRegistry) | - |
| comments | XV-13 G18/G70 and NOT_TESTABLE reasons cite the 288-root structure | reworded; the test loops every gate's note and reason | fbb9cee |
| comments | XV-13 spectral_loss types chi_eff = 144 and divisor 12 | bridge count from bridge_params.shape[0] | fbb9cee |

### Data to confirm
- XV-01: DESI DR2 w_a = -0.86 +0.23/-0.20 (desi_2025_constraints.json, arXiv:2503.14738); the prediction -1/sqrt(b3), about -0.15, is above the centre, so the row is scored with +0.23.
- XV-06: `alp.mass_meV` and `portals.alp_photon_coupling_gev_inv` are PREDICTED in parameters.json while the oracle labels the ALP row INPUT_ANSATZ (source abstract_v17_2 / alp_portals_v23, outside L7).
- XV-07: BabyIAXO first results 2025 (past, uncited), IAXO 2028, ALPS-II "Commissioning" and 2026: confirm with the collaborations.
- XV-16: on b3_24 the plane verdict is INPUT_CONDITIONED and wa 1D reads 3.08 sigma; under b3_live the plane reads 3.53-4.10 sigma (TENSION_nSIGMA_RHO_DEPENDENT). AutoGenerated/de_plane_gate.json is stale until the rebuild.
- XV-02: the on-disk AutoGenerated/statistical_rigor_report.json (metaphysica, and PrincipiaMetaphysica dated Nov 1) predate XV-03; `find_headline` raises KeyError on them until rebuilt.

### Needs other lane
- XV-03: src/metaphysica/simulations/visualizations/figure4_pvalue_distribution.py:59-63,99,115 (L6 algebra-portals-viz): PM marker from `summary.p_value`, `summary.dof`, `summary.status`; EDOF curve labelled a side figure; bands from the `P_*` constants; no typed 'EDOF = 3' or CREDIBLE.
- XV-15: planner: record a retroactive grant of results.py (STOCHASTIC only) and tests/testground/test_results_publish.py to XV-15 in WAVE_A_CLOSEOUT.md.
- XV-14: FormulasRegistry.py owner: register the declared Pneuma spinor size next to D_ancestral_*; until then the beacon's spinor term is an identity.
- XB-08: pm-constants-loader.js (L10): no NOT_EVALUABLE branch; needed before the value of a NOT_EVALUABLE row can become None.

### Next round
- XV-01 (new): dark_energy.py:1324-1333,1609-1615,1740-1742 score w0 = w0_from_b3(43) = -42/43 as PREDICTED while CANON w0 is -23/24 INPUT; :1420 eml_description names desi.w0 0.057 but the row uses the CANON thawing anchor.
- XV-06: distiller:762,791 `achieves_topological_compression` is always True beside FAILS_AS_TALLIED; :374 states the isomorphism as fact.
- XV-13: generate_72_certificates.py:77,105,142 VERIFIABLE_GATES notes credit the 288-root system (planner: in scope?); adversarial_axiom_tester.py:272,274 literal 12.
- XB-10: build.py unlinks the rigor report before the validator step (package-init failures still precede the removal).
- Rebuild: stale statistical_rigor_report.json and de_plane_gate.json.
- Wave D: analyze_code_theoretical_integrity (171 lines), calculate_compression_ratio, generate_72_certificates.py (984 lines), hard_certificate_audit.run_hard_audit (189 lines).
