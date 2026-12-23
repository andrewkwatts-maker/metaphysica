"""Which sources can fix the volume modulus: sign patterns in the size L (S1).

Frame. D = 4 + n, internal metric L^2 g. The 4D Planck term carries L^n, so the 4D
Einstein metric is g_J = L^-n g_E and sqrt(-g_J) = L^-2n sqrt(-g_E). The internal
volume gives L^n. So V ~ L^(-2n) * L^n * rho(L) = L^-n rho, rho the D-dim density:
- bulk cosmological constant: rho = const, a = n;
- curvature: rho = -R/2 ~ L^-2, a = n + 2, sign minus that of the integrated R;
- internal q-form flux, fixed quanta: rho ~ |F|^2 ~ L^-2q, a = n + 2q, positive;
- 4D-filling brane on k internal dimensions: rho ~ T L^k / L^n, a = 2n - k, sign of T;
- one-loop Casimir of massless fields: rho ~ L^-D = L^-(n+4), a = 2n + 4, either sign.

Verdict. Put x = 1/L (monotone, so minima map to minima) and V = sum c_i x^a_i with
0 < a_1 < ... < a_m. Then V(0) = 0, and V' = sum c_i a_i x^(a_i-1) has the sign
pattern of V. By Descartes' rule (generalised by Rolle to any real exponents) the
word of signs that V' takes along x > 0 begins with sign c_1, ends with sign c_m and
changes sign no more often than the pattern does.
- A minimum needs V' to go from - to +, so the pattern needs "- ... +".
- A minimum with V >= 0: V > 0 just left of it, V' < 0 there, and V(0) = 0 <= V(min),
  so V' > 0 somewhere before. V' reads + - +, so the pattern needs "+ ... - ... +".
- A minimum with V < 0 needs only "- ... +" (if the pattern starts with +, that
  already is + - +).
Sufficient, for some positive magnitudes: take those two or three terms, where the
minimum is non-degenerate and (for three) its value crosses zero as the first
coefficient varies; then give every other term a small enough coefficient.

So V<0 is allowed iff "-+" is a subsequence; V=0 and V>0 iff "+-+" is.
Necessary for a vacuum at every shape, not sufficient. V identically zero is not a
minimum.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""
from __future__ import annotations

from itertools import product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

__all__ = ["exponent", "pattern", "verdict", "enumerate_actions", "KINDS"]

KINDS = ("V>0", "V=0", "V<0")
SIGNS = (-1, 0, 1)
GRAVITY_DIMS = range(5, 27)

Pattern = Tuple[int, ...]
Term = Tuple[int, int]  # (exponent a, sign)


def exponent(source: str, n: int, q: int = 0, k: int = 0) -> int:
    """a in V ~ L^-a for n internal dimensions; raises on an impossible source."""
    if not isinstance(n, int) or n < 1:
        raise ValueError("n must be a positive integer, got %r" % (n,))
    if source == "cosmological":
        return n
    if source == "curvature":
        return n + 2
    if source == "flux":
        if not 1 <= q <= n:
            raise ValueError("flux rank q=%r needs 1 <= q <= n=%d" % (q, n))
        return n + 2 * q
    if source == "brane":
        if not 0 <= k <= n:
            raise ValueError("wrapped dimension k=%r needs 0 <= k <= n=%d" % (k, n))
        return 2 * n - k
    if source == "casimir":
        return 2 * n + 4
    raise ValueError("unknown source %r" % (source,))


def pattern(terms: Iterable[Term]) -> List[Pattern]:
    """Every sign pattern the terms allow, in increasing exponent.

    Equal exponents with both signs have an undetermined sum: branch over -, 0, +.
    """
    merged: Dict[int, set] = {}
    for a, sign in terms:
        if a <= 0 or sign not in (-1, 1):
            raise ValueError("term needs exponent > 0 and sign +-1, got %r" % ((a, sign),))
        merged.setdefault(a, set()).add(sign)
    choices = [SIGNS if len(merged[a]) > 1 else tuple(merged[a]) for a in sorted(merged)]
    out: List[Pattern] = []
    for combo in product(*choices):
        reduced = tuple(s for s in combo if s != 0)
        if reduced not in out:
            out.append(reduced)
    return out


def _contains(signs: Pattern, word: Pattern) -> bool:
    rest = iter(signs)
    return all(letter in rest for letter in word)


def verdict(signs: Sequence[int]) -> Tuple[str, ...]:
    """Kinds of minimum (subset of KINDS) some positive magnitudes give."""
    signs = tuple(signs)
    if any(s not in (-1, 1) for s in signs):
        raise ValueError("pattern entries must be +-1, got %r" % (signs,))
    if _contains(signs, (1, -1, 1)):
        return KINDS
    return ("V<0",) if _contains(signs, (-1, 1)) else ()


def _terms(n: int, combo: Dict[str, Any]) -> List[Term]:
    """Terms of one combination; `curvature` is the sign of the integrated R."""
    found = [("curvature", -combo["curvature"], {}),
             ("casimir", combo["casimir"], {}),
             ("flux", int(combo.get("g4", False)), {"q": 4}),
             ("flux", int(combo.get("g7", False)), {"q": 7}),
             ("cosmological", combo.get("cosmological", 0), {}),
             ("brane", combo.get("m5", 0), {"k": 2})]
    return [(exponent(name, n, **extra), sign) for name, sign, extra in found if sign]


def _record(action: str, dim: int, combo: Dict[str, Any], apply_s2: bool) -> Dict[str, Any]:
    used = dict(combo)
    dropped = apply_s2 and used.get("g4", False) and used.get("g7", False)
    if dropped:
        used["g7"] = False
    n = dim - 4
    branches = [{"pattern": "".join("+" if s > 0 else "-" for s in p),
                 "allows": list(verdict(p))} for p in pattern(_terms(n, used))]
    allowed = [k for k in KINDS if any(k in b["allows"] for b in branches)]
    return {"action": action, "D": dim, **combo, "g7_dropped_by_s2": dropped,
            "realisable": not (n == 1 and combo["curvature"] != 0),
            "branches": branches, "allows": allowed}


def _base_combos() -> List[Tuple[str, int, Dict[str, Any]]]:
    out = [("gravity_spinor", dim, {"curvature": r, "casimir": c})
           for dim, r, c in product(GRAVITY_DIMS, SIGNS, SIGNS)]
    out += [("sugra11", 11, {"curvature": r, "casimir": c, "g4": g4, "g7": g7})
            for r, c, g4, g7 in product(SIGNS, SIGNS, (False, True), (False, True))]
    return out


def _declared_combos() -> List[Tuple[str, int, Dict[str, Any]]]:
    """Sources absent from the actions; an M5 has positive tension."""
    out = []
    for action, dim, combo in _base_combos():
        branes = (0, 1) if action == "sugra11" else (0,)
        for cc, m5 in product(SIGNS, branes):
            if cc or m5:
                out.append((action, dim, {**combo, "cosmological": cc, "m5": m5}))
    return out


def enumerate_actions(apply_s2: bool = False) -> Dict[str, List[Dict[str, Any]]]:
    """{'action': own sources only, 'declared': with extra sources}.

    g4 on means a non-zero free class of G4; apply_s2 then drops the seven-form term.
    """
    tables = {"action": _base_combos(), "declared": _declared_combos()}
    return {name: [_record(a, d, c, apply_s2) for a, d, c in combos]
            for name, combos in tables.items()}
