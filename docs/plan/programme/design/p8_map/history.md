# P8 map: the project's own candidate families (history)

Read only. Speculative, unvalidated model: no framework result is stated here. Sources are the
split idea rows of the P7 pass (scratchpad `p7try/rows_*.md`, built from the lane files in
`docs/plan/programme/ideas/`). Row ids (CC-, E38-, E09-, E10-, E11-, ED-, EPR-, S11-, 12a-, 12b-,
26A-, 01b-, S2606-, S7-, SD-, SI-) are the lane row ids. Commit hashes are the first-seen
commits the rows give. I did not re-open the commits. Forks live in
`src/metaphysica/simulations/core/variants/catalogue/` (called `cat/` below). "Today" = fork option
or none. Bug or physics: B = the reason was a code or bookkeeping bug, P = a physics or maths
obstruction, A = an argument or ruling only, ? = the record does not let me tell.

Measured by me: `cat/g2_forms.py` declares `bulk_signature` at :329 with options 24_2 (:336, adopted),
26_2 (:352), 25_1 (:365). The shadow count, the time count and the dimension of the shadows are
not fork ids: the fork file ids are joyce_contribution_table, g2_form_convention,
g2_construction, moduli_indexing, bulk_signature (g2_forms.py:19,77,180,244,329). Other fork ids
seen: re_t_adoption (cosmology.py:170), chi_eff_route (g2_metric.py:106), face_genericity
(policy.py:102), b3_seed (seed.py:20), n_gen_source (seed.py:120). The four `action_*` fork ids come from rows E10-17..20, not re-opened.

## 1. Bulk dimension and signature

| Candidate | Source | Status then | Reason | B/P | Today |
|---|---|---|---|---|---|
| 26D (24,2), one time per shadow | dca1fc1; E10-01 | ADOPTED (ruling 2026-08-31) | only reading where shadows stay 13D (12,1); costs recorded in g2_forms.py:339-346 | A | fork 24_2 |
| 28D (26,2) | dca1fc1; E10-11, EPR-05 | not taken (recommended 2026-08-20) | breaks 26 = b3+2; passes lattice mod 8 and Bars-Kounnas d=28 (g2_forms.py:352-361) | A | fork 26_2 |
| 26D (25,1), one time | dca1fc1; E10-12 | not taken | passes mod 8 and Leech II_25,1; abandons two-time (g2_forms.py:365) | A | fork 25_1 |
| 27D (24,1,2) shared time + (0,2) sampler | EPR-01; E10-10; ED-02 | RETIRED | b3+2 and b3+3 both "forced"; shadows sum to 25 not 27; spinor non-chiral | P (arith, chirality) | none |
| 27D (26,1) with central sampler | E10-09; 01b-12; S2606-01 | superseded, retired | "no 27D option in current_forks" (B:1889) | A | none |
| 25D (24,1) as bulk | E10-08; EPR-02; S7-05 | RETIRED | mislabel: (24,1) is the physics core | B (label) | none |
| 12D (10,2) Bars two-time | E10-02 | superseded | "severe causality paradoxes" | A | none |
| 13D (12,1) bulk, CY4 internal | E10-05; S11-01 | superseded | 13 - 8 = 5 not 4 (B:1846) | P (count) | none |
| 14D x 2, two (12,2) halves, shared 2 times | E10-07; S11-30; S11-31 | WITHDRAWN (owner ruling) | "contradicts MASTERPLAN2 and the user's clarification" | A | none |
| D_bulk = D_crit = 26 as the reason | E09-04; SI-04; S7-06 | WITHDRAWN | two-time critical dimension is 27-28 (Bars-Kounnas hep-th/9705205, source_unverified, cited in DPC:97) | P (literature) | prose only |
| 26 = 24+2 as two times | E38-11; EPR-16 | refuted by argument | it is 24 transverse + a lightcone pair; "+2" has three inconsistent readings | A | prose only |
| (26,1) with Cl -> 4096 | ED-04 | refuted | Cl(26,1) gives 8192 | P (arith) | none |
| Bars-Kounnas 27D (25,2), 28D (26,2) | SI-15; 12b-04 | refuted for three times | 27D total does not buy D_crit for three times | P | 28D only |

