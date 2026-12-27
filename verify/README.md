# Reproducing the cubic NLS certificate

The proof is in `../nls.pdf`. The programs verify the interval inequalities in Sections 4–8 and Appendix A. The published profile theorem, the analytic arguments and Li's nonlinear stability theorems are mathematical inputs to the interpretation of the output.

## Run

From this directory on a POSIX system with CPython 3.12, use a fresh environment. Acquisition of the article source is a separate step. The calculation itself is offline.

```sh
set -eu
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B -O fetch.py
PYTHON="$PWD/.venv/bin/python" ./run_all > replay.log 2>&1
tail -n 4 replay.log
```

For an existing environment set `PYTHON` to the interpreter path. The exact verification command after acquisition is `PYTHON="$(command -v python)" ./run_all > replay.log 2>&1` with that environment activated. The launcher runs `driver.py` with `-I -O -B -u` and limits numerical libraries to one thread. Local modules and inputs resolve relative to this directory. Both installed dependencies must be visible to the isolated interpreter. The individual modules are not verification entry points.

The reference run used CPython 3.12.11, python-flint 0.9.0, FLINT 3.6.0 (including Arb and Acb), and NumPy 2.5.5 on an arm64 Mac. It took **489.51 seconds** in the driver, excluding acquisition and installation. The driver prints the actual library versions. Main calculations use 120 bits, with 400 bits for the translated polynomial comparisons.

## Profile input

The [arXiv v3 record](https://arxiv.org/abs/2406.16597) links the [non-exclusive arXiv distribution licence](https://arxiv.org/licenses/nonexclusive-distrib/1.0/license.html). No separate redistribution grant for the ancillary files was identified in the source archive. The archive and those files are omitted. The fetcher obtains [the versioned source](https://arxiv.org/src/2406.16597v3) and saves it here as `2406.16597v3.src`. It does not unpack paths from the archive. To use a previously downloaded copy instead, replace the acquisition command above with

```sh
.venv/bin/python -B -O fetch.py --from-file /path/to/2406.16597v3.src
```

The reference run used this local-file option. A different archive, even if merely recompressed, fails the digest check. A file already present is checked and never overwritten. Both coefficient columns must agree exactly with all 51 indexed entries of Appendix A.1 in `nls3ex.tex`. The verifier rechecks these conditions. The two JSON files are the auxiliary comparison matrices in Appendix A of the present paper. Their hexadecimal entries are treated as exact binary rationals.

| Input | SHA-256 |
|---|---|
| `2406.16597v3.src` | `9d01ba943b29b8805eee1f76cca414b769b822eb4ae3aa1f76413899ba294421` |
| `anc/data/Re_Pstar.dat` | `a020445a9830aebbceebdda17f6771e33d0a3a714ab11d89aa00959e09b4970b` |
| `anc/data/Im_Pstar.dat` | `de553121fc460e50f7a7246fd262f0bcb0c77ebbbdc5057521eaf56e31a3879c` |
| `S_V.json` | `36d4b2341e64ecd22a432a0590b6fc92ae9434dd501097ce9a34f9f26c6aa4eb` |
| `S_B.json` | `5874a6041d0587fff0d9460b5cd9b8f57831c40e2a2f20ba8db16567ebc29fed` |

## Interpreting the result

Require exit status zero and the exact final check line

```text
PASS 1738225/1738225 checks, 728 discs, windings 2 1
```

`run.log` is the saved transcript. `expected.log` is the same output with the timing line removed, SHA-256 `95996df31afb569ea2befc56c091fdc1e55bb06f0bd8b08ab4a86e1f3f63f67b`. To compare a replay on an identical system use `sed '/^Wall time /d' replay.log | diff -u expected.log -`. QR proposals and the last printed digits can vary across platforms. Acceptance depends on checked inequalities, coverage, counts and exit status. The verifier reads neither transcript.

The table counts successful explicit tests in `gates.need`, cumulatively. A rejected control is counted when its expected reason has been verified. Stage totals and the final independent comparisons in `driver.py` guard these counts and are outside them. No check depends on Python debug mode.

| Stage | Cumulative checks | Scope |
|---|---:|---|
| Inputs | 114 | Both readers check the pinned archive, members, indices and coefficient pairs |
| Radial bounds | 16,510 | 16,384 closed cells, potential bounds and reversed sign |
| Spline comparisons | 82,051 | 32,768 steps for each matrix, endpoints and bad slope |
| Polynomial comparisons | 82,064 | Two matrix hashes and norms, perturbation, ten enclosures and six strict violations |
| Controls and short arcs | 93,284 | Tail, three modes, argument cut, oversized midpoint disc, lifts, grid and two test discs |
| Degree zero | 915,588 | Filled rectangle, 364 discs, 89,909 radial transfers and winding 2 |
| Degree one | 1,738,225 | Filled rectangle, 364 discs, 89,946 radial transfers and winding 1 per harmonic |

`bounds.py` generates and checks the linear splines. `riccati.py` checks the polynomial comparisons with exact rational coefficients and interval evaluation. Its failure to enclose a positive lower bound aborts the proof. The negative comparisons use strict point witnesses. In `controls.py`, rejection of a separation test at a symmetry value tests the algorithm's response. Existence of these modes follows from the profile equation. `matching.py` constructs the exterior graph and propagates the two frames with transfer errors.

`contour.py` checks every join, both axial endpoints, counts and margins. It can bisect an unresolved arc. The pinned run requires exactly 364 attempts and 364 accepted discs per degree. Any additional subdivision fails this requirement. The counts do not uniquely determine the partition. Moving an interior breakpoint while preserving the number of arcs can leave all checks satisfied.

The complete replay checks 181,082 transfer steps including controls. It validates this implementation of the proof and does not reprove the profile enclosure or independently certify the arithmetic libraries.

## Rebuild the paper

With TeX Live, BibTeX and latexmk available, run from the directory containing `nls.tex` and `refs.bib`.

```sh
latexmk -norc -pdf -interaction=nonstopmode -halt-on-error nls.tex
```
