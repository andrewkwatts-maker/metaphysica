# Default master action: gravity, declared matter, expansion

Owner rulings D-031 to D-033 (2026-12-23). The action *contains* the Standard Model; it does not *derive* it.
`GAUGE_SOURCE_CLASS` stays `None` and `nonabelian_gauge_source` keeps failing.

## 1. The 4D action on the default path (mostly plus)

| Term id | Lagrangian term | Coefficient source | Origin |
|---|---|---|---|
| `R`, `psi_kin` | as today | DECLARED | reduction |
| `ym_su3`, `ym_su2`, `ym_u1` | -(1/4) F^2 | INPUT g3, g2, g1 | declared_sector |
| `kin_Q`, `kin_uc`, `kin_dc`, `kin_L`, `kin_ec` | chiral kinetic, 3 copies | DECLARED | declared_sector |
| `higgs_kin`, `higgs_mu2`, `higgs_lam` | -\|DH\|^2 + mu^2 \|H\|^2 - lam \|H\|^4 | INPUT | declared_sector |
| `yuk_u`, `yuk_d`, `yuk_e` | -y f f^c H + h.c. | INPUT | declared_sector |
| `L_nu_mass` | none written | OPEN | Majorana or Dirac is undecided |
| `sigma_kin`, `sigma_mass` | -(1/2)(d sigma)^2 - (1/2) m^2 sigma^2 | INPUT m_sigma | declared_sector |
| `chi_kin`, `chi_V` | -(1/2)(d chi)^2 - V0 exp(-lam_chi chi / M_Pl) | INPUT, FITTED values | declared_sector |

- sigma is the canonical fluctuation of log(Vol_7 Vol_2). The reduction gives it no potential (Y_7 x K_2 is Ricci-flat), so its mass is an input.
- chi is minimally coupled: no coupling to matter. That is an assumption, stated wherever chi is shown.
- `L_portal` and `L_DM` have no definition. They are left out of the default (D-029 ruling 3) and listed under `not_covered`, with neutrino mass, dark matter and the matter asymmetry.
- `Psi` stays as the reduced bulk field. It is not identified with any Standard Model fermion.
- The sign of a scalar kinetic term follows the convention option. The F^2 and potential signs do not.

Declared parameters: 19 for the Standard Model with massless neutrinos (3 gauge, 9 Yukawa, 4 CKM, mu^2, lam, theta_QCD = 0 with no term written) and 3 for the scalars (m_sigma, V0, lam_chi). The report lists each by name.

## 2. Switches (28 -> 30 forks)

| Fork | Options | `none` means |
|---|---|---|
| `action_matter_sector` | `sm_declared` (default), `none` | today's action: `A4:L_SM`, `L_portal`, `L_DM` OPEN |
| `action_vacuum_sector` | `two_scalar_potential` (default), `constant_lambda`, `none` | no scalar term, zero potential |

`constant_lambda` keeps the heavy sigma and replaces chi by a constant -V0, because Cassini excludes a massless sigma on either option. With both forks at `none`, `report()` must equal today's report apart from the new keys.

## 3. Engine

- `Field.rep`: optional (dim SU(3), dim SU(2), Y); `Field.copies`: default 1. `anomaly_compute` reads the action's own Weyl fields when any carries a `rep`, and `SM_GENERATION` only for the control action.
- `Term.origin`: optional, `declared_sector`. `Term.function`: optional, `exp`; then the factors are the dimensionless argument and add no mass dimension.
- New verdict `HOLDS_BY_INPUT`: the check holds, and some needed role is supplied only by closed `declared_sector` terms. It is never added to `REPRODUCED`. `established_counts` gets the new key.
- `field_equations`: several matter kinetic terms; a scalar with closed potential terms gives Box phi = dV/dphi, V varied from the terms; the Einstein source includes -G_MN V. Gauge-covariant kinetic terms give D_mu F^{mu nu} = J^nu with the charged fields named; Yukawa terms enter the spinor and Higgs equations. Anything else still raises. An OPEN term still raises.
- `_spoils_vacuum`: an `exp` term spoils the vacuum (V and V' are both non-zero).

## 4. Consistency checks, each with a control that must fail

| Check | Holds when | Control |
|---|---|---|
| `declared_anomaly` | all sums over the action's own fields vanish, copies included | drop `ec` |
| `ppn_gamma_declared_mass` | \|gamma(r) - 1\| <= Cassini bound, gamma(r) = (1 - a e^{-m r})/(1 + a e^{-m r}), a = n/(n+2), n = 9, r = the Sun's radius | m = 0 gives gamma = 1/(n+1) = 0.1 |
| `no_ghost` | every closed bosonic kinetic term has the healthy sign in the convention | flip chi |
| `stable_minimum` | sigma: V'' = m^2 > 0 at 0; Higgs: minimum at v^2 = mu^2/lam, lam > 0 | lam < 0 |
| `epoch_order` | radiation, then matter, then acceleration today (section 5) | V0 = 0 never accelerates |

m_sigma = 1e5 GeV is a declared choice, not a derivation. Every value above about 1e-2 eV gives the same verdicts here. This one also decays before nucleosynthesis for a gravitationally coupled scalar. The bound is read from the package's data source. If there is none, add it with its citation (Bertotti, Iess and Tortora 2003: gamma - 1 = (2.1 +- 2.3)e-5).

## 5. Expansion: `PM/cosmology/scalar_background.py`

Pure functions, no registry. Units: H0 = 1, reduced Planck mass = 1, N = ln a. Solve phi'' + (3 + H'/H) phi' + V_phi/H^2 = 0 with 3 H^2 = rho_m + rho_r + phi'^2 H^2/2 + V, from a = 1e-6 with phi' = 0 (frozen).

- Inputs: Omega_m, Omega_r, w0. V0 is fitted to 1 - Omega_m - Omega_r, and lam_chi to w0. Both are FITTED.
- **w_a is an output.** Return w_a = -dw/da at a = 1. Never fit it, and never choose the potential by it.
- Also return w(z), Omega_DE(z), the redshift where acceleration starts and matter-radiation equality.
- Limits: lam_chi = 0 matches LambdaCDM (E^2 = Om a^-3 + Or a^-4 + OL) to 1e-6. w0 <= -1 raises, except the exact -1 of lam_chi = 0. No solution raises.
- Expected from thawing in general: w_a about -1.5 (1 + w0), so near -0.06 at w0 = -0.958, against the published -0.204. Publish the difference; change neither.

## 6. What must not move

No published number moves (D-018 kill condition). New rows are additions. The path digest and fork counts change because two forks are added: update those pins to the new measured values in the same commit and name them there.
