# P8 map: the forks as they are

Measured 2026-11-11 by reading code. Nothing was run except a count of `FORKS` (26). The model is speculative and unvalidated. Nothing here is a framework result.
Paths are under `src/metaphysica/` unless stated. LIVE and LABEL below come from reading the code for a branch on the resolved option. No selection was executed, so "LIVE" means a reader branches, not that a number was seen to move.

## Machinery (measured)

- 26 forks, ordered by `_ORDER` in `simulations/core/variants/catalogue/__init__.py:37-62`; the fork and option classes live in `testground/switches/model.py` (Fork fields at :182-198 include `kind`, `stage`, `binding`, `consumers`, `applies_when`).
- Declared `kind` is only `physics` or `policy` (`switches/model.py:182`). It does not say STRUCTURAL or NUMERICAL. The column below is my own reading.
- Option status: ACTIVE, CONSIDERED, DISABLED. Resolve order: override, `forced`, selection file, env `METAPHYSICA_VARIANT_<ID>`, adopted default (`variants/selection.py:277-305`).
- Sweeps: `testground/configurations/enumerate.py` (DFS with requires/excludes pruning), modes assess, reassess, archaeology, single, probe-constraint (`configurations/modes.py:42-50`). Policy forks are never swept (`modes.py:14`).
- A fork gets only a switch on a value that already exists elsewhere (`variants/__init__.py:17-22`). The adopted default is read from CANON or a module switch by a `_x_adopted` function (`variants/adopted.py`).

## Table of the 26 forks

STRUCT = changes a dimension, signature, shadow or time count, internal-space class, gauge source or spinor type. NUM = seed, route or normalisation. Options: A active, C considered, D disabled. Readers: call sites of `resolve("id")` outside `variants/` and `testground/` (grep, one line each, may miss indirect readers).

| id | options | kind | readers, one file:line | live? |
|---|---|---|---|---|
| spectral_index_route | A golden_modulated; D one_minus_2_over_b3, re_t_slow_roll | NUM | 1, PM/cosmology/spectral_routes.py:44 | LIVE |
| h0_route | A odowd_composite; D ricci_flow, kk_bridge | NUM | 2, PM/cosmology/late_time_routes.py:35 | LIVE |
| dark_energy_mechanism | A thawing_quintessence; D mep_11_13 | NUM | 1, late_time_routes.py:41 | LIVE |
| re_t_adoption | A calibrated; D computed_vacuum | NUM | 2, PM/cosmology/baryon_asymmetry.py:168 | LIVE |
| b3_seed | A seed_43_joyce; C seed_24; D seed_7, 19, 31_joyce | NUM seed (fixes b2,b3 of Y7, so near STRUCT) | 3, PM/geometry/b3_path.py:164 | LIVE |
| n_gen_source | A b2_over_faces; C b3_over_dim_O, chi_eff_over_48; D chi_over_24 | NUM | 1, b3_path.py:250, only if `is_explicit` (:249) | LIVE only when set explicitly |
| b3_origin | A derived_joyce_a1; C input_24, arc_flag_stabiliser, d4_root_shell, joyce_twisted_sector | NUM | 2, core/switch_search.py:517 (consistency check only) | LABEL in builds (tests/test_every_fork_accounted.py:25) |
| joyce_contribution_table | A absent; C supplied | NUM | 1, PM/geometry/joyce_contributions.py:83 | LIVE (a gate) |
| g2_form_convention | A octonion_derived; C all_plus_one | NUM | 5, PM/algebra/octonions.py:114 | LIVE |
| flavour_seed_coupling | A follow_seed; C calibrated_24 | NUM | 1, PM/particle/yukawa_derivation.py:913 | LIVE |
| metric_construction | A quadratic_contraction; C hitchin_cubic | NUM | 2, PM/geometry/g2_differential.py:516 | LIVE but no build step calls it (test_every_fork_accounted.py:27) |
| chi_eff_route | A k3_reading; C unruled, constant_144; D seed_dependent | NUM | 5, core/active_path.py:69 | LIVE |
| twisted_norm_convention | A orbit_sum; C orbit_average | NUM | 1, PM/geometry/metric_pairing.py:174 | LIVE but no build step reaches it (test_every_fork_accounted.py:29) |
| lattice_24d | A leech; C niemeier_e8x3 | STRUCT (lattice class) | 1, PM/algebra/leech_lattice.py:335 | LIVE (not checked what it changes) |
| g2_construction | A joyce_orbifold; C fano_tcs | STRUCT (internal-space class) | 1, PM/geometry/g2_closure.py:481 | REFUSAL gate: fano_tcs raises ValueError (:484), so only one path runs |
| moduli_indexing | A b3_clusters; C b2_gauge, cy3_shadow | STRUCT (what the 4 T_i are) | 0 | LABEL (DEAD, test_every_fork_accounted.py:31) |
| bulk_signature | A 24_2; C 26_2, 25_1 | STRUCT (dimension, times) | 0 | LABEL (DEAD, :31; CANON["bulk"] states it) |
| dark_energy_betti | A b3_24; C b3_live, b2_4, ngen_3, chi_over_b3_6, bridges_12, octonion_8 | NUM | 1, late_time_routes.py:55 | LIVE |
| render_policy | A strict; C permissive | NUM (policy) | 1, generators/eml_render_validity.py:198 | LIVE on the render output only |
| theory_uncertainty_policy | A cited_only; C always, experimental_only | NUM (policy) | 1, generators/generate_validation_certificates.py:185 | LIVE on reports only |
| face_genericity | A generic; C all | NUM | 0 | LABEL (DEAD, :33) |
| seed_selection | A wa1_correspondence; C ruling_only | NUM | 1, PM/geometry/closed_geometry/selection.py:52 | LIVE |
| action_bulk_sectors | A none; C undecided, e8xe8_ym, flux_f4, kk_tower | STRUCT (gauge source of the action) | 2, PM/gauge/master_ladder.py:97 (via ITEM_FORKS :59) | LIVE on the ladder bookkeeping only; the bulk terms stay OPEN (catalogue/action.py:51) |
| action_bulk_spinor | A weyl; C dirac | STRUCT (spinor type) | 2, PM/validation/consistency_beacons.py:451; master_ladder.py:97 | LIVE on component counts and OPEN-term lists |
| action_planck_exponent | A exponent_24; C exponent_23, exponent_25 | NUM | 1, master_ladder.py:97 | LIVE (a dimension check passes or fails) |
| action_sign_convention | A mostly_plus_mtw; C mostly_minus | NUM | 1, master_ladder.py:97 | LIVE (weak-field check) |

