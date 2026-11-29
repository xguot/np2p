# Final report

## Question and claim

This session asked whether the order-based exact decomposition family —
layered cut-rank programs, deterministic prefix state DAGs, Boolean-ideal
traces, and their Tseitin/carry extensions — can ever decide all of `P` or
prove `P = NP`. The answer is no, and the reason is a lower bound rather than
a failure to find an algorithm.

**Proved.** On the permutation-matrix family `J_k` (`k^2` Boolean variables,
one equality with `O(k log k)`-bit positive weights, input length
`L = Theta(k^3 log k)`, feasible set equal to the permutation matrices):

1. **Exact width.** The minimum width at cut `i` of a layered linear program
   over any field equals `rank H_i(f)`; at the balanced cut this is at least
   `2^{floor(k/12)}` in **every** variable order.
2. **State-DAG barrier.** Every exact deterministic prefix decomposition
   along any order has `|Q_i| >= rank H_i(f)` at every cut, hence needs
   `2^{floor(k/12)}` states at some cut. The state representation may be
   nonlinear, infinite, set-valued, hashed, or algebraic; only exactness is
   assumed. Zero-error randomisation is covered branch by branch.
3. **Auxiliary tradeoff.** Every exact existential extension with `t`
   auxiliary bits, computed by a layered program of width `w` over any
   interleaved order, satisfies `t + log_2 w >= floor(k/12)`.
4. **Strict inclusion.** `J_k` is solvable in polynomial time by minimum-cost
   assignment, yet its feasibility predicate has exponential cut rank in every
   order. Hence the set of instances the Stage 4 mechanism decides in
   polynomial time is a strict subset of `P`.

**Consequence.** No order-decomposition method can decide all of `P` in
polynomial time, so no such method can prove `P = NP`. This closes the
research direction rather than the objective. It does **not** prove
`P != NP`: the separating family is easy, and the bound applies to a
representation class, not to all algorithms. A successful algorithm must
decide instances on which every order-based exact summary is exponentially
large; that is now a necessary condition any future candidate must satisfy.

**Not claimed.** `P = NP`, `P != NP`, any lower bound against algorithms that
do not summarise prefixes, or any bound on polynomial-size extensions
(Theorem 5.1 constrains `t + log_2 w` but is satisfied by polynomial `t`).

## Classification

**Proved.**

- Lemma 2.1: the mixed `2 x 2` block constant improves from `k/16` to `k/12`.
- Lemma 2.2: an identity minor of order `2^{floor(k/12)}` exists in the
  balanced-cut matrix of the permutation predicate, for every balanced
  partition of the cells, hence for every order.
- Theorem 3.2: `|Q_i| >= rank H_i(f)` for every exact deterministic prefix
  decomposition, so `2^{Omega(k)}` states are necessary on `J_k` in every
  order. This covers arbitrary state representations and zero-error
  randomisation.
- Lemma 4.1: fixing the auxiliary bits of a layered program over an
  interleaved order yields a slice program of the same width.
- Theorem 5.1: `t + log_2 w >= floor(k/12)` for exact existential extensions
  on `J_k`.
- Theorem 6.2 and Corollary 6.3: the mechanism's polynomial-time domain is a
  strict subset of `P`, so the family cannot decide all of `P` and cannot
  prove `P = NP`.

**Empirical / measurement.** Exact balanced-cut ranks `5, 6, 19, 20` at
`k = 3,4,5,6`. These confirm the counting code and the construction. They do
not establish the growth rate, and the proved bound `2^{floor(k/12)}` is `1`
throughout that range, so they say nothing about its tightness.

**Externally established (quoted).** Pudlak's superpolynomial sequential
Gomory-Chvatal line bound for clique-colouring; the `log Delta` equivalence for
the unrestricted objective.

**Unresolved.** The exact cut rank of `T_{J_k}`; a lower bound against
non-prefix-summarising algorithms; a structure theorem for polynomial-size
extensions whose projection is polynomial-time decidable.

