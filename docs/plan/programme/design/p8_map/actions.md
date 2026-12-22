# P8 map: how generic the actions package is

Scope: `src/metaphysica/actions/` plus the PM ladder that consumes it. Read only; nothing run. Paths are under `src/metaphysica/`. Speculative, unvalidated model: no
framework result is stated here. "Not checked" marks what I did not open.

## 1. What a model is today

Frozen dataclasses, no theory imports (`actions/model.py:1-8`).
- `Field(name, kind, components, mass_dim, chirality)` (`model.py:34-39`). kind is scalar, vector,
  spinor, metric or `form:p` (`model.py:19,29`). Names `R` and `d` are reserved (`model.py:46`).
- `Coefficient(symbol, mass_dim, source, provider)` (`model.py:67-71`). source is INPUT, DERIVED,
  CALIBRATED or OPEN (`model.py:15`). A provider is required unless OPEN (`model.py:76`).
- `Term(id, coefficient, factors, derivatives, sign, open, latex, bilinear)` (`model.py:81-89`).
  factors is a tuple of field names plus `R` and `d`. A term is a monomial, not an operator tree.
- `Action(id, dim, signature, fields, terms, convention)` (`model.py:97-103`). Post-init checks
  sum(signature) = dim, unique names, known factors (`model.py:105-120`). `term_dim` counts R as 2
  and each `d` as 1 (`model.py:125-135`).
- `Check(id, measured, holds, can_fail, source, detail)` (`model.py:51-59`); `can_fail` is set by hand, True in every check read.
- Verdicts: `EstablishedCheck(id, area, ref, needs, compute, max_dim)` and `Verdict`
  REPRODUCED, FAILS, BLOCKED (`established.py:18-47`). BLOCKED means a needed role is absent or
  OPEN (`established.py:86-97`). Roles are fixed: gravity, spinor_kinetic, vector_kinetic,
  gauge_sm, scalar_potential (`established.py:77-83`).
- `InternalSpace(name, dim, ricci_flat, betti, volume_symbol)` and `Reduction(parent, child,
  internal, coefficient_map, signature_change, zero_mode_rule)` (`reduction.py:18-39`).
- `Step(id, action, reduction, correspondences)` and `Ladder(steps)` (`ladder.py:20-30`).
  `Ladder.report` runs `check_action`, `check_reduction` and each correspondence per step, and the
  verdict is the first failing check id (`ladder.py:33-44`).
Not in the model: gauge group, representation content, topology, holonomy, a shadow or time label,
a measure, a boundary or a data target. Gauge content is only a term id prefix: `ym*` or `L_SM`
(`established.py:67-68`).

## 2. Where the action in force is declared

- Not in `actions/`, except small controls (`actions/controls/four_d.py:116,121`).
- PM actions: `simulations/PM/gauge/master_ladder_steps.py`. `action_26` hard-codes dim 26,
  signature (24, 2), `weyl_dim(26)`, and fields G, Psi, A (`form:1`), T, phi (`:97-114`).
  `action_13`, `action_6`, `action_4` pass 13 (12,1), 6 (5,1), 4 (3,1) (`:123-139`).
- The ladder is assembled in `master_ladder.py:164-177` (`build_ladder`) from the option dict
  `OWNER_ITEMS` (`:33-53`) resolved through forks (`ITEM_FORKS` `:56`, `resolve_options`).
  The options cover sectors, Weyl or Dirac, Planck exponent, sign. They do not cover dimension,
  signature split, internal class or gauge source.
- The internal spaces are built in `_internals` (`master_ladder.py:138-145`): "bridge" 13,
  "G2_Y7" 7 with betti {0:1, 1:0, 2:b2, 3:b3}, "KK" 2. The path in force is `b3_path.resolve_path`
  (`simulations/PM/geometry/b3_path.py:145`; docstring: seed_43_joyce, b3 = 7 + 3 b2; body not read).
- Open terms with audit refs: `OPEN_TERMS` (`master_ladder_steps.py:23-38`).

## 3. Functions: dimension and signature as inputs, and hard-coded numbers

Take D or (s, t) as inputs (reusable on any spec):
- `canonical_dim(kind, D)` (`dimensions.py:15`); `dirac_dim`, `weyl_dim`, `majorana_*`,
  `product_spinor_dim(D1, D2)` (`spinors.py:19-57`).
- `weyl_bilinears(s, t)` and `check_spinor_bilinears` (`spinor_bilinears.py:66,167`); `_dimension`
  rejects odd D and s+t < 2 (`:40-45`).
