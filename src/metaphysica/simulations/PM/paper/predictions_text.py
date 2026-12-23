"""Section 6's statements that depend on the path or on this build's values.

The section typed the b_3 = 24 results on every path, and typed numbers its own
build does not give: the mixing angles, tau_p, M_GUT, the axion mass, Delta
N_eff, the cross-shadow phase. Here a number is either computed from the formula
the section prints or shown as a span bound to this build's parameters.json.
`tests/test_predictions_follow_path.py` checks both.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

import math
from typing import List, Tuple

from metaphysica.simulations.PM.cosmology.cosmology_intro_text import (
    frozen_seed,
    no_racetrack,
    volume_open,
)
from metaphysica.simulations.PM.geometry.geometry_narration import (
    generation_route,
    render,
)
from metaphysica.simulations.PM.paper.introduction_text import (
    is_reachable,
    n_singular,
)
from metaphysica.simulations.PM.paper.results_text import (
    chi_eff,
    live_b3,
    sigma,
    w0_against_desi,
    w0_basis,
    w0_published,
    w0_status,
    w0_value,
)

#: Model inputs of the section. None is derived from the internal space.
#: 144 is typed; it equals chi_eff on some paths only (see the note below).
NORMALISATION = 144
N_BRIDGES = 12
#: Measured inverse fine-structure constant, rounded (CODATA 2022).
ALPHA_INV_CODATA = 137.036
ALPHA_LEAK = 1.0 / math.sqrt(6.0)
ALPHA_T = 2.6
#: Mirror temperature ratio, calibrated to the Planck dark-matter abundance.
T_RATIO = 0.57
#: Super-Kamiokande 2020, p -> e+ pi0, 90% CL (arXiv:2010.16098), in years.
SUPER_K_BOUND = 2.4e34
#: Planck 2018 N_eff (TT,TE,EE+lowE+lensing+BAO) and the Standard Model value.
PLANCK_NEFF, SM_NEFF = (2.99, 0.17), 3.044
#: DESI DR2 w0waCDM (BAO+CMB+DESY5) w_a, with the mean of its two errors.
DESI_WA = (-0.86, 0.215)
#: Lightest mass (an input) and measured splittings, normal ordering, eV^2.
M1_MEV, DM2_21, DM2_31 = 0.83, 7.42e-5, 2.515e-3
CKM_US = (0.22500, 0.00067)
#: (platform, path length in m, de Broglie wavelength in m, sensitivity)
PLATFORMS = (
    ("Cold atom interferometer", 1.0, 1e-9, "~10⁻⁹ rad/√Hz"),
    ("Neutron interferometer", 0.1, 1e-10, "~10⁻⁶ rad"),
    ("Electron holography", 1e-3, 1e-12, "~10⁻⁴ rad"),
)
_SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


# ------------------------------------------------------------------ formatting
def span(path: str, unit: str = "") -> str:
    """A value bound to this build's parameters.json."""
    from metaphysica.generators.headline_stats import NOT_AVAILABLE

    return ('<span class="pm-value" data-pm-value="%s">%s</span>%s'
            % (path, NOT_AVAILABLE, unit))


def power(exponent: int) -> str:
    return "10" + str(exponent).translate(_SUP)


def sci(value: float, digits: int = 2) -> str:
    """'4.27 × 10⁻⁸'."""
    mantissa, exponent = ("%.*e" % (digits, value)).split("e")
    return "%s × %s" % (mantissa, power(int(exponent)))


def _num(value: float, digits: int) -> str:
    return ("%.*f" % (digits, value)).replace("-", "−")


def _html(template: str) -> str:
    return render(template, "html")


# -------------------------------------------------------------------- geometry
def cite(row: str) -> str:
    """' (CG.n)' where Joyce's construction, which the row is about, applies."""
    return " (%s)" % row if is_reachable() else ""


def moduli_clause() -> str:
    return "the scale rests on moduli that are OPEN: " + volume_open()


