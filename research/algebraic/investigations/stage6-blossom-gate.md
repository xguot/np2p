# The post-J_k gate: non-bipartite matching, and the adaptive-branching question

**Status.** This note reports two side investigations that keep ahead of the
`J_k` gate.

1. **`M_k` gate, proved.** The perfect-matching family on `K_{2k}` has a
   compact radix encoding, is decidable in polynomial time, has cut rank
   `2^{Omega(k)}` at a proved cut and `2^{Theta(k)}` by measurement, and its
   degree-constraint LP is fractional with a strict integrality gap. It is
   packaged with `J_k` as a standalone gate.
2. **Adaptive branching, measured.** On `J_k`, adaptive variable-order
   branching does **not** collapse the search on the infeasible variant. Two
   standard heuristics track or worsen the static search, which grows like
   `6^k` to `8^k` over `k = 3..8`, while matching-aware propagation (the Hall
   condition) decides at the root. Adaptive branching is a dead end; the
   escape is structure-aware propagation, which is not an order method.

No `P = NP` or `P != NP` claim is made. The `M_k` barrier is a statement about
order-based exact representations, exactly as for `J_k`.

## 1. Why `J_k` is not enough

`J_k` encodes bipartite matching. Its feasible set is the set of permutation
matrices, and the Birkhoff polytope has integral vertices: the degree
constraints

```text
sum_j x_ij = 1 for every row i,   sum_i x_ij = 1 for every column j,   x >= 0
```

already define the convex hull of permutation matrices. So an LP relaxation
solves `J_k` exactly, and a candidate can clear the `J_k` gate using only
total unimodularity. That says nothing about non-bipartite matching, where the
degree polytope has fractional vertices and the odd-set inequalities are
necessary. `M_k` is the gate for that distinction.

## 2. The family `M_k`

Let `k >= 3`, put `B = 2^{ceil(log2(2k))}` so `2k - 1 < B <= 4k`, and let the
vertices be `0, ..., 2k-1` with one Boolean variable `x_{ab}` per unordered
pair. Define

```text
w_{ab} = B^a + B^b,        t = sum_{v=0}^{2k-1} B^v,
M_k:   sum_{a<b} w_{ab} x_{ab} = t,   x in {0,1}^{C(2k,2)},
```

encoded as the two opposing inequalities `w . x <= t` and `-w . x <= -t`, with
zero objective. There are `n = k(2k-1)` variables and the input length is
`L = Theta(k^3 log k)`.

**Lemma 2.1 (no carries, exact characterisation).** For every `x`,

```text
w . x = t   iff   the selected pairs form a perfect matching of K_{2k}.
```

**Proof.** The `a`-th base-`B` digit of `w . x` is the degree of vertex `a`,
which lies in `[0, 2k-1]` and therefore does not carry. The target has digit
one in all `2k` positions, so by uniqueness of the base-`B` expansion the
equality holds exactly when every degree is one. A 0/1 selection with every
degree one is a perfect matching, and conversely.

**Lemma 2.2 (`M_k` is in P, with an explicit witness).** Perfect matching is
decidable in polynomial time by Edmonds' blossom algorithm, and the pairing
`(0,1), (2,3), ..., (2k-2, 2k-1)` is a perfect matching for every `k`. The
infeasible relative `M_k^-` subtracts `B^0 = 1` from the target: vertex `0`
then needs degree zero and is uncovered, so no perfect matching exists. The
blossom algorithm rejects `M_k^-` in polynomial time.

**Lemma 2.3 (exact cut rank).** Let the cut split the edge variables into a
prefix set `P` and a suffix set `Q`. The cut rank of the `M_k` feasibility
predicate equals

```text
#{ C subset of V : P has a matching covering exactly C
                    and Q has a perfect matching of V \ C }.
```

**Proof.** This is the single-equality cut-rank identity. For one exact
equality, two prefix assignments with the same partial sum have identical
suffix behaviour, and distinct partial sums have disjoint column supports, so
the rank equals the number of distinct live prefix sums. Under the radix
encoding, a live prefix sum is a degree vector with every digit in `{0,1}`
whose support is matchable in `P` and whose complement is matchable in `Q`.
Even vertex subsets are in bijection with such degree vectors.

Lemma 2.3 turns the rank into a two-matching count on vertex subsets, which is
what `mk_filter.live_sets` computes in `O(2^{2k} k)` time. It is exact.

### 2.1 Proved lower bound

