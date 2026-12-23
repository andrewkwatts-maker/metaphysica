"""Catalogue: cosmology forks (spectral index, H0, dark energy, Re(T)).

Split out of the former single-file variants.py; text moved verbatim.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from typing import Dict

from ..model import DISABLED, Fork, VariantOption
from ..adopted import (
    _dark_energy_betti_adopted,
    _dark_energy_mechanism_adopted,
    _h0_route_adopted,
    _re_t_adoption_adopted,
    _spectral_index_route_adopted,
)

FORKS: Dict[str, Fork] = {
    "spectral_index_route": Fork(
        id="spectral_index_route",
        question="Where does the spectral index n_s come from?",
        source="simulations.PM.cosmology.spectral_routes.ADOPTED_ROUTE",
        status="RULED",
        read_adopted=_spectral_index_route_adopted,
        notes=(
            "Opened 2026-10-25 (D-022) from the lineage catalogue. Consumers: "
            "G2Inflation.derive_observables (cosmology.n_s) and "
            "GeometricAnchors.n_s (geometry.n_s), both through "
            "PM/cosmology/spectral_routes.py. The adopted route is what the "
            "source computes today: n_s = 1 - 2 phi^2/chi_eff, which the source "
            "itself calls the golden-modulated e-fold count (N_eff = chi_eff/"
            "phi^2). CAVEAT: the catalogue's golden_modulated entry cites "
            "0b984a37:config.py, which is not in any local repository, so the "
            "original 2026-01 form could not be diffed against the current one."
        ),
        options=[
            VariantOption(
                id="golden_modulated",
                summary="n_s = 1 - 2 phi^2/chi_eff = 1 - 2/N_eff, N_eff = chi_eff/phi^2",
                consequence=(
                    "ADOPTED (read from inflation._infrared_closure_n_s and "
                    "GeometricAnchors.n_s v18.0). Catalogue: golden-modulated "
                    "e-folds, under 1 sigma; geometric justification phi^2 = phi + 1. "
                    "restored_from: 0b984a37:config.py; source 0b984a37."
                ),
                adopted=True,
            ),
            VariantOption(
                id="one_minus_2_over_b3",
                summary="n_s = 1 - 2/b3",
                consequence=(
                    "WIRED D-022. Catalogue: 11.48 sigma off; replaced 2026-01-10. "
                    "GeometricAnchors.n_s docstring v16.0: 0.9167 at b3 = 24. "
                    "restored_from: 2c246586:config.py (parent of 0b984a37); source "
                    "0b984a37. Each consumer uses its own b3 (inflation B3_SEED = 24; "
                    "GeometricAnchors.elder_kads)."
                ),
                status="disabled",
            ),
            VariantOption(
                id="re_t_slow_roll",
                summary="V ~ W_flux + W_inst; epsilon = 3/(2 Re(T)^2); n_s = 1 - 6 eps + 2 eta",
                consequence=(
                    "WIRED D-022. Catalogue: n_s = 0.9996, FALSIFIED at 8.3 sigma vs "
                    "Planck 2018 (8.263 sigma FAIL); still rescored every build as "
                    "cosmology.n_s_slow_roll; Re(T) inputs off-path. restored_from: "
                    "main:src/metaphysica/simulations/PM/cosmology/inflation.py; "
                    "source metaphysica/docs/DISCARDED_PATH_COVERAGE.md row 41."
                ),
                status="disabled",
            ),
        ],
    ),
    "h0_route": Fork(
        id="h0_route",
        question="Where does the displayed H0 (cosmology.H0_local) come from?",
        source="simulations.PM.cosmology.late_time_routes.ADOPTED_H0_ROUTE",
        status="RULED",
        read_adopted=_h0_route_adopted,
        notes=(
            "Opened 2026-10-25 (D-022) from the lineage catalogue. Consumer: "
            "FormulasRegistry.calculate_h0_local (-> cosmology.H0_local) via "
            "PM/cosmology/late_time_routes.py. The adopted route is what the "
            "source computes today: the O'Dowd composite 288/4 - 163/144 + "
            "eta_S = 71.55, which canonical_values CANON['H0_km_s_Mpc'] rules a "
            "DISPLAY value, not a topology-first prediction."
        ),
        options=[
            VariantOption(
                id="odowd_composite",
                summary="H0 = 288/4 - 163/144 + eta_S (three fitted inputs)",
                consequence=(
                    "ADOPTED (FormulasRegistry.calculate_h0_local). Catalogue: "
                    "canonical DISPLAY value; 1.43 sigma SH0ES, 8.3 Planck; H0 is "
                    "NOT a topology-first prediction. restored_from: main:src/"
                    "metaphysica/simulations/core/canonical_values.py."
                ),
                adopted=True,
            ),
            VariantOption(
                id="ricci_flow",
                summary="H0 = H0_planck (1 + sin^2(31 deg)/2) via G2 Ricci flow",
                consequence=(
                    "WIRED D-022. Catalogue: 3.17 sigma from SH0ES (76.34); still "
                    "published as cosmology.H0_ricci_variant; fitted angle "
                    "THETA_MIXING_13D_26D_DEG = 31. restored_from: main:src/"
                    "metaphysica/simulations/PM/cosmology/ricci_flow_h0.py; "
                    "source engine 871a296, 2beca44."
                ),
                status="disabled",
            ),
            VariantOption(
                id="kk_bridge",
                summary="early-dark-energy-like KK modes shift H0 through the sound horizon",
                consequence=(
                    "WIRED D-022 with the steps of hubble_tension.HubbleTensionEDE."
                    "run. Catalogue: REFUTED; lightest KK mass ~5e28 eV vs ~1e-28 eV "
                    "needed, ~57 orders off; H0 stays at the Planck value to ~5e-7. "
                    "restored_from: main:src/metaphysica/simulations/PM/cosmology/"
                    "hubble_tension.py."
                ),
                status="disabled",
            ),
        ],
    ),
    "dark_energy_mechanism": Fork(
        id="dark_energy_mechanism",
        question="What sets the dark-energy equation of state w0 (the mechanism)?",
        source="simulations.PM.cosmology.late_time_routes.ADOPTED_DE_MECHANISM",
        status="RULED",
        read_adopted=_dark_energy_mechanism_adopted,
        notes=(
            "Opened 2026-10-25 (D-022). Consumers: FormulasRegistry.calculate_w0 "
            "(w0_dark_energy) and DarkEnergy._derive_dark_energy_eos "
            "(cosmology.w0_derived). The adopted mechanism is what the source "
            "does today: thawing quintessence, w0 = -1 + 1/b3 (the catalogue says "
            "the 2025-12-31 v16.2 change replaced mep_11_13 with it). The "
            "catalogue's other mechanisms (thermal_time, mashiach_quintessence, "
            "pi_attractor, flux_attractor) stay declared: none has a w0 formula "
            "in the current source that is not already this one."
        ),
        options=[
            VariantOption(
                id="thawing_quintessence",
                summary="w0 = -1 + 1/b3 (thawing quintessence from the b3 3-cycles)",
                consequence=(
                    "BUYS: a w0 written with one integer n, so the choice "
                    "is visible and testable.\n"
                    "COSTS: nothing on Y_7 derives it. The leading-order "
                    "flux potential cannot accelerate (CG.11), a "
                    "holonomy-G2 metric is already a fixed point of Ricci "
                    "flow, and the 1/n is an ansatz whose form was chosen "
                    "after the data. The companion wa = -4/sqrt(b3) is "
                    "fitted, and with it the CPL line falls below w = -1 "
                    "in the past, which a thawing field cannot do.\n"
                    "WHY CURRENT: no mechanism with a derivation exists to "
                    "replace it, so the equation of state is stated as an "
                    "assumption. Agreement with a DESI row is not a "
                    "reason: the form was chosen after the data."
                ),
                kill_condition=(
                    "A potential that Y_7 does have gives a different w0, "
                    "or w < -1 in the past is established, which excludes "
                    "any canonical thawing field."
                ),
                adopted=True,
            ),
            VariantOption(
                id="mep_11_13",
                summary="w0 = -(D-1)/(D+1) = -11/13 at D = 12 (maximum entropy production)",
                consequence=(
                    "WIRED D-022. w0 = -11/13 = -0.846, 1.65 sigma from "
                    "DESI DR2; the catalogue quotes 1.76 sigma. Replaced "
                    "2025-12-31 by thawing quintessence. restored_from: "
                    "5755a1e0:config.py (not in any local repository; the "
                    "formula is the D_eff form quoted in dark_energy.py), "
                    "source a40b0bfa.\n"
                    "WHAT HAPPENS NOW (2026-12-23): it runs and gives the "
                    "same w0 on every b3_seed option, because D = 12 is "
                    "typed and nothing in the formula reads Y_7. No "
                    "entropy functional is written down whose maximum "
                    "gives (D-1)/(D+1), so it moves the assumption from n "
                    "to D rather than removing it. It fits DR2 better than "
                    "the current option, which is not a reason to adopt "
                    "it.\n"
                    "REOPENS IF: an entropy-production principle is stated "
                    "for the compactification and its maximum yields D "
                    "from the geometry."
                ),
                status="disabled",
            ),
        ],
    ),
    "re_t_adoption": Fork(
        id="re_t_adoption",
        question="Which Re(T) does the baryogenesis sector use?",
        source="simulations.PM.cosmology.baryon_asymmetry.RE_T_CALIBRATED",
        status="RULED",
        read_adopted=_re_t_adoption_adopted,
        notes=(
            "RULED 2026-10-01 by the author (D-015): Re(T) is an OPEN modulus. "
            "Y_7 fixes no Re(T) at leading order -- the G4 flux potential is "
            "positive and runs away (certificate CG.6) -- and Y_7 carries no "
            "gaugino racetrack: its singular loci hold N = 4 super Yang-Mills "
            "(CG.5) and full holonomy excludes a confining sector in phi's "
            "Joyce family (CG.10). So the value consumers use is a "
            "CALIBRATION, labelled as such, and computed_vacuum -- the "
            "stationary point of a racetrack this geometry does not have -- "
            "is demoted but kept runnable for comparison.\n\n"
            "Opened 2026-09-14. racetrack_vacuum solves the framework's own "
            "declared equations completely -- W = A e^{-aT} + B e^{-bT} with "
            "a = 2 pi / topology.elder_kads and b = 2 pi / dimensions.D_bulk, "
            "and the full N=1 potential -- and finds ONE minimum on "
            "(0.5, 300): a supersymmetric AdS vacuum, stable in the axion "
            "direction, with the dS saddle barrier above it. The incumbent "
            "value used for baryogenesis is not a stationary point of those "
            "equations, and neither is the Higgs-inverted one.\n\n"
            "So this is not a preference between two fits. One branch is the "
            "solved vacuum of the declared model; the other is a calibration "
            "that reproduces eta_b. Both are runnable so the cost of the true "
            "vacuum can be measured rather than argued."
        ),
        options=[
            VariantOption(
                id="calibrated",
                summary=("the BBN-calibrated value: a calibration, since "
                         "Re(T) is an open modulus of Y_7"),
                consequence=(
                    "BUYS: the baryon asymmetry match that the sector was "
                    "tuned for, and no published number moves.\n"
                    "COSTS: the value is not a stationary point of the "
                    "framework's own declared racetrack equations under "
                    "either Kahler slope, so moduli stabilisation is asserted "
                    "rather than solved, and the Higgs sector separately "
                    "inverts m_H to obtain a different Re(T) -- the "
                    "three-way tension stays open.\n"
                    "WHY CURRENT: no derivation of Re(T) exists to replace "
                    "it, so an open modulus is stated as an input. Matching "
                    "eta_b is not a reason: the value was tuned to it."
                ),
                kill_condition=(
                    "A potential this Y_7 does have fixes Re(T), at any value."
                ),
                adopted=True,
            ),
            VariantOption(
                id="computed_vacuum",
                summary="the solved stationary point of the declared potential",
                consequence=(
                    "BUYS: Re(T) becomes an OUTPUT -- the unique minimum of "
                    "the declared N=1 potential, supersymmetric, axion-stable, "
                    "with its barrier located. The six-way Re(T) freedom "
                    "collapses to the single ratio B/A, on which the vacuum "
                    "depends only logarithmically.\n"
                    "COSTS: the moduli damping exp(-Re T) falls by roughly "
                    "e^{-31}, so the eta_b match this sector was calibrated "
                    "for is destroyed. That is the honest price of the true "
                    "vacuum under the present baryogenesis model, and seeing "
                    "it is the reason this branch exists.\n"
                    "DEMOTED 2026-10-01 (D-015): the declared racetrack is "
                    "not a potential Y_7 has (CG.5, CG.10), so its vacuum is "
                    "not this geometry's Re(T). Runnable for comparison.\n"
                    "WHAT HAPPENS NOW (2026-12-23): with n_gen = 3 the solver "
                    "returns no minimum on any b3_seed option, so the "
                    "baryogenesis sector falls back to the calibrated value "
                    "and eta_b does not move. The e^{-31} above describes "
                    "the earlier vacuum.\n"
                    "REOPENS IF: a confining gauge sector is shown to exist "
                    "on Y_7, against CG.5 and CG.10, and its own racetrack "
                    "has a minimum."
                ),
                status=DISABLED,
            ),
        ],
    ),
    "dark_energy_betti": Fork(
        id="dark_energy_betti",
        question="Which topological integer n sets w0 = -(n-1)/n?",
        source="simulations.PM.cosmology.dark_energy_thawing",
        status="RULED",
        read_adopted=_dark_energy_betti_adopted,
        # Its only consumer is late_time_routes.thawing_w0, which
        # w0_for_mechanism calls only under thawing_quintessence.
        applies_when=(("dark_energy_mechanism", "thawing_quintessence"),),
        options=[
            VariantOption(
                id="b3_24",
                summary=(
                    "n = 24 as a FROZEN integer, w0 = -23/24 = -0.9583 "
                    "(adopted). This summary read 'n = b3 = 24' until "
                    "2026-09-26, which the b3_seed ruling made false: b_3 = "
                    "43 on the adopted path, so 24 is no longer b_3 and this "
                    "option is a constant rather than a topological read. "
                    "See the b3_live option for the live-seed reading, and "
                    "the fork notes for what else the ruling moved here."
                ),
                consequence=(
                    "BUYS: no published number moves while the author's "
                    "ruling on n is open.\n"
                    "COSTS: 24 was b_3 of the retired seed. On the adopted "
                    "seed it is a frozen input, so this is neither pure "
                    "topology nor parameter-free, and the static-pressure "
                    "argument it came with (a 24-cycle with 12-pair "
                    "aggregation) describes a manifold that is no longer "
                    "used. It is 3.62 sigma from DR2 on w0 alone. The 2D "
                    "figure of 3.21-3.52 sigma was computed at b_3 = 24, "
                    "and its Caldwell-Linder band, wa in [-1/8, -1/24], "
                    "excludes the DR2 central wa = -0.86.\n"
                    "WHY CURRENT: no derivation of n exists on the adopted "
                    "seed, so replacing one assumed integer by another "
                    "would change published numbers without a reason. Fit "
                    "is not the reason: this is among the worst-fitting "
                    "options."
                ),
                kill_condition=(
                    "A derivation on Y_7 gives n other than 24, or the "
                    "author rules that n is read from the live seed "
                    "(b3_live)."
                ),
                adopted=True,
            ),
            VariantOption(
                id="b3_live",
                summary=(
                    "n = b_3 on whatever seed is live -- 43 on the adopted "
                    "path, giving w0 = -42/43 = -0.976744"
                ),
                consequence=(
                    "NOT ADOPTED, and the gap it names is the point. This "
                    "is the reading that b3_path.downstream() publishes as "
                    "the adopted path's consequence. b_3 counts the chiral "
                    "multiplets of M-theory on Y_7 (a metric modulus with "
                    "a C_3 axion each), so it is the only option that "
                    "counts scalars which could roll.\n"
                    "WHAT HAPPENS NOW (2026-12-23): it runs. w0 = -42/43 = "
                    "-0.976744, which is 3.94 sigma from DR2 and 0.29 "
                    "sigma from the thawing row (3.62 and 0.02 for the "
                    "current option). It fits worse, and the count is "
                    "topological, but the form 1/n is still assumed.\n"
                    "REOPENS IF: the author rules for it, or the 1/b_3 "
                    "step is derived from the moduli kinetic terms. The "
                    "option was added 2026-09-26; declaring it changes no "
                    "published number."
                ),
            ),
            VariantOption(
                id="b2_4",
                summary="n = b2 = h11 = 4, w0 = -3/4 = -0.75",
                consequence=(
                    "RULED OUT 2026-09-06, despite being the best fit by a "
                    "large margin (0.04 sigma on w0).\n"
                    "WHAT HAPPENS NOW (2026-12-23): it runs, but 4 is no "
                    "longer b_2: the adopted seed has b_2 = 12, so the "
                    "option is a typed constant there. The reason it stays "
                    "out is the counting: in M-theory on a G2 manifold b_2 "
                    "counts abelian vector multiplets, which contain no "
                    "scalar, so it cannot count a rolling field.\n"
                    "THE EARLIER REASON NO LONGER STANDS: the ruling "
                    "called b_2 a count of Kahler moduli and gave them a "
                    "racetrack mass of 24.6 TeV against the b3 H0 = "
                    "3.5e-32 eV a rolling field needs "
                    "(geometry.kahler_over_quintessence_mass). Y_7 has no "
                    "Kahler moduli in that sense and no gaugino racetrack "
                    "(CG.5, CG.10), and the figures were computed at b_3 = "
                    "24.\n"
                    "REOPENS IF: a light scalar is shown to come from the "
                    "b_2 classes, and there are four of them on the seed "
                    "in use."
                ),
            ),
            VariantOption(
                id="ngen_3",
                summary="n = 3 (E8 blocks = generations), w0 = -2/3 = -0.6667",
                consequence=(
                    "WHAT HAPPENS NOW (2026-12-23): it runs. w0 is 1.50 "
                    "sigma from DR2, and it is the only option whose "
                    "thawing band, wa in [-1, -1/3], contains the DR2 "
                    "central wa = -0.86. That is a statement about fit. "
                    "The 3 counts generations of chiral matter, which are "
                    "fermion families and not scalars that roll, so it has "
                    "no geometric route to w0.\n"
                    "REOPENS IF: a derivation ties the dark-energy field "
                    "to the three families, stated before its w0 is "
                    "compared with data."
                ),
            ),
            VariantOption(
                id="chi_over_b3_6",
                summary=(
                    "n = 6 aligned bridge pairs (chi_eff/b3 on seed_24 "
                    "only), w0 = -5/6 = -0.8333"
                ),
                consequence=(
                    "WHAT HAPPENS NOW (2026-12-23): it runs, but its name "
                    "is true only on seed_24. chi_eff/b_3 = 144/43 on the "
                    "adopted seed, which is not an integer. The 6 survives "
                    "only as the number of aligned bridge pairs behind "
                    "alpha_leak = 1/sqrt(6), and those pairs are not "
                    "scalar fields. w0 is 1.43 sigma from DR2, a middling "
                    "fit.\n"
                    "REOPENS IF: the bridge pairs are shown to carry a "
                    "light scalar each."
                ),
            ),
            VariantOption(
                id="bridges_12",
                summary="n = 12 bridges, w0 = -11/12 = -0.9167",
                consequence=(
                    "WHAT HAPPENS NOW (2026-12-23): it runs. On the "
                    "adopted seed b_2 is also 12, so this is the live b_2 "
                    "reading as well, and it fails for the same reason as "
                    "b2_4: b_2 counts vector multiplets, which contain no "
                    "scalar, and the bridges are not shown to carry one. "
                    "w0 is 2.89 sigma from DR2.\n"
                    "REOPENS IF: twelve light scalars are derived from the "
                    "bridges or the b_2 classes."
                ),
            ),
            VariantOption(
                id="octonion_8",
                summary="n = dim(O) = 8, w0 = -7/8 = -0.875",
                consequence=(
                    "WHAT HAPPENS NOW (2026-12-23): it runs. dim(O) = 8 is "
                    "a property of the algebra behind G2 and is the same "
                    "for every G2 manifold, so it says nothing about this "
                    "Y_7 and no field is counted by it. w0 is 2.16 sigma "
                    "from DR2.\n"
                    "REOPENS IF: an argument shows that w0 depends on the "
                    "holonomy group alone and not on the manifold."
                ),
            ),
        ],
        notes=(
            "RULED 2026-09-06 in favour of an option that fits worse. The "
            "fork was opened because putting the framework's own integers "
            "through the same form w0 = -(n-1)/n spans 0.04 to 3.94 sigma "
            "on w0 against DR2: the result depends more on which integer "
            "is chosen than on any physics around it.\n"
            "WHAT SETTLED IT THEN, AND WHY THAT NO LONGER HOLDS: the "
            "ruling said b_2 counts Kahler moduli, which the racetrack "
            "fixes at 2 k_gimel m_3/2 = 24.6 TeV, far above what a rolling "
            "field needs. It was computed at (b_2, b_3) = (4, 24). Y_7 "
            "carries no gaugino racetrack (CG.5, CG.10), so that mass is "
            "not one this geometry gives.\n"
            "WHAT HOLDS WITHOUT IT (2026-12-23): in M-theory on a G2 "
            "manifold b_2 counts vector multiplets and b_3 counts chiral "
            "multiplets, so of the topological counts only b_3 counts "
            "scalars. A C_3 axion can stay light because of its shift "
            "symmetry. This selects b_3 as the thing to count; it does not "
            "derive the form 1/n, and it favours the live b_3 rather than "
            "a frozen 24.\n"
            "WHAT THE b3_seed RULING MOVED: since 2026-09-22 the adopted "
            "seed is (12, 43). The adopted option's 24 is a frozen "
            "integer, b3_live gives the live reading, and b2_4 and "
            "chi_over_b3_6 are named after values the adopted seed does "
            "not have. 2D sigma figures quoted for the fork were computed "
            "at b_3 = 24. Whether n should follow the seed is the AUTHOR'S "
            "ruling; nothing here changes a published number.\n"
            "A CAUTION THAT SURVIVES: the DR2 central wa = -0.86 lies "
            "outside the Caldwell-Linder thawing wedge for every n >= 4. "
            "If DR2 holds, thawing is disfavoured whichever integer is "
            "used, so the open question is whether the dark energy thaws "
            "at all."
        ),
    ),
}