def racetrack_clause() -> str:
    return no_racetrack("the internal space")


def massless_sector() -> str:
    """The gauge group and matter the internal space gives on this path."""
    from metaphysica.simulations.PM.geometry.b3_path import seed_values

    b2, n = int(seed_values()[1]), n_singular()
    if n is None:
        return ("harmonic 2-forms would give U(1)<sup>%d</sup>, and no "
                "non-abelian group or chiral matter is established on this "
                "path (D-011)" % b2)
    if n == 0:
        return ("with b₂ = 0 the internal space gives no gauge field at all, "
                "and no chiral matter (D-011)")
    return ("the internal space gives U(1)<sup>%d</sup> on the smooth "
            "manifold (SU(2)<sup>%d</sup> at the orbifold point) and no "
            "chiral matter (CG.5, D-011)" % (b2, b2))


def betti_origin() -> str:
    if is_reachable():
        return "the Betti numbers come from Joyce&rsquo;s construction, CG.1"
    return ("the Betti numbers are assumed on this path; no construction is "
            "known for them")


def generation_note() -> str:
    """The generation count, and whether it is the observed three."""
    n = generation_route()["n_gen"]
    text = _html("{n_gen_route}") + cite("CG.3") + "; it uses "
    text += _html("{chi_eff}")
    if n == 3:
        return text
    return text + ". The observed number is 3, so this path is EXCLUDED"


def generation_status() -> str:
    if generation_route()["n_gen"] != 3:
        return "EXCLUDED"
    return "DERIVED" if is_reachable() else "RATIO, NOT DERIVED"


def index_reading() -> str:
    """What chi_eff is on this path, for the retired-CY4 row and 6.1."""
    n = n_singular()
    if n is None:
        return _html("It uses {chi_eff}.")
    return ("The effective index is the K3 reading adopted by the "
            "author&rsquo;s ruling D-015: &chi;<sub>eff</sub> = 2 &Sigma; "
            "&chi;(K3) = 48n, the Kummer K3 surfaces transverse to the n "
            "singular involutions counted once per shadow, so "
            "&chi;<sub>eff</sub> = %d at n = %d and &chi;<sub>eff</sub>/48 = "
            "n restates the count." % (chi_eff(), n))


# ----------------------------------------------------------------- dark energy
def w0_note() -> str:
    return w0_basis() + " " + w0_against_desi()


def w0_row_status() -> str:
    """No w0 formula here has a derivation; the rest is the comparison."""
    return "NOT DERIVED; " + w0_status()


def log_form_wa() -> float:
    """dw/dz today of w0 [1 + (alpha_T/3) ln(1+z)], which CPL calls w_a."""
    return w0_published() * ALPHA_T / 3.0


def wa_note() -> str:
    """The two w_a the model gives, and their distance from DESI."""
    value = log_form_wa()
    return ("The published wₐ is %s. The logarithmic form gives a different "
            "one: its slope today is w₀α<sub>T</sub>/3 = %s, which is %.1fσ "
            "from DESI DR2 (−0.86, errors +0.23 and −0.20). The model does not "
            "choose between them, so wₐ is OPEN"
            % (span("cosmology.wa_derived"), _num(value, 2),
               sigma(value, DESI_WA)))


# --------------------------------------------------------------------- flavour
def pmns_rows() -> List[List[str]]:
    """This build's fitted angles beside NuFIT, for both orderings.

    The build holds separate inverted-ordering values only for theta_23 and
    delta_CP; the other two barely depend on the ordering.
    """
    rows = (("θ₁₂", "theta_12", ""), ("θ₁₃", "theta_13", ""),
            ("θ₂₃", "theta_23", "theta_23_IO"),
            ("δ<sub>CP</sub>", "delta_CP", "delta_CP_IO"))
    return [[label, span("neutrino.%s_pred" % path, "°"), "FITTED",
             span("nufit." + path, "°"),
             span("nufit." + io, "°") if io else "—"]
            for label, path, io in rows]


