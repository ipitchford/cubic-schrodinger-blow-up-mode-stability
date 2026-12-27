# Environment

## Reference run

- Machine: Apple M2, macOS (arm64).
- CPython 3.12.11 in a virtual environment with python-flint 0.9.0 (FLINT 3.6.0, including Arb and Acb) and
  NumPy 2.5.5, the versions pinned in `requirements.txt`.
- Command: `PYTHON=<venv>/bin/python ./verify.sh`; the verifier runs as `python -I -O -B -u` with
  `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and `NUMEXPR_NUM_THREADS`
  set to 1 (`verify/run_all`).
- Wall time of the proof computation: 489.51 seconds in the driver (`verify/run.log`), about eight minutes; the
  acquisition takes a few seconds once the archive is present.
- Precision: 120 bits for the main estimates, 400 bits for the translated polynomial comparisons.

## Research CI

`.github/workflows/verify.yml` runs on GitHub's `ubuntu-24.04` runner with CPython 3.12 from `actions/setup-python`
and the pinned packages installed with pip. On every push it checks `SHA256SUMS`, compiles every program, refuses an
`assert` statement and runs `./verify.sh --quick` on a clean `git archive` export of the commit: acquisition of the
pinned arXiv source from arXiv with its digest and coefficient checks, and the negative control. The full proof
computation runs on Linux when the workflow is started by hand with `full` set.

## What must match

Acceptance depends on the exit status, the checked inequalities, the coverage and the fixed counts, all enforced by
the verifier, and on the exact final line `PASS 1738225/1738225 checks, 728 discs, windings 2 1`. The transcript
compares equal to `verify/expected.log` (timing line removed) on an identical system; floating-point QR proposals and
the last printed digits can differ across platforms, so `verify.sh` reports such a difference without failing.
