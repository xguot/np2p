# Resume checkpoint

The session is complete and concluded with outcome `refuted`. Read `report.md`
first, then `notes/summary-compression-floor.md` for the proofs.

State of the work:

- `research/combinatorial/code/iplp/run_dp.py` holds the run-merged interval
  solver: exact reductions, the run dynamic program, and witness recovery.
- `research/combinatorial/code/iplp/candidates.py` registers
  `run_interval_solver`, a thin wrapper over `run_dp.py`.
- `research/combinatorial/tests/test_run_dp.py` covers the solver, the shape
  extraction, and the candidate through the trusted evaluator.
- `verify_summary_floor.py` is the exact evidence script for the dominance
  refutation, the summary-key bound, the gap lemma, and the solver.
- `experiments/summary-floor.json` with `experiments/runs/summary-floor/` is
  the reproducible evaluator record: 51 instances, 51 correct, no
  counterexamples.

Verified commands at conclusion: the combinatorial suite (222 tests, `OK`, 4
skipped for missing SciPy), the top-level suite (13 tests, `OK`), the algebraic
verifier (105840 exhaustive cases and 600 random instances), the session
verifier (exit 0), and the evaluator run above.

Open threads, in the order the report lists them: a run-count bound from the
instance's additive structure; a polynomial branch-and-bound tree for a
run-merged relaxation; an extension of the one-pass state bound to algorithms
that reorder or re-read coefficients; and any exact mechanism outside the two
closed families.

Do not merge this branch without an independent review of the proofs and the
candidate. Nothing here is progress on `P = NP`.