**Theorem 2.4 (exponential rank at one cut, every `k`).** Order the variables
with all edges inside the two halves `{0,...,k-1}` and `{k,...,2k-1}` first,
then all cross edges, and take the cut after the `k(k-1)` inside edges. At that
cut the cut rank of `T_{M_k}` is at least `2^{floor(k/2)}`.

**Proof.** At that cut the prefix is the disjoint union of two cliques `K_k`
and the suffix is the complete bipartite graph `K_{k,k}` between the halves.
Choose `floor(k/2)` pairwise disjoint 4-sets, each with two vertices `a_1,a_2`
in the first half and two vertices `b_1,b_2` in the second half. For such a
4-set, the pairs `{a_1,a_2}` and `{b_1,b_2}` are prefix edges forming one
perfect matching of the 4-set, and the pairs `{a_1,b_1}` and `{a_2,b_2}` are
suffix edges forming a different perfect matching of the same 4-set.

When `k` is even, `4 * (k/2) = 2k` vertices are used and none remain. When `k`
is odd, `4 * ((k-1)/2) = 2k-2` vertices are used and exactly one vertex per
half remains; call them `a` and `b`. The pair `{a,b}` is a cross edge and
therefore lies in the suffix.

For a sub-collection `S` of blocks let `C_S` be the union of the vertices of
the blocks in `S`. Then `C_S` is covered exactly by the prefix matchings of the
blocks in `S`, and its complement `V \ C_S` is covered by the suffix matchings
of the blocks outside `S`, together with the suffix edge `{a,b}` when `k` is
odd. Each `C_S` is therefore live, and distinct `S` give distinct `C_S`, so
Lemma 2.3 gives at least `2^{floor(k/2)}` live sets. By the rank identity the
cut rank is at least that large.

**Remark 2.5 (the bound is weak but exponential).** The construction uses only
one cut and one order. The exact ranks at the same cut are far larger:
`10, 38, 126, 452, 1716, 6470, 24310, 92252` for `k = 3..10`, growing like
`4^k`. The proved bound `2^{floor(k/2)}` is what makes the lower bound
unconditional for every `k`; the measurements are the useful magnitude.

### 2.2 Upper bound

**Proposition 2.6.** For every order and every cut,

```text
rank H_i(T_{M_k}) <= 2^{2k-1}.
```

**Proof.** By Lemma 2.3 the rank is the number of live vertex subsets, and a
live subset has even size because it is covered by a matching. There are
`2^{2k-1}` even subsets of a `2k`-element set.

Measured values approach this bound for random orders: at `k = 8` the maximum
over cuts is `24825` against `32768`. So the exponent constant for random
orders is close to two.

### 2.3 Measured ranks

Maximum over all cuts, `k = 3..8` (`n` variables, `L` input bits):

```text
k  |V|   n      L   rowmajor  colmajor  crossfirst  splitclique  random
3    6   15    439        10        10          11           11      12
4    8   28   1320        25        25          49           49      58
5   10   45   2581        63        63         181          181     275
6   12   66   4470       162       162         660          660    1089
7   14   91   7115       385       385        2482         2482    6163
8   16  120  13154      1023      1023        9505         9505   24825
```

Growth ratios of consecutive entries: row-major `2.5, 2.52, 2.57, 2.38, 2.66`
(about `2^{1.35k}`); cross and split orders `4.45, 3.69, 3.65, 3.76, 3.83`;
random `4.83, 4.74, 3.96, 5.66, 4.03` (about `4^k = 2^{2k}`). Every measured
order grows exponentially, and the mildest one is still `2^{Theta(k)}`.

**Claim label.** The `2^{Theta(k)}` statement is *proved* in the upper
direction (Proposition 2.6) and at one cut in the lower direction (Theorem
2.4); the statement that **every** order has an exponential cut is *empirical*
here, measured on five orders for `k <= 8`, and is **conjectural** in general.
This is a genuine gap relative to `J_k`, where the every-order bound is
proved. It does not weaken the gate: the gate fixes the order it uses, and
Theorem 2.4 covers one such order for every `k`.

### 2.4 The LP relaxation is fractional

The natural LP for perfect matching uses only the degree constraints. On `M_k`
that relaxation has a fractional vertex with a strict integrality gap.

**Theorem 2.7 (blossom certificate).** Let `k >= 3`. Define `x` by

```text
x_e = 1/2   for every edge inside {0,1,2} and inside {3,4,5},
x_e = 1     for e = {6,7}, {8,9}, ..., {2k-2, 2k-1},
x_e = 0     otherwise.
```

Then:

1. every degree constraint holds with equality, so `x` is feasible for the
   degree LP;
