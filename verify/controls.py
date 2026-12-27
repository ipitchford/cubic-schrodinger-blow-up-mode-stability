"""Distinguish strict counterexamples from expected failures to enclose."""

from matching import R, C, need, test, tail, phase
from contour import lattice, pi, grid
from bounds import matrices, b


def rejects(fn, kind):
    try:
        fn()
    except ArithmeticError as exc:
        detail = exc.args[0]
        tag = detail[0] if isinstance(detail, tuple) else detail
        need(tag == kind, ("wrong failure", kind, detail))
        print("CONTROL rejected", detail)
        return
    raise ArithmeticError(("control unexpectedly passed", kind))


def check():

    t = R(1) / 2
    v, c = matrices(t)[0]
    need((t * t + (1 - t) ** 2) * (v + abs(c)) > 10, "tighter V control survived")
    print("CONTROL (1+r^2) lambda_max(V) exceeds 10 at r=1")
    # Full closed rectangle, including the interior, in one box.
    z = C(R(0, 24), R(-2, 2.125))
    for j in (0, 1):
        _, e, rhs = tail(z, j, R(24))
        need(e.is_finite(), "global graph")
        print("uniform exterior", j, "error", e, "ball RHS", rhs)
    rejects(lambda: tail(z, 1, R(24), w=R("0.00001")), "exterior ball")
    # At a symmetry mode the algorithm must refuse to separate the planes.
    rejects(lambda: test(0, 0, 0, verbose=False), "match")
    rejects(lambda: test(1, complex(0, -0.917356143), 1e-8, verbose=False), "match")
    rejects(lambda: test(0, complex(0, -1.834712286), 1e-8, verbose=False), "match")
    need(abs(b - R("0.917356143")) * 2 < R(1e-8), "symmetry discs")
    rejects(lambda: phase(C(R(1, ".9"), R(0, ".9"))), "phase disc")
    p = phase(C(-1, R(0, "0.0001")))
    need(p.rad() < R(".001") and abs(abs(p.mid()) - pi) < R("1e-20"), "phase cut")
    rejects(lambda: lattice(R(0), R(4), 2 * pi), "nonunique lift")
    rejects(lambda: lattice(pi, R(".01"), 2 * pi), "lift")
    need(len(list(grid())) == 364, "grid")
    for j in (0, 1):
        _, angle, margin = test(j, C(24, -2), R(1) / 64)
        need(
            margin > R((".86367", ".85346")[j]) and angle < R((".14115", ".14114")[j]),
            "short segment",
        )
    print("PASS controls")


if __name__ == "__main__":
    raise SystemExit("Use run_all to enforce all prerequisites and fixed counts.")
