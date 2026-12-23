"""Independent derivations of the master-action claims (rules S4). Imports no metaphysica code.

Conventions: mostly plus, MTW curvature sign. Exact arithmetic throughout.

Copyright (c) 2025-2026 Andrew Keith Watts. All rights reserved.
"""

from __future__ import annotations

from fractions import Fraction as Fr
from functools import lru_cache

import sympy as sp

T = sp.Symbol("t")


def _christoffel(g, x):
    """{(L, M, N): Gamma^L_MN} of the diagonal metric g(x), zero entries omitted."""
    n, out = len(g), {}
    for L in range(n):
        for M in range(n):
            for N in range(n):
                v = 0
                if L == M:
                    v += sp.diff(g[L], x[N])
                if L == N:
                    v += sp.diff(g[L], x[M])
                if M == N:
                    v -= sp.diff(g[M], x[L])
                if v != 0:
                    out[L, M, N] = v / (2 * g[L])
    return out


def ricci_diagonal(g, x):
    """(R_MM list, R) of a diagonal metric."""
    n, gam = len(g), _christoffel(g, x)
    G = lambda *k: gam.get(k, 0)  # noqa: E731
    trace = [sum(G(L, L, P) for L in range(n)) for P in range(n)]
    ric = []
    for M in range(n):
        v = sum(sp.diff(G(L, M, M), x[L]) for L in range(n)) - sp.diff(trace[M], x[M])
        v += sum(trace[P] * G(P, M, M) for P in range(n))
        v -= sum(G(L, M, P) * G(P, M, L) for L in range(n) for P in range(n)
                 if (L, M, P) in gam)
        ric.append(v)
    return ric, sum(r / gm for r, gm in zip(ric, g))


def _coords(n):
    return [T] + list(sp.symbols("z1:%d" % n))


def euler_lagrange(L, q):
    """dL/dq - d/dt dL/dq' + d2/dt2 dL/dq''."""
    d1, d2 = sp.diff(q, T), sp.diff(q, T, 2)
    y0, y1, y2 = sp.symbols("y0 y1 y2")
    flat = L.subs(d2, y2).subs(d1, y1).subs(q, y0)
    back = {y2: d2, y1: d1, y0: q}
    part = lambda y: sp.diff(flat, y).subs(back, simultaneous=True)  # noqa: E731
    return part(y0) - sp.diff(part(y1), T) + sp.diff(part(y2), T, 2)


# --- check 1 -------------------------------------------------------------------------------

def scalar_gravity(dim, potential, c, kinetic_sign=-1):
    """Equations of sqrt(-g)[c R + kinetic_sign/2 (d phi)^2 - V], from N(t), a(t), phi(t).

    Returns the variational E_00, E_ii, scalar equation and the tensors built by hand, all at
    N = 1. E_MN means 2c G_MN - T_MN + g_MN V.
    """
    N, a, phi = (sp.Function(n)(T) for n in ("N", "a", "phi"))
    g = [-N ** 2] + [a ** 2] * (dim - 1)
    ric, R = ricci_diagonal(g, _coords(dim))
    dphi2 = -sp.diff(phi, T) ** 2 / N ** 2
    V = potential(phi)
    L = N * a ** (dim - 1) * (c * R + sp.Rational(kinetic_sign, 2) * dphi2 - V)
    one = lambda e: sp.simplify(e.subs(N, 1).doit())  # noqa: E731
    el = {q: one(euler_lagrange(L, q)) for q in (N, a, phi)}
    T_MN = [sp.diff(phi, T) ** 2 - g[0] * dphi2 / 2, -g[1] * dphi2 / 2]
    tensor = [one(2 * c * (ric[i] - g[i] * R / 2) - T_MN[i] + g[i] * V) for i in (0, 1)]
    box = -(sp.diff(phi, T, 2) + (dim - 1) * sp.diff(a, T) / a * sp.diff(phi, T))
    return {"E00": sp.simplify(el[N] / a ** (dim - 1)),
            "Eii": sp.simplify(-el[a] / ((dim - 1) * a ** (dim - 4))),
            "scalar": sp.simplify(el[phi] / a ** (dim - 1)),
            "tensor00": tensor[0], "tensorii": tensor[1],
            "box_minus_dV": sp.simplify(box - sp.diff(V, phi))}


