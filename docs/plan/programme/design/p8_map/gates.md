# P8 map: the gates G1 to G6 as code

Speculative, unvalidated model; nothing below is a framework result. Measured = ran `master_ladder.report()` once (default options, seed-43 path). Read = source only. Paths under `src/metaphysica/`. Gates: `PROGRAMME_2026-11-11.md:97-150`.
Speculative, unvalidated model. Nothing here is a framework result. Paths are under
`src/metaphysica/` unless stated. "Measured" = I ran `master_ladder.report()` once (default

## The ladder that runs today
- `actions/ladder.py:33-44`: per step, runs `check_action` (dimensions), `check_reduction`, and the
  step's `Correspondence` list. Verdict = first failing check id, else VALIDATED.
- Chain and steps built in `simulations/PM/gauge/master_ladder.py:157-181` (`build_ladder`):
  26D (24,2) -> 13D (12,1) -> 6D (5,1) -> 4D (3,1). Dimensions, signatures, 13, 7, 2 and the
  Betti set `{0:1,1:0,2:b2,3:b3}` are typed in this file (`:116-121`, `:166-172`), not read from
  a spec. b3, b2 come from `b3_path.seed_values` (path fork).
- `coefficient_map` of each reduction is typed (`:168-170`, e.g. `"M6_4": "M13_11*Vol_7"`); the
  check only compares mass dimension and the Planck relation to it (`actions/reduction.py:57-67`,
  `actions/established_matter.py:110-125`).
- Measured, default options: 9 open terms, 3 failing checks (`nonabelian_gauge_source`,
  `owner_item_6`, `zero_modes:scalar`), established 29 REPRODUCED, 0 FAILS, 16 BLOCKED.
  Matches the programme text (`PROGRAMME:~135`).
## G1: the action is written out and its field equations hold on the vacuum
Existing checks:
- `actions/field_equations.py:91` `field_equations(action)` derives the LaTeX field equations
  for the EH term and one kinetic term per field. It raises for mass, potential and interaction
  terms (docstring `:1-22`). Computed from the action's term list.
- `actions/field_equations.py:130-180` `_ricci_flat`, `_potential_check`, `vacuum_checks`: a
  product vacuum is Ricci-flat by explicit metric (`curvature.ricci_tensor`) OR by a named
  certificate `Check` computed elsewhere (`:132-134`, a G2-holonomy certificate is the stated
  example). An open term makes the check fail as "not evaluable" (`:15-18`).
- Established gravity checks on each action (`established_gravity.py:212-222`): Schwarzschild
  vacuum, weak field, FLRW, waves. Schwarzschild is skipped above D=13 (`:28`; A26 skipped,
  measured). The metric ansatz inside each is built from `action.signature` (`_pq`, `:37`), so
  these run on any dimension in `signature`; they test the EH term of that one action.
Result today: `vacuum_checks` and `Factor` are called only from tests
(`tests/actions/test_actions_generic_closeout.py:13`); not called by `build_ladder` or
`report()` (grep, not checked in other callers outside src and tests). So no step of the
ladder checks that a vacuum solves the 26D, 13D or 6D equations. The 29 REPRODUCED established
rows test the standard forms of GR and the Dirac equation on the action's own EH and kinetic terms.
Missing for any model spec: a vacuum object in the spec (internal space with a Ricci-flatness
certificate computed, not asserted); a ladder step that calls `vacuum_checks`; field equations for
mass, potential and form-field terms. 9 open terms (below) block the full action.
Decided by: computed for EH and kinetic only; the Ricci-flat G2 vacuum is not decided anywhere
in the ladder (read; the certificate route exists but is unused).
## G2: 4D gravity (massless graviton, Newton's constant from the volume)
Existing checks:
- `established_gravity.py:161-174` `weak_field_compute`: linearised Einstein equations give
  `G_12 = 0`, `G_00 = (p-1)/(p-2) laplacian Phi`; `G_N = (p-2)/((p-1)4pi) / M^(D-2)`; in D=4 it
  checks `G_N = 1/(8 pi)` in units of the coefficient. Computed (sympy) from the action's EH term.
  Needs the EH coefficient to have mass dimension D-2 and sign +1.
- `established_gravity.py:200-209` `gravitational_wave_compute`: TT wave speed from linear
  `R_12` is c, and polarisation count equals D(D-3)/2. This is the massless-graviton test on a
  4D block of the same action; it does not see the Kaluza-Klein tower or the moduli.
- `established_matter.py:110-125` `_planck_compute`: `M_c^(Dc-2) = M^(D-2) Vol`, on the typed
  `coefficient_map`. `controls/kaluza_klein.py:123-135`: `G_4 = G_5/(2 pi L)` on a circle,
  symbolic, a control for the method only (not PM).
Result today: all four gravity rows REPRODUCED on A13, A6, A4 (A26 skips Schwarzschild; the
others measured REPRODUCED, 0 FAILS). The Planck relation is REPRODUCED for each reduction.
Missing: a numeric Newton's constant from the volume of the internal space of the spec (the
volumes have no values here); a spectrum check (lowest graviton mode zero, gap to the tower);
a stage with a KK space: PM declares none (`master_ladder.py:121`, `InternalSpace("KK",2,...,None)`).
Decided by: computed for form and dimension; no value is checked. The 2D "KK" step is a label.
## G3: forces from the geometry (non-abelian SU(3) x SU(2) x U(1), sourced by the action)
Existing checks:
- `simulations/PM/gauge/master_ladder_zero.py:70-82` `nonabelian_gauge_source`. FAILS today
  (measured): "no source". It holds only if PM declares no SU(3)/SU(2) content, or a class is set
  in `GAUGE_SOURCE_CLASS` (`:20`, a module constant, `None` today). Content is found by
  searching field names for "SU(" and open-term audit text for "SU(3)"/"SU(2)" (`:48-59`):
  a string match, not a computed gauge algebra.
