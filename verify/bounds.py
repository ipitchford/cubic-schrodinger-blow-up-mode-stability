"""Profile enclosures and degree-two comparison in log radius."""

from fetch import coefficients, SOURCE
from gates import need
from flint import arb as R, acb as C, fmpq, ctx

ctx.prec = 120
ctx.threads = 1
I = C(0, 1)
b0 = R(772201763088846) / 841768781900003
b = b0 + R(0, "1e-10")
eps = R("1.2e-6")


def load():
    parts = coefficients(SOURCE.read_bytes())
    return [
        C(R(fmpq(x.numerator, x.denominator)), R(fmpq(y.numerator, y.denominator)))
        for x, y in zip(*parts)
    ]


coeff = load()
p1 = sum(coeff)
dp1 = sum(k * k * c for k, c in enumerate(coeff))
shift = 2 * I * b / (1 - I * b) * dp1 - p1
# Markov for a single T_k and its exact endpoint second derivative.
D1 = sum(k * k * abs(c) for k, c in enumerate(coeff))
D2 = sum(k * k * (k * k - 1) * abs(c) for k, c in enumerate(coeff)) / 3


def box(h):
    return C(R(0, h), R(0, h))


def profile(t):
    """q=(1+r)^(1+i/b) Q and d=(1+r)^(1+i/b) r Q', t=r/(1+r)."""
    y = 2 * t - 1
    u = y.mid()
    h = y.rad()
    T, U = R(1), R(0)
    p, dp = coeff[0], C(0)
    # T_{k+1} = u T_k - (1-u^2) U_{k-1}, U_k=T_k+u U_{k-1}
    v = 1 - u * u
    for k in range(1, 51):
        T, U = u * T - v * U, T + u * U
        p += coeff[k] * T
        dp += coeff[k] * k * U
    q = p + shift + box(eps + D1 * h)
    d = 2 * t * (1 - t) * (dp + box(D2 * h)) + box(eps / 2) - (1 + I / b) * t * q
    return q, d


def matrices(t, sign=1):
    q, d = profile(t)
    v = 2 * (q * q.conjugate()).real
    a = q * q
    w = -v - 4 * (q.conjugate() * d).real
    c = -a - 2 * q * d - sign * (2 * I / b) * a
    return (v, a), (w, c), q, d


def bounds(n=16384):
    need(n == 16384, "radial cells")
    # Order: V_f, B_f, V_r, B_r, Q^2, r^3 row norm of V', V_r,B_r exterior.
    maxima = [R(0)] * 8
    lower = R(10)
    need(b > R(".917") and b < R(".918") and D1 < 12, "parameters")
    for i in range(n):
        t = R(2 * i + 1, 1) / (2 * n)
        need(t.contains(R(i) / n) and t.contains(R(i + 1) / n), ("cell coverage", i))
        (v, a), (w, c), q, d = matrices(t)
        A, B = v + abs(a), w + abs(c)
        l, m = t * t, (1 - t) * (1 - t)
        vals = [
            A * (l + m),
            B * (l + m),
            A * l,
            B * l,
            v * m / 2,
            6 * l * abs(q) * abs(d),
        ]
        if not t < R(32) / 33:
            vals.extend([A * l, B * l])
        for k, x in enumerate(vals):
            maxima[k] = maxima[k].max(x.upper())
        lower = lower.min(abs(q).lower())
    limits = list(
        map(
            R,
            ("10.960", "9.837", "7.089", "8.168", "3.559", "19.191", "6.109", "6.166"),
        )
    )
    print("upper bounds (Vf Bf Vr Br Q2 dV Vr_ext Br_ext)", *(str(x) for x in maxima))
    print("lower (1+r)|Q|", lower)
    for k, (x, y) in enumerate(zip(maxima, limits)):
        need(x < y, ("bound", k, x, y))
    need(lower > R("1.424"), "possible profile zero")
    # Require proof that the wrong sign actually violates the r^2 bound.
    t = R(2) / 3
    w, c = matrices(t, -1)[1]
    bad = t * t * (w + abs(c))
    need(bad > R("13.40"), "reversed sign survived")
    print("CONTROL reversed sign, r^2 B_max(2)", bad, "> 13.40")


def interval(a, b):
    return a.union(b)


def riccati(n=32768, delta="0.05"):
    """Generate dyadic linear splines and verify independently of predictor accuracy."""
    need(n == 32768, "comparison cells")
    h = 7 * R(2).log() / n
    prev = R(1) / 4
    S = [(R(2), C(0))] * 2
    mins = [R(1)] * 2
    cap = R(25) / 4
    for i in range(n):
        nxt = ((i + 1) * h).exp() / 4
        r = interval(prev, nxt)
        # Monotonic compactification, avoid interval division of r by 1+r.
        t = interval(prev / (1 + prev), nxt / (1 + nxt))
        phase = (-2 * I / b * (1 + r).log()).exp()
        for k, (v, c) in enumerate(matrices(t)[:2]):
            m, f = cap - t * t * v, -t * t * c * phase
            x, y = S[k]
            # Predictor may round arbitrarily. All acceptance tests use the actual knots.
            X = (x + h * (m.mid() - x * x - abs(y) ** 2 - R(delta))).mid()
            Y = (y + h * (f.mid() - 2 * x * y)).mid()
            a = interval(x, X)
            u = C(interval(y.real, Y.real), interval(y.imag, Y.imag))
            diag = m - (X - x) / h - a * a - abs(u) ** 2
            off = f - (Y - y) / h - 2 * a * u
            eig = diag - abs(off)
            need(eig > R((".04456", ".01233")[k]), ("residual", k, i, eig))
            mins[k] = mins[k].min(eig.lower())
            if i == 0 and k == 0:
                # Replace the slope by +10 I on this first cell. Fail already at x0.
                test = m - 10 - x * x - abs(y) ** 2 - abs(f - 2 * x * y)
                need(test < 0, "slope control survived")
                print("CONTROL bad first slope, residual eigenvalue", test, "< 0")
            S[k] = (X, Y)
        prev = nxt
    print("residual lower bounds V B", *mins, "steps", n, "delta", delta)
    for k, (x, y) in enumerate(S):
        print("terminal lambda_min", k, x - abs(y))
        need(x - abs(y) > R((".735", ".521")[k]), ("terminal", k))
    need(
        cap - 11 * R(1) / 16 - 4 > R(".01") and cap - R("6.166") > R(".01"),
        "inner extension",
    )


if __name__ == "__main__":
    raise SystemExit("Use run_all to enforce all prerequisites and fixed counts.")
