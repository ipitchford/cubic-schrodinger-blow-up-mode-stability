"""Enclose a regular and an exterior frame on a closed spectral disc."""

from bounds import R, C, I, b, eps, shift, coeff, ctx, need, profile, D1, D2
from flint import acb_mat as Mat, acb_poly as Poly, acb_series as Series
import numpy as np
from functools import lru_cache

import math


eye = Mat([[int(i == j) for j in range(4)] for i in range(4)])
two = Mat([[1, 0], [0, 1]])
zero = R(0)


def frob(M):
    return sum(v.abs_upper() ** 2 for v in M.entries()).sqrt().upper()


def sv(M):
    """Bounds on the extreme singular values of a 2-by-2 matrix."""
    a, b1, c, d = M.entries()
    x, y = (
        a.abs_upper() ** 2 + c.abs_upper() ** 2,
        b1.abs_upper() ** 2 + d.abs_upper() ** 2,
    )
    w = (a.conjugate() * b1 + c.conjugate() * d).abs_upper()
    hi = ((x + y + (abs(x - y).upper() ** 2 + 4 * w**2).upper().sqrt()) / 2).sqrt()
    return ((a * d - b1 * c).abs_lower() / hi).lower() if hi > 0 else zero, hi.upper()


def block(T, i, j):
    return Mat(2, 2, [T[k, l] for k in range(i, i + 2) for l in range(j, j + 2)])


def diag(a):
    return Mat([[x if k == l else 0 for k in range(4)] for l, x in enumerate(a)])


def join(A, B):
    return Mat([x + y for x, y in zip(A.tolist(), B.tolist())])


def stack(A, B):
    return Mat(A.tolist() + B.tolist())


def unit(F):
    # Numerical proposal only. All following transforms use its interval inverse.
    q = np.linalg.qr(np.array(F.tolist(), dtype=complex), mode="complete")[0]
    U = Mat(q.tolist())
    need(frob(U.conjugate().transpose() * U - eye) < R("1e-12"), "frame")
    return U


# Upper bounds on ||U||_2, ||U^-1||_2 for the verified frames.
uni = R("1.000000000002")


def tail(z, j, r, w=None):
    """Riccati graph U'=KU of the slow exterior bundle, in a spectral box."""
    L = j * (j + 1)
    c = (abs(1 + z)).max(abs(1 - z)).upper()
    d = (1 - 4 * c / (b * r) ** 2).sqrt()
    A = 2 * c / (b * (1 + d))
    E = A / d
    F = 2 * E * (b + E / r**2) / (b * d)
    g = b - 2 * A / r**2
    p = 2 * z.imag.max(0) / (b * d)
    t = (L + 9 + E) / g
    u = (2 * L + 40 + F + t * (b + 2 * E / r**2)) / g
    # T0 uses V0 (g=0). Remove T0' by one more integration by parts.
    alpha = 1 + I / b
    q = R(3).sqrt()
    q1 = abs(alpha) * q + 2 * D1 / (1 + r)
    q2 = (
        abs(alpha * (alpha + 1)) * q
        + 4 * abs(alpha + 1) * D1 / (1 + r)
        + 4 * D2 / (1 + r) ** 2
    )
    G2 = 6 * (q1**2 + q * q2)
    dv = 6 * q * eps
    dv1 = 6 * (q1 + q * (abs(alpha) + R(1) / 2)) * eps
    Hp = b + 2 * E / r**2
    G3 = (3 * b + 6 * E / r**2) * F / (b * d)
    u2 = (6 * L + G2 + G3 + 2 * Hp * u + 2 * F * t / r**2) / g
    loss = (dv1 + Hp * dv / g) / g
    P0 = u / g
    P1 = (u2 + Hp * P0) / g
    S = t + P0 / r**2
    need(d > 0 and g > 0 and p < 3, "exterior geometry")
    base = loss / (3 - p) + P1 / (r**2 * (5 - p))
    if w is None:
        w = (2 * (base + S**2 / (r**2 * (5 - p)))).upper()
    rhs = base + (S + w) ** 2 / (r**2 * (5 - p))
    need(
        w > 0 and rhs < w and 2 * (S + w) < r**2 * (5 - p),
        ("exterior ball", rhs, w, d, g, p),
    )
    D = []
    Dp = []
    for s in (1, -1):
        a = -I * s * b * r * (1 - (1 - 4 * (1 + s * z) / (b * r) ** 2).sqrt()) / 2
        D.append(a)
        Dp.append(-I * s * b * a / (I * s * b * r + 2 * a))
    q = profile(r / (1 + r))[0] * (-(1 + I / b) * (1 + r).log()).exp()
    V = [[2 * abs(q) ** 2, q * q], [q.conjugate() ** 2, 2 * abs(q) ** 2]]
    K = Mat(2, 2)
    for k, s in enumerate([1, -1]):
        for m in range(2):
            T = ((L / r**2 - Dp[k] if k == m else 0) - V[k][m]) / (
                I * s * b * r + D[k] + D[m]
            )
            K[k, m] = T + (D[k] if k == m else 0)
    # Row infinity norm remainder -> Euclidean norm.
    return K, R(2).sqrt() * (w + P0 / r**2) / r**3, rhs.upper()