- Same function calls `active_scan` (`:62-67`) -> `geometry/orbifold_gauge_scan.py` (D-028 scan of
  the active Z2^3): measured gauge `SU(2)^12`, `b1 = [3]` adjoint chirals (non-chiral),
  `has_su3_su2 = False`, kept (b2,b3) = (0,7). This is a computed fact about the orbifold. It
  shows the adopted orbifold, with its A1 loci kept, gives no SU(3) and no chirality.
- `zero_modes.py:80-103` `zero_modes`: vectors = `b1` (0 for full G2); scalars = `b3` moduli
  (G2) ; p-forms give b_k lower forms. Computed from Betti numbers and holonomy.
  The 6D child (`master_ladder_steps.py:106-109`, `_simple`) declares only a metric and a
  spinor; the 13D parent has no form field (`:106-109`). So the A26 field `A` (form:1) and its
  open `ym` term never reach 6D, and no non-abelian sector can be sourced by the action as built.
- `established_gauge.py:131-141` Maxwell, Yang-Mills (SU3, SU2, U1 structure constants),
  anomaly, Higgs checks. Measured: BLOCKED on all four actions, because the gauge term is open
  (`A4:L_SM`, role map `master_ladder.py:~196`). Computed only on the control action
  `sm_gauge_action` (`established_gauge.py:32-37`, SM-like, closed, typed).
Missing: a gauge-algebra object computed from the internal space (isometry, singular loci, a
bundle) for any spec; `GAUGE_SOURCE_CLASS` replaced by a computed class; a check that the
algebra contains su(3)+su(2)+u(1) (matching on structure, not names).
Decided by: a computed Betti rule plus a module constant `None` and a string search. The gate is
decided FALSE by a typed `None`; it cannot be decided TRUE on any spec today.

## G4: chiral fermions in three generations, anomaly-free
Existing checks:
- `zero_modes.py:131-156` `chiral_index`, `chirality_check`: n_+ - n_- of parallel spinors
  (flat 0, G2 0 as odd dimension, SU2 K3 = 2). Computed from a table of holonomy. Used only in
  `tests/actions/test_chiral_index.py:7-23`; not in `build_ladder` (grep). G2 gives 0: no chirality.
- `established_gauge.py:89-107` `anomaly_sums`, `anomaly_compute`: six anomaly sums on the typed
  list `SM_GENERATION` (`:28-29`; Q,u^c,d^c,L,e^c with charges typed). Passes by arithmetic on
  the standard model content, with `control_anomaly_missing_e_c` a failing control. The content is
  not read from the action or from the zero modes. BLOCKED on A26..A4 (measured).
- Generations: `b3_path.py:208-233` `n_gen_report`: `n_gen = b2/n_faces` (`n_faces = 4` typed,
  "derived: moved coordinates of an involution") or `b3/8` (`dim_o = 8` typed). On the seed-43
  path b2 = 12 gives 3 (read from `master_ladder`'s `betti` and `seed_values`; the 12 is from
  the `nonabelian_gauge_source` detail, measured). `simulations/core/active_path.py:55-72` only
  rejects a non-integer count. `config/constants.py:112-114` returns the stored value. This is a
  ratio of a Betti number to a typed number, not an index.
