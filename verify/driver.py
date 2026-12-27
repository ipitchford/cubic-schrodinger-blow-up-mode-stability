"""Single entry point. Check totals are independent of computed outcomes."""

from pathlib import Path
from time import perf_counter
import platform
import sys
import flint
import numpy

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from gates import counts
from fetch import SOURCE


def checkpoint(stage, expected):
    actual = counts.total()
    if actual != expected:
        raise ArithmeticError((stage, actual, expected, counts))
    print(f"PASS {stage} cumulative checks {actual}")


def main():
    start = perf_counter()
    if len(sys.argv) != 1:
        raise SystemExit("run_all takes no arguments")
    print(
        "CPython",
        platform.python_version(),
        platform.machine(),
        "python-flint",
        flint.__version__,
        "FLINT",
        flint.__FLINT_VERSION__,
        "NumPy",
        numpy.__version__,
    )
    if not SOURCE.exists():
        raise SystemExit("Run python3 fetch.py in the verification directory first.")
    import bounds, controls, contour, riccati

    checkpoint("inputs", 114)
    bounds.bounds()
    checkpoint("radial bounds", 16510)
    bounds.riccati()
    checkpoint("spline comparisons", 82051)
    riccati.verify()
    checkpoint("polynomial comparisons", 82064)
    controls.check()
    checkpoint("controls and short arcs", 93284)
    winding = []
    for degree, target in enumerate((915588, 1738225)):
        winding.append(contour.count(degree))
        checkpoint(f"degree {degree}", target)
    if (
        winding != [2, 1]
        or counts["arc"] != 728
        or counts["residual"] != 65536
        or counts["transfer"] != 181082
    ):
        raise ArithmeticError(("incomplete", winding, counts))
    print("PASS 1738225/1738225 checks, 728 discs, windings", *winding)
    print(f"Wall time {perf_counter() - start:.2f} seconds")


if __name__ == "__main__":
    main()