Open obstruction on the adopted bulk: 24 - 2 = 6 mod 8, "left unanswered" (E09-06; g2_forms.py:344-346).

## 2. Number and dimensions of shadows

| Candidate | Source | Status then | Reason | B/P | Today |
|---|---|---|---|---|---|
| Two 13D (12,1) shadows, 12 bridge pairs | E09-07, SD-04 | ADOPTED | per-shadow 13 = 4+7+2 (ED-17) | A | not a fork |
| Two 14D (13,1) shadows, 13+13+2 from II_26,2 | E38-07; EPR-08 | never implemented | each dim G2 = 14; "needs a 7->4 reduction that does not exist" (cdc47b5) | P | in 26_2 text only |
| 13+13+2 partition "derived from the lattice" | E38-08; EPR-07 | derivation WITHDRAWN | reverts to a motivated choice (d8ad6d1) | A | prose |
| One 24D (23,1) shadow (Sp(2,R) gauge fixing) | S7-09; E09-05; EPR-12 | refuted as a two-shadow source | gauging (24,2) gives one (23,1), not two (12,1) | P | none |
| Three shadows, 24 = 3x8, (24,3) | S7-10; SI-10; SI-13 | FALSIFIED | 8 space dims cannot hold G2(7) + 3 visible | P | none |
| Four shadows, 7D (6,1) each | S7-12; SI-11 | refuted | 0 left after G2, "short by 4" | P | none |
| (8,6,6,6) face clustering | SI-20 | FALSIFIED | 26 partitioned, Golay code lives on 24 | P | none |
| 1 observable (5,1) + 3 shadow (3,1) branes, RS warp | B:636 (v6.2); CC-55; 12a-19; 26A-08 | superseded, constants kept | renamed to one shadow + Z2 mirror (B:637); `config/constants.py:65-69` still holds N_SHADOW_BRANES = 3 (measured) | A | none |
| Dual shadows, Z2 mirror, 8 branes | S11-20; S11-19; 12a-23 | superseded or removed | "72+72" text replaced (78bcb217); 8-brane page removed as speculative | A | none |
| (12,0) spatial shadows over shared time | CC-54; E11-36 | RETIRED | "nothing reads it" (bridge.py:133) | A | none |
| Shadows as Horava-Witten walls | SD-05; SI-68; E10-32 | refuted | walls 25D, shadows 13D; AKM spectra non-chiral (source_unverified) | P | none |
| Nahm's theorem against 13D (12,1) for spin <= 2 | E38-25; EPR-23 | recorded obstruction, unruled | "afflicts the framework equally" | P (source_unverified) | prose |

## 3. Number and placement of times

| Candidate | Source | Status then | Reason | B/P | Today |
|---|---|---|---|---|---|
| Two times, one per shadow | E10-01; EPR-03 | ADOPTED; STRUCTURAL_CHALLENGED | one-time-per-shadow is the only reading under (24,2) | A | via 24_2 |
| One shared unified time (24,1) | E38-02; EPR-11; S2606-06 | superseded 2026-08 | odd-D Cl(24,1) cannot give chirality (36484fb) | P | via 25_1 only |
| One shared time + (0,2) sampler | ED-13; EPR-01 | superseded | sampler recast as timelike | P | none |
| Three times (27 = 3 + 24, J3(O)) | E38-06; S7-13; SI-14 | refuted | breaks D_crit, chirality, Sp(2,R) | P | none |
| Second time compact (circle) | E11-22 | refuted | tachyonic tower m^2 = -n^2/R^2 (ASD:53) | P | none (planned `second_time:compact`) |
| Second time non-compact product | E11-23 | refuted | Vol_13 diverges (ASD:54) | P | none (planned) |
| Second time removed by Sp(2,R) | E11-24; E09-05; EPR-12 | in force only as ASSUMPTION; ghost appeal WITHDRAWN | action has no Sp(2,R) structure (ASD:56) | P | none (planned `sp2r_in`) |
| Second time dropped in 26 -> 13, no ruling | ED-16; SD-07 | open | owner item 6 fails under every option (MAS:21) | ? | none |
| Weyl kinetic term, Hermitian form at even t | E11-16 | now FAILS, option kept | Hermitian bilinear exists iff t odd (ASD:19) | P (computed) | action_bulk_spinor:weyl |

