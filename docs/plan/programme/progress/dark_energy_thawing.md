# `cosmology/dark_energy_thawing.py`: done in `041bef4`

All ten fixes below and both fork notes are in. What was left is under "Defects found" in `HANDOFF.md`. Kept for the record.

Line numbers are for commit b94c694. "Before" dumps for the default path are in `D:\ClaudeScratch\metaphysica\de\before\default\`. Against the default, `seed_24` differs in 43 lines and `seed_7_joyce` in 41; the `dark_energy_betti` live, `mep`, `plus` and `ricci` selections differ in none, so the text ignores them.

## Fix

1. **First-seed cache.** `_REG.elder_kads`, `_REG.chi_eff_total` and `_REG.n_gen` at 193-197, 673, 678, 958-959, 1259, 1495, 1737-1744 (also "Binomial[4,2]/24" and "0.25"), 1916, 2037, 2141, 2148, 2179. Read `path_b3()`, `results_text.chi_eff()` and the live n_gen.
2. **Stale typed values.** 0.133 at 841 and "13.3%" at 1540 and 2202: the default gives 0.2531. `k_gimel / b_3` = 0.51 at 1187 is the b3 = 24 value.
3. **`_current_epsilon_t()` (1377)** uses `mephorash_chi` = 72 and gives 0.506, so `validate_self` check 5 fails before a run. Use chi_eff = 48n and handle 0 (`seed_7_joyce` makes the leakage undefined; say so). Keep the unresolved 72-or-144 note at 1545-1553; its "0.265" is stale.
4. **"Approaches -1 at high z"** (704-709, 1100-1101) is false: w0 + wa is about -1.587, which crosses below -1.
5. **Seed-bound claims.** Joyce and b_3 = 7 + 3 b_2 (745-755, 852-854, 1015, 1299), and oddness, "not divisible by 4" and FALSIFIED (868-880, 1220-1246, 1274-1304), are wrong on `seed_24`. Use `construction_in_force()`. The EXACT_TOPOLOGY wording "on the adopted seed it is not" is wrong there too.
6. **Certificate wording.** "Derived w0 ... from G2 24-cycle pressure" in CERT_THAWING_W0_DESI; keep `{w0:.6f}` in it.
7. **Beginner text.** "3.5 x", "0.29 sigma_single", "12-Pair" and "b3/2 = pairs" (wrong for odd b3). The 4-Face block at 912-929 is a duplicate. alpha_sample = 0.57 is an ANSATZ, not alpha_leak.
8. **Ricci flow** (707-719, 813-825, 1189-1191, 2062-2066, docstring). A holonomy-G2 metric is Ricci-flat, so it is a fixed point of Ricci flow. No relaxation is established.
9. **DESI w_a "+-0.32"** matches no row. `established.py` has -0.99 +- 0.33 (attribution UNVERIFIED); the loader has -0.86 (+0.23, -0.20). `__main__` prints a DESI w0 of -0.728; the loader has -0.752.
10. **Say it plainly:** the published w0 is not this section's live w0, and thawing is not the selected mechanism under `mep_11_13`. Use `results_text.w0_basis()` and `w0_against_desi()`.

## Constraints

- Only `seed_43` and `seed_24` can build; `run_all_simulations` refuses n_gen != 3. The other seeds are display only.
- Import-time asserts (2094-2116): id `dark_energy_thawing_v16_2`, version "22.0", 8 formulas.
- Tests forbid some literals anywhere in the source, such as "1.0/24.0", "-23/24", "k_gimel", "0.8165" and "0.2041". Search `tests/` before typing a number.
- Pattern: `baryon_asymmetry_text.py` and `tests/test_baryon_asymmetry_follows_path.py`.

## Fork notes to write with it (`core/variants/catalogue/cosmology.py`)

`dark_energy_mechanism` and `dark_energy_betti`. Run each option first. At b3 = 43, `chi_over_b3_6` is 144/43, not an integer. `bridges_12` equals b_2 on the adopted seed. The mass argument for `b2_4` and the sigma figures of `dark_energy_betti` were computed at b3 = 24.
