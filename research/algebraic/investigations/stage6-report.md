# Stage 6 report: M_k gate and adaptive branching

Proofs and full tables are in
[stage6-blossom-gate.md](stage6-blossom-gate.md). This file records the
deliverables, the claim labels, and the exact commands.

## Deliverables

```text
research/algebraic/experiments/mk_filter.py         M_k gate, standalone
research/algebraic/experiments/probe_mk_rank.py     rank tables, block bound, blossom data
research/algebraic/experiments/probe_jk_adaptive.py adaptive branching node counts
research/algebraic/experiments/runs/mk_rank_table.txt
research/algebraic/experiments/runs/jk_adaptive_table.txt
tests/test_mk_filter.py                             25 tests
```

Untouched: `research/combinatorial/code/iplp/evaluator.py`, `verifier.py`,
`solvers.py`, `candidates.py`, `model.py`, and the verdict criteria.

## The `M_k` family

`M_k` is perfect matching on `K_{2k}` under a carry-free radix encoding:

```text
vertices 0..2k-1, edges e = {a,b},  B = 2^ceil(log2(2k)) > 2k-1,
w_e = B^a + B^b,  t = sum_{v<2k} B^v,
sum_e w_e x_e = t   encoded as two opposing inequalities, zero objective.
```

`n = k(2k-1)` variables, `L = Theta(k^3 log k)`.

**Proved.**

1. The equality holds exactly on perfect matchings, by base-`B` digit
   uniqueness and the degree bound `2k-1 < B`.
2. `M_k` is in `P` (blossom algorithm) with an explicit pairing witness. The
   relative `M_k^-`, target reduced by `B^0 = 1`, is infeasible because vertex
   `0` then needs degree zero.
3. Cut rank equals the number of vertex subsets covered by a prefix matching
   whose complement is covered by a suffix matching (single-equality rank
   identity). Computed exactly in `O(2^{2k} k)`.
4. **Every `k`**: at the cut after the `k(k-1)` inside-half edges of the
   `splitclique` order, the rank is at least `2^{floor(k/2)}`. The prefix is
   two cliques, the suffix is `K_{k,k}`, and `floor(k/2)` mixed 4-blocks each
   contribute an independent bit. For odd `k` one vertex per half remains and
   is joined by a suffix cross edge.
5. Every order and cut satisfy `rank <= 2^{2k-1}` (only even vertex subsets
   are live).
6. **Blossom certificate.** The half-integral point `1/2` on both triangles
   `{0,1,2}`, `{3,4,5}` and `1` on the tail pairing satisfies every degree
   constraint, violates the odd-set inequality for `{0,1,2}` (`x(delta W) = 0
   < 1`), and has no perfect matching in its support. With zero cost inside a
   triangle and one outside, the fractional cost is `k-3` and the integer cost
   is `k-2`, so the integrality gap is exactly one.

**Measured, `k = 3..8`, maximum over all cuts.**

```text
k  |V|   n      L   rowmajor colmajor crossfirst splitclique random
3    6   15    439        10       10         11          11     12
4    8   28   1320        25       25         49          49     58
5   10   45   2581        63       63        181         181    275
6   12   66   4470       162      162        660         660   1089
7   14   91   7115       385      385       2482        2482   6163
8   16  120  13154      1023     1023       9505        9505  24825
```

Exact ranks at the `splitclique` boundary cut for `k = 3..10`:
`10, 38, 126, 452, 1716, 6470, 24310, 92252`.

**Claim label.** `2^{Omega(k)}` at one cut and `2^{O(k)}` everywhere are
*proved*. The statement that **every** order has an exponential cut is
*empirical* for five orders at `k <= 8` and **conjectural** in general. This is
the one gap relative to `J_k`; it does not weaken the gate, because the gate
fixes the order it uses and Theorem 2.4 covers that order for every `k`.

## Adaptive branching on `J_k`

Four exact solvers, node counts until the answer is proved, cap two million.

```text
 k    variant     static        mrv     degree       hall  min states
 3   feasible         10         10          4         10          5
 3 infeasible         16         16         26          1          5
 4   feasible         17         17          5         17          6
 4 infeasible         70         66        165          1          6
 5   feasible         26         26          6         26         19
 5 infeasible        355        330       1090          1         19
 6   feasible         37         37          7         37         20
 6 infeasible       2116       2031       7725          1         20
 7   feasible         50         50          8         50         69
 7 infeasible      14674      15147      64549          1         69
 8   feasible         65         65          9         65         70
 8 infeasible     116446     129445     562561          1         70
```

**Finding.** Adaptive ordering does not help. On `J_k^-` the static search
grows `16, 70, 355, 2116, 14674, 116446` with increasing ratios `4.4 -> 7.9`;
`mrv` tracks it and is worse at `k = 7, 8`; `degree` is far worse. Only
matching-aware propagation (Hall's condition) decides, at one node, and that
is a global structure test rather than an order rule.

The feasible variant is solved in `k^2 + 1` nodes, but only because `K_{k,k}`
is complete and the greedy diagonal works; that is a property of the instance,
not an escape from the barrier. The informative number is the cost of
*deciding*, which is exponential on the infeasible relative.

**Claim label.** *Empirical* on four specific rules for `k <= 8`. It does not
prove that no adaptive strategy succeeds.

## Answering the two questions

**(1) Is there a `P`-easy, exponentially-wide, LP-fractional family?** Yes.
`M_k` is decidable by blossom, has exponential cut rank, and its degree LP is
fractional with a strict gap. It is strictly harder than `J_k` as a gate: a
candidate that clears `J_k` via the Birkhoff polytope fails `M_k`.

**(2) Is adaptive branching a real escape hatch?** No, on the evidence. The
standard adaptive heuristics do not reduce the decision tree, and the only
successful strategy in the probe uses structure-aware propagation, which is
the non-order method the `J_k`/`M_k` gates are designed to force.

## Commands

```text
python3 -m unittest tests.test_mk_filter                 25 tests, OK
python3 -m unittest discover -s tests                    53 tests, OK
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests
                                                         202 tests, OK (4 skipped)
python3 -B research/algebraic/experiments/verify_bip_algebra.py
                                                         OK
python3 research/algebraic/experiments/mk_filter.py --self-test
                                                         self-test passed
PYTHONPATH=research/algebraic/experiments \
  python3 research/algebraic/experiments/probe_mk_rank.py --kmax 8 --check
                                                         checks passed
PYTHONPATH=research/algebraic/experiments \
  python3 research/algebraic/experiments/probe_jk_adaptive.py --kmax 8
                                                         table above
```