def power_poly():
    a, p = Poly([1]), Poly([0, 1])
    s = coeff[0] * a + coeff[1] * p
    for c in coeff[2:]:
        a, p = p, Poly([0, 2]) * p - a
        s += c * p
    return s


P = power_poly()
N = 18
ctx.cap = N + 1


@lru_cache(maxsize=2048)
def potential(x, h):
    """Power coefficients of V at x+h*u, |u|<=1; separate nonanalytic g."""
    a = 1 + x
    y = 1 - 2 / a
    l = h / a
    # Translate polynomial first. In w=l*u/(1+l*u) the new argument is y+2w/a.
    pol = P(Poly([y, 2 / a])) + shift
    X = Series([0, l])
    q = Series(pol.coeffs()[: N + 1])(X / (1 + X)) * ((1 + X) * a) ** (-1 - I / b)
    qb = Series([v.conjugate() for v in q.coeffs()])
    V1, V2 = 2 * q * qb, q * q
    # Nonnegative series majorant P_abs(|l|u/(1-|l|u))/(a*(1-|l|u)^2)
    # with exponent 2 dominating |1+i/b|. Bound the exact coefficient tail of V.
    rho = abs(l)

    M = Poly([v.abs_upper() for v in pol.coeffs()])
    total = (M(rho / (1 - rho)) / (a * (1 - rho) ** 2)).real
    H = Series([0, rho])
    m = Series(M.coeffs()[: N + 1])(H / (1 - H)) / (a * (1 - H) ** 2)
    extra = eps / (a - abs(h))
    tail2 = (total**2 - sum((m * m).coeffs()).real).upper().max(0)
    err = 3 * (tail2 + extra * (2 * total + extra))
    return (
        tuple(V1[k] for k in range(N + 1)),
        tuple(V2[k] for k in range(N + 1)),
        err.upper(),
    )


def scales(r, z, j):
    # Any positive exact dyadics work. Close to flux normalization for each channel.
    x = float(r)
    lam = 1 + j * (j + 1) / x**2 - (float(b) * x / 2) ** 2
    v = complex(z)
    proposed = [
        R(max(0.8, abs(lam + s * (v + 0.5j * float(b)))) ** 0.25) for s in [1, -1]
    ]
    need(all(t > 0 and t.is_exact() for t in proposed), "scales")
    return proposed