def pmns_short() -> str:
    return ("Fitted values: " + ", ".join(
        "%s = %s" % (row[0], row[1]) for row in pmns_rows())
        + ". Flavour is OPEN until a chiral sector exists (D-011)")


def ordering_note() -> str:
    """The registered prediction, and the module that contradicts it."""
    return ("The registered prediction is normal ordering, and inverted "
            "ordering at more than 3σ falsifies it. This build does not yet "
            "agree with itself: its spectral module gives %s and its "
            "neutrino-mixing module gives %s. The 76%% confidence quoted "
            "earlier is withdrawn, because nothing in the build computes it"
            % (span("spectral.hierarchy"), span("neutrino.ordering")))


def normal_masses() -> Tuple[float, float, float]:
    """m1 (input), m2 and m3 in meV from the measured splittings."""
    m1 = M1_MEV * 1e-3
    return tuple(1e3 * m for m in (
        m1, math.sqrt(m1 ** 2 + DM2_21), math.sqrt(m1 ** 2 + DM2_31)))


def mass_rows() -> List[List[str]]:
    m1, m2, m3 = normal_masses()
    return [
        ["m₁", "%.2f meV" % m1, "INPUT", "Lightest in normal ordering"],
        ["m₂", "%.1f meV" % m2, "FROM DATA",
         "√(m₁² + Δm²₂₁), Δm²₂₁ = 7.42 × 10⁻⁵ eV² (NuFIT)"],
        ["m₃", "%.1f meV" % m3, "FROM DATA",
         "√(m₁² + Δm²₃₁), Δm²₃₁ = 2.515 × 10⁻³ eV² (NuFIT)"],
        ["Σm<sub>ν</sub>", "%.0f meV" % (m1 + m2 + m3), "FROM DATA",
         "< 120 meV (cosmology)"],
        ["Σm<sub>ν</sub>, spectral module", span("spectral.sum_m_nu", " eV"),
         "MODEL ESTIMATE", "< 0.12 eV (cosmology)"],
        ["Σm<sub>ν</sub>, neutrino-mixing module",
         span("neutrino.mass_sum", " eV"), "FITTED", "< 0.12 eV (cosmology)"],
        ["Ordering", "Normal: m₁ < m₂ < m₃", "REGISTERED PREDICTION",
         "Testable by JUNO (2027) / DUNE (2030)"]]


def ckm_note() -> str:
    canonical = math.exp(-1.5)
    return ("The racetrack value ε = 0.2257 is %s; %s. The canonical ε = "
            "e<sup>−3/2</sup> = %.5f rests on the ansatz λ = 1.5 and lies "
            "%.1fσ from PDG 2024 (0.22500 ± 0.00067). This build has "
            "δ<sub>CP</sub> = %s (an ansatz) and J = %s (fitted)"
            % (_html("{calibrated_at_24}"), racetrack_clause(), canonical,
               sigma(canonical, CKM_US), span("ckm.delta_cp", " rad"),
               span("ckm.jarlskog_invariant")))


# --------------------------------------------------- unification, proton, axion
def gut_note() -> str:
    return ("The running couplings meet at M<sub>GUT</sub> = %s with "
            "1/α<sub>GUT</sub> = %s. The quoted &lsquo;geometric&rsquo; scale "
            "is %s, which does not agree with it and is not derived from the "
            "internal space" % (span("gauge.M_GUT", " GeV"),
                                span("gauge.ALPHA_GUT_INV"),
                                span("gauge.M_GUT_GEOMETRIC", " GeV")))


def tau_p() -> str:
    return "τ<sub>p</sub> = " + span("proton_decay.tau_p_years", " yr")


def channel_note() -> str:
    return ("Branching ratios: BR(e⁺π⁰) = %s and BR(K⁺ν̄) = %s"
            % (span("spectral.BR_e_pi0"), span("spectral.BR_nu_K")))