Result today: none decides G4 from the action. The only chirality check on G2 says no
chiral index (read; run in tests, not measured here). Three generations is a typed ratio.
Missing: a family index for the actual internal space and bundle; chiral content per
gauge rep from the zero modes; anomaly sums computed from that content, not `SM_GENERATION`.
Decided by: typed list and typed divisors; not by the action.

## G5: a prediction an experiment can rule out, named with the experiment
Existing: no ladder check. Falsifiability is carried by registries outside `actions/`
(not checked in this map: `config/constants.py:218` holds a `status` label and `sigma` per
constant, e.g. `n_gen` is labelled DERIVED with sigma 0.0). Missing: a field on each model spec
that lists predicted rows, the experiment, and a kill condition, and a check that each named row
is computed from the spec (not an input, calibrated or fitted row). Decided by: label.

## G6: agreement with data within tolerance
Existing: scoring and chi2 live in `build.py`, `generators/headline_stats.py` and
`simulations/data/experimental_data_loader.py` (grep only, not read). Programme text records:
chi2 2.24e9 over 63 rows, one quantity scored twice, a UNIT_CHECK row at 402,385 sigma
(`PROGRAMME:~139-144`, taken from the programme, not re-measured). Missing: the tolerance
(2 sigma, 3 sigma cap, p >= 0.01, trials correction) as code on spec-level rows; the
input/predicted split enforced; the number of paths tried carried into the p-value.
Decided by: a label (row status) and a headline chi2 that the programme itself calls not clean.

## Open terms and failing checks of the action in force
Measured (`report()`): 9 open terms (`master_ladder.py:184-193`, reasons `master_ladder_steps.py:25-47`)
- `A26:xi_R_phi2`: phi dimension 12 against g_s = e^phi (item 8).
- `A4:L_SM`: SU(3)/SU(2) sources OPEN, D-011. `A4:L_portal`, `A4:L_DM`: named, not defined.
- `undefined:rho_breath`, `undefined:OR^i` (L_bridge row), `undefined:V_bridge`, `undefined:V_face`,
  `undefined:V_tor` (double counting or no definition).
Dropped, not resolved: if item 1 = "none" (the default value of item 1 was not printed; inferred from the missing terms) `_apply_sectors` removes `ym`, `kT`, `V`, `L_bridge`, `L_C`, `V_face` (`master_ladder.py:150-155`); Weyl drops `psi_mass`, `psi_quartic` (`master_ladder_steps.py:96`). Read from code.
3 failing checks:
- `owner_item_6` (13D): constant `("unresolved", False)` (`master_ladder.py:134-136`); it can not be
  true; a typed failure that stands for a missing ruling on where the dropped time goes.
- `zero_modes:scalar` (6D): expected 43 (b3 moduli), child `A6` declares no scalar (`reduction.py:82`).
- `nonabelian_gauge_source` (6D): see G3.

## Findings that the design must use
- G3 is decided FALSE by a module constant (`GAUGE_SOURCE_CLASS = None`, `master_ladder_zero.py:20`) and a string match on "SU(", not by a computed gauge algebra.
- `owner_item_6` is a constant False (`master_ladder.py:134-136`); `zero_modes:scalar` fails because the 6D child declares no scalar.
- The 13D, 6D and 4D actions carry only a metric and a spinor (`master_ladder_steps.py:106-109`), so the 26D form field `A` and its open `ym` term cannot produce a gauge sector below 26D.
- The Planck-mass relations are checked against a typed `coefficient_map`; volumes are free symbols with no values, so no Newton's constant is computed (G2 form only).
- `vacuum_checks` (Ricci-flat certificate route) and `chirality_check` exist but only tests call them; the ladder never checks a vacuum or a chiral index.
- The adopted G2 route has chiral index 0 (odd dimension) and, with its A1 loci kept, the orbifold scan gives SU(2)^12 with no SU(3) (`has_su3_su2 = False`), non-chiral.
- Anomaly cancellation and `n_gen = b2/4` use typed lists and divisors (`SM_GENERATION`, `n_faces = 4`), not zero modes of the action.
- Checks that already take `dim` and `signature` from the action (gravity rows, `zero_modes`, `reduction_dim`) can be reused as generic code; `Check.can_fail` and BLOCKED/NOT_EVALUABLE style verdicts exist (`established.py:18`).

## Gaps
- I did not read `build.py`, `headline_stats.py` or the data loader, so how G6 chi2 is formed is not checked.
- `orbifold_gauge_scan.py` was not read; the SU(2)^12 result is quoted from the check detail.
- Whether a graviton-mass or KK-spectrum check exists outside `actions/` (`config/core_formulas.py:759` labels the KK graviton mass OPEN) was not followed up.