def transfer(x, h, z, dz, j, s):
    """In fixed step scales, return T and a bound in 2-norm on the omitted part."""
    L = j * (j + 1)
    need(N == 18 and ctx.cap == 19 and ctx.prec == 120, "series settings")
    v, c, eV = potential(x, h)
    k, l = s[0] * s[0], s[1] * s[1]
    w = s[0] * s[1]
    mn = k.min(l)
    # y = (S U, S^-1 (U'+ i b J r U/2)), dy/du=A(u)y, r=x+h u.
    ah = h * I * b / 2
    coef = []
    norms = []
    mu = zero
    cent = R(L) / x**2
    for i in range(N + 1):
        d = ah * (x if i == 0 else h if i == 1 else 0)
        a = cent * (i + 1) - v[i]
        cent *= -h / x
        if i == 0:
            a += 1 - (b * x) ** 2 / 4
        if i == 1:
            a -= b**2 * x * h / 2
        if i == 2:
            a -= (b * h) ** 2 / 4
        Z = z + I * b / 2 if i == 0 else 0
        f = h * (a + Z) / k
        g = h * (a - Z) / l
        off = -h * c[i] / w
        K, H = (h * k, h * l) if i == 0 else (zero, zero)
        A = Mat(
            [[-d, 0, K, 0], [0, d, 0, H], [f, off, -d, 0], [off.conjugate(), g, 0, d]]
        )
        coef.append(A)
        norms.append(frob(A))
        mu += (abs(K + f).max(abs(H + g)) + abs(off)) / 2
    ratio = abs(h / x)
    need(ratio < 1 and abs(h / (1 + x)) < R("0.5"), "series ratios")
    eL = L / x**2 * ratio ** (N + 1) * ((N + 2) - (N + 1) * ratio) / (1 - ratio) ** 2
    delta = (abs(h) * (eL + eV) / mn).upper()
    # Track the linear term in z+lambda*dz, |lambda|<=1.
    Z = Mat(4, 4)
    Z[2, 0], Z[3, 1] = h * dz / k, -h * dz / l
    nu = (abs(h) * dz / mn).upper()
    sol, lin = [eye], [Mat(4, 4)]
    T, Y = sol[0], lin[0]
    for n in range(N):
        M = coef[n]
        W = Z * sol[n]
        for i in range(n):
            M = M + coef[i] * sol[n - i]
            W = W + coef[i] * lin[n - i]
        sol.append(M / (n + 1))
        lin.append(W / (n + 1))
        T = T + sol[-1]
        Y = Y + lin[-1]
    # Defect of T(u)+lambda*Y(u) for the polynomial generator:
    # high powers u^N and above, plus -lambda^2 Z*Y(u).
    defect = nu * frob(sol[N])
    cum = zero
    quadratic = zero
    for i in range(N + 1):
        cum += frob(sol[N - i]) + frob(lin[N - i])
        defect += norms[i] * cum
        quadratic += nu * frob(lin[i]) / (i + 1)
    err = ((mu + nu + delta).exp() * (delta + quadratic + defect / (N + 1))).upper()
    need(err >= 0 and err.is_finite(), ("transfer", x, h))
    return T, Y, err


def phase(z):
    need(z.abs_lower() > 0, "uncertain local determinant")
    c = z.mid()
    rho = (z - c).abs_upper() / c.abs_lower()
    need(rho < 1, "phase disc")
    return c.arg() + R(0, rho.asin())


class Plane:
    """True basis = frame [I;E] G. Enclose E by lambda*L + remainder."""

    def __init__(self, F, err, s):
        self.s = s
        self.frame = unit(F)
        H = self.frame.inv() * F
        A = block(H, 0, 0)
        e = uni * err
        lo = sv(A)[0]
        need(lo > e, ("initial", lo, e))
        self.rad = ((frob(block(H, 2, 0)) + e) / (lo - e)).upper()
        self.L = Mat(2, 2)
        self.rem = self.rad
        self.arg = phase(A.det())
        self.angle = (2 * (e / lo).asin()).upper()
        self.peak = self.rad
        self.steps = 0

    def rescale(self, s):
        a, b1 = s[0] / self.s[0], s[1] / self.s[1]
        self.s = s
        self.frame = diag([a, b1, 1 / a, 1 / b1]) * self.frame
        return a.max(b1).max(1 / a).max(1 / b1)

    def push(self, T, Y, err, s, x):
        scale = self.rescale(s)
        G = T * self.frame
        U = unit(Mat([v[:2] for v in G.tolist()]))
        inv = U.inv()
        M = inv * G
        P = inv * Y * self.frame
        A1, B1, D1, H1 = [block(P, i, k) for i, k in [(0, 0), (0, 2), (2, 0), (2, 2)]]
        A, B, D, H = [block(M, i, k) for i, k in [(0, 0), (0, 2), (2, 0), (2, 2)]]
        lo = sv(A)[0]
        e = (err * uni**2 * scale * (1 + self.rad**2).sqrt()).upper()
        dev = (
            e + sv(A1 + B * self.L)[1] + sv(B)[1] * self.rem + sv(B1)[1] * self.rad
        ).upper()
        need(lo > dev, ("transport", x, self.rad, lo, dev))
        R1 = D1 + H * self.L
        L = (R1 * A.inv()).mid()
        num = (
            frob(D)
            + frob(R1 - L * A)
            + sv(H)[1] * self.rem
            + sv(H1)[1] * self.rad
            + e
            + sv(L)[1] * dev
        )
        self.rem = (num / (lo - dev)).upper()
        self.L = L
        self.rad = (self.rem + sv(L)[1]).upper()
        self.frame = U
        self.arg += phase(A.det())
        self.angle = (self.angle + 2 * (dev / lo).asin()).upper()
        self.peak = self.peak.max(self.rad)
        self.steps += 1