Counts. LABEL (no reader): moduli_indexing, bulk_signature, face_genericity (3). b3_origin reads only in `switch_search`, not in a build (4 inert in `tests/test_forks_are_wired.py:72-77`). The four STRUCT forks with a reader that changes a computed value: action_bulk_sectors, action_bulk_spinor (bookkeeping only), lattice_24d (not checked), g2_construction (refusal only). No fork today changes a dimension, a shadow count or a time count in any computed value.

## Choices the owner named that have no fork

How the number is held now (measured): `FormulasRegistry._D_ancestral_total = 26` at `simulations/core/FormulasRegistry.py:1228`, `_D_shadow_total = 13` at :1242, `_D_shadow_time = 1` at :1244. `N_SHADOWS = 2` is a literal in `config/constants.py:43` and `config/parameters/bridge.py:123`. `TIME_STRUCTURE = "per-shadow"` and `TIME_SHARED = False` are literals at `bridge.py:128-133`. `_ssot_dim` (`config/registry.py:22`) reads the registry; 34 lines name `D_ancestral_*` (grep). A raw count of lines with the integers 26 or 13 in `src` is 1305 (includes unrelated uses; not filtered).

| choice | exists as | code that must read it to be live |
|---|---|---|
| number of shadows (2 or 3) and their dimensions | literal `N_SHADOWS`, `_D_shadow_*` | `config/constants.py`, `bridge.py` (the 6 `N_SHADOWS` lines), registry dims, plus every code that assumes 26 = 13 + 13 (not enumerated) |
| times: one in the bulk, one per shadow, three | text in `bulk_signature` options (24_2 two times; 25_1 one time); `TIME_STRUCTURE` literal | `TIME_FIBER_SIGNATURE` (`bridge.py:130`), the signature gates, the Lorentzian reflection gate (not checked) |
| bulk dimension up or down | `bulk_signature` (3 options, no reader) | registry dims above; `CANON["bulk"]`; `_bulk_signature_adopted` (`variants/adopted.py:206`) only reads the state, it does not set it; lattice test in `lattice_24d` |
| class of internal space: Joyce orbifold, TCS, G2 with ADE singularities, CY x circle, torus | `g2_construction` (joyce_orbifold, fano_tcs); fano_tcs is refused | `g2_closure.py:481` and every `PM/geometry` module that assumes Y7 is Joyce (`joyce_orbifold.py`, `joyce_resolution.py`, `b3_path.py`); ADE, CY x circle and torus options: nothing found, not checked |
| gauge source: isometries, singularities, lattice, brane stack, extra one-forms | `action_bulk_sectors` (E8xE8 YM, flux F4, KK tower); `moduli_indexing` (b2_gauge) | `PM/gauge/` modules (`orbifold_gauge_scan`, `non_abelian_kk_gauge`, `su3_qcd_gauge`), `master_ladder.py`; no reader for isometry, lattice, brane-stack or one-form sources found, not checked |
| spinor type | `action_bulk_spinor` (weyl, dirac) | `consistency_beacons.py:451`, ladder; Majorana-Weyl or the shadow spinor of `bulk_signature` 26_2: no option |

