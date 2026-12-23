"""The closure table of round 2: does any path pass every step K1 to K7?

The rules are docs/plan/programme/search/CLOSURE_GATES_2.md. A step is computed here
where the repo can compute it (volume sources, spin structures, the Freund-Rubin
solution); every other entry carries its reason. Paper evidence is PROVISIONAL.
For a family of orbifolds an entry is that of the best class for that step alone, so
two good entries need not belong to the same class.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

from metaphysica.modelspace.volume_sources import enumerate_actions
from metaphysica.simulations.PM.geometry.moduli_scaling_screen import spin_structure_count

__all__ = ["STEPS", "S3_COUNTS", "Candidate", "allowed_minima", "freund_rubin",
           "candidates", "is_closed", "render"]

STEPS = ("K1", "K2", "K3", "K4", "K5", "K6", "K7")
STATUSES = ("PASS", "FAIL", "PROVISIONAL", "NOT_EVALUABLE", "HOLDS_BY_INPUT")

# Output of scripts/scan_condensing_loci.py on the 740 D-028 records:
# (span condition holds, a racetrack pair exists) -> number of classes.
S3_COUNTS = {(False, False): 592, (False, True): 37, (True, False): 100, (True, True): 11}

Entry = Tuple[str, str]


@dataclass(frozen=True)
class Candidate:
    """One path: a status and a reason for each step."""

    name: str
    steps: Dict[str, Entry]

    def __post_init__(self) -> None:
        if tuple(self.steps) != STEPS:
            raise ValueError("%s: steps must be %s in order" % (self.name, STEPS))
        for step, (status, reason) in self.steps.items():
            if status not in STATUSES or not reason:
                raise ValueError("%s %s: bad entry" % (self.name, step))

    def first(self, *statuses: str) -> Optional[str]:
        return next((k for k, v in self.steps.items() if v[0] in statuses), None)

    @property
    def first_failure(self) -> Optional[str]:
        return self.first("FAIL")

    @property
    def first_not_passed(self) -> Optional[str]:
        return self.first(*(s for s in STATUSES if s != "PASS"))


def is_closed(candidate: Candidate) -> bool:
    return candidate.first_not_passed is None


def allowed_minima(action: str, curvature: int, casimir: Tuple[int, ...]) -> set:
    """Kinds of volume minimum the action's own sources allow, any flux, after S2."""
    rows = [r for r in enumerate_actions(apply_s2=True)["action"]
            if r["action"] == action and r["curvature"] == curvature
            and r["casimir"] in casimir]
    if not rows:
        raise ValueError("no row for %s, curvature %r" % (action, curvature))
    return {kind for r in rows for kind in r["allows"]}


def freund_rubin(f2: Fraction = Fraction(1)) -> Dict[str, Fraction]:
    """AdS4 x S^7 from R_MN = (1/12)(F_MPQR F_N^PQR - g_MN F^2/12), F = f vol_4.

    F^2 = -24 f^2 and F_mPQR F_n^PQR = -6 f^2 g_mn in 4D, zero inside. With
    R_mn = -3 g/l^2 in 4D and 6 g/r^2 inside this fixes both radii.
    """
    if f2 <= 0:
        raise ValueError("f2 must be positive")
    square = -24 * Fraction(f2)
    outside = (-6 * Fraction(f2) - square / 12) / 12
    inside = -square / 144
    ads2, sphere2 = -3 / outside, 6 / inside
    return {"ricci_4d": outside, "ricci_7d": inside, "ads_radius_sq": ads2,
            "sphere_radius_sq": sphere2, "size_ratio_sq": sphere2 / ads2}


_NO_VACUUM = ("NOT_EVALUABLE", "no volume minimum, so no vacuum to judge")
_SMOOTH_MATTER = ("FAIL", "smooth space: no codimension-7 point (round 1, reading 17)")
_FLAT_SHAPE = ("FAIL", "the shape moduli of Y_7 have no potential")
_ABELIAN = ("FAIL", "no singular locus: abelian group only")


def _volume(action: str, casimir: Tuple[int, ...], reason: str) -> Entry:
    found = allowed_minima(action, 0, casimir)
    if found:
        raise ValueError("%s allows %s; the table expects none" % (action, sorted(found)))
    return "FAIL", reason


def _layouts() -> List[Candidate]:
    if spin_structure_count() != 1:
        raise ValueError("the adopted Y_7 no longer has a single spin structure")
    gravity = _volume("gravity_spinor", (-1, 0, 1),
                      "Ricci-flat: Casimir energy is the only source, and one source has no minimum")
    sugra = _volume("sugra11", (0,),
                    "one spin structure, so no leading Casimir term; both fluxes push the same way")
    solved = ("PASS", "the Ricci-flat background solves the equations; no source fixes its size")
    one_time = ("PASS", "one time; every step down follows (round 1, G1)")

    def row(name: str, time: Entry, volume: Entry) -> Candidate:
        return Candidate(name, dict(zip(STEPS, (
            solved, time, volume, _NO_VACUUM, _FLAT_SHAPE, _ABELIAN, _SMOOTH_MATTER))))

    return [row("`L0` 26D (24,2), smooth Y_7 (default)",
                ("FAIL", "the action does not remove the second time"), gravity),
            row("`L1` one time, smooth Y_7", one_time, gravity),
            row("`L2` 11D, smooth Y_7", one_time, sugra)]


