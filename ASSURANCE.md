# Assurance

Status: unrefereed research candidate. AI-assisted. Computer-assisted proof. Not peer reviewed. Not formally
verified.

## What rests on what

| Step (paper location) | Kind of argument | Machine check in `verify/` |
|---|---|---|
| Profile input (Section 2, (2.1)) | the Donninger–Schörkhuber enclosure, used as a published theorem (Comm. Pure Appl. Math. 79 (2026), Theorem 1.4) | `fetch.py`: the pinned arXiv v3 archive, both ancillary coefficient files and all 51 coefficient pairs of its Appendix A.1, by SHA-256 and exact comparison |
| Decay and regularity of the profile (Lemma 2.1) | written proof | the pointwise lower bound `(1 + r)|Q| > 1.424` (radial bounds stage) |
| Operator domain and energy identity (Section 3, Lemma 3.1, Proposition 3.2) | written proof | none |
| Angular exclusion of degrees `j ≥ 2` and the spectral rectangle (Section 4, Lemmas 4.1–4.2, Proposition 4.3) | written proof with interval estimates | `bounds.py`: 16,384 closed cells, potential bounds, linear splines (32,768 steps per matrix); `riccati.py`: the polynomial comparison for `j = 2` (Appendix A) in exact rational and interval arithmetic |
| The plane at infinity (Section 5, Proposition 5.1) | written proof | `matching.py`: the exterior graph with its tail estimate at `R = 24` |
| Matching determinant, normalization and initial errors (Section 6) | written proof | `matching.py` |
| Validated radial transfer and transport of planes (Section 7) | written error propagation | `matching.py`: 181,082 transfer steps with defect and propagation bounds |
| Separation and winding on the rectangle (Section 8, Proposition 8.1) | argument principle on certified data | `contour.py`: 364 discs per degree, every join, both axial endpoints, lifts; windings 2 (degree 0) and 1 (degree 1) |
| From zeros to Riesz ranks (Section 9) | written proof (symmetry modes, simple zeros, no Jordan chains) | none |
| Corollary 1.2 | Li's Theorems 1.4 and 1.5 applied to Theorem 1.1, with the normalization remark of Section 1.1 | none |

The verifier works in Arb ball arithmetic (FLINT through python-flint) at 120 bits, with 400 bits for the translated
polynomial comparisons; every strict inequality must hold for the whole enclosure. Floating-point QR, mesh and scale
choices are only proposals checked by these inequalities. Every check is an explicit test in `gates.need`, which
raises an exception on failure; the code has no `assert`, so `python -O` removes nothing. The driver requires fixed
cumulative counts at each stage (1,738,225 checks in all, 728 discs, 65,536 residual checks and 181,082 transfer
steps) and windings exactly 2 and 1.

Built-in controls (`controls.py` and the stage tests; lines marked `CONTROL` in `verify/run.log`): a reversed sign
and a bad first slope in the spline comparisons, strict violations of the polynomial comparisons (wrong degree,
gauge sign and scale), a tighter potential bound, an exterior ball that is too small, the separation of planes at
the three symmetry modes, a phase disc across the argument cut and non-unique lifts must all be rejected, each for
its expected reason. `verify.sh` adds a further control: an archive with one changed byte
must be refused.

Not machine-checked: the written analytic arguments (domain, energy identity, angular reduction, plane at infinity,
error propagation formulas, Riesz ranks, Corollary 1.2); the Donninger–Schörkhuber fixed-point argument; Li's
theorems. The counts of discs do not determine the partition uniquely; moving an interior breakpoint while keeping
the number of arcs can leave every check satisfied (see `verify/README.md`).

## Review record

The work is AI-assisted: the proof, the paper and the verifier were developed with AI systems. It was checked by
AI-assisted adversarial review, each made in a fresh session without a desired verdict. These are internal checks,
not peer review and not independent human reproduction.

1. **Independent second count.** A separately written implementation, made without reading the code of the first,
   counted the zeros of the degree-0 and degree-1 determinants on the rectangle in ball arithmetic and agreed:
   windings 2 and 1 (enclosed as 2.0 ± 0.065 and 1.0 ± 0.028), with its own controls rejected as expected. Its
   hand-derived error inequalities have not been read by a second reader, and it is not part of this package; it
   is a cross-check, not part of the proof. It also traced a factor of 1.73 between the two tail bounds to the
   verifier's choice of ball radius, which is on the safe side; the paper states that choice.
2. **Adversarial audit of the proof and code.** A fresh audit examined the operator and domain, the energy identity,
   the angular exclusion and rectangle, the exterior graph, tail and profile uncertainty, the validated transfer,
   frames, phases and winding, and the Riesz ranks, line by line. It replayed the full computation, including a
   perturbed replay, and checked that deliberate breakages are rejected. Verdict: the proof holds. It also asked
   for repairs to a supplementary certificate, which were made.
3. **Two independent final audits of the paper text.** Each read the paper against the code and replayed the
   verifier in ordinary and optimized (`-O`) modes; both replays passed with the expected transcript. Together they
   applied 25 deliberate mutations to the code; every one that changed a tested quantity was rejected (three sign
   errors are caught only by the symmetry controls of the full run, which are kept). One mutation, moving an
   interior breakpoint while preserving the counts, survived; the verifier's README now states this limit instead
   of claiming that a changed partition fails. Both audits asked for fixes before publication: the quantifier order
   in Corollary 1.2(b) (the manifold depends on `σ`); an explicit bridge from the normalization of Li's printed
   (1.14) to the cited theorems; the attribution of a term in the proof of Proposition 4.3; a remark number in the
   citation of Dahné–Figueras; the wording "without a further spectral hypothesis"; journal versions and DOIs for
   five references; and two further related works (Donninger–Lichtnecker; Li's 2025 survey). All were applied;
   the theorem and every numbered equation are unchanged, and the verifier code is byte-identical to the audited
   code.

## Prior art

A prior-art search made on 27 December 2026 (arXiv, publisher and DataCite records, citing works of Li 2023 and of
Donninger–Schörkhuber) found no earlier proof or claim of Li's Assumption 1.2 at `d = p = 3`, and no open-set
asymptotic stability theorem for this blowup. Adjacent results are credited in Section 1.2 of the paper. The live
Zenodo keyword search returned HTTP 403 during the search, so for Zenodo the search relied on DataCite metadata and
earlier queries. A bounded search is not proof of absence. See `RESEARCH_GATES.json`.

## Replay

`verify.sh` (see `README.md`) was run before release, and the frozen release archive is replayed again from a fresh
extraction before publication; the research CI runs the quick checks on Linux for the tagged commit, and the full
computation on request. Results: `REPLAY_RECEIPT.md`.