## 4. Internal space

| Candidate | Source | Status then | Reason | B/P | Today |
|---|---|---|---|---|---|
| TCS G2 "#187", (b2,b3) = (4,24) | E38-20; EPR-24; SD-09; SI-31 | RETIRED; refuted | Crowley-Nordstrom parity: 4+24 even; TCS b3 floor 71-155; "#187" in no published list (source_unverified) | P | fano_tcs (g2_construction) |
| Fano-pair TCS as Y7 | ED-29; E10-23 | refuted; "REFUSED (D-023)" | no cited building blocks | P | fano_tcs |
| Joyce T^7/(Z2)^3 resolution (12,43) | E10-21; SD-11; SI-40 | ADOPTED | hypotheses measured (g2_closure); Gamma forced by phi | P (computed) | joyce_orbifold; b3_seed seed_43_joyce |
| Joyce (7,24), (4,27), (5,26), (4,19) | E38-22; EPR-26 | not implemented | (4,24) unreachable (SI-33) | P | b3_seed seed_19/7/31 only |
| Joyce Example 4, b2=8+l, b3=47-l | S7-39; SD-13; SI-42 | unknown | "choice left to author" | ? | seed options |
| CY4 (h11=4), F-theory | S11-06..10; 12a-08 | superseded by G2 | 13-8 = 5; (2,3) in CP^5 is a 3-fold | P (arith) | none; prose |
| G2 x S1 | S11-05; 12a-09 | refuted | holonomy Spin(7), not SU(4) | P | none |
| CY3 x S1/Z2 | CC-48; 12a-07; S2606-11 | comment only, never built | none given | ? | moduli_indexing:cy3_shadow is the nearest |
| Residual 2D space S^2 | E11-19 | refuted | R = 2/r^2 needs flux | P | none (planned `residual_space:s2`) |

## 5. Action terms

| Candidate | Source | Status then | Reason | B/P | Today |
|---|---|---|---|---|---|
| Minimal Weyl action M, Weyl 4096, R_26 | E11-06; ED-19 | in force | common core of A, B, E | A | action_bulk_sectors:none; weyl |
| Dirac 8192 bulk spinor | E10-18; SD-69 | superseded, evaluable | Psi-bar Psi = 0 for one Weyl spinor | P | :dirac |
| Statement A: mass m and (Psi-bar Psi)^2 | E11-01; E11-18 | retired | vanish for Weyl; earlier reasons "wrong at two times" | B (the 2026-11-01 reasons) | none |
| B: bulk E8xE8 YM | E11-02; ED-71 | retired | no 26D anomaly argument | A | :e8xe8_ym |
| C: two-layer OR, V_bridge, V_face | E11-03; 01b-46; S7-67 | superseded | terms undefined | A | none |
| D: F4 flux, V_tor, KK tower | E11-04 | retired; readmission candidate | F4 is an 11D object | A | :flux_f4, :kk_tower |
| E: master-action-27d | E11-05 | retired id | cites withdrawn D_crit | A | none |
| Planck exponent 23 or 25 | E11-09; CC-67 | superseded | dimension check fails | P | exponent_23/25 |
| Mostly-minus signs | E11-10; CC-68 | superseded | weak-field sign check FAILS (found by E1) | B (sign) | mostly_minus |
| Minimal action as complete theory | E11-25 | FALSIFIED | gamma 0.1 vs Cassini 2.1e-5 (ASD:77-80) | P (data) | none |
| Cross-shadow C3^F_A^F_B | E38-40; S7-24; ED-69 | FALSIFIED | degree 7 on a 13-manifold, short by six | P | none |
| Cross-shadow phi^F_A^F_B, 42 of 210 | E38-37; ED-68; SI-69 | in force, flat R^7 only | resolved at stated scope | A | prose |
| Reflection-positivity shadow-swap gate | E38-34; EPR-39 | MARGINAL_VACUOUS | zero matrix passes trivially | B (vacuous gate) | none |