# --- check 2 -------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def einstein_frame_kinetic(n):
    """K in L = (M^2/2) sqrt(-g_E)[R_E - K (d psi)^2], internal radius e^psi, computed."""
    if n < 1:
        raise ValueError("need at least one internal dimension")
    N, a, psi = (sp.Function(s)(T) for s in ("N", "a", "psi"))
    weyl = sp.exp(-n * psi / 2)
    g = [-(N * weyl) ** 2] + [(a * weyl) ** 2] * 3 + [sp.exp(2 * psi)] * n
    _, R = ricci_diagonal(g, _coords(4 + n))
    full = sp.powsimp(sp.expand(N * weyl * (a * weyl) ** 3 * sp.exp(n * psi) * R))
    _, R4 = ricci_diagonal([-N ** 2] + [a ** 2] * 3, _coords(4))
    K = sp.Symbol("K")
    rest = full - N * a ** 3 * (R4 + K * sp.diff(psi, T) ** 2 / N ** 2)
    eqs = [sp.simplify(sp.powsimp(euler_lagrange(rest, q), deep=True)) for q in (N, a, psi)]
    sols = set()
    for e in eqs:
        if e != 0:
            sols.update(sp.solve(e, K))
    if len(sols) != 1 or any(sp.simplify(e.subs(K, list(sols)[0])) != 0 for e in eqs):
        raise ArithmeticError("no unique kinetic coefficient for n = %d: %s" % (n, sols))
    return sols.pop()


def gamma_linearised(n):
    """gamma from linearised (4+n)D Einstein equations, dust coupled to the 4D metric only.

    ds^2 = -(1+2 Phi)dt^2 + (1-2 Psi)dx^2 + (1+2 S)dy^2, one Fourier mode k along x.
    """
    D = 4 + n
    Phi, Psi, S, k, rho = sp.symbols("Phi Psi S k rho")
    eta = [-1] + [1] * (D - 1)
    h = [-2 * Phi] + [-2 * Psi] * 3 + [2 * S] * n
    d = lambda M: sp.I * k if M == 1 else 0  # noqa: E731

    def gam(L, M, N):
        val = lambda A, B: h[A] if A == B else 0  # noqa: E731
        return eta[L] * (d(M) * val(L, N) + d(N) * val(L, M) - d(L) * val(M, N)) / 2

    eqs = []
    for M in (0, 1, 2, D - 1):
        ric = d(1) * gam(1, M, M) - d(M) * sum(gam(L, M, L) for L in range(D))
        source = (rho if M == 0 else 0) - eta[M] * (-rho) / (D - 2)
        eqs.append(sp.expand(ric - source))  # units 8 pi G = 1
    sol = sp.solve(eqs, [Phi, Psi, S], dict=True)
    if len(sol) != 1:
        raise ArithmeticError("linearised equations have no unique solution for n = %d" % n)
    return sp.simplify(sol[0][Psi] / sol[0][Phi])


def scalar_coupling_strength(n):
    """Exchange strength of the canonical modulus relative to the graviton's: n^2 / (2 K)."""
    return sp.Rational(n * n, 1) / (2 * einstein_frame_kinetic(n))


# --- check 3 -------------------------------------------------------------------------------

# one generation, left-handed Weyl: (SU(3): 1, 3 or -3 for 3bar; SU(2) dim; hypercharge)
GENERATION = {"Q": (3, 2, Fr(1, 6)), "uc": (-3, 1, Fr(-2, 3)), "dc": (-3, 1, Fr(1, 3)),
              "L": (1, 2, Fr(-1, 2)), "ec": (1, 1, Fr(1))}


def anomalies(content):
    """The six sums; SU(N) index T(fundamental) = 1/2, cubic index +1 for 3, -1 for 3bar."""
    out = dict.fromkeys(("SU3^3", "SU3^2 U1", "SU2^2 U1", "U1^3", "grav^2 U1"), Fr(0))
    doublets = 0
    for su3, su2, y in content.values():
        colour = abs(su3)
        out["U1^3"] += colour * su2 * y ** 3
        out["grav^2 U1"] += colour * su2 * y
        if colour == 3:
            out["SU3^3"] += (1 if su3 > 0 else -1) * su2
            out["SU3^2 U1"] += Fr(1, 2) * su2 * y
        if su2 == 2:
            out["SU2^2 U1"] += Fr(1, 2) * colour * y
            doublets += colour
    out["witten_parity"] = doublets % 2
    return out


# --- check 4 -------------------------------------------------------------------------------

INPUTS = ("mu2", "lam", "m_sigma", "V0", "lam_chi")


def declared_potential(mu2, lam, m2_sigma, V0, lam_chi):
    """(V, fields): V = -mu2|H|^2 + lam|H|^4 + m^2 sigma^2/2 + V0 exp(-lam_chi chi), M_Pl=1."""
    h = sp.symbols("h1:5", real=True)
    sigma, chi = sp.symbols("sigma chi", real=True)
    x = sum(v ** 2 for v in h) / 2  # |H|^2 with canonical real components
    V = -mu2 * x + lam * x ** 2 + m2_sigma * sigma ** 2 / 2 + V0 * sp.exp(-lam_chi * chi)
    return V, list(h) + [sigma, chi]


