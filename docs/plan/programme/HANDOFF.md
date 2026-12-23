Next step: Phase 4 W5 of `docs/plan/programme/design/P9_PATH_BUILDS.md` (sections 5 and 7: the six formatters and `{{param:key}}` use one `PMPath.display`, and each loader shows its error state on status 424). Split it into two agent jobs, formatters and loaders; W4 in one job reached 124k tokens. W2, W4 and W7 are finished; the published formats are in `docs/plan/paths/contracts.md`.

In parallel (a second session, by agreement): Phase 3 item 2 of `docs/plan/programme/PLAN_2026-12-23.md`. Appendices p, q and s are done. Next: fix the Rule 1 regressions (listed under "Open" below), then `appendix_d_alignment.py`, then `foundations.py`. Brief and acceptance rules: `docs/plan/programme/design/P3_APPENDICES_SQPD.md`. That session does not touch `testground/results/*`, `theories/pm/{results,path_compare}.py`, `tests/testground/*` or `docs/plan/paths/contracts.md`.

Closure search (owner's direction, 2026-12-23: widen the searches, improve and check the geometric solutions, check the master actions, find closed paths)
- **Round 2 is done and no path closes.** Rules `search/CLOSURE_GATES_2.md` (never edit), result `search/CLOSURE_SCORES_2.md`, table in `modelspace/closure_table.py`. The hyperbolic 7-manifold goes furthest without a failure (to K5), on one paper we have not recomputed; it has no SU(3) or SU(2).
- **Round 3 (codimension-7 points) is done: all 35 target classes fail, at all 944 points.** Result `search/CODIM7_SCORES_3.md`. Rules `search/CODIM7_GATES_3.md` (never edit), code `modelspace/codim7_points.py`, scan `scripts/scan_codim7_points.py`, tests `tests/test_codim7_points.py`.
  - Reason: x -> -x commutes with every stabiliser H, so with C -> -C it conjugates the gauge group at the point and keeps 4D chirality. Matter at a flat point is therefore not chiral. The curved cones of the literature escape, because their map inverts Z_k.
  - The scan can be resumed or widened: `python -E -P D:/ClaudeScratch/metaphysica/r3/here.py scripts/scan_codim7_points.py <classes.pkl> <records.jsonl> <out.jsonl> --workers 8` (inputs in `D:\ClaudeScratch\metaphysica\d028`, results in `r3\codim7.jsonl`). The 35 classes take several minutes on a busy machine.
  - The other 185 classes with such points are not scanned (`--all`). The reason does not depend on the class.
  - Open: a discrete C field at the point that differs from its negative, and curved deformations of T^7/Gamma.
- Code: `modelspace/volume_sources.py`, `flux_relaxation.py`, `condensing_loci.py`; `tests/actions_independent/` derives the actions again.
- The S3 scan writes one record per class: `D:\ClaudeScratch\metaphysica\r2\s3.jsonl`, made by `scripts/scan_condensing_loci.py`. Clean and folded loci: a locus is unfolded if `exceptional[0]` equals k - 1 in the D-028 record.
- Lead 1, hyperbolic 7-spaces with singular loci, is not started and has no known example here.
- `moduli_scaling_screen.py` now says "no_de_sitter_minimum" where it said "undetermined".

End goal and route (the owner asked on 2026-12-23 for end goals, status updates and a commit and push per working feature)
- End goal: release R1. One default path, paper and site text that follow the selected path, green suite and CI, then PyPI and the live site.
- Give the owner a short status with the remaining steps after each push.

| Step | What | Rough estimate |
|---|---|---|
| 1 | Phase 3 items 2 to 5: cosmology sections, about 30 section and appendix files, lint, old-path sections | 3 to 5 h |
| 2 | Phase 4 W5 to W9 | 4 to 7 h |
| 3 | W10: build and publish every option | 3.6 to 7.9 h if serial |
| 4 | Phase 5: clean build, five shards, CI, release | 1 to 2 h if green first time |

Notes for the remaining sections
- Dump a section with `python -X utf8 -P D:/ClaudeScratch/metaphysica/sec_dump.py MODULE CLASS OUTDIR` (set `METAPHYSICA_OUT`, `TEMP` and `TMP`).
- A module-level `_REG` is the registry of the first seed. Read the seed per call, as `results_text.live_b3()` does.
- Reuse `cosmology/cosmology_intro_text.py`: `construction_in_force()`, `no_racetrack()`, `calibrated()`, `volume_open()`, `bridges()`, `published_w0_note()`.
- Tests: give each parallel pytest process its own `--basetemp`; sharing one makes unrelated tests fail with FileNotFoundError. Run one process per path case. A certificate render takes 30 s or more per case.
- Typed-value counts, highest first: appendix d_alignment 20, `foundations` 15 (s, q and p are done).
- Always include `tests/test_value_context_audit.py` in the affected tests: a new text module with a bare 144, 288, 125, 163 or 137.036 fails it. `226428e` was pushed with four such literals; `6ff42f8` fixed them.
- A formula's title is its description up to the first full stop, so start the description with a sentence that has no decimal number.
- A test that calls `run()` sets b_3 in the shared `PMRegistry`; give it an instance of its own and restore the old one, as `test_speed_of_light_follows_path.py` does.
- Split each file into three agent jobs (text module, rewrite, test): the text and rewrite jobs reached about 120k tokens each.
- Also noted: the section 4 table types theta_13 = 8.67 (the build gives 4.835); `methodology.py` and `integrity.py` carry "ledger-derived compression ratio" text.

State on 2026-12-23
- `main` is the only branch. Phase 0 is done. No full suite has run on the commits after `d3fa6d6`; only the affected tests have. A clean `--fast` build passed on 2026-12-23 with the layout switch and the path index files, then uncommitted, in the tree.
- **Phase 1 is done** (`580f764`). The 4D action carries the Standard Model and two scalars as declared input, behind `action_matter_sector` and `action_vacuum_sector`. Both set to `none` reproduce the old report. The fork matrix shows no tracked number moving under any of their options. The computed w_a is -0.0587 and the published one is -0.2041; the report states the disagreement and neither is changed.
- **Phase 2 is done.** The layouts are a switch, `layout` (`design/P8_LAYOUT_SWITCH.md`): 10 options, because classes with identical gate outcomes share one. `L0` stays the default and no option moves a tracked number. The build writes `layout.json`. Totals: 31 forks, 98 options. Scores (`2d5303b`, `search/LAYOUT_SCORES_1.md`). `L0` (0 of 5) stays the default only because `L1` and `L2` tie at 1. Never edit the pinned gate files `LAYOUT_GATES_1*.md`, and do not reopen a reading because of its outcome.
- **Phase 3, item 1 is done.** The build step "Write the path status" (`generators/generate_path_status.py`) writes `path_status.json`: the path's standing (default, alternative, no_go), topology, action terms, ladder checks, gates, layout, and every option off the path with its reason and what runs instead. It refuses a ladder or layout report written under another selection. It runs last, so prose generated earlier in a build cannot read this build's file. Prose therefore reads the live ladder terms the file copies, not the file.
- **Phase 3, item 2: `master_action.py` is done.** `gauge/master_ladder_prose.py` writes the 4D action, the field equation and the status sentences from the ladder's 4D step; `tests/test_master_action_prose_follows_path.py` compares them with the status record under all six sector choices. The default field equation no longer has a portal source, and the sign of R now matches the ladder. Use `gauge_sentence`, `sector_sentences` and `parameter_sentence` for the same claims elsewhere. Not regenerated by a build yet. Do not call `master_ladder.report()` in prose: its first call takes 70 s.
- 102 affected test files ran on the `master_action.py` change: all passed except `test_published_formulas_under_ceilings` (see Defects).
- **Phase 3, item 2: the abstract is done** (`b6072fd`). `geometry_narration.generation_route()` gives the n_gen ratio in force; the `construction`, `structure` and `n_gen_route` fragments follow the path everywhere they are used. `core_text` claims the holonomy-G2 metric only when CG.13 holds and the real form allows it, and names CG.5, CG.9, CG.10 and CG.11 only when they hold. On the default path the abstract changed by one phrase ("The model starts from"). Formula (0.1), the beginner text and the text checks in `abstract.py` follow too. 23 affected test files ran: 273 passed, 5 skipped. No build has run on it.
- **Phase 3, item 2: the introduction is done** (`0de7b28`). The core introduction, beginner text and foundations follow the selection, through the new `paper/introduction_text.py`. The extended introduction is pinned text (sha256 in `test_core_paper.py`): it always describes the default geometry, and on another seed, n_gen source or chi_eff route it opens with a note saying so. New fragment `b3_total`; `b3_split` and `chi_eff` are now true on `seed_24`. On the default path two texts changed: the status paragraph (it now names the last published path comparison) and one phrase in the generations foundation. The affected tests passed with `METAPHYSICA_OUT` set to this repo, 63 of them new. No build has run on it.
- **Phase 3, item 2: the results section is done** (`3319938`). H0, w0, their distances from data, the formula rows, certificates and `validate_self` are computed through the new `paper/results_text.py`. The H0 check now fails under `seed_7_joyce`, `ricci_flow` and `kk_bridge`, as it should. The v2.1.0 scorecard is kept as a labelled record beside this build's values. The withdrawn 0.48 sigma claim is gone from the formula rows. The superseded callout names the seed in force. 72 new test cases and the affected suites passed; the lint ceiling failure listed below remains. No build has run on it.
- **Phase 3, item 2: `cosmology_intro.py` is done** (`0f4e1b9`), through the new `cosmology/cosmology_intro_text.py`. b_3, the construction, the certificate rows cited, the bridge correspondence and the published w_0 follow the selection. The shared fragments now call b_3 = 24 "the retired seed" when it is the live seed, in every section that uses them. On the default path only a few phrases changed. 56 new cases and the 37 affected test files passed. No build has run on it.
- **Phase 3, item 2: `baryon_asymmetry.py` is done** (`94156e4`), through the new `cosmology/baryon_asymmetry_text.py`. The number of cycles, eta_b, its distance from data and the status are computed for the seed in force, and `results.py`, `discussion.py` and `integrity.py` quote the same value. eta_b is 6.85e-10 on the default seed, 18.2 sigma from the data; the 1.63 sigma match belongs to the retired seed 24, where Re(T) was tuned. The affected tests pass except the two known defects; no build has run on this change.
- **Phase 3, item 2: `dark_energy_thawing.py` is done** (`041bef4`), through the new `cosmology/dark_energy_thawing_text.py`. The section states w0 as assumed and w_a as fitted for the seed in force, says the CPL line falls below w = -1 in the past (so the pair is not a thawing history), no longer gives Ricci flow as the cause, and tells its w0 apart from the published one. The leakage uses chi_eff = 48 n and is undefined on `seed_7_joyce`. `run()` values did not change. The forks `dark_energy_mechanism` and `dark_energy_betti` carry end-point notes. 121 affected test files: 2637 passed, 342 skipped, 1 failed (the known plotting defect); `tests/testground` 611 passed, 1 skipped, with the blocked files in the tree. No build has run on it.
- **Phase 3, item 2: `predictions_aggregator.py` (Section 6) is done** (`226428e`), through the new `paper/predictions_text.py`. Rows, status words, certificates and gates are computed for the selection in force; build values are bound spans. Withdrawn numbers are gone, among them two typed proton lifetimes, Delta N_eff 0.08-0.16 (the formula gives 0.32) and a phase of 1e-10 rad (the formula gives 4e8). `run()` values did not change. The ordering certificate reads the registry when certificates are collected, because `spectral.hierarchy` is written in Phase 6 of the run, after this module; it now FAILS, since the build publishes two orderings (see "Waiting for the owner"). No build has run on it.
- **Phase 3, item 2: `speed_of_light.py` (Section 5.8) is done** (`4d9589b`), through the new `cosmology/speed_of_light_text.py`. The section says the chain is a fit made at b_3 = 24 (299,792,423 m/s there, 179,077,057 m/s on the default seed) and cannot be a prediction, since c is exact by definition. All seven formulas are FITTED. Three display rows in `FormulasRegistry.py` compute their arithmetic. `run()` values did not change. 66 new cases pass. Of the 60 dependent test files, 39 finished with 985 passed and one failure, the audit, since fixed; a first run over all 60 hit its time limit with no failure up to `test_flux_quantization.py`. No build has run on it.
- **Phase 3, item 2: `appendix_z_terminal_ledger.py` is done** (`31c08c8`), through the new `appendices/appendix_z_text.py`. One computed ledger table replaces the typed b_3 = 24 arithmetic; certificates and gate G03 are live, so most now FAIL on the default seed (closure 307 against 288). The "zero free parameters" certificate FAILS on every seed, because 4040 is a fitted scale. `run()` values did not change. The trees of `c05m-manifold-tax`, `c37cp-strong-cp-lock` and `c42g-gravitational-anchor` stay false off b_3 = 24: correcting them would remove their b_3 root. 68 new cases pass; the related test files gave 601 passed and 17 setup errors, traced to `test_cosmology_wa_fitted.py` leaving b_3 locked in the shared registry and fixed in `6ff42f8`. No build has run on it.
- **Phase 3, item 2: `appendix_h_288_roots.py` is done** (`23415cd`), through the new `appendices/appendix_h_text.py`. The root count is stated as a chosen balance; G03, G06, G08 and two certificates now show as failed on the default path. `run()` numbers did not change. The affected tests pass. No build has run on it.
- **Phase 3, item 2: appendices P, Q and S are done** (`487e314`, `8258a25`; `72a4bc8`; `1e61003`), each through a new `appendix_<x>_text.py` with a `test_appendix_<x>_follows_path.py`. Certificates that evaluate nothing now say OFFLINE. Q says the index of a closed 7-manifold is 0, so chi_eff/48 and b3/8 are not indices; S calls the 125 split and its three residues chosen. For S and Q, `run()` was compared with the old code on five seeds and is identical. No build has run on them.
- **Open: `test_ssot_full_compliance.py` Rule 1 fails on main** (each formula needs 3 or more `derivation.steps`; these have 2): `speed_of_light.py` (pneuma-tensioner-z6), `appendix_h_288_roots.py` (shadow-torsion-sum, sterile-projection-filter, pressure-divisor-formula) and `appendix_z_terminal_ledger.py` (7 formulas). These are regressions from this programme's rewrites (`4d9589b`, `23415cd`, `31c08c8`): the old versions had 3 or more. Restore real steps, not padding, and correct any that were false. Rules 2 to 9 were not run to the end on the whole registry; they pass on P, Q and S.
- Slow tests, one process each: `test_shadow_no_conflicts.py` (a whole fast build into the repo's own `AutoGenerated`; run nothing that reads those files beside it), `test_ssot_full_compliance.py` (6 min), `test_preferred_path_and_switches.py` (13 to 15 min) and `test_switch_search.py` (26 min, with other suites running).
- **Owner rules, 2026-12-23:** reason from the geometry and do not fit; use switches to explore, and leave a note at each end point saying why it fails and why the current path is best. The first lead and its terms are in `design/P8_GENERALIZED_DESCENTS.md`, "Reasons before numbers". The work item is Phase 3 item 6 in the plan.
- **Owner request, 2026-12-23, not started:** a range of seeds, descents and scales as switches, and generalized formulas and simulations with an A/B guard. Proposal and three owner decisions: `design/P8_GENERALIZED_DESCENTS.md`.
- **Phase 4, W2b is done** (`8668480`).
- **Phase 4, W4 is done.** Brief: `design/P9_W4_SWITCHER_BRIEF.md`. Code: `website/js/pm-path-switcher.js` (groups, "change one fork") and `pm-path-context.js` (bar, no-go label, unknown-path notice). Tests T5 (js), T8 and T17 are in `tests/js/`, with a shared fake page in `fake_dom.mjs`.
  - Checked in headless Chromium at 375 and 1280 px on a fixture index: no sideways scroll, no script errors. Not checked: other browsers, a real `/2` index (none is published yet), measured contrast.
  - `python -E -P D:/ClaudeScratch/metaphysica/w4/shot.py` takes the screenshots again. It serves the copy in `w4/site`, so copy changed JS there first.
  - It must not reach the live site before W10 republishes the paths.
- **Phase 4, W7 is done.** `fork_reads.json` has `by_step`, and a failing or tolerated step shows its real time. A partial build (`--only`, `--skip-sims`) keeps the other steps' reads and failures. The code is `src/metaphysica/build_records.py`. `tests/test_fork_read_discipline.py` refuses a look at the selection that `resolve` does not count, unless its ALLOWED list gives a reason.
  - Acceptance: a clean `--fast` build of `020ed8e` plus W7 finished with no failed step, in 703 s on a busy machine. Slowest steps: Run all simulations 180 s (exit 72, not sterile, as before), action ladder 87 s, racetrack pairs 84 s, theory overview 51 s, paper conclusions 49 s. 24 forks are read; 17 of 64 steps read none. Log: `D:\ClaudeScratch\metaphysica\w7\build.log`.
  - Limit of the read audit: the introduction renders its pinned text under `forced(default_geometry())`, so `b3_seed`, `n_gen_source` and `chi_eff_route` count as read on every path.
- D-018: OT18 is done. SP13 and OT13 each moved a published row the decision does not name, so both were reverted. Do not redo them without an owner decision.
- The site repo has 11 uncommitted files. They are build output copied from the engine. Leave them until the next site build.

Unblocked on 2026-12-23
- The owner approved the commits: `e032277` (path patches), `8668480` (path index v2). The follow-up also landed: `STEP_OUTPUTS` covers `layout.json` and `path_status.json`, and gates that publish the boolean True now count as passed (39 of 176 rows in the last build). `tests/testground`: 613 passed, 1 skipped.
- A hook now refuses bare `python`. Use `python -E -P script.py`; `-E` ignores PYTHONPATH, so `D:\ClaudeScratch\metaphysica\r3\here.py` (SCRIPT or `pytest`, then arguments) puts `src` first.

Making a section follow the path (used for the abstract and the introduction)
- Dump the section's text on the default path and on `seed_24`, `seed_7_joyce`, `seed_19_joyce` and `g2_form_convention=all_plus_one`, before and after the edit, and compare. The default text should change only where it was wrong.
- Certificate rows that fail: `seed_24` CG.1-6, 8, 9, 12, 13; `seed_7_joyce` CG.5, 8, 12, 13; `seed_19_joyce` and `seed_31_joyce` CG.8, 12, 13; `all_plus_one` CG.13; the default none.
- `core_text._cert()` takes about 25 s on its first call, so do not call it in `get_foundations`. Use `introduction_text.is_reachable()` and `n_singular()`, and tie them to the certificate in a test (`tests/test_introduction_follows_path.py`).
- Reuse `w0_comparison`, `generations_status`, `moduli_status` and `flavour_gap` from `introduction_text.py`.

Remaining phases
1. Phase 4, `design/P9_PATH_BUILDS.md`: W5, W6, W12, W9, W8, W10. Notes: `D:\ClaudeScratch\metaphysica\w2\handoff.md`. W2 is done (`d6feeff` and the contract commit after it); it has published only synthetic test trees, never a real sweep. A real publish is refused until the build writes `fingerprint` to `build_status.json`. Values can still be borrowed at `website/index.html:503-532`, `Pages/geometry-to-physics.html:31` and `Pages/paths.html:63-64`.
2. Phase 3, items 2 to 5: the rest of the text that follows the path, the lint, and the facts in `docs/claude-context.md`. In `master_action.py` the 13D paragraph still says chi_eff/48 fixes three generations, and certificates, gate checks and `validate_self` still type PASS. `formula-registry.js` (`effective-action-4d`) and diagram 7 of `theory-diagrams.html` now carry fixed notes that hold on every path; they do not follow the path.
3. Phase 5: clean build, five shards, a manual CI start (CI no longer starts by itself), then release R1. Check that the wheel contains `modelspace/data/layout_scores_1.json`: `maturin` is not installed here, so this is unchecked.

Gauge-source step (optional; the scoring did not need it)
- `scripts/d028_gauge_source.py` saves each class and can be resumed: 38 of 92 classes were done at 04:00. Data and log: `D:\ClaudeScratch\metaphysica\d028\`. Check that no copy is running before starting another.

Clean build and full suite
1. Unlink the junction `src/metaphysica/simulations/AutoGenerated` with `cmd //c rmdir` (never delete it recursively: it points at a real folder). Move `AutoGenerated` aside.
2. `METAPHYSICA_OUT=<repo> PYTHONPATH=src python -P -X utf8 -m metaphysica.build --fast --out .`, then `python -P -m metaphysica.simulations.core.fork_implications`.
3. Run the suite in five shards, each with its own copy of `AutoGenerated` as `METAPHYSICA_OUT` (`D:\ClaudeScratch\metaphysica\shards.py`, about 27 minutes). No agent may edit sources meanwhile.
4. The b3-coverage tests read the repo's own `AutoGenerated`, not `METAPHYSICA_OUT`.

S1 chain, after the plan's phases
1. S1-02 chain: L2-04 (the part not waiting on the owner), L2-26, L2-27, L3-05, L4-01 to L4-05, L5-01 to L5-03, L2-15, L2-17, L2-18, L2-23 to L2-25, L2-28, L2-29, L5-04, XP-11a, XP-11c.
2. S1-01, and S1-04 onward, when their files do not overlap.
3. Release R1 when the gates of "Release and publish" hold.

Second opinions (owner, 2026-12-23)
- Gemini may review code, papers and missing geometric options: `scripts/second_opinion.py`, rules in `docs/SECOND_OPINION.md`. Findings are leads to check, never evidence.
- It has not run yet: `GEMINI_API_KEY` is not set. Once it is, start with `--lens closure` on `core/variants/catalogue/*.py` and `design/P8_GENERALIZED_DESCENTS.md`.
- Overview page for the owner: https://claude.ai/artifact/Xsmb773BkXUY5wM7yGt8nY (source `D:\ClaudeScratch\metaphysica\artifact\index.html`).

Waiting for the owner
- **Higgs vacuum energy:** the declared potential gives about -10^8 GeV^4 at its minimum, about 55 orders above dark energy, and the expansion history leaves it out. Declare a cancelling constant (recommended; one more tuned input), or list it as a known failure?
- `GEMINI_API_KEY` in the user environment.
- `L1` or `L2`: they tie, and only a ruling or a new gate fixed in advance can separate them.
- SP13 and OT13: may the extra rows move?
- SP11: `dark_energy_betti` to the live b3 (w0 -0.958 to -0.977). Recommended; held. The 2026-09-06 reason for excluding n = b_2 (a 24.6 TeV racetrack mass) does not hold: Y_7 has no racetrack (CG.5, CG.10). What excludes b_2 is that it counts vector multiplets, and the same count favours the live b_3. The form 1/n stays assumed either way.
- `bulk_D = 26`: ANSATZ or GEOMETRIC. L2-04: remove `geometry.elder_kads` = 24.
- `abstract.py` `run()` publishes typed counts (125, 55, 26, 24, 620 and others). Correcting them moves published values.
- Neutrino mass ordering: `spectral.hierarchy` is normal, `neutrino.ordering` is INVERTED and `particle.hierarchy` is inverted. The registered prediction is normal, and Section 6 now says the build disagrees with itself. Which one should be published?
- Proton lifetime: `proton_decay.tau_p_years` 4.757e34 against `spectral.tau_proton` 1.32e39, and two Super-K bounds (2.4e34 in Section 6, 1.67e34 in the registry). Which pair stands?
- Formula (8.1) publishes 8.0 while the build counts 10 predictions.
- The mirror temperature ratio 0.57 gives Delta N_eff = 0.32, about 2.2 sigma above Planck. Keep it as a stated tension, or retire the ratio?
- `terminal.closure_verified` is published as True while the closure gives 307 against 288 on the default seed. Compute it? The text now says it is typed.
- `cosmology.speed_of_light_derived` is still PREDICTED and `cosmology.spatial_projection` DERIVED, while their formulas are FITTED. Changing them moves the published counts; board item L3-10 retires the rows.
- Gate G72 in Appendix Z publishes True for an integrity hash it does not check. The text says so; no "not evaluated" value exists.
- Torsion pins: 24 or the live b3 (SP14). Section 10 of `design/P8_MODEL_SEARCH.md`.

Defects found, not fixed
- In print, the "Research status" disclaimer (`pm-header.js`, `injectHeader`) is near-white text on a pale box, so it cannot be read. Its colour is an inline `var(--text-primary)`. Fix it with W6, which owns the printed statements.
- With `METAPHYSICA_OUT` unset, `test_export_active_path_only.py` fails on `geometry.k_gimel`, because it reads an older build. It passes with `METAPHYSICA_OUT` set to this repo.
- The design table calls `R` and `psi_kin` in the 4D action reductions; the engine labels them DECLARED, and no 4D term is derived from 26D or 13D.
- The gamma check uses a coupling of sigma to matter that the 4D action does not contain.
- `paper/discussion.py:227` types eta = 0.113, the b3 = 24 value; the live one is `predictions_text.dispersion_coupling()`, 0.035.
- M_GUT is 6.32e15 in the build, while older text quotes 2.1e16.
- Unchecked against sources: the NuFIT values are labelled 6.0 but look like 5.2; the CMB-S4 status and dates; the CHSH figures quoted in Section 6 (Hensen, Giustina).
- `four_face_structure.py` (about 656-711) still publishes the 24.6 TeV Kahler mass argument (`geometry.kahler_over_quintessence_mass`), which needs a racetrack Y_7 does not have.
- `validation/certificate_gates/cosmo.py:70-97` scores w_a against -0.99 +- 0.32, which matches no `established.py` row (0.33).
- `results_text.py` and `established.py:367` call the thawing row a "DESI 2025 BAO-only fit", while the row's own attribution is UNVERIFIED. `tests/test_w0_scoring_anchor.py:78` pairs w0_thawing with 0.33, where the row has 0.067.
- `cosmology.torsional_leakage` is marked DERIVED, but its formula is an assumption. Correcting it moves the published counts.
- `eml_integration.b3_leaf()` caches the first seed, so under `forced()` in one process the EML leg can disagree with the value. A build has one seed per process and is not affected.
- `cosmology_sector_complete.py` still defines eta_b as DERIVED "~6.2e-10". `baryon_asymmetry.run()` registers `cosmology.eta_baryon_geometric` as DERIVED while its definition says CALIBRATED.
- The baryon sector uses chi_eff = 72 on every `b3_seed` option, while the K3 reading 24n gives 24 on `seed_19_joyce` and 48 on `seed_31_joyce`. Compare no seeds on eta_b until this is settled.
- `tests/test_preferred_path_and_switches.py` takes about 13 minutes, nearly all in `test_consistency_does_not_imply_closure`. The commit before this change is slow in the same place. Give it its own process.
- `test_published_formulas_under_ceilings` fails on the repo's `AutoGenerated/formulas.json` (built 2026-12-23 01:43): 13 superseded hits, ceiling 12. None is in `master_action.py`. Recheck after a clean build before looking for the extra one; do not raise the ceiling.
- w_a is published with different values: -0.1525 (`DarkEnergyV16`; in `formulas.json`, `sections.json`, `theory_output.json`, `beginner-guide.json`), -0.2041 (built `parameters.json`) and -0.8165 (stale packaged `data/parameters.json`).
- `dark_energy.py` and `dark_energy_thawing.py` state different breathing-variance reductions (sqrt(21) and sqrt(84)). Each now has its own formula id.
- `GATES_72.json` header still carries roots 288 and chi_eff 72; the build publishes 915 and 144.
- The arithma walker publishes `root_seed: "b3=24"` though the seed is 43.
- The pneuma gate check reports a typed PASS with `b3: 24`. `appendix_g_omega_seal.py` writes P_12 = b3/2.
- `chirality.py` `validate_self` check 4 and gate G17 assert a typed 3.
- `appendix_j_torsion_funnel.py` types 288/125, and `cosmology_sector_complete.py` about line 344 types 163/288.
- `s8_suppression.py` about line 920 matches the b3 = 24 leakage, while the live alpha_leak is 0.5465.
- The seed-blindness checks skip, rather than fail, when a harvest errors.
- `test_optional_plotting_names_the_extra_rather_than_raising_bare` fails on `ed0b944` here: matplotlib is installed but `optional_plotting.available()` says False.
- With `METAPHYSICA_OUT` unset, two tests in `tests/test_free_variable_ledger.py` read the site repo's older build (70) and fail against the live 114. They pass with `METAPHYSICA_OUT` set to this repo.
- With `METAPHYSICA_OUT` unset, `test_core_paper.py`, `test_fork_implications.py` and `test_ssot_full_compliance.py` also fail, on an older build found elsewhere (`KeyError: 'dof'`; 76 deviations against 98).
- The introduction says "The only postulate is the bulk", while its provenance lists several postulates and WA-1. Not changed: the claim predates this work.
- `chi_eff_claim()` still cites singular involutions on `seed_24`, and it and the `chi_eff` fragment use 48 n_gen under every n_gen source.
- "126,748" is still in the built `sections.json` and `theory_output.json`, typed by modules other than `abstract.py`.
- Published text still names a 6D stage: list in `progress/S1-03.md`, P4b-07.

Notes
- Models: Opus 5.6 designs and reviews, Sonnet 5.6 codes, never Fable; at most 3 agents, one target per brief.
- Scratch: `D:\ClaudeScratch\metaphysica`; TEMP and TMP: `D:\ClaudeTemp`.
- Give each agent its own `METAPHYSICA_OUT` copy; shared folders cause races.
- Commits: owner as author and committer, no attribution; `git add -- <paths> && git commit -m ... -- <paths>`.
