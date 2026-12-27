"""Rigorous (Arb, python-flint) one-variable certificates on y=(r-1)/(r+1) in [-1,1], i.e. ALL r in [0,inf].
Gauge: Q = s e^{i phi} G, s=1/(1+r), t=r/(1+r), phi=-log(1+r)/b, G=g_*+g, H=rG'.  In that gauge
 r^2 V  = t^2 [[2|G|^2, G^2],[cc, 2|G|^2]]
 r^2 B  = t^2 [[B0,B1],[cc,B0]],  B0=-2(|G|^2(1-2t)+2Re(conj(G)H)),  B1=-(G^2(1-2t+2is/b)+2GH)
A 2x2 [[p,q],[qbar,p]] (p real) is >0 iff p>|q|.  All of p,q are polynomials in y once g=0,a=0; the true profile
(DS Thm 1.4: |a|<=1e-10, sup|g|+2sup r|g'|<=1.2e-6) is covered by the explicit perturbation bound below.
"""

import json
from hashlib import sha256
from flint import arb, acb, arb_poly, fmpq, fmpq_poly, ctx
from gates import need
from bounds import matrices, D1
from fetch import ROOT, SOURCE, coefficients

HASHES = {
    "V": "36d4b2341e64ecd22a432a0590b6fc92ae9434dd501097ce9a34f9f26c6aa4eb",
    "B": "5874a6041d0587fff0d9460b5cd9b8f57831c40e2a2f20ba8db16567ebc29fed",
}


def comparison(op):
    raw = (ROOT / f"S_{op}.json").read_bytes()
    need(sha256(raw).hexdigest() == HASHES[op], ("comparison digest", op))
    d = json.loads(raw)
    need(
        d["op"] == op and all(len(d[k]) == 61 for k in ("a", "re", "im")), ("shape", op)
    )
    cols = [
        [fmpq(*float.fromhex(x).as_integer_ratio()) for x in d[k]]
        for k in ("a", "re", "im")
    ]
    need(sum(map(abs, cols[1] + cols[2])) < 5, ("exact coefficient norm", op))
    return [cheb(c) for c in cols]


def cheb(co):
    T0, T1 = fmpq_poly([1]), fmpq_poly([0, 1])
    out = fmpq_poly([0])
    for k, x in enumerate(co):
        if k == 0:
            T = T0
        elif k == 1:
            T = T1
        else:
            T0, T1 = T1, fmpq_poly([0, 2]) * T1 - T0
            T = T1
        out += T * x
    return out


RP, IP = [
    cheb([fmpq(v.numerator, v.denominator) for v in col])
    for col in coefficients(SOURCE.read_bytes())
]
bq = fmpq(772201763088846, 841768781900003)
one = fmpq_poly([1])
Yp = fmpq_poly([0, 1])
s = (one - Yp) * fmpq(1, 2)
t = (one + Yp) * fmpq(1, 2)
w = (one - Yp * Yp) * fmpq(1, 2)
# K0 = 2ib/(1-ib) P'(1) - P(1);  2ib/(1-ib) = (-2b^2+2ib)/(1+b^2)
kr, ki = -2 * bq * bq / (1 + bq * bq), 2 * bq / (1 + bq * bq)
dR, dI = RP.derivative(), IP.derivative()
R1, I1 = dR(fmpq(1)), dI(fmpq(1))
Gr = RP + (kr * R1 - ki * I1 - RP(fmpq(1)))
Gi = IP + (kr * I1 + ki * R1 - IP(fmpq(1)))
Hr, Hi = dR * w, dI * w
m = Gr * Gr + Gi * Gi
sqr, sqi = Gr * Gr - Gi * Gi, 2 * Gr * Gi
u = one - 2 * t
gh = Gr * Hr + Gi * Hi
ghr, ghi = Gr * Hr - Gi * Hi, Gr * Hi + Gi * Hr
OP = {
    "V": (2 * m, sqr, sqi),
    "B": (
        -2 * (m * u + 2 * gh),
        -(sqr * u - sqi * s * (2 / bq) + 2 * ghr),
        -(sqi * u + sqr * s * (2 / bq) + 2 * ghi),
    ),
}


def toarb(p):
    return arb_poly(p)


def certify(name, p, qr, qi, floor, maxdepth=22):
    """prove p-|q| > floor on [-1,1] by adaptive bisection with exact recentring; returns (ok,#boxes,min lower bound seen)"""
    P, A, Bq = (toarb(x) for x in (p, qr, qi))
    N = 0
    low = None
    st = [(fmpq(0), fmpq(1), 0)]
    while st:
        c0, h, d = st.pop()
        X = arb(0, 1) * arb(h)
        sh = arb_poly([arb(c0), 1])

        def ev(F):
            L = F(sh).coeffs()
            acc = arb(0)
            for z in reversed(L):
                acc = acc * X + z
            return acc

        pv, av, bv = ev(P), ev(A), ev(Bq)
        gap = (
            pv - (av * av + bv * bv).sqrt()
            if (av * av + bv * bv) > 0
            else pv - (abs(av) + abs(bv))
        )
        if gap > floor:
            N += 1
            lo = gap.lower()
            low = lo if low is None else low.min(lo)
        elif d >= maxdepth or gap < floor:
            print(
                f"  {name}: FAILED near y={float(c0.p) / float(c0.q):+.6f}, gap={gap.str(6)}"
            )
            return False, N, None
        else:
            q = h / 2
            st += [(c0 - q, q, d + 1), (c0 + q, q, d + 1)]
    print(name, "boxes", N, "lower", low)
    return True, N, low


