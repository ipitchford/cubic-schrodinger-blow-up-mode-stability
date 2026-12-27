# Full mode stability of a self-similar blowup profile for the three-dimensional cubic NLS

Release name: `cubic-schrodinger-blow-up-mode-stability` · version 0.1.0-candidate · author: Anonymous (Evidence Press) ·
doi:[10.5281/zenodo.25698402](https://doi.org/10.5281/zenodo.25698402) (all versions:
doi:[10.5281/zenodo.25698401](https://doi.org/10.5281/zenodo.25698401)) · unrefereed: **not peer reviewed**.

The focusing cubic Schrödinger equation `i∂ₜu + Δu + |u|²u = 0` in three space dimensions has solutions that blow up
in finite time by concentrating a fixed profile `Q` on the shrinking length scale `√(2b(T − t))`. R. Donninger and
B. Schörkhuber proved that such a self-similar profile exists, with a rigorous numerical enclosure (Comm. Pure Appl.
Math. 79 (2026), doi:10.1002/cpa.70042; arXiv:2406.16597v3). Zexing Li's general theory (arXiv:2304.02078v2) gives
its asymptotic stability for perturbations in a manifold of finite codimension, as Donninger and Schörkhuber noted.
Li's stronger conclusions, stability for all small perturbations up to the symmetries of the equation, are conditional
on a spectral hypothesis, Li's Assumption 1.2: below the essential line, the linearized operator must have no
eigenvalues other than the three forced by the symmetries, with the multiplicities those symmetries predict.

## What this release proves

**Theorem 1.1 (full mode stability).** For the linearized operator `H` around the Donninger–Schörkhuber profile on
`(Ḣ^σ(ℝ³))²`, with `0 < σ − 1/2 < min{δ₁, 10⁻⁴}` (`δ₁` from Li's Lemma 4.3 and Proposition 4.5), the discrete
spectrum in the half-plane `{Im z < b(σ − 1/2)}` is exactly `{0, −ib, −2ib}` (phase, translation and scaling), with
Riesz projections of complex ranks 1, 3 and 1. Thus Li's Assumption 1.2 holds for `d = p = 3`, with no restriction
to radial perturbations.

**Corollary 1.2.** Li's Theorems 1.4 and 1.5 hold for this profile without a further spectral hypothesis: (a) for
every small perturbation in `Ḣ^σ` there are unique modulation parameters for which the solution blows up with the
self-similar decomposition; (b) the finite-codimension statement of Theorem 1.5(i), restated with the manifold
chosen after `σ`; (c) a nonempty open set of `H¹` data blows up self-similarly. The corollary still rests on the
Donninger–Schörkhuber theorem, on Li's theorems and on the computation of this package; it removes the
finite-codimension restriction for this profile. The paper also records a normalization remark on Li's printed
formula (1.14).

The proof is computer-assisted. A commutator (energy) identity excludes every spherical harmonic of degree at least
two and confines the remaining spectral search, in degrees 0 and 1, to a bounded rectangle. On that rectangle the
zeros of two holomorphic matching determinants are counted by a validated winding computation in ball arithmetic: a
validated exterior graph at infinity, a validated radial transfer in moving frames, and winding numbers 2 (degree 0)
and 1 (degree 1, each of the three harmonics). The symmetry solutions account for every zero, and a differentiation
argument excludes Jordan chains, which gives the ranks.

## What it does not claim

- It is **not** the first stability result for this profile. Finite-codimension asymptotic stability is Li's
  (arXiv:2304.02078v2, as observed by Donninger and Schörkhuber), and full mode stability slightly above mass
  criticality is Li's (arXiv:2507.11248 and arXiv:2507.11259). The contribution is full mode stability at the cubic
  exponent in three dimensions, `d = p = 3`, critical index 1/2, and with it the removal of the finite-codimension
  restriction.
- Nothing is asserted at `σ = 1/2` or about the spectrum above the essential line.
- The result concerns the profile in the Donninger–Schörkhuber enclosure (Section 2 of the paper). It does not
  classify all cubic self-similar profiles and gives no numerical radius for Li's neighbourhoods of initial data.
- The profile enclosure of Donninger and Schörkhuber is used as a published theorem; its fixed-point argument is not
  rechecked. The nonlinear conclusions are Li's theorems, used as published.
- The computation assumes the correctness of FLINT/Arb, of the python-flint bindings, of their execution and of the
  implementation of the stated inequalities. Nothing is formally verified.

## Assurance

The work is AI-assisted: the proof, the paper and the verifier were developed with AI systems. It was checked by
AI-assisted adversarial review, not by peer review. Two separately written implementations of the zero count agree
(windings 2 and 1); a fresh adversarial audit of the proof and code replayed the computation and rejected deliberate
breakages (verdict: the proof holds); two independent final audits of the paper text asked for listed fixes, all of
which were applied before release. The prior-art search of 27 December 2026 found no earlier proof or claim of the
result; its limits are recorded. **Not peer reviewed; not formally verified.** Details: [ASSURANCE.md](ASSURANCE.md).

## Checking the computation

Requirements: Python with python-flint 0.9.0 and NumPy 2.5.5 (`requirements.txt`; the reference run used CPython
3.12.11 on an arm64 Mac).

```
PYTHON=/path/to/python ./verify.sh
```

The profile coefficients are not redistributed here (see [Licences](#licences)). `verify.sh` lets
`verify/fetch.py` download the arXiv v3 source of Donninger–Schörkhuber, or uses a local copy given as
`ARXIV_SOURCE=/path/to/2406.16597v3.src`; the archive must match the pinned SHA-256. It then checks:

1. the archive, its two ancillary coefficient files and all 51 coefficient pairs of its Appendix A.1;
2. a negative control: a copy of the archive with one changed byte must be refused;
3. the proof computation, `verify/run_all` (run as `python -I -O -B -u`, one numerical thread), which must exit 0
   and print exactly `PASS 1738225/1738225 checks, 728 discs, windings 2 1`.

It exits 0 on success, 1 if a check fails and 2 if the setup fails. The full run takes about eight minutes on one
core; `./verify.sh --quick` runs only steps 1 and 2. What the verifier checks, its stage counts and its built-in
controls are described in [verify/README.md](verify/README.md); `verify/run.log` is the reference transcript.

## Contents

| Path | What it is |
|---|---|
| `nls.pdf` | The paper (22 pages) |
| `nls.tex`, `refs.bib`, `nls.bbl` | LaTeX source, bibliography and the generated bibliography file used for the PDF |
| `verify/` | The verifier: `driver.py` (entry point, run by `run_all`), `fetch.py`, `gates.py`, `bounds.py`, `riccati.py`, `controls.py`, `matching.py`, `contour.py`, the comparison matrices `S_V.json` and `S_B.json`, the transcripts `run.log` and `expected.log`, `requirements.txt` and `README.md` |
| `verify.sh`, `requirements.txt` | Replay of the package and pinned versions |
| `ASSURANCE.md` | What rests on what, the review record, and what is not checked |
| `CLAIMS.json` | The claims, their scope and what is not claimed, in machine-readable form |
| `PROVENANCE.md` | How the files were made; source digests and the one change made at publication |
| `RESEARCH_GATES.json` | Comparison with earlier work, sources read, and limitations (machine-readable) |
| `ENVIRONMENT.md` | Reference software versions and machine |
| `REPLAY_RECEIPT.md` | Replays before release, with their results |
| `AI_INDEX.md` | Guide for machine readers: results, files and replay |
| `LICENSE`, `licences/FONTS.txt` | Licences |
| `CITATION.cff`, `.zenodo.json` | Citation and archive metadata |
| `.github/workflows/verify.yml` | Research CI: checks `SHA256SUMS` and runs `./verify.sh --quick` on Linux (the full run on request) |
| `SHA256SUMS` | SHA-256 checksums of every other file |

## Licences

Everything in this package is dedicated to the public domain under CC0-1.0 (`LICENSE`): the paper and its sources,
the verifier, the comparison matrices, the transcripts, the documentation and the metadata. The fonts embedded in
the PDF (Latin Modern, and the AMS fonts MSAM10 and MSBM10) keep their own licences (`licences/FONTS.txt`). The arXiv
source of Donninger and Schörkhuber, with the profile coefficients the verifier reads, is distributed by arXiv under
its non-exclusive distribution licence; no separate redistribution grant for its ancillary files was identified, so
it is not included and `verify/fetch.py` acquires it. Cited works keep their own rights.

## Citation

Anonymous (2026). *Full mode stability of a self-similar blowup profile for the three-dimensional cubic NLS.*
Evidence Press, version 0.1.0-candidate (unrefereed). Zenodo.
doi:[10.5281/zenodo.25698402](https://doi.org/10.5281/zenodo.25698402).
Repository: https://github.com/ipitchford/cubic-schrodinger-blow-up-mode-stability.
Page: https://evidencepress.org/releases/cubic-schrodinger-blow-up-mode-stability/.
