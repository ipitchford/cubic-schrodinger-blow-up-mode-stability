# Guide to the package

This package contains the paper *Full mode stability of a self-similar blowup profile for the three-dimensional
cubic NLS* ([`nls.pdf`](nls.pdf), 22 pages; source [`nls.tex`](nls.tex)) and the ball-arithmetic verifier of its
computer-assisted proof ([`verify/`](verify/README.md)).

The paper studies the linearization `H = −J(L + I) + ibD` of the focusing cubic NLS `i∂ₜu + Δu + |u|²u = 0` on
`ℝ³` around the self-similar blowup profile `Q` of Donninger and Schörkhuber (Comm. Pure Appl. Math. 79 (2026),
doi:10.1002/cpa.70042), in Zexing Li's spaces `(Ḣ^σ)²` (arXiv:2304.02078v2). It proves:

- Theorem 1.1: for `0 < σ − 1/2 < min{δ₁, 10⁻⁴}`, the discrete spectrum in `{Im z < b(σ − 1/2)}` is exactly
  `{0, −ib, −2ib}` with Riesz ranks 1, 3, 1, so Li's Assumption 1.2 holds at `d = p = 3`;
- Corollary 1.2: Li's Theorems 1.4 and 1.5 hold for this profile without a further spectral hypothesis, which removes
  the finite-codimension restriction of the earlier stability result;
- along the way: degrees `j ≥ 2` are excluded and the eigenvalues of degrees 0 and 1 lie in the rectangle
  `[−24, 24] + i[−33/8, 1/8]` (Proposition 4.3); the two matching determinants have two and one zeros there
  (Proposition 8.1).

It is not the first stability result for this profile (finite-codimension stability is Li's; mode stability slightly
above mass criticality is Li's arXiv:2507.11248 and arXiv:2507.11259). Nothing is asserted at `σ = 1/2`.

Assurance: AI-assisted; computer-assisted proof; AI-assisted adversarial review (a second independent count, an audit
of the proof and code, two final audits of the paper text, all fixes applied). Not peer reviewed; not formally
verified. Details: [ASSURANCE.md](ASSURANCE.md).

Version 0.1.0-candidate, doi:[10.5281/zenodo.25698402](https://doi.org/10.5281/zenodo.25698402) (all versions:
doi:[10.5281/zenodo.25698401](https://doi.org/10.5281/zenodo.25698401)); repository
https://github.com/ipitchford/cubic-schrodinger-blow-up-mode-stability; author: Anonymous (Evidence Press).

Start with [README.md](README.md) (results, scope and replay), then [ASSURANCE.md](ASSURANCE.md) and
[CLAIMS.json](CLAIMS.json) (the claims and what is not claimed).

## Where each step is checked

| Paper | Content | Verifier |
|---|---|---|
| Section 2, (2.1) | the published profile enclosure and its coefficients | [`verify/fetch.py`](verify/fetch.py) (archive and coefficient digests, 51 pairs) |
| Lemma 4.1, Lemma 4.2, Appendix A | radial bounds, splines, polynomial comparison for `j = 2` | [`verify/bounds.py`](verify/bounds.py), [`verify/riccati.py`](verify/riccati.py) |
| Sections 5–7 | exterior graph, matching determinant, validated transfer | [`verify/matching.py`](verify/matching.py) |
| Section 8, Proposition 8.1 | separation and winding (2 and 1) | [`verify/contour.py`](verify/contour.py) |
| failure tests | controls that must be rejected | [`verify/controls.py`](verify/controls.py) |
| all stages | fixed cumulative counts, entry point | [`verify/driver.py`](verify/driver.py), [`verify/gates.py`](verify/gates.py), [`verify/run_all`](verify/run_all) |
| Sections 3, 9; Corollary 1.2 | domain, energy identity, Riesz ranks, Li's theorems | written proofs only |

## Files

| File | Role |
|---|---|
| [`nls.pdf`](nls.pdf) | the paper |
| [`nls.tex`](nls.tex), [`refs.bib`](refs.bib), [`nls.bbl`](nls.bbl) | source and bibliography |
| [`verify/README.md`](verify/README.md), [`verify/run.log`](verify/run.log), [`verify/expected.log`](verify/expected.log) | verifier documentation and reference transcripts |
| [`verify/S_V.json`](verify/S_V.json), [`verify/S_B.json`](verify/S_B.json) | comparison matrices of Appendix A (exact binary rationals) |
| [`verify.sh`](verify.sh), [`requirements.txt`](requirements.txt) | replay (exit 0 = pass) and pinned versions |
| [`ASSURANCE.md`](ASSURANCE.md), [`CLAIMS.json`](CLAIMS.json), [`PROVENANCE.md`](PROVENANCE.md) | assurance, claims, provenance |
| [`RESEARCH_GATES.json`](RESEARCH_GATES.json) | comparison with earlier work, sources, limitations |
| [`ENVIRONMENT.md`](ENVIRONMENT.md), [`REPLAY_RECEIPT.md`](REPLAY_RECEIPT.md) | reference environment and replay results |
| [`LICENSE`](LICENSE), [`licences/FONTS.txt`](licences/FONTS.txt) | CC0-1.0; font licences |
| [`CITATION.cff`](CITATION.cff), [`.zenodo.json`](.zenodo.json) | citation and archive metadata |
| [`.github/workflows/verify.yml`](.github/workflows/verify.yml) | research CI on Linux |
| [`SHA256SUMS`](SHA256SUMS) | checksums |

## Replay

```
PYTHON=/path/to/python ./verify.sh
```

Expected: the line `PASS proof computation: PASS 1738225/1738225 checks, 728 discs, windings 2 1` and the final line
`OVERALL verify: PASS` (about eight minutes; needs network access to arXiv unless `ARXIV_SOURCE` names a local copy
of the pinned archive).