def vacuum_of(mu2, lam, m2_sigma, V0, lam_chi):
    """Stationary point in (h, sigma) at fixed chi (chi has none), mass matrix and value."""
    V, f = declared_potential(mu2, lam, m2_sigma, V0, lam_chi)
    h4, sigma, chi = f[3], f[4], f[5]
    at_zero = {f[0]: 0, f[1]: 0, f[2]: 0, sigma: 0}
    roots = sp.solve(sp.diff(V.subs(at_zero), h4), h4)
    v = [r for r in roots if r != 0 and sp.sympify(r).is_positive]
    if len(v) != 1:
        raise ArithmeticError("no unique positive Higgs vev: %s" % roots)
    point = dict(at_zero)
    point[h4] = v[0]
    if any(sp.simplify(sp.diff(V, q).subs(point)) != 0 for q in f[:5]):
        raise ArithmeticError("not stationary in the Higgs and sigma directions")
    mass = sp.simplify(sp.hessian(V, f).subs(point))
    return {"v2": sp.simplify(v[0] ** 2), "mass": mass, "value": sp.simplify(V.subs(point)),
            "chi_slope": sp.simplify(sp.diff(V, chi).subs(point))}


# --- check 5: gamma matrices as exact Pauli strings ------------------------------------------
# A string is (p, x, z) = i^p X^x Z^z on qubits given by the bit masks x and z.

def _odd(m):
    return bin(m).count("1") % 2


def mul(a, b):
    return ((a[0] + b[0] + 2 * _odd(a[2] & b[1])) % 4, a[1] ^ b[1], a[2] ^ b[2])


def transpose(a):
    return ((a[0] + 2 * _odd(a[1] & a[2])) % 4, a[1], a[2])


def conj(a):
    return (-a[0] % 4, a[1], a[2])


def dagger(a):
    return conj(transpose(a))


def neg(a):
    return ((a[0] + 2) % 4, a[1], a[2])


def product(strings):
    out = (0, 0, 0)
    for s in strings:
        out = mul(out, s)
    return out


def gammas(s, t):
    """Gammas of signature (s, t): the first s square to +1, the last t to -1."""
    D = s + t
    out = []
    for j in range(D // 2):
        bit, string = 1 << j, (1 << j) - 1
        out += [(0, bit, string), (1, bit, string | bit)]  # X, Y = iXZ
    if D % 2:
        out.append((0, 0, (1 << (D // 2)) - 1))
    return out[:s] + [((g[0] + 1) % 4, g[1], g[2]) for g in out[s:]]


def clifford_holds(s, t):
    g = gammas(s, t)
    for a in range(len(g)):
        if mul(g[a], g[a]) != ((0 if a < s else 2), 0, 0):
            return False
        if any(mul(g[a], g[b]) != neg(mul(g[b], g[a])) for b in range(a)):
            return False
    return True


def intertwiners(s, t, image):
    """Products M of gammas with M g M^-1 = eta image(g) for every g and one eta."""
    g = gammas(s, t)
    out = []
    for keep in (True, False):
        M = product([x for x in g if (image(x) == x) == keep])
        signs = set()
        for x in g:
            lhs = mul(mul(M, x), dagger(M))
            signs.add(1 if lhs == image(x) else -1 if lhs == neg(image(x)) else 0)
        if len(signs) == 1 and 0 not in signs and M not in out:
            out.append(M)
    return out


def _symmetry(M):
    return "sym" if transpose(M) == M else "antisym"


def _fate(M, weyl):
    """Fate of Psi^T M dPsi for anticommuting Psi (chirality block if weyl)."""
    if weyl and _odd(M[1]):
        return "zero"
    return "nonzero" if _symmetry(M) == "sym" else "total_derivative"


def holomorphic_kinetic(s, t):
    """Set of verdicts of Psi^T C Gamma^M d_M Psi over every C and M (Weyl iff D is even)."""
    weyl = (s + t) % 2 == 0
    Cs = intertwiners(s, t, transpose)
    if not Cs:
        raise ArithmeticError("no charge conjugation in (%d, %d)" % (s, t))
    return {_fate(mul(C, g), weyl) for C in Cs for g in gammas(s, t)}


def hermitian_kinetic(s, t):
    """Set of verdicts of Psi^dagger A Gamma^M d_M Psi, A the product of timelike gammas."""
    weyl = (s + t) % 2 == 0
    g = gammas(s, t)
    A = product(g[s:])
    return {"zero" if weyl and _odd(mul(A, x)[1]) else "nonzero" for x in g}


def reality(s, t):
    """(Majorana exists, Majorana-Weyl exists): B conj(B) = 1, and B keeps chirality."""
    B = [b for b in intertwiners(s, t, conj) if mul(b, conj(b)) == (0, 0, 0)]
    keeps = [b for b in B if (s + t) % 2 == 0 and not _odd(b[1])]
    return bool(B), bool(keeps)