## Correctness argument

*Exact width.* For a layered program of width profile `w_i`, the cut matrix
factors as `H_i(f) = P Q` through `F^{w_i}`, so `rank H_i(f) <= w_i`. The
matching construction is the forward/backward basis reduction of Stage 4
Theorem 1. The lower bound is field-independent because it is a rank bound on
the same factorization.

*Identity minor.* For a balanced cell partition `P,Q`, greedily select
`r = floor(k/12)` row- and column-disjoint `2 x 2` blocks each meeting both
sides. The greedy survives because fewer than `k^2/3` cells are removed and
more than five rows and columns remain at every step. Inside a block the two
perfect matchings intersect `P` in different sets, so the `2^r` prefix
assignments `pi_alpha ∩ P` are pairwise distinct, and likewise the `2^r`
suffix assignments `pi_beta ∩ Q`. For `alpha = beta` the union is the
permutation `pi_alpha`; for `alpha != beta` some block contains a mixed
pattern that is not a perfect matching on that block, and no cell outside the
block touches its rows or columns, so the union is not a permutation. The
indexed submatrix is therefore the identity.

*State-DAG barrier.* Two prefixes reaching the same state produce identical
cut-matrix rows, because the state determines the value on every completion.
The rank is at most the number of distinct rows, which is at most the number
of states. Hence `|Q_i| >= rank H_i(f)` at every cut, and the balanced cut
supplies the exponential bound. The argument uses no property of the state
representation.

*Slice lemma.* Reading an interleaved layered program in order and grouping
each input position with the auxiliary positions that follow it produces one
`w x w` block per input variable; leading auxiliary positions multiply the
initial row. Products of `w x w` matrices are `w x w`, so the width is
preserved, and substituting the fixed auxiliary values reproduces exactly the
slice. The slice's cut matrix therefore factors through dimension `w`.

*Auxiliary tradeoff.* Each slice has cut rank at most `w`, so its 1-set is
covered by `w` combinatorial rectangles, one per term of its rank
decomposition. The projection identity makes the 1-set of `H` the union over
`2^t` slices, so it is covered by `2^t w` rectangles. A union of `c`
rectangles has a 0/1 indicator that is a sum of `c` rank-one matrices, so
`rank H <= c`. Therefore `2^{floor(k/12)} <= 2^t w`.

*Strict inclusion.* `J_k`'s feasible set is the set of permutation matrices,
so minimum-cost assignment solves it in `O(k^3)` arithmetic operations. The
Stage 4 compiler runs in `poly(L, W)`, which is polynomial on instances with
polynomial `W`. Since `W(J_k) >= 2^{floor(k/12)}` in every order, `J_k` is in
`P` and outside the mechanism's polynomial-time domain.

## Worst-case bit complexity

The mechanism's cost is unchanged from Stage 4:
`O(s n^2 (W+1)^6 (L + log(s n W + 2)))` bit operations with `s = poly(L)`.
On `J_k`, `W >= 2^{floor(k/12)}` and `k = Theta((L/log L)^{1/3})`, so the cost
is `2^{Omega((L/log L)^{1/3})}`, superpolynomial in `L`. The barrier does not
bound the cost of algorithms outside the family.

The proof machinery is cheap. The greedy block selection is `O(k^2)` cell
scans per block and `O(k^3)` overall. The identity minor is verified by
enumerating `2^r x 2^r` pairs, which is exponential in `r` but is only used as
a finite check, never in the algorithm. The exact rank computation by
subset-sum counting costs `O(2^{n-cut})` per cut, which is why measurement
stops at `k = 6`.

## Computational checks and limitations

`verify_stage5.py` in this session directory ran with fixed seeds:

- slice lemma: 600 random interleaved programs over `n <= 5` input variables,
  `t <= 2` auxiliary bits, widths `1..3`; the slice program matches the full
  program on the fixed-auxiliary half and never exceeds the original width;
