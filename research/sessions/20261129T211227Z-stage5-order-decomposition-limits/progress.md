# Session log

- 2026-11-29T21:12:27+00:00: session created from `d6a6ad40086fc6d675483282425c338c1f344279` on `research/20261129-0125-overnight`.
- Next: read the shared result, barrier, and open-problem registers; record the initial hypothesis and falsification test.

- 2026-11-29: Carried the reviewed Stage 4 note and register updates into this branch by explicit path from commit `4f8c96c`. This is a checkpoint continuation of the same line, not a merge of the concluded session branch.
- 2026-11-29: Probed the slice lemma numerically before proving it: fixing the auxiliary bits of a random interleaved layered program yields a slice program of the same width with the identical truth table. First two attempts had the block order reversed and the comparison mask wrong; both defects were caught by the probe, not by the proof.
- 2026-11-29: Improved the mixed-block constant from `k/16` to `k/12`. The greedy needs `4k(r-1) < k^2/3`, which holds for `r = floor(k/12)`. Verified the greedy and the full `2^r x 2^r` identity minor for `k = 12..40` and for `k = 48,64,80,96,128` across four partition families.
- 2026-11-29: Proved Theorem 3.2: any exact deterministic prefix decomposition along any order has `|Q_i| >= rank H_i(f)` at every cut, hence needs `2^{floor(k/12)}` states at some cut on `J_k`. The state representation is unrestricted, so this removes linearity, the field, and the arithmetic model from the Stage 4 barrier.
- 2026-11-29: Proved Lemma 4.1 (slice) and Theorem 5.1 (`t + log_2 w >= floor(k/12)`) for exact existential extensions with `t` auxiliary bits and layered width `w` over any interleaved order. The proof goes through support-rectangle covers of rank-`w` matrices and `rank <= rectangle cover`.
- 2026-11-29: Proved Theorem 6.2: the mechanism's polynomial-time domain is a strict subset of `P`, since `J_k` is solved by minimum-cost assignment yet has exponential cut rank in every order. Hence no order-decomposition method can decide all of `P` and none can prove `P = NP`.
- 2026-11-29: Measured exact balanced-cut ranks `5, 6, 19, 20` for `k = 3,4,5,6` by subset-sum counting, cross-checked against Gaussian elimination, against the distinct-nonzero-row count, and against the exhaustive no-carry test. Recorded that the proved bound is loose there and that exact enumeration beyond `k = 6` exceeds memory, so the true growth rate is unresolved.
- 2026-11-29: Wrote and ran `verify_stage5.py`: 600 slice-lemma cases, 136 mixed-block/identity-minor cases, 3 exhaustive no-carry scans, 4 exact-rank regressions, 27 state-count checks, 60 assignment comparisons, 60 support-rectangle checks. All passed.
- 2026-11-29: Project suites passed: 202 combinatorial tests OK (4 skipped, SciPy unavailable), 13 top-level tests OK, algebraic verifier OK (105,840 exhaustive tiny signed cases, 300 equality and 300 inequality randomized cases).
- Next: write the report, checkpoint, commit, conclude.

- 2026-11-29T21:20:58+00:00: session concluded with outcome `proved`