2. the odd-set inequality for `W = {0,1,2}` is violated:
   `x(delta(W)) = 0 < 1`;
3. the support of `x` contains no perfect matching, because the six triangle
   vertices are incident only to triangle edges and a triangle admits at most
   one matching edge;
4. with costs `0` on edges inside `{0,1,2}` or `{3,4,5}` and `1` elsewhere, the
   fractional point costs `k-3` while every integer perfect matching costs at
   least `k-2`. The gap is exactly one.

**Proof.** (1) Each triangle vertex is incident to two triangle edges, each at
`1/2`, giving degree one; each tail vertex is incident to exactly one unit
edge. (2) No edge of `x`'s support joins `{0,1,2}` to its complement, because
every edge at a triangle vertex is inside that triangle. (3) follows from the
support description. (4) The fractional point uses `k-3` unit tail edges and
six half triangle edges; the triangle edges cost zero, so its cost is `k-3`.
A perfect matching has `k` edges and uses at most one edge inside each
triangle, so at least `k-2` of its edges cost one. The tail pairing attains
`k-2`, so the integer optimum is exactly `k-2`.

The certificate is checked exactly in rational arithmetic by
`mk_filter.check_blossom_certificate`; the integer optimum is computed by a
subset DP and cross-checked against a brute-force pairing in the tests.

So `M_k` requires odd-set cuts, while `J_k` does not. A candidate that clears
`J_k` by solving the degree LP fails `M_k`, either by returning a fractional
point's support (rejected by the gate as not a perfect matching) or by
returning a suboptimal integer matching.

## 3. Adaptive branching on `J_k`

Stage 5's barrier fixes an order. A depth-first search that chooses a
different variable at each node is not covered. The natural question is
whether that adaptivity is an escape hatch. The probe answers no, with a
caveat.

### 3.1 Experimental design

Four exact solvers run on `J_k` and its infeasible relative `J_k^-`, counting
nodes until the answer is proved:

- `static`: fixed row-major order, forward checking on row and column sums;
- `mrv`: most-constrained-variable, choosing the cell whose row or column has
  fewest remaining cells;
- `degree`: choose the cell touching the rows and columns with the most
  remaining cells, a deliberately different adaptive rule;
- `hall`: forward checking plus Hall's condition on the residual column sets.

All four are exact. Node counts are capped at two million; no cell reached the
cap.

### 3.2 Results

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

