# Resume checkpoint

The session is complete and concluded with outcome `restricted`. Read
`report.md` first, then `notes/overlap-carries.md`.

State of the work:

- `research/combinatorial/code/iplp/overlap.py` holds the divisibility-free
  machinery: `greedy_split`, `block_data`, `decide`, `verify`, `witness`,
  `window_bounds`, `branching_bound`, `certificate_bound`,
  `delta_condition`, `constant_branching`.
- `compose.py`, `ideal.py`, `radix.py` carry the previous session's carry
  chain and block structure forward, unchanged.
- `research/combinatorial/tests/test_overlap.py` has 12 tests.
- `verify_overlap.py` is the exact evidence script: 116,272 families,
  5,170,568 decisions, 1,713,516 certificates, largest 45 nodes, three
  no-chain prime families, three gap families.

Verified commands at conclusion: combinatorial suite (249 tests, `OK`, 4
skipped for missing SciPy), top-level suite (13 tests, `OK`), algebraic
verifier, session verifier (exit 0).

Main results: divisibility in the carry chain only makes digits unique;
the value-ordered overlap recursion is exact for arbitrary coefficients; its
branching is bounded by the window overlap `omega_j`; the gap condition
`M_{j-1} < delta_j` forces constant branching and is the block-level
superincreasing condition, holding on families with no divisibility chain;
memoising on `(level, residual)` shares subcircuits across all carry prefixes.

Open threads: bound `prod omega_j` structurally; exact search for the split
minimising the branching product; compose the shared DAG with mixed-radix
ladder levels.

Do not merge this branch without an independent review. Nothing here is
progress on `P = NP`.