## 6. Gauge source

| Candidate | Source | Status then | Reason | B/P | Today |
|---|---|---|---|---|---|
| Smooth Y7 gives U(1)^12 only | E10-30; ED-70 | in force; nonabelian source OPEN | fails under every option (MAS:21) | P | none |
| SU(3)xSU(2) from A2/A1 loci, order-3 classes | E10-29; S7-60 | nothing adopted | necessary-condition filter only | ? | none |
| SU(3) from A2 loci on a TCS | SD-56 | refuted | active manifold has 12 A1 loci only | P | none |
| Non-abelian from the metric on Y7 | E11-26 | refuted | no Killing vector, b1 = 0 | P | none |
| sin2 theta_W geometric 0.2319 | E38-59; SD-66 | FALSIFIED | COMPUTED_FAIL vs PDG | P (data) | none |

## 7. Candidates most worth running again after the bug fixes

1. 28D (26,2) and 26D (25,1) as full paths. Both exist as forks (g2_forms.py:352,365), both
   were never evaluated end to end, and the 26_2 case carries the one lattice argument the
   adopted case lacks. Test the 26_2 descent with 14D shadows, since 14 - 7 = 7 is the stated
   break.
2. Even-t Weyl action (E11-16, E11-17). Its failure was a computed bilinear fact. Re-run both
   kinetic forms across bulk signatures: it separates a bug from a no-go.
3. Mostly-minus, exponent 23 and 25 (E11-09, E11-10). These were cut by checks that carried a
   known sign bug (E1). Re-test now the sign check is fixed.
4. Three and four shadows with other partitions (S7-10, S7-12). Falsified by counting at fixed
   G2 internal. Re-run with a different internal space (Joyce members, CY3 x S1/Z2).
5. Second-time options (E11-22..24): each has a stated mechanism and a kill condition.
6. Internal alternatives never built: CY3 x S1/Z2, other flat G2 orbifolds (D-028), singular
   Y7. The gauge source is open for every one of them.
7. Minimal action plus a modulus potential: the minimal action is excluded by Cassini
   (E11-25), so a volume-modulus term is the smallest addition to test.
Keep as no-go: TCS #187 (4,24), C3^F^F coupling, flux-fixed moduli, Horava-Witten walls.

## Findings that the design must use
- Dimension, shadow count and time count are fixed in code except bulk_signature (three options); the rest need new generic parameters.
- Most rejections are arithmetic or counting failures at fixed G2(7) internal: a generic search must vary the internal space with the dimensions.
- Rejections caused by a bug or label error: E11-16 (Hermitian at even t, computed), sign check, (24,1) mislabel, "reasons wrong at two times", vacuous reflection gate.
- Falsified and kept so: 3 shadows, (8,6,6,6), minimal action (Cassini), sin2 theta_W 0.2319, C3^F^F, Re(T)=1.833.
- The adopted (24,2) path carries three recorded costs: no D_crit, no Bars ghost freedom, the mod-8 lattice obstruction.
- Planned fork ids exist only in text (second_time:*, residual_space:*); none are built.
- Gauge source fails under every option in the master ladder (MAS:21).
- Readmission rule (MAS:48): a dropped term returns only with definition, coefficient source and a failing check.

## Gaps
- I did not open the commits or the lane files directly; every status comes from the split rows.
- The `action_*` fork ids are from row text, not read in `cat/action.py`.
- Whether the sign and Weyl-bilinear bugs are fixed in the code today: not checked.
- Rows for cosmology, generations, lattice and particle families are not covered here.
- Literature (Bars-Kounnas, Crowley-Nordstrom, Nahm, AKM) is source_unverified.
- Which candidates the sibling map files (actions.md, mechanisms.md) already cover: not checked.
- Many rows have reason "none" (no recorded reason): marked ? above.
- Row `today` columns were produced by the P7 pass; only the bulk_signature fork was re-read.
