# Replay receipt

## Reference run (27 December 2026)

- Code: the files of `verify/`, byte-identical to those shipped (see `PROVENANCE.md`).
- Environment: CPython 3.12.11, python-flint 0.9.0, FLINT 3.6.0, NumPy 2.5.5; Apple M2, macOS (arm64).
- Command: `.venv/bin/python -B -O fetch.py --from-file <local copy of 2406.16597v3.src>`, then
  `PYTHON="$PWD/.venv/bin/python" ./run_all > replay.log 2>&1` in `verify/`.
- Result: exit 0; final lines

```
PASS degree 1 cumulative checks 1738225
PASS 1738225/1738225 checks, 728 discs, windings 2 1
Wall time 489.51 seconds
```

- Transcript: `verify/run.log`; the same with the timing line removed is `verify/expected.log`.

## Replays in the audits (27 December 2026)

- The adversarial audit of the proof and code replayed the full computation and a perturbed variant, and checked
  that deliberate breakages are rejected.
- Each of the two final audits of the paper replayed the verifier in ordinary and optimized (`-O`) modes; both passed
  with the expected transcript, on the verifier files shipped here.

## Before publication

The frozen release archive is replayed once more from a fresh extraction with `verify.sh` (all three steps) before
publication; the result is given in the release notes of the GitHub release and on the Evidence Press page. The
research CI runs `./verify.sh --quick` on Linux for the tagged commit.
