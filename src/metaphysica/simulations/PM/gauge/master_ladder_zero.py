"""Lane L3a: zero modes and the nonabelian gauge source on the 13D -> 4D step of the master ladder.

The massless 4D spectrum is counted on Y_7 x K_2 by using `metaphysica.actions.zero_modes`
twice (G2 on Y_7, then flat on K_2) and compared with what PM's actions declare. A mismatch
is a failing check, never patched. The second step needs a flat torus, so it is evaluated
only for `residual_space` = flat_t2; other options report "not evaluated".

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Callable, Dict, List, Mapping, Optional

from metaphysica.actions.correspondence import Correspondence
from metaphysica.actions.model import DECLARED_SECTOR, Action, Field
from metaphysica.actions.spinors import dirac_dim
from metaphysica.actions.zero_modes import zero_modes
from metaphysica.simulations.PM.gauge import master_ladder_steps as S

# The D-028 class (name) whose singular A_(k-1) loci are kept to give nonabelian gauge
# fields. PM declares none today (L3a); set it only when a class is adopted.
GAUGE_SOURCE_CLASS: Optional[str] = None
GAUGE_REF = ("Acharya hep-th/9812205; Atiyah & Witten hep-th/0107177: M-theory on a smooth G2 "
             "gives U(1)^b2 only, from its 3-form; nonabelian groups need singular loci kept")


FLAT_K2 = "flat_t2"  # the only `residual_space` option that is a flat torus
T2_BETTI = {0: 1, 1: 2, 2: 1}


def _as_fields(counts: Mapping[str, int]) -> List[Field]:
    """One field per counted zero mode, so `zero_modes` can reduce the result again."""
    return [Field("%s%d" % (kind, i), kind, 1, Fraction(0))
            for kind, count in counts.items() for i in range(count)]


def _k2_reason(k2: str) -> str:
    return ("not evaluated: the K_2 zero modes are counted only for a flat torus (%s), and "
            "`residual_space` is %s" % (FLAT_K2, k2))


def massless_spectrum(parent: Action, betti: Mapping[int, int], k2: str) -> Dict[str, int]:
    """Kind -> number of massless 4D fields of the parent on Y_7 (G2) x K_2.

    Raises ValueError when K_2 is not the flat torus.
    """
    if k2 != FLAT_K2:
        raise ValueError(_k2_reason(k2))
    on_y7 = zero_modes(parent.fields, 7, betti, "G2")
    return zero_modes(_as_fields(on_y7), 2, T2_BETTI, "flat")


def reduced_fields(child: Action) -> List[Field]:
    """The child's fields that come from the reduction: not those of declared terms only."""
    declared = {f for t in child.terms if t.origin == DECLARED_SECTOR for f in t.factors}
    other = {f for t in child.terms if t.origin != DECLARED_SECTOR for f in t.factors}
    return [f for f in child.fields if f.name not in declared - other]


def zero_mode_rule_for(parent: Action, child: Action, k2: str
                       ) -> Optional[Callable[[Mapping[int, int]], Dict[str, int]]]:
    """Betti -> {child field name: components}, from `massless_spectrum`; None if K_2 is
    not the flat torus (see `not_evaluated`).

    A kind the child does not declare keeps the kind name, so it reports as undeclared.
    """
    if k2 != FLAT_K2:
        return None

    def rule(betti: Mapping[int, int]) -> Dict[str, int]:
        out: Dict[str, int] = {}
        for kind, count in massless_spectrum(parent, betti, k2).items():
            fields = [f for f in reduced_fields(child)
                      if f.kind == kind or (kind == "vector" and f.kind == "form:1")]
            name = fields[0].name if fields else kind
            out[name] = count * (dirac_dim(child.dim) if kind == "spinor" else 1)
        return out
    return rule


def not_evaluated(k2: str) -> tuple:
    """A failing check in place of the zero-mode counts when K_2 is not the flat torus."""
    if k2 == FLAT_K2:
        return ()
    return (Correspondence("zero_modes:not_evaluated", "4D", "residual_space fork",
                           lambda: ("not evaluated", False, _k2_reason(k2))),)


def declared_nonabelian(*actions: Action) -> Dict[str, str]:
    """SU(3) or SU(2) content PM declares in the given actions: fields or open terms."""
    out = {}
    for a in actions:
        for f in a.fields:
            if "SU(" in f.name:
                out["%s:%s" % (a.id, f.name)] = f.kind
        for t in a.terms:
            ref = S.OPEN_TERMS.get("%s:%s" % (a.id, t.id), ("", ()))[0]
            if "SU(3)" in ref or "SU(2)" in ref:
                out["%s:%s" % (a.id, t.id)] = ref
            if t.id in ("ym_su3", "ym_su2") and t.origin == DECLARED_SECTOR:
                out["%s:%s" % (a.id, t.id)] = "declared input, not derived"
    return out


def active_scan() -> Dict[str, object]:
    """D-028 scan of the active Z2^3 with its A1 loci kept singular."""
    from metaphysica.simulations.PM.geometry import orbifold_gauge_scan as o

    lat = o.z7_lattice()
    rec = o.analyse(o.close_group(o.active_generators(lat, o.phi_active())), lat)
    ks = tuple(sorted({r["k"] for r in rec["strata"] if r["kind"] == "A"}))
    kept = o.betti_with_keep(rec["flat_betti"], rec["strata"], keep=ks)
    return {"gauge": rec["gauge"]["text"], "has_su3_su2": rec["gauge"]["has_su3_su2"],
            "b1": sorted({r["b1"] for r in rec["strata"]}), "kept_b2_b3": (kept[2], kept[3]),
            "smooth_b2_b3": (rec["betti"][2], rec["betti"][3])}


def nonabelian_gauge_source(a4: Action, parent: Action,
                            betti: Mapping[int, int]) -> Correspondence:
    def compute():
        vectors = zero_modes(parent.fields, 7, betti, "G2").get("vector", 0)
        claims = declared_nonabelian(a4)
        scan = active_scan()
        detail = ("on the smooth Y_7 (b2 = %d) the fields of %s give %d vectors; PM declares SU(3)/SU(2) in %s; source class: %s. "
                  "Active Z2^3 with its 12 A1 loci kept: %s with b1 = %s adjoint chirals "
                  "(non-chiral), has_su3_su2 = %s, kept (b2, b3) = %s. %s"
                  % (betti[2], parent.id, vectors, sorted(claims) or "nothing", GAUGE_SOURCE_CLASS, scan["gauge"],
                     scan["b1"], scan["has_su3_su2"], scan["kept_b2_b3"], GAUGE_REF))
        holds = not claims or GAUGE_SOURCE_CLASS is not None
        return ("no source" if claims and not holds else "ok"), holds, detail

    return Correspondence("nonabelian_gauge_source", "4D", GAUGE_REF, compute)