Z = fmpq_poly([0])


def perturbation():
    # Use the nominal polynomial bounds below and D1 from the same table.
    eta = arb("1.3e-6")
    need(
        arb("1.2e-6") + 2 * D1 * arb("1e-10") < eta
        and arb(bq) - arb("1e-10") > arb(".917"),
        "shift",
    )
    need(
        arb("1e-10") / arb(".917") ** 2 < arb("2e-10") and 2 / arb(".917") < arb("2.2"),
        "reciprocal",
    )
    need(arb("2.9") + eta < 3 and arb("1.9") + eta / 2 < 2, "nominal margins")
    dm = 6 * eta
    dg = 3 * eta / 2 + 2 * eta
    inv = arb("2e-10")
    err = 2 * dm + 4 * dg + dm * arb("3.2") + 2 * dg + 2 * (9 + arb("5.5")) * inv
    need(err < arb("0.000068"), "perturbation")
    print("polynomial perturbation upper", err)
    return err


def verify():
    with ctx.workprec(400):
        main()


def main():
    S = {op: comparison(op) for op in "VB"}
    err = perturbation()
    f = arb("3e-4")
    ok = []
    boxes = []

    def prove(label, *args):
        good, n, lo = certify(label, *args, f)
        ok.append(good and lo > err)
        boxes.append(n)

    prove("|G|<2.9", one * fmpq(841, 100) - m, Z, Z)
    prove("|G|>1.4", m - one * fmpq(196, 100), Z, Z)
    prove("|H|<1.9", one * fmpq(361, 100) - (Hr * Hr + Hi * Hi), Z, Z)
    prove("|Q|^2<3.56", one * fmpq(356, 100) - s * s * m, Z, Z)
    st2 = s * s + t * t
    for op, kk, cs in (
        ("V", "(1+r^2)V < 10.96", fmpq(1096, 100)),
        ("B", "(1+r^2)B < 9.8", fmpq(98, 10)),
    ):
        p, a, bb = OP[op]
        prove(kk, one * cs - st2 * p, st2 * a, st2 * bb)
    for op, cs in (("V", fmpq(71, 10)), ("B", fmpq(812, 100))):
        p, a, bb = OP[op]
        prove(
            f"r^2 {op} < {float(cs.p) / float(cs.q)}",
            one * cs - t * t * p,
            t * t * a,
            t * t * bb,
        )

    def ric(op, J4, sc=1, sgn=1):

        al, br, bi = [column * sc for column in S[op]]
        p, a, bb = OP[op]
        ph = -t / bq * sgn  # phi_x=-t/b
        r0 = one * J4 - t * t * p - w * al.derivative() - al * al - br * br - bi * bi
        rr = -t * t * a - w * br.derivative() + 2 * ph * bi - 2 * al * br
        ri = -t * t * bb - w * bi.derivative() - 2 * ph * br - 2 * al * bi
        return r0, rr, ri

    for op in "VB":
        prove(f"j=2 Riccati, operator -Delta-{op} > 0", *ric(op, fmpq(25, 4)))

    need(len(ok) == 10 and all(ok), "polynomial enclosures")
    need(boxes == [5, 6, 4, 7, 57, 36, 13, 34, 10, 48], ("polynomial leaves", boxes))
    # c records whether the incorrect positive claim can survive at its witness.
    c = []
    point = fmpq(0)
    for label, triple in [
        ("j=1 V", ric("V", fmpq(9, 4))),
        ("j=1 B", ric("B", fmpq(9, 4))),
        ("gauge sign B", ric("B", fmpq(25, 4), 1, -1)),
        ("scale B", ric("B", fmpq(25, 4), fmpq(11, 10))),
    ]:
        p, a, d = [arb(x(point)) for x in triple]
        upper = p - abs(acb(a, d)) + err
        c.append(not (upper < -1))
        print("CONTROL", label, "at y=0, upper", upper)
    T = arb(7) / 10
    for (p, a), limit in zip(matrices(T)[:2], ("7.02", "8.09")):
        lower = T**2 * (p + abs(a))
        c.append(not (lower > arb(limit)))
        print("CONTROL t=7/10, lower", lower)
    need(len(c) == 6 and not any(c), "strict counterexamples")
    print("PASS polynomial 10/10 proofs, 6/6 strict controls")


if __name__ == "__main__":
    raise SystemExit("Use run_all to enforce all prerequisites and fixed counts.")
