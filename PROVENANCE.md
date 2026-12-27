# Provenance

- Author of record: Anonymous. Published by Evidence Press (https://evidencepress.org). The work is AI-assisted: the
  proof, the paper and the verifier were developed with AI systems, and checked by AI-assisted adversarial review
  (see `ASSURANCE.md`). Not peer reviewed.
- Version 0.1.0-candidate, released 27 December 2026; doi:10.5281/zenodo.25698402 (all versions:
  doi:10.5281/zenodo.25698401).

## Source files and their digests

The paper, its bibliography and the verifier were frozen on 27 December 2026 after the final audits and their fixes.
Every file in `verify/` and `refs.bib` is shipped byte for byte. One change was made at publication: line 43 of
`nls.tex`, the empty `\date{}`, now prints the date, the version, the word "unrefereed" and the DOI on the first page;
the PDF was rebuilt from that source. Nothing else in the text changed, and the mathematics, the numbering and the
22 pages are unchanged.

| File in this package | Frozen file | Frozen SHA-256 | Shipped SHA-256 |
|---|---|---|---|
| `nls.tex` | `nls.tex` | `a92439e6b88be78912cfd5f93751c46cb651a6ffee2f3b2a8117fd8b07ed6e09` | `5aa276446341e7f9404328c10a127b75b6a2c9c1c6a480431f2797b3fb1c4ff8` (date line only) |
| `nls.pdf` | `nls.pdf` | `a1c42973fbdc89ce2804cf568b0b6bdb850429150589e6b40d5c5cd729f22918` | rebuilt (see `SHA256SUMS`) |
| `refs.bib` | `refs.bib` | `05ca9a9ca9a0e0fa501026eee6349a173401785125346616b62fc8d58d2cb66a` | identical |
| `verify/README.md` | `verify/README.md` | `fed8bfdfb4948d5cc0574ac580fb168970ae84661a132b486a4de327345743f6` | identical |
| `verify/S_B.json` | `verify/S_B.json` | `5874a6041d0587fff0d9460b5cd9b8f57831c40e2a2f20ba8db16567ebc29fed` | identical |
| `verify/S_V.json` | `verify/S_V.json` | `36d4b2341e64ecd22a432a0590b6fc92ae9434dd501097ce9a34f9f26c6aa4eb` | identical |
| `verify/bounds.py` | `verify/bounds.py` | `a963b38b6d06e6a6045277f9efa1b05583d16f8f0c5d5b3196356ffaa437572e` | identical |
| `verify/contour.py` | `verify/contour.py` | `3ca373c4baa80991698b8e06788a38a8d75708448f78cc98f33706ed5991f2cd` | identical |
| `verify/controls.py` | `verify/controls.py` | `5bd57398ef3230c57830192a83adb64992edd1f477334ad9a5cc5f5ae1fb4332` | identical |
| `verify/driver.py` | `verify/driver.py` | `37ef1efa24aed189a2d6d5c9c591b8f662f9bf0feacf7fe7611eea154e45094b` | identical |
| `verify/expected.log` | `verify/expected.log` | `95996df31afb569ea2befc56c091fdc1e55bb06f0bd8b08ab4a86e1f3f63f67b` | identical |
| `verify/fetch.py` | `verify/fetch.py` | `b2c3cd439a7b922e11b9967add6b709b1c0d3db0dbf7cdab7a62f2b8aafe33a5` | identical |
| `verify/gates.py` | `verify/gates.py` | `eb766b940c68daa8f48e769c7c66e3386d5cbf246ddc06f3b988f076d1acce33` | identical |
| `verify/matching.py` | `verify/matching.py` | `74c0028e69d8cfa788ca1f13059cdd1bb5506a0d61a09fccfb6bcac206ce00a0` | identical |
| `verify/requirements.txt` | `verify/requirements.txt` | `23848681fe80072b30b606f14a841ab789194d229d0fb31912684a5b54aaf685` | identical |
| `verify/riccati.py` | `verify/riccati.py` | `455cb0303e5cedc563582be44d4750a14a1a1a69cd87242859ee07c014715b1c` | identical |
| `verify/run.log` | `verify/run.log` | `9eb3d49b1e2bc73ad2460a5e784b8b8dbeb6defb02250f64f983bb5629e93408` | identical |
| `verify/run_all` | `verify/run_all` | `df05817ab2db7456dab57d6c26f6d5c0f1a77673bff3425ae05288f9de48d4e9` | identical |

The PDF was rebuilt with TeX Live (pdfTeX 1.40.29, `amsart`) by
`latexmk -norc -pdf -interaction=nonstopmode -halt-on-error nls.tex` with `SOURCE_DATE_EPOCH` set to 27 December
2026: 22 pages, no LaTeX or package warnings and no overfull boxes, and, apart from the new first-page footnote, the
same extracted text as the frozen PDF (line and page breaks aside). `nls.bbl` is the BibTeX output of that build, so
`pdflatex -halt-on-error nls.tex` run twice rebuilds the paper without BibTeX. A rebuild need not be byte-identical
to the shipped PDF. The LaTeX log is not shipped (it records local paths of the build machine).

## External input not shipped

The verifier reads the profile coefficients from the arXiv v3 source of Donninger–Schörkhuber
(https://arxiv.org/src/2406.16597v3, SHA-256 `9d01ba943b29b8805eee1f76cca414b769b822eb4ae3aa1f76413899ba294421`). arXiv
distributes it under its non-exclusive distribution licence; no separate redistribution grant for the ancillary
files was identified, so it is not part of this package. `verify/fetch.py` acquires it and checks the digests listed
in `verify/README.md`.

## Files written for publication

`README.md`, `ASSURANCE.md`, `CLAIMS.json`, `RESEARCH_GATES.json`, `AI_INDEX.md`, `ENVIRONMENT.md`,
`REPLAY_RECEIPT.md`, this file, `verify.sh`, `requirements.txt` (identical to `verify/requirements.txt`), `LICENSE`,
`licences/FONTS.txt`, `CITATION.cff`, `.zenodo.json`, `.github/workflows/verify.yml`, `nls.bbl` and `SHA256SUMS`.
The digests of every shipped file are in `SHA256SUMS`.
