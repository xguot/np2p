# Resume checkpoint

The session is complete and concluded with outcome `restricted`. Read
`report.md` first, then `notes/carry-ideal-multipliers.md`.

State of the work:

- `research/combinatorial/code/iplp/compose.py` holds level structures,
  terminal oracles, the exact carry decision, rejection certificates with an
  independent checker, and witness recovery.
- `research/combinatorial/code/iplp/ideal.py` holds the carry-chain
  factorisation: mixed-radix digits, accumulating carry bounds, the composed
  multiplier, its verifier, and the size bound.
- `research/combinatorial/code/iplp/candidates.py` registers
  `composed_block_certifier`.
- `research/combinatorial/tests/test_compose.py` (21 tests) and
  `test_ideal.py` (14 tests) cover both modules.
- `verify_compose.py` is the exact evidence script.

Verified commands at conclusion: the combinatorial suite (277 tests, `OK`, 4
skipped for missing SciPy), the top-level suite (13 tests, `OK`), the algebraic
verifier (105,840 exhaustive cases and 600 random instances), and the session
verifier (exit 0).

Main results: the carry chain `s_j + c_{j-1} = d_j + M_j c_j` with
`c_0 = c_K = 0` is equivalent to the integer equality, by telescoping; the
carry bounds accumulate (`kappa_j = floor((Sigma_j + kappa_{j-1})/M_j)`, not
`floor(Sigma_j/M_j)`); the composed multiplier has `O(K * prod(kappa_j + 1))`
nodes against `O(6^n)` and `O((s+1)2^n)` on the two prior branches; at `n = 64`
with 53 separated levels it is a 53-node object against a `2^64` normal form;
and four terminal oracle kinds remove the fixed-column-type restriction at a
declared constant cost.

Open threads: bounding `prod_j (kappa_j + 1)` structurally; composing with the
bounded-distinct-value count; an exact search for the structure minimising the
carry product.

Do not merge this branch without an independent review of the proofs and the
candidate. Nothing here is progress on `P = NP`.