def axion_values() -> str:
    return ("m<sub>a</sub> = %s, f<sub>a</sub> = %s"
            % (span("axion.m_a", " eV"), span("axion.f_a", " GeV")))


def axion_fa_floor(coupling: float = 1e-12) -> float:
    """f_a in GeV at which alpha/(2 pi f_a), times an O(1) factor C, is it."""
    return 1.0 / (ALPHA_INV_CODATA * 2.0 * math.pi * coupling)


def axion_note() -> str:
    """What the ADMX window at 5-7 micro-eV can say about this model."""
    return ("A QCD axion obeys m<sub>a</sub> ≈ 5.7 μeV × (10¹² GeV / "
            "f<sub>a</sub>), so the ADMX window at 5–7 μeV tests f<sub>a</sub> "
            "≈ 10¹² GeV. This build gives %s. The 6 μeV quoted earlier is not "
            "a value it computes, so the window tests the model only if the "
            "two coincide. The axion scale is an estimate: it is set by the "
            "compactification volume, and %s"
            % (axion_values(), volume_open()))


# --------------------------------------------------------------- mirror sector
def delta_neff(ratio: float = T_RATIO) -> float:
    """Three mirror neutrinos at T'/T: Delta N_eff = 3 (T'/T)^4."""
    return 3.0 * ratio ** 4


def ratio_for(delta: float) -> float:
    """The T'/T at which `delta_neff` equals `delta`."""
    return (delta / 3.0) ** 0.25


def neff_note() -> str:
    delta = delta_neff()
    return ("At T′/T = 0.57 the formula ΔN<sub>eff</sub> = 3(T′/T)⁴ gives "
            "%.2f for the mirror neutrinos alone, not the 0.08–0.16 quoted "
            "earlier. N<sub>eff</sub> = %.2f would lie %.1fσ above Planck 2018 "
            "(2.99 ± 0.17), so this ratio is already in TENSION with data. A "
            "bound ΔN<sub>eff</sub> < 0.06 would require T′/T < %.2f"
            % (delta, SM_NEFF + delta, sigma(SM_NEFF + delta, PLANCK_NEFF),
               ratio_for(0.06)))


# ---------------------------------------------------------- two-layer OR bridge
def leak_probability() -> float:
    return math.exp(-N_BRIDGES) / NORMALISATION


def leak_value() -> str:
    return sci(leak_probability())


def normalisation_note() -> str:
    """Whether the typed 144 is this path's effective index."""
    if chi_eff() == NORMALISATION:
        return ("The 144 is a normalisation chosen in the model; it equals "
                "χ<sub>eff</sub> on this path")
    return ("The 144 is a normalisation chosen in the model; it is not "
            "χ<sub>eff</sub> on this path, which is %d" % chi_eff())


def phase(length: float, wavelength: float) -> float:
    """alpha_leak L / lambda_dB in radians."""
    return ALPHA_LEAK * length / wavelength


def phase_note() -> str:
    return ("For cold atoms (L = 1 m, λ<sub>dB</sub> = 10⁻⁹ m) the formula "
            "gives δφ = %s rad, not the 10⁻¹⁰ to 10⁻⁸ rad quoted earlier. An "
            "interferometer measures only the difference between its arms, and "
            "the model does not say how the shift differs between them, so it "
            "does not yet predict an observable" % sci(phase(1.0, 1e-9), 1))


def phase_rows() -> List[List[str]]:
    return [[name, "%g m" % length, "~%s m" % power(
        round(math.log10(wavelength))), sci(phase(length, wavelength), 1),
        reach] for name, length, wavelength, reach in PLATFORMS]


# ------------------------------------------------------------------ dispersion
def dispersion_coupling() -> float:
    """exp(|T_omega|)/b_3 at the section's own T_omega = 1/sqrt(6)."""
    return math.exp(ALPHA_LEAK) / live_b3()


