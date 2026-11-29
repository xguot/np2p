# Resume checkpoint

The session is complete and concluded with outcome `restricted`. Read
`report.md` first, then `notes/corrections-and-block-circuits.md`.

State of the work:

- `research/combinatorial/code/iplp/certificates.py` carries the corrected ring
  statements: `field_unit_criterion` over `Q`, `integral_unit_criterion` over
  `Z`, `inverse_is_integral`, `orbit_count_maximum`, and
  `trivial_circuit_gates`.
- `research/combinatorial/code/iplp/blocks.py` holds the hierarchical block
  decomposition: `decompose`, `block_info`, `reachable`, `max_at_most`,
  `min_at_least`, `witness`, and `expand`.
- `research/combinatorial/code/iplp/candidates.py` registers
  `block_digit_solver`.
- `research/combinatorial/tests/test_ring_and_blocks.py` has 20 tests covering
  both criteria, the multilinear equivalence, the CNF reduction, the orbit
  maximum, the block walk, and the candidate.
- `verify_corrections_and_blocks.py` is the exact evidence script: 16632 ring
  pairs, 6651 multilinear assignments, 584 CNF formulas, 78 orbit-maximum
  pairs, 8009 block families with 671533 queries, and candidate evidence.
- `experiments/block-circuits.json` with `experiments/runs/` is the evaluator
  record: 41 instances, 13 correct and 28 `unknown` for the class solver, 41
  correct for the baseline, no counterexamples.

Verified commands at conclusion: the combinatorial suite (242 tests, `OK`, 4
skipped for missing SciPy), the top-level suite (13 tests, `OK`), the algebraic
verifier (105840 exhaustive cases and 600 random instances), the session
verifier (exit 0), and the evaluator run above.

Three corrections supersede session
`research/session/20261129T152900Z-circuit-constructions-and-verification`:

1. The unit criterion holds over a field, not over `Z`; over `Z` the criterion
   is `|f(v)| = 1` everywhere and `a = (2, 3), t = 1` is the smallest
   counterexample.
2. Cube identity testing is coNP-complete while formal PIT is in coRP, and the
   two coincide only on multilinear-form circuits; the hardness is the cost of
   the multilinear normal form.
3. The orbit count is at most `((n+k)/k)^k`, so the method is polynomial exactly
   for bounded numbers of distinct values, not up to logarithmic many.

New results: a universal `n + 1` gate circuit exists for every infeasible
instance, so circuit size is never the obstruction; the block digit walk decides
a class containing instances with `Theta(n)` distinct values and orbit counts of
hundreds of digits, in linear time.

Open threads: a verification-friendly normal form cheaper than the multilinear
one; a taxonomy of non-vanishing certificates; an exact search for the coarsest
block decomposition; and block structures with bounded rather than exact
divisibility remainders.

Do not merge this branch without an independent review of the proofs and the
candidate. Nothing here is progress on `P = NP`.