def initial(j, z, dz, r, s, exterior, w=None):
    zz = z + C(R(0, dz), R(0, dz))
    S = Mat([[s[0], 0], [0, s[1]]])
    J = Mat([[1, 0], [0, -1]])
    if exterior:
        K, e, _ = tail(zz, j, r, w)
        F = stack(S, S.inv() * (K + J * (I * b * r / 2)))
        return Plane(F, e / s[0].min(s[1]), s)
    # y=r^(-j-1) U, y(0)=I. Bound y-I and r*y' by integration.
    m = 1 + abs(zz) + 11 + b * (j + 1)
    a = r * r / (2 * j + 3)
    need(a * (m / 2 + b) < 1, "regular ball")
    dy = m * a / (1 - a * (m / 2 + b))
    D = two * ((j + 1) / r) + J * (I * b * r / 2)
    F = stack(S, S.inv() * D)
    e = dy * (
        s[0].max(s[1]) / 2 + ((j + 1) / 2 + 1 + b * r * r / 4) / (r * s[0].min(s[1]))
    )
    return Plane(F, e, s)


def march(j, z, dz, ext, match, X, w, detail=False):
    r = R(X) if ext else R(1) / 1024
    y = initial(j, z, dz, r, scales(r, z, j), ext, w)
    while r != match:
        x = float(r)
        dx = min(
            x * 0.22,
            1.4
            / (
                0.46 * x
                + math.sqrt(2 + abs(complex(z)) + 0.212 * x * x + j * (j + 1) / x**2)
            ),
        )
        # Dyadic step endpoints; floats only choose the partition.
        step = R(max(1, int(dx * 2**20))) / 2**20
        nxt = (r - step).max(match) if ext else (r + step).min(match)
        need(nxt.is_exact() and (nxt < r if ext else nxt > r), "grid")
        s = scales((r + nxt) / 2, z, j)
        T, Y, e = transfer(r, nxt - r, z, dz, j, s)
        y.push(T, Y, e, s, r)
        if detail and y.steps % 20 == 1:
            print(
                "ext" if ext else "reg",
                y.steps,
                *(float(v) for v in (nxt, e, y.rad, y.angle)),
            )
        r = nxt
    need(r == match and y.steps > 0, "matching endpoint")
    y.push(eye, Mat(4, 4), zero, scales(match, z, j), r)
    return y


def test(j, z, dz, match=2, X=24, w=None, detail=False, verbose=True):

    z = C(z)
    need(
        j in [0, 1] and z.real.is_exact() and z.imag.is_exact() and R(dz) >= 0, "input"
    )
    match = R(match)
    need(match.is_exact() and R(1) / 1024 < match and match < X, "matching radius")
    a, b1 = [march(j, z, R(dz), ext, match, X, w, detail) for ext in (False, True)]

    def cols(y, i):
        return Mat([v[i : i + 2] for v in y.frame.tolist()])

    M = join(cols(a, 0), cols(b1, 0))
    E = join(cols(a, 2), cols(b1, 2))
    # I + M^-1 E diag(E_reg,E_ext), entire determinant and angular margin.
    D = M.inv() * E * diag([a.rad, a.rad, b1.rad, b1.rad])
    eta = frob(D)
    need(eta < 1, ("match", eta, a.rad, b1.rad))
    arg = phase(M.det()) + a.arg + b1.arg
    # Sum |lambda_i| <= sqrt(4) ||perturbation||_F. Use convexity of asin.
    ang = (2 * eta.asin() + a.angle + b1.angle + arg.rad()).upper()
    arg = arg.mid()
    need(ang.is_finite(), "phase")
    margin = (abs(M.det()) * (1 - eta) ** 4).lower()
    need(margin > 0, "normalized margin")
    if verbose:
        print(
            "j",
            j,
            "z",
            complex(z),
            "dz",
            float(dz),
            "steps",
            a.steps + b1.steps,
            "peak",
            float(a.peak),
            float(b1.peak),
            "radii",
            float(a.rad),
            float(b1.rad),
            "eta",
            float(eta),
            "margin",
            float(margin),
            "arg",
            math.remainder(float(arg), 2 * math.pi),
            "+/-",
            float(ang),
            flush=True,
        )
    return arg, ang, margin


if __name__ == "__main__":
    raise SystemExit("Use run_all to enforce all prerequisites and fixed counts.")
