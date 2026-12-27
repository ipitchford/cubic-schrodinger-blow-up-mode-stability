"""Closed half-boundary, overlap tests and reflected winding."""

from matching import R, C, test, need, tail

pi = R.pi()


def lattice(center, rad, unit):
    """Require a unique multiple of unit in the arc. Existence follows from geometry."""
    need(2 * rad < unit, "nonunique lift")
    n = ((center / unit) + R(1) / 2).floor().unique_fmpz()
    need(
        n is not None and abs(center - int(n) * unit) < rad, ("lift", center, rad, unit)
    )
    return int(n)


def grid():
    # Dyadics. From the bottom axis counterclockwise to the top axis.
    v = C(0, -4.125)
    for group, (n, h) in enumerate(
        [
            (96, C(0.25)),
            (14, C(0, 0.25)),
            (6, C(0, 0.125)),
            (168, C(-0.125)),
            (32, C(-0.0625)),
            (16, C(-0.03125)),
            (32, C(-0.015625)),
        ]
    ):
        for _ in range(n):
            yield v, v + h
            v += h
        need(
            v
            == [
                C(24, -4.125),
                C(24, -0.625),
                C(24, 0.125),
                C(3, 0.125),
                C(1, 0.125),
                C(0.5, 0.125),
                C(0, 0.125),
            ][group],
            "vertex",
        )
    need(v == C(0, 0.125), "grid endpoint")


def cover(j, a, b, stat, depth=0):
    z = (a + b) / 2
    r = abs(b - a) / 2
    need(
        depth < 12 and r.is_exact() and (a.real == b.real or a.imag == b.imag),
        "subdivision",
    )
    stat["tried"] += 1
    try:
        c, d, m = test(j, z, r, verbose=False)
        if 2 * d < pi:
            yield a, b, c, d, m
            return
    except ArithmeticError as exc:
        if depth >= 10:
            raise ArithmeticError((a, b, exc)) from exc
    yield from cover(j, a, z, stat, depth + 1)
    yield from cover(j, z, b, stat, depth + 1)


def count(j, verbose=False):

    # A common holomorphic exterior graph on the entire filled rectangle.
    _, err, rhs = tail(C(R(0, 24), R(-2, 2.125)), j, R(24))
    need(err.is_finite() and err < R((".000379", ".000405")[j]), "global exterior")
    print("filled rectangle", j, "uniform graph error", err, "RHS", rhs, flush=True)
    n = 0
    stat = {"tried": 0}
    mx = R(0)
    mn = R(100)
    gap = pi
    width = R(0)
    last = C(0, -4.125)
    for x, y in grid():
        for a, b, c, d, m in cover(j, x, y, stat):
            need(last == a and 0 < d and 2 * d < pi and m > 0, "arc")
            if not n:
                first = lattice(c, d, pi)
                lift = c
            else:
                k = lattice(lift - c, width + d, 2 * pi)
                lift = c + 2 * k * pi
                gap = gap.min(pi - width - d)
            width = d
            mx = mx.max(d)
            mn = mn.min(m)
            n += 1
            last = b
            if verbose or n % 50 == 0:
                print(
                    "cover",
                    j,
                    n,
                    complex(b),
                    "lift/pi",
                    float(lift / pi),
                    "arc radius",
                    float(d),
                    "margin",
                    float(m),
                    flush=True,
                )
    need(last == C(0, 0.125) and gap > 0, "incomplete")
    end = lattice(lift, width, pi)
    wind = end - first
    print(
        "COUNT",
        j,
        "winding",
        wind,
        "accepted",
        n,
        "attempts",
        stat["tried"],
        "min margin",
        mn,
        "max angle",
        mx,
        "lift slack",
        gap,
        flush=True,
    )
    need(wind == 2 - j, ("unexpected winding", wind))
    need(n == stat["tried"] == 364, "number of discs")
    need(mn > R((".01278", ".26306")[j]), "minimum separation")
    need(mx < R(("1.37158", "1.37235")[j]), "maximum angle")
    need(gap > R((".46099", ".45883")[j]), "minimum slack")
    return wind


if __name__ == "__main__":
    raise SystemExit("Use run_all to enforce all prerequisites and fixed counts.")