Notes on text found (measured): `bulk_signature` 26_2 records that 4096 becomes the shadow-pair spinor and that two 14D shadows would break the descent (`catalogue/g2_forms.py:358-365`). The 24_2 option records it fails the even self-dual lattice test (24 - 2 = 6 mod 8, `:344-348`). These are the declared costs, kept as written, not re-derived here.

## Add a fork option today

Steps and files (read from the code, not performed):
1. Write `_x_adopted()` in `simulations/core/variants/adopted.py`; it must read the state that already exists and fail on an undeclared value (see `_bulk_signature_adopted`, :206).
2. Add the `Fork` with `VariantOption`s in a `catalogue/<domain>.py` file; set requires/excludes, `applies_when`, `consumers`, `binding`.
3. Add the id to `_ORDER` and re-export in `catalogue/__init__.py:37` and `variants/__init__.py:61-82`.
4. Add the `resolve("id")` branch in each consumer module. Without it the fork is inert.
5. Tests: `tests/test_forks_are_wired.py` (`_INERT`, `:72`, pinned), `tests/test_every_fork_accounted.py` (`UNREAD_OK`, pinned size 7 at :37), the default-equals-source test, `tests/test_fork_reads.py`, `tests/test_action_forks.py` for action forks.
6. A build writes `AutoGenerated/variants.json` and `fork_reads.json`; the reads test needs that build (`require_build`).

What makes it slow (measured vs assumed):
- Measured: a new option on a LIVE fork needs 4 to 6 files in 3 packages, and pinned counts in two tests that must be edited by hand.
- Measured: a dimension, shadow or time option needs the registry and config literals made readable first; no fork sets them (see above).
- Measured: the reads test is skipped without a build and fails under CI (`test_every_fork_accounted.py` docstring).
- Not measured: the time of one `--fast` build, or of a sweep; `testground/sweep/` and `configurations/store.py` not read.

## Findings that the design must use

- No fork changes a dimension, shadow count or time count in a computed value today; `bulk_signature` has no reader and `N_SHADOWS`, `D_*` are literals (`bridge.py:123`, `FormulasRegistry.py:1228`).
- Three forks are LABEL (moduli_indexing, bulk_signature, face_genericity) and b3_origin is read only by a consistency search; most of the rest are NUM by my reading.
- A fork is a view over a value held elsewhere; a dimension fork must move the SSOT into the fork, which reverses the rule at `variants/__init__.py:17-22`.
- `g2_construction` is a refusal gate: the other option raises, so the sweep sees one path (`g2_closure.py:484`).
- Declared `kind` cannot mark STRUCTURAL; the design needs a new field.
- The sweep engine already prunes with requires/excludes and gates (`enumerate.py`), so structural forks can reuse it.
- Comparison must report every option and rank by consistency first, fit second (`variants/__init__.py:30-37`); no option is adopted by sweep.
- Options on the action forks change only bookkeeping while bulk terms are OPEN (`catalogue/action.py:51`).

## Gaps

- I did not run any selection, so LIVE is not confirmed by a changed value.
- Reader counts come from one regex over `resolve(...)`; readers through `_resolved`, `FORKS[...]` or tables may be missed.
- What `lattice_24d` changes was not read.
- Whether code outside the registry and `bridge.py` hardcodes 26, 13 or 2 shadows was not enumerated.
- No code for ADE singularities, CY x circle, torus, isometry, brane-stack or one-form gauge sources was found, but the search was by name only.
- Where the master action reads dimension and shadow count (`master_action.py`) was not read.
- Sweep cost and build time were not measured.
- The `testground/sweep`, `results` and `decisions` packages were not read.