def dispersion_note() -> str:
    return ("η = exp(|T<sub>ω</sub>|)/b₃ = %.3f at T<sub>ω</sub> = 1/√6 and "
            "b₃ = %d (the 0.113 quoted earlier used another T<sub>ω</sub> and "
            "b₃ = 24)" % (dispersion_coupling(), live_b3()))


# --------------------------------------------------------------------- summary
def opening() -> str:
    """The section's first paragraph; the abstract is its plain short form."""
    status = ("derived and certified (Section 2.4)" if is_reachable()
              else "used as an input on this path, not derived")
    return _html(
        "Experimental tests and observational constraints that can validate "
        "or falsify the Principia Metaphysica framework. This section "
        "collects the model&rsquo;s falsifiable statements &mdash; a "
        "Kaluza-Klein graviton benchmark at 5.0 TeV, proton decay channels, "
        "the neutrino mass ordering, Lorentz-violation tests through the "
        "Standard-Model Extension, and precision tests from collider physics "
        "to cosmology &mdash; and labels each by status. The geometry is %s: "
        "the internal space {manifold} has {betti_pair}, and {n_gen_route}. "
        % status) + w0_note() + (
        " Several other headline values are calibrations or fits. The model "
        "does not fit the data globally (registry verdict POOR_FIT); each "
        "comparison below cites its own row.")


def abstract() -> str:
    return ("Experimental tests and observational constraints that can "
            "validate or falsify the Principia Metaphysica framework: a "
            "Kaluza-Klein graviton benchmark at 5.0 TeV, proton decay "
            "channels, the neutrino mass ordering, Lorentz-violation tests "
            "through the Standard-Model Extension, and precision tests from "
            "collider physics to cosmology, each labelled by status. The "
            "published dark-energy value, w₀ = %s, is not derived; against "
            "DESI its status is %s, and dark energy is open."
            % (w0_value(), w0_status()))


# ---------------------------------------------------------------- bookkeeping
#: (test, first year of data); CMB-S4 and Hyper-K dates as the section lists.
PLANNED_TESTS = (("ADMX Phase III/IV axion search", 2026),
                 ("CMB-S4 N_eff", 2027), ("DESI DR3 w0", 2027),
                 ("Hyper-Kamiokande proton decay", 2027),
                 ("JUNO mass ordering", 2027), ("LISA dispersion", 2037))
#: Section entries that name no quantity an experiment can measure yet.
NOT_YET_TESTABLE = ("cross-shadow phase shift (no arm difference given)",
                    "M_GUT (not directly measurable)")


def tests_by(year: int) -> List[str]:
    return [name for name, start in PLANNED_TESTS if start <= year]


def orderings_agree(orderings: List[str]) -> bool:
    """True only when every module's mass ordering was read and is the same."""
    seen = {o.strip().lower().split()[0] for o in orderings if o}
    return len(orderings) > 1 and all(orderings) and len(seen) == 1


def seed_note() -> str:
    """'the off-path seed b₃ = 24', or 'the retired seed ...' on that seed."""
    return frozen_seed("b₃")


def registered_w0_steps() -> List[str]:
    """Derivation steps of formula (8.8), the value registered before DR2."""
    return [
        "OFF-PATH: the value was fixed at b₃ = 24; the live seed has b₃ = %d"
        % live_b3() if live_b3() != 24 else
        "The value was fixed at the retired seed b₃ = 24, which is live here",
        "Proposed reading: w_0 = -1 + 1/b_3 = -23/24 ~ -0.9583 (no derivation)",
        w0_basis(), w0_against_desi(),
        "DESI DR3 target: sigma(w_0) ~ 0.02",
        "A DR3 result near -0.958 would agree with the value but not derive "
        "it: the leading-order flux potential cannot accelerate (CG.11)",
        "Exclusion of [-0.99, -0.92] at 3 sigma falsifies the registered value"]