- `zero_modes(fields, n, betti, holonomy)`, `full_betti(betti, n)`, `chiral_index(n, holonomy)`
  (`zero_modes.py:84,36,140`). n and Betti numbers are arguments; Poincare duality is checked.
- `check_reduction` uses `p.dim - internal.dim` and the time counts (`reduction.py:90-96`).
- `euclidean_gammas`, `lorentzian_gammas`, `dirac_compute` (`established_matter.py:36,55,77`) and the gravity checks (p, q from signature, `established_gravity.py:37,132,146,178`).

Hard-coded 26, 24, 13, 12, 7, 4, (24,2), (12,1), Betti, or a family of one kind:
- `zero_modes.py:30-31`: G2_DIM = 7, K3_DIM = 4. `:66-67`: flat moduli n(n+1)/2, G2 moduli = b3.
  `:29,70-76`: holonomy in ("flat", "G2") only; G2 needs n = 7 and b1 = 0. `:99`: G2 gives 1 spinor
  (of dirac_dim(7) = 8). `:133-135`: SU2 needs n = 4. So the internal class is a string tag with
  three cases, not data. CY3 (n = 6, SU3), Spin(7) (n = 8), K3 x T^n, orbifolds have no case.
- `master_ladder_zero.py:26`: `zero_mode_rule_for(..., n: int = 7)` calls `zero_modes(..., "G2")`
  (`:34`). It also multiplies spinor counts by `dirac_dim(child.dim)` (`:36`).
- `established_gravity.py:28`: MAX_SCHWARZSCHILD_DIM = 13 (cost note: D = 13 about 40 s, D = 26
  over 20 min; a comment, not measured here). `:191-198`: the wave speed uses a 4D block
  [t, x, y, z]. `:37-42`: needs p >= 3. The check runs as a skip above max_dim
  (`established.py:121`), so a D = 26 action gets no Schwarzschild verdict.
- `established_gauge.py:33-37`: `sm_gauge_action` builds a 4D action, (3, 1) fixed. `:27-29`:
  `SM_GENERATION` is one SM generation; `anomaly_compute` and `higgs_compute` ignore the action
  and use SU(3) x SU(2) x U(1) (`:102-128`). `maxwell_compute` uses the signature (`:41-45`) but
  `four_d._maxwell_residual` swaps to `x0:n` symbols for n != 4 (`controls/four_d.py:78`).
- `controls/g2_zero_modes.py:26`: Joyce (b2, b3) = (12, 43) as a named example; `controls/kaluza_klein.py`
  is a 4 + 1 metric (`:30-61`, range(4)).
- `master_ladder.py:143-145`: 13, 7, 2 and the names "bridge", "G2_Y7", "KK". `:170-173`: the
  coefficient maps `M13_11`, `M6_4`, `M_Pl_2` are literal strings.
- `master_ladder_steps.py:114,121,129-139`: every Action(..., dim, sig) is a literal chain.

## 4. What a spec must add to describe a path completely

Today a path is (a chain of Actions) + (InternalSpace per step) + (a tag for holonomy).
Missing, with the nearest existing hook:
- Splits: spatial and time counts per shadow. Only `signature_change: bool` exists
  (`reduction.py:36`); item 6 ("how the second time enters") is an unresolved gate that always
  fails (`master_ladder.py:132`, `_item6_gate`). A spec needs: parent (s, t), list of
  shadows each with (s, t), the map of times to shadows, and the shadow count. 26 = 13 + 13 is
  only prose plus `_product_check` (`master_ladder.py:113`, spinor count only).
- Internal class: dim, holonomy or structure group, orientability, compactness, Ricci-flat flag
  (exists), singular-locus treatment ("kept" strata are in `master_ladder_zero.py:57-67`,
  outside the package), supersymmetry count, parallel spinors by chirality (derived today at
  `zero_modes.py:122-137`, by tag).
- Topological numbers: full Betti set (exists as `betti`), plus Euler characteristic, Hodge
  numbers (needed for CY and K3), torsion, fundamental group, flux quanta. None exist. `betti` is
  passed to `Reduction` but `_zero_mode_checks` returns [] when betti is None (`reduction.py:78-79`),
  so the "bridge" (13) and "KK" (2) steps get no zero-mode check at all.
- Gauge source: `GAUGE_SOURCE_CLASS` is a module string, None in PM (`master_ladder_zero.py:21`).
  A spec needs: source class (bulk YM, KK isometry, singular locus, brane), group, rank,
  representation content per generation, anomaly data, coupling map. The package has no gauge
  group type.