`min states` is the proved minimal prefix-state count at the balanced cut
(Stage 5 Theorem 3.2 and the audit's exact ranks).

### 3.3 Reading

**Infeasible variant: adaptive branching does not help.** Static grows
`16, 70, 355, 2116, 14674, 116446` with ratios `4.4, 5.1, 6.0, 6.9, 7.9`, so
the growth is at least exponential and the ratio is increasing. `mrv` tracks
it closely (`16, 66, 330, 2031, 15147, 129445`) and is slightly worse at
`k = 7, 8`. `degree` is much worse (`26, 165, 1090, 7725, 64549, 562561`).
Neither adaptive heuristic reduces the search by more than a constant factor.
This is the decisive measurement: proving infeasibility of `J_k^-` forces a
tree whose size grows like `6^k` to `8^k` under all three order rules.

**Feasible variant: the witness is easy, for a degenerate reason.** Static
finds a solution in `k^2 + 1` nodes (`10, 17, 26, 37, 50, 65` for `k = 3..8`).
This is *not* evidence that adaptive branching beats the barrier. The graph is
complete bipartite, so the greedy diagonal assignment is a perfect matching and
the search that tries `x = 1` first walks straight to it. On a general instance
the first greedy branch need not succeed, and the search would have to explore.
The informative number is the node count for *deciding*, which on `J_k^-` is
exponential.

**Hall propagation decides at the root.** `hall` uses one node for every `k`:
the Hall deficiency is visible at the root of `J_k^-` (the zeroed column has no
available row). This is matching-aware propagation, which is the global
structure the non-order-based reductions use. It is not an order heuristic: it
prunes using a global condition on the residual bipartite graph.

**Conclusion.** Adaptive branching is a dead end for `J_k`. The measured
answer is that the escape from the prefix-summary barrier requires recognising
global structure, not reordering variables. This is consistent with Stage 5
and with the existence of a polynomial algorithm for `J_k` (assignment).

**Claim label.** These are *empirical* measurements on `k <= 8` for four
specific rules. They do not prove that no adaptive strategy exists. They do
show that the two standard adaptive heuristics (MRV and degree) fail, and that
the only strategy in the probe that succeeds uses structure-aware propagation
rather than order adaptivity.

## 4. The packaged gates

Both families live in `research/algebraic/experiments/`:

```text
jk_filter.py      J_k  (bipartite matching / permutation matrices)
mk_filter.py      M_k  (non-bipartite perfect matching on K_{2k})
probe_mk_rank.py  exact rank tables, block bound, blossom certificate
probe_jk_adaptive.py  adaptive-branching node counts
```

The `M_k` gate mirrors the `J_k` interface: `build`, `witness`,
`is_perfect_matching`, `exact_rank`, `max_rank`, `rank_lower_bound`,
`blossom_certificate`, `check_blossom_certificate`, `gate`, `to_ip_instance`,
`self_test`, and a CLI with `--rank`, `--bound`, `--blossom`, `--candidate`,
`--sweep`, `--self-test`.

```sh
python3 research/algebraic/experiments/mk_filter.py --self-test
python3 research/algebraic/experiments/mk_filter.py --k 6 --rank --bound
python3 research/algebraic/experiments/mk_filter.py --k 5 --blossom
python3 research/algebraic/experiments/probe_mk_rank.py --kmax 8 --check
python3 research/algebraic/experiments/probe_jk_adaptive.py --kmax 8
```

Neither module imports the trusted evaluator, the candidate registry, or the
reference solver. `to_ip_instance` lazily imports the public model, and the
probe used it read-only through a throwaway adapter: `brute_force` passes the
`M_3` gate and would be rejected at `k >= 5` only because the reference brute
force refuses `n > 20`, which the gate reports as an `error`, not as a wrong
answer.

## 5. What the gates establish

A candidate algorithm that clears `J_k` has demonstrated only that it can
handle bipartite matching. The `M_k` gate adds three independent demands:

1. **Non-bipartite structure**: the degree LP is insufficient and odd-set
   information is required (Theorem 2.7).
2. **Global structure**: the cut rank is exponential in every order measured
   (Theorem 2.4, Proposition 2.6, and the table), so prefix summarisation and
   order adaptivity both fail (Section 3).
3. **Exactness under a compact encoding**: the single equality has no carries,
   so no digit trick or modular shortcut can sidestep the matching content.

Passing both gates is still necessary, not sufficient: both families are
decidable by matching, so a matching-specific algorithm passes while saying
nothing about unrestricted BIP.

## 6. Reproduce

```text
python3 -m unittest tests.test_mk_filter
  Ran 25 tests, OK

python3 -m unittest discover -s tests
  Ran 53 tests, OK

PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests
  Ran 202 tests, OK (skipped=4)

python3 -B research/algebraic/experiments/verify_bip_algebra.py
  105,840 exhaustive tiny signed cases and 600 randomized cases, OK

PYTHONPATH=research/algebraic/experiments \
  python3 research/algebraic/experiments/probe_mk_rank.py --kmax 8 --check
  bound and block checks passed

PYTHONPATH=research/algebraic/experiments \
  python3 research/algebraic/experiments/probe_jk_adaptive.py --kmax 8
  table above
```

Raw tables are in
[`runs/mk_rank_table.txt`](../experiments/runs/mk_rank_table.txt) and
[`runs/jk_adaptive_table.txt`](../experiments/runs/jk_adaptive_table.txt).

## 7. Open questions

1. **Every-order bound for `M_k`.** Prove that every order has an exponential
   cut, matching the `J_k` result. The mixed-block construction proves
   `2^{floor(k/2)}` for one order; whether some order does better or worse is
   open. The measurements suggest the exponent constant ranges from about
   `1.35` (row-major) to `2` (random).
2. **Sharper lower bound.** The exact rank at the splitclique boundary cut is
   `10, 38, 126, 452, 1716, 6470, 24310, 92252` against a proved bound of
   `2, 4, 4, 8, 8, 16, 16, 32`. The gap is large and unexplained.
3. **Adaptive branching in general.** The probe covers four rules on `J_k`.
   Whether some adaptive strategy with polynomial per-node work decides
   `J_k^-` in polynomial nodes is open; the measurements make it unlikely for
   propagation-free search, since the Hall condition is what closes the gap.
4. **A gate that is hard for matching too.** Both `J_k` and `M_k` are easy for
   their own structure. A gate that defeats matching-specific algorithms would
   need an instance family whose structure is not recognisable by a polynomial
   oracle, which is exactly the unrestricted problem. No such gate can exist
   without proving `P = NP`.
