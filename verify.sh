#!/usr/bin/env bash
# Replay of the computer-assisted part of the proof (verify/, described in verify/README.md).
#
#   PYTHON=/path/to/python [ARXIV_SOURCE=/path/to/2406.16597v3.src] ./verify.sh [--quick]
#
# PYTHON must have python-flint 0.9.0 and NumPy 2.5.5 (requirements.txt); the reference run used CPython 3.12.11.
# ARXIV_SOURCE is an optional local copy of the arXiv v3 source of Donninger-Schoerkhuber (2406.16597v3); without it
# verify/fetch.py downloads https://arxiv.org/src/2406.16597v3. Either way the archive must have the pinned SHA-256.
#
# Steps (all in a new work folder, VERIFY_WORKDIR or a fresh temporary folder; nothing in the package is modified):
#   1. Acquisition: verify/fetch.py checks the archive, the two ancillary coefficient files and all 51 coefficient
#      pairs of Appendix A.1 of the arXiv source.
#   2. Negative control: a copy of the archive with its last byte changed must be refused by verify/fetch.py.
#   3. The proof computation (skipped with --quick): verify/run_all, which runs verify/driver.py as
#      "python -I -O -B -u" with one numerical thread, must exit 0 with empty standard error and print the exact
#      final line "PASS 1738225/1738225 checks, 728 discs, windings 2 1". Its output is also compared with
#      verify/expected.log (timing line removed); a difference in printed floating-point digits is reported but is not
#      a failure, because acceptance rests on the checked inequalities, counts and exit status (see verify/README.md).
#
# Exit status: 0 if every step passes, 1 if a step fails, 2 if the setup fails. The full run takes about eight
# minutes on one core of an Apple M2.
set -u
cd "$(dirname "$0")" || exit 2
PY="${PYTHON:-python3.12}"
QUICK=0
if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--quick" ]; }; then echo "usage: ./verify.sh [--quick]"; exit 2; fi
[ "$#" -eq 1 ] && QUICK=1
export PYTHONDONTWRITEBYTECODE=1 LC_ALL=C
WORK="${VERIFY_WORKDIR:-$(mktemp -d)}"
mkdir -p "$WORK" || exit 2
[ -e "$WORK/verify" ] && { echo "SETUP FAIL: $WORK/verify already exists"; exit 2; }

if grep -nE '^[[:space:]]*assert([[:space:](]|$)' verify/*.py; then
  echo "SETUP FAIL: assert statement found"; exit 2
fi
"$PY" -I -O -c 'import flint, numpy, sys; sys.exit(0 if flint.__version__ == "0.9.0" else 1)' \
  || { echo "SETUP FAIL: PYTHON needs python-flint 0.9.0 and NumPy (see requirements.txt)"; exit 2; }
cp -R verify "$WORK/verify" || exit 2
echo "work folder: $WORK"
"$PY" -I -O -c 'import platform, flint, numpy; print("python", platform.python_version(), "python-flint", flint.__version__, "FLINT", flint.__FLINT_VERSION__, "NumPy", numpy.__version__)'

fails=0

# 1. acquisition and input checks
if [ -n "${ARXIV_SOURCE:-}" ]; then
  (cd "$WORK/verify" && "$PY" -B -O fetch.py --from-file "$ARXIV_SOURCE") > "$WORK/fetch.out" 2> "$WORK/fetch.err"
else
  (cd "$WORK/verify" && "$PY" -B -O fetch.py) > "$WORK/fetch.out" 2> "$WORK/fetch.err"
fi
rc=$?
if [ $rc -eq 0 ] && [ ! -s "$WORK/fetch.err" ] && grep -q '^Verified v3 archive and 51 Appendix A.1 coefficient pairs ' "$WORK/fetch.out"; then
  echo "PASS acquisition: pinned arXiv v3 archive, both coefficient files and 51 coefficient pairs verified"
else
  echo "FAIL acquisition (exit $rc; see $WORK/fetch.out and fetch.err)"; exit 1
fi

# 2. negative control: a changed archive must be refused
"$PY" -I -O -c 'import sys; d = bytearray(open(sys.argv[1], "rb").read()); d[-1] ^= 1; open(sys.argv[2], "xb").write(d)' \
  "$WORK/verify/2406.16597v3.src" "$WORK/corrupt.src" || exit 2
(cd "$WORK/verify" && "$PY" -B -O fetch.py --from-file "$WORK/corrupt.src") > "$WORK/control.out" 2> "$WORK/control.err"
rc=$?
if [ $rc -ne 0 ] && grep -q "ArithmeticError: archive digest" "$WORK/control.err"; then
  echo "PASS negative control: an archive with one changed byte is refused (archive digest)"
else
  echo "FAIL negative control (exit $rc; see $WORK/control.err)"; fails=$((fails + 1))
fi

# 3. the proof computation
if [ $QUICK -eq 1 ]; then
  echo "SKIPPED proof computation (--quick)"
else
  PYTHON="$PY" "$WORK/verify/run_all" > "$WORK/replay.log" 2> "$WORK/replay.err"
  rc=$?
  final="PASS 1738225/1738225 checks, 728 discs, windings 2 1"
  if [ $rc -eq 0 ] && [ ! -s "$WORK/replay.err" ] && grep -qxF "$final" "$WORK/replay.log"; then
    echo "PASS proof computation: $final"
    grep '^Wall time ' "$WORK/replay.log"
    if sed '/^Wall time /d' "$WORK/replay.log" | cmp -s - verify/expected.log; then
      echo "NOTE transcript identical to verify/expected.log apart from the timing line"
    else
      echo "NOTE transcript differs from verify/expected.log in printed values (not a failure; see verify/README.md)"
    fi
  else
    echo "FAIL proof computation (exit $rc; see $WORK/replay.log and replay.err)"; fails=$((fails + 1))
  fi
fi

if [ "$fails" -eq 0 ]; then
  echo "OVERALL verify: PASS"; exit 0
else
  echo "OVERALL verify: FAIL ($fails failing steps)"; exit 1
fi