def _hyperbolic() -> Candidate:
    if "V>0" not in allowed_minima("sugra11", -1, (-1,)):
        raise ValueError("the hyperbolic pattern no longer allows V>0")
    paper = "De Luca, Silverstein, Torroba (arXiv:2104.13380); not recomputed"
    return Candidate("11D, smooth hyperbolic 7-manifold", dict(zip(STEPS, (
        ("PROVISIONAL", paper),
        ("PROVISIONAL", "one time; the split into 4 + 7 rests on the same paper"),
        ("PROVISIONAL", "the signs allow a minimum (S1, S2); the minimum itself is from the paper"),
        ("PROVISIONAL", paper),
        ("NOT_EVALUABLE", "no full stability matrix found in the paper"),
        ("FAIL", "a closed hyperbolic space has a finite symmetry group and, being smooth, "
                 "no singular locus: abelian group only"),
        _SMOOTH_MATTER))))


def _freund_rubin() -> Candidate:
    if allowed_minima("sugra11", 1, (0,)) != {"V<0"}:
        raise ValueError("positive curvature with flux no longer gives V<0 only")
    ratio = freund_rubin()["size_ratio_sq"]
    if ratio != 4:
        raise ValueError("unexpected size ratio %s" % ratio)
    return Candidate("11D, positively curved Einstein 7-manifold with seven-form flux", dict(zip(
        STEPS, (
            ("PASS", "exact solution, computed for the round S^7"),
            ("PASS", "one time; the 4 + 7 split is a solution of the action"),
            ("PASS", "curvature against seven-form flux: one minimum"),
            ("FAIL", "negative energy, and the S^7 radius is twice the AdS radius"),
            ("NOT_EVALUABLE", "shape spectrum not computed"),
            ("PROVISIONAL", "spaces with this symmetry group are known in the literature; not computed"),
            _SMOOTH_MATTER))))


def _flat_casimir() -> Candidate:
    if allowed_minima("sugra11", 0, (-1, 0, 1)) != {"V<0"}:
        raise ValueError("flat spaces no longer allow V<0 only")
    return Candidate("11D, flat T^7/Gamma with Casimir energy (740 classes)", dict(zip(STEPS, (
        ("NOT_EVALUABLE", "the shape equations with Casimir energy are not solved"),
        ("PASS", "one time (round 1)"),
        ("PROVISIONAL", "the signs allow a minimum at fixed shape; coefficients not computed"),
        ("FAIL", "the only minimum allowed has negative energy (S1, S2)"),
        ("NOT_EVALUABLE", "shape potential not computed"),
        ("PASS", "5 of 740 classes (round 1, G3)"),
        ("NOT_EVALUABLE", "220 classes have unclassified codimension-7 points; none is among those 5")))))


def _condensing() -> List[Candidate]:
    both = S3_COUNTS[(True, True)]
    rest = sum(S3_COUNTS.values()) - both
    loci = ("NOT_EVALUABLE", "fields at the singular loci are not reduced to 4D (round 1)")
    time = ("PASS", "one time (round 1)")
    points = ("NOT_EVALUABLE", "codimension-7 points not classified")
    return [
        Candidate("T^7/Gamma, condensation fails S3 (%d classes)" % rest, dict(zip(STEPS, (
            loci, time,
            ("FAIL", "%d classes miss the span condition; %d meet it with no racetrack pair"
             % (S3_COUNTS[(False, False)] + S3_COUNTS[(False, True)], S3_COUNTS[(True, False)])),
            _NO_VACUUM, ("NOT_EVALUABLE", "follows the volume step"),
            ("PASS", "5 classes (round 1, G3)"), points)))),
        Candidate("T^7/Gamma, span condition and racetrack pair (%d classes)" % both, dict(zip(
            STEPS, (
                loci, time,
                ("PROVISIONAL", "every pair crosses other loci, and its larger group is folded"),
                ("FAIL", "negative energy unless hidden charged matter is shown, and none is"),
                ("PROVISIONAL", "the loci span all five moduli; no mass matrix computed"),
                ("NOT_EVALUABLE", "some strata have no assigned group, and every locus above SU(2) is folded"),
                points)))),
    ]


def candidates() -> List[Candidate]:
    return [*_layouts(), _hyperbolic(), _freund_rubin(), _flat_casimir(), *_condensing()]


def render() -> str:
    """The table and the reasons, as markdown."""
    rows = candidates()
    out = ["| Path | %s | First failure |" % " | ".join(STEPS), "|---" * (len(STEPS) + 2) + "|"]
    for c in rows:
        cells = " | ".join(c.steps[k][0].replace("_", " ").lower().replace("pass", "PASS")
                           .replace("fail", "FAIL") for k in STEPS)
        out.append("| %s | %s | %s |" % (c.name, cells, c.first_failure))
    out.append("")
    for c in rows:
        out += ["**%s**" % c.name, ""]
        out += ["- %s: %s." % (k, c.steps[k][1]) for k in STEPS] + [""]
    return "\n".join(out).rstrip() + "\n"