- improved constant: 136 cases for `k = 12..40` and `k = 48,64,80,96,128`
  across row-major, column-major, checkerboard, and random partitions; the
  greedy finds `floor(k/12)` mixed blocks, and for `k <= 40` the full
  `2^r x 2^r` identity minor is verified;
- no-carry digits: exhaustive for `k = 2,3,4`, with feasible count equal to
  `k!`;
- exact ranks: `k = 3,4,5,6` reproduce `5, 6, 19, 20`, cross-checked against
  Gaussian elimination at `k = 3,4` and against distinct-nonzero-row counts;
- state count: 27 cut checks confirming `rank <= #distinct nonzero rows <=
  #distinct rows`;
- assignment: 60 comparisons of minimum-cost assignment against brute force
  over permutation matrices with random signed costs;
- support rectangles: 60 random rank-`w` matrix products, confirming that
  every nonzero entry lies in one of the `w` rectangles.

Project suites:

```text
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests
  202 tests, 4 skipped (SciPy unavailable), OK

python3 -m unittest discover -s tests
  13 tests, OK

python3 -B research/algebraic/experiments/verify_bip_algebra.py
  105,840 exhaustive tiny signed cases, 300 equality and 300 inequality
  randomized cases, OK
```

Limitations. The finite checks validate code and constructions, not the
universal claims. The exact rank measurements cover only `k <= 6`; beyond that
the proved identity minor is the only lower bound, and it is very loose at
small `k`. The barrier is a statement about exact prefix summarisation and
layered programs; it does not bound algorithms that avoid both. The trusted
evaluator, verifier, reference solver, candidate registry, and verdict
criteria were not modified, and no candidate was registered.

## Literature and provenance

Carried by explicit path from Stage 4 commit `4f8c96c`: the Stage 4
investigation note and the register updates. The Stage 4 line itself rests on
sessions `20261129T164431Z` (simultaneous multilinearization),
`20261129T160446Z` (sequential Boolean-ideal division),
`20261129T160902Z` (carry-chain factorization), `20261129T174939Z`
(bit-sliced transfer circuits), and `20261129T184644Z` (audited baseline).

External references: Stefan Kiefer, *Notes on weighted automata over a field*,
arXiv:2009.01217, for forward/backward linear reduction; Ingo Wegener,
*Branching Programs and Binary Decision Diagrams*, SIAM 2000, chapter 4, for
the permutation predicate as a standard hard function for ordered decision
diagrams; Grochow and Pitassi, *Circuit Complexity, Proof Complexity, and
Polynomial Identity Testing: The Ideal Proof System*, JACM 65(6), 2018, for
the ideal-proof framing. Pudlak's sequential Gomory-Chvatal bound is quoted
from `research/KNOWN-BARRIERS.md` and geometric note 17. No unproved
complexity assumption is used.

## Remaining questions

1. What is the exact cut rank of `T_{J_k}` at the balanced cut? The proved
   bound is `2^{floor(k/12)}`, the measurements are `5, 6, 19, 20` at
   `k = 3..6`, and `2^{O(k log k)}` is an upper bound. A sharper answer changes
   the mechanism's cost, not the polynomial-versus-exponential conclusion.
2. Which exact algorithms avoid prefix summarisation, and what technique can
   lower-bound them? This is the only remaining shape a positive result can
   take inside the algebraic direction.
3. Which polynomial-size extensions have a projection decidable by structure
   rather than search? Theorem 5.1 constrains auxiliary bits plus log width
   but leaves polynomial extensions open; the projection is NP-hard in
   general, and for `J_k` it is matching.
4. Can the geometric and combinatorial programs produce an algorithm that is
   not order-decomposable? Any candidate must be checked against `J_k` before
   further work.
5. Is there a proof system whose refutations of the infeasible relatives of
   `J_k` are polynomial? The width obstruction sits on the feasible side; the
   infeasible relatives are the natural test.