- Data targets and tolerances: no field for an observable, a value, a tolerance, a source.
- Status (falsified, withdrawn, no-go) on a path or term: no field.

## 5. Which checks run unchanged on a spec of another dimension

Runs unchanged if the spec supplies a valid Action (measured from reading, not run):
- `check_action`: dimension balance, source named, OPEN only if marked (`dimensions.py:28-44`).
  Uses `action.dim`. Valid for any D.
- `check_spinor_terms` (`spinors.py:65`): D-generic but wrong at two times (its own docstring,
  `:67-73`). `check_spinor_bilinears` is the correct signature-aware check and is not called by
  `check_action` or `Ladder.report` (grep: only tests and a docstring reference it). Gap: wire-in.
- `check_reduction`: dim, time count, coefficient map dimensions (`reduction.py:63-96`). Generic.
  The map is hand-written per step; a generic spec must generate it (Planck mass: M_c^(Dc-2) =
  M^(D-2) Vol, `established_matter.py:110`).
- `field_equations` and `vacuum_checks` (`field_equations.py:87,147`): generic. They raise for any
  term that is not R or one kinetic bilinear (`:59`), so a mass, potential, gauge or flux term is
  refused. `vacuum_checks` needs an explicit factor metric or a named certificate (`:107-136`).
- `zero_modes` and `chiral_index`: generic in n and Betti, restricted to flat, G2, SU2 tags.
- `established_matter.dirac_compute`, `universal_coupling_compute`: generic in D and signature.
- `gravity` checks: weak field, FLRW, Schwarzschild: generic in (p, q) for p >= 3.
  Schwarzschild is capped at D = 13 (`:28`); the cap is a symbolic cost, so a deeper search needs a
  numeric or reduced form (not designed here).

Would not run unchanged:
- Gauge checks: Yang-Mills, anomaly, Higgs are 4D SM only (`established_gauge.py:82-128`).
  The role predicate keys on the term id prefix (`established.py:67`). Another gauge group needs
  new checks, and the gauge source is the open item in PM.
- Gravitational waves: 4D block (`established_gravity.py:191-198`); polarisation count is generic.
- `surfaces.py`: dim 2 only. `kaluza_klein.py`, `four_d.py` controls: dim 4 or 5.
- `master_ladder.established` / `report`: the ROLE_OPEN map names "A4:L_SM" (`master_ladder.py:214`),
  so BLOCKED reasons point at PM ids. Hard-wired to the PM chain.

## Findings that the design must use

1. `Action` has dim and signature as fields and most checks read them, so a model spec of another D needs no change to `Action` itself (`model.py:97-120`).
2. The internal space is a three-case string tag with n pinned for G2 (7) and SU2 (4) (`zero_modes.py:29-31,70-76,133-135`); a generic spec needs data (holonomy group, parallel spinors by chirality, moduli rule), not new branches.
3. The PM chain is literal in `master_ladder_steps.py:114-139` and `master_ladder.py:138-177`; no builder takes (D, signature, split, internal) as arguments.
4. The option dict `OWNER_ITEMS` has no dimension, split, internal-class or gauge-source option (`master_ladder.py:33-53`), so no path can be selected or swept by the existing forks.
5. Gauge checks are 4D SM constants (`established_gauge.py:27-29,82-128`), and the PM gauge source class is None (`master_ladder_zero.py` `GAUGE_SOURCE_CLASS`); that is the largest non-generic part for "forces from geometry".
6. `field_equations` raises on any term but R and one kinetic bilinear (`field_equations.py:59`), so it cannot yet derive equations for a master action with flux, potential or gauge terms.
7. `check_spinor_bilinears` is correct for two times but is not wired into `check_action` or `Ladder.report`; `check_spinor_terms` still runs and is documented as one-time only (`spinors.py:65-73`).
8. Reductions with `betti=None` (bridge, KK) get no zero-mode check (`reduction.py:78-79`); the shadow split (26 -> 13 + 13) is an always-failing prose gate, not a computed test.

## Gaps

1. Not read: the body of `b3_path.resolve_path` and `PATHS` generator beyond the docstring; the path in force is taken from the docstring.
2. Not read in full: `spinor_bilinears.py` internals, `latex.py`, `correspondence.py`, three controls files; test coverage by D not checked.
4. Not run: measured cost of any check above D = 13; the 40 s and 20 min figures are a code comment (`established_gravity.py:28`).
6. Not checked: whether `Reduction.coefficient_map` can be generated automatically for non-product internals (warped, fibred).
7. Not determined: how a falsified path is recorded (no status field) or compared with data (no observable or tolerance type); the data side was out of scope.
