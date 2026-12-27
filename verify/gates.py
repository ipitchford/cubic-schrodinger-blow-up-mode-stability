"""Explicit proof obligations, including in optimized Python."""

from collections import Counter

counts = Counter()


def need(predicate, detail):
    if not predicate:
        raise ArithmeticError(detail)
    tag = detail[0] if isinstance(detail, tuple) else detail
    counts[tag] += 1


if __name__ == "__main__":
    raise SystemExit("Use run_all to enforce all prerequisites and fixed counts.")
