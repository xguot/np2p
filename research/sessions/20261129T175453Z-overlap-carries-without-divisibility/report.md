# Final report

Session `20261129T175453Z-overlap-carries-without-divisibility`, branch
`research/session/20261129T175453Z-overlap-carries-without-divisibility`. Claims
use `research/PROTOCOL.md` vocabulary. No `P = NP` claim is made.

## Question and claim

The request was to integrate the carry-chain factorisation with the concurrent
symbolic constructions, investigate shared subcircuits and compact carry-state
composition without enumerating carry sequences, and extend beyond
divisibility-chain coefficients while preserving global assignment consistency.

Four results, all proved, plus a memoisation theorem and a verifier.

1. **Divisibility was only making digits unique** (Section 1 of the note). The
   telescoping equivalence does not use it.
2. **Value-ordered decomposition and overlap recursion (Theorems 1, 2).** Blocks
   cut from the sorted multiset need no arithmetic relation at all; correctness
   is the Minkowski-sum identity for a partition. Global consistency is
   preserved because the blocks partition the multiset, so every witness is a
   genuine 0/1 assignment over the original columns.
3. **Branching bound and a divisibility-free sufficient condition
   (Theorems 3, 4).** Branching is bounded by the window size, and the condition
   `M_{j-1} < delta_j`, with `delta_j` the smallest positive gap in a block's
   reachable set, forces constant branching. For singleton blocks it is exactly
   the superincreasing condition, so this is its block-level generalisation.
4. **Shared subcircuits across carry states (Theorem 5).** Memoising on
   `(level, residual)` turns the search tree into a DAG with at most
   `K * (M_{K-1} + 1)` nodes, so no carry *sequence* is enumerated.

## Classification

- **Proved (Theorem 1):** the value-ordered decomposition is exact, by the
  Minkowski sum of parts.
- **Proved (Theorem 2):** the overlap recursion is exact and yields finite
  rejection certificates.
- **Proved (Theorem 3):** the certificate has at most `(K+1) * prod omega_j`
  nodes.
- **Proved (Theorem 4):** the gap condition forces `omega_j <= 2`, hence `O(K)`.
- **Proved (Corollary 4.1):** the gap condition holds on families with no
  divisibility chain, checked on three explicit prime families.
- **Proved (Theorem 5):** memoisation on `(level, residual)` bounds the shared
  DAG by `K * (M_{K-1} + 1)` nodes.
- **Empirical:** 116,272 families, 5,170,568 decisions, 1,713,516 verified
  certificates, 0 failures.
- **Unresolved:** unrestricted BIP. The branching product is unbounded and the
  gap condition is a real restriction. No lower bound is claimed.
- **Outcome label:** `restricted`.

## Correctness argument or counterexample

**Theorem 1.** Subset sums of a partition are the Minkowski sum of the parts'
subset sums, and the blocks are a partition of the positive coefficients.

**Theorem 2.** Induction on `j`. The blocks below `j` contribute at most
`M_{j-1}`, so `r - s` must lie in `[0, M_{j-1}]`, and conversely any such `s`
with a feasible residual completes a decomposition.

**Theorem 3.** Each node is a distinct prefix of block choices; at most one node
per level per prefix; each level branches at most `omega_j` ways.

**Theorem 4.** Two elements of `R_j` inside a window of width `M_{j-1}` would
differ by less than `delta_j`, contradicting the definition of `delta_j`.

**Theorem 5.** The recursion value depends only on `(j, r)` and `r` is confined
to `[0, M_{K-1}]` inside the window.

All proofs are in [`notes/overlap-carries.md`](notes/overlap-carries.md).

## Worst-case bit complexity

- Decision: `O(prod_j omega_j * b * M(L))` bit operations, `O(K * M(L))` under
  the gap condition.
- Certificate: `O(K * prod_j omega_j * L)` bits.
- Shared DAG: `O(K * M_{K-1})` nodes, `O(K)` under the gap condition.
- Construction: `O(n log n + 2^b b)` per block, polynomial for fixed block size.

## Computational checks and limitations

```sh
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
python3 -B research/algebraic/experiments/verify_bip_algebra.py
python3 -B research/sessions/20261129T175453Z-overlap-carries-without-divisibility/verify_overlap.py
```

Session verifier: exit 0, 116,272 families, 5,170,568 decisions, 1,713,516
certificates, largest certificate 45 nodes, three no-chain families and three
gap families checked. Twelve new unit tests pass.

Defects found in my own work, recorded because each was caught only by the
checks: the witness returned a wrong-length vector when a block contributed
zero; the certificate bound was first stated as `K + prod` rather than
`(K+1) * prod`, because a branch node can have a single child; two test
families were fully reachable so their assertions were vacuous; and the test
suite imported the wrong `BudgetExceeded` class from the sibling module.

Limitations. Finite checks falsify code and examples only; the proofs carry the
universal claims. The decision walks are bounded by declared state budgets and
return `unknown` beyond them. The trusted evaluator, verifier, reference solver,
and verdict criteria were not modified.

## Review of the concurrent branches

- `20261129T160446Z-constructive-f2-ideal-multipliers`: gatewise division,
  `O(6^n (s+1))` repeated construction, `CUBE-ZERO` `coNP`-complete over `F_2`,
  correct refutation of circuit-output idempotence. Sound.
- `20261129T164431Z-simultaneous-boolean-elimination`: simultaneous
  interpolation, `O((s+1)2^n)`, the `coNP` boundary for quotient-zero testing,
  refutations of dense ANF tables and fixed-order cofactor DAGs. Sound.
- `20261129T171913Z-target-specific-auxiliary-certificates` and
  `20261129T174939Z-direct-coefficient-ideal-certificates`: session records with
  no report content at all. Incomplete, not wrong; nothing is claimed from them.
- `20261129T162015Z-symbolic-ideal-multipliers` and
  `20261129T163911Z-boolean-ideal-multipliers`: likewise records only.

## Literature and provenance

No external citation is load-bearing. The Minkowski-sum identity for a partition,
the superincreasing criterion, and subset-sum enumeration are elementary. The
carry chain is from session `20261129T160902Z` on this repository; the two
symbolic branches are cited as comparison points and are unmodified.

## Remaining questions

- Bound `prod_j omega_j` structurally. The gap condition is sufficient; is there
  a necessary-and-sufficient characterisation of constant branching?
- Replace the greedy value-ordered split with an exact search minimising the
  branching product; the objective is computable in polynomial time from a
  candidate split.
- Compose the shared DAG with the carry chain's terminal oracles so that a level
  may itself be a mixed-radix ladder rather than an enumerated block.

## Integrate before trusting

Re-run the session verifier and the three suites, check Theorems 1 to 5 against
`PROTOCOL.md`, and confirm that `build_levels` really returns `None` on the prime
families. Then record in `research/KNOWN-BARRIERS.md` that the carry-chain
factorisation does not need divisibility for correctness, only for unique digits,
and that the branching factor is the overlap measure. Review `overlap.py`
independently before integration. Nothing here should be merged into a base
branch without that review, and nothing here should be described as progress on
`P = NP`.
