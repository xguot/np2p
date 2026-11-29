# Compact compositional Boolean-ideal multipliers by carry chains

Session `20261129T160902Z-compositional-block-certificates`. Claims use the
labels of `research/PROTOCOL.md`. No `P = NP` claim is made.

## 1. What the prior work left open

Two branches attack the same obstruction and both hit it.

`research/session/20261129T160446Z-constructive-f2-ideal-multipliers` proves that
over `F_2` a gatewise compiler divides any `s`-gate circuit by one Boolean
generator `x_j^2 + x_j`, that repeating it yields
`T = sum_j Q_j (x_j^2 + x_j) + R` with `R` the multilinear representative, and
that the explicit repeated construction has `O(6^n (s+1))` gates.

`research/session/20261129T164431Z-simultaneous-boolean-elimination` improves
that to `O((s+1) 2^n)` gates by simultaneous interpolation, and proves the
matching boundary: keeping the circuit unreduced is an `O(s)` representation
whose zero test is `coNP`-complete.

Both exponential factors are `2^n` or worse, with `n` the number of variables.
This session shows that the exponent can be replaced by a quantity that depends
only on how much adjacent blocks overlap.

## 2. The carry chain: a Tseitin factorisation of the equality ideal

**Setup.** A level structure is a list of pairs `(w_j, U_j)` with `w_1 = 1`,
`w_j | w_{j+1}`, and `U_j` a list of positive integers. The coefficient multiset
is `{ w_j u : u in U_j }`. Write `s_j` for the subset sum inside level `j`, so
the instance is `sum_j w_j s_j = t`.

**Theorem 1 (carry chain).** Write `M_j = w_{j+1}/w_j` for `j < K` and
`M_K = 1`, and let `d_j` be the mixed-radix digits of `t`, so
`t = sum_j w_j d_j`. Then

```text
sum_j w_j s_j = t   <=>   there exist integers c_0 = c_K = 0 with
                          s_j + c_{j-1} = d_j + M_j c_j   for every j.
```

*Proof.* Multiply equation `j` by `w_j` and sum. The carry terms are

```text
sum_j w_j c_{j-1} - sum_j w_j M_j c_j
  = sum_{j=0}^{K-1} w_{j+1} c_j - sum_{j=1}^{K} w_{j+1} c_j
  = w_1 c_0 - w_{K+1} c_K,
```

using `w_j M_j = w_{j+1}` for `j < K` and `M_K = 1`, so `w_{K+1} = w_K`. Because
`c_0 = c_K = 0` this is zero, leaving `sum_j w_j (s_j - d_j) = 0`, which is the
claim. Conversely, given a solution the carries are forced recursively by
`c_j = (s_j + c_{j-1} - d_j)/M_j`, and the recursion terminates at
`c_K = 0` by the forward identity. Square.

Theorem 1 is the composition law this session needed. Each equation mentions
only level `j`'s own variables plus the two carries at its boundary, so the
carry variables are Tseitin auxiliaries with a frontier of size two, and the
global ideal is the existential projection of the product of the local ideals.

**Corollary 1.1 (multiplier composition).** A Boolean-ideal multiplier for the
whole instance is obtained by eliminating the carries level by level. Every
level contributes its own local multiplier, and the composed multiplier costs
one local multiplier per *reachable carry state*, not one per cube point.

## 3. The carry bound, and why it accumulates

**Theorem 2 (carry bounds).** In the chain of Theorem 1, with `Sigma_j` the sum
of level `j`'s units,

```text
0 <= c_j <= kappa_j,   kappa_1 = floor(Sigma_1 / M_1),
                       kappa_j = floor((Sigma_j + kappa_{j-1}) / M_j).
```

*Proof.* By induction. `c_j = (s_j + c_{j-1} - d_j)/M_j` and `d_j >= 0`, so
`c_j <= (Sigma_j + c_{j-1})/M_j`, and the right side is monotone in `c_{j-1}`.
Square.

**The bound is not the level's own sum divided by the next weight.** This is the
first real error this session found in its own work, and it is worth recording
because it is easy to make. For levels `(1, [1,6])`, `(2, [1,6])`, `(4, [1])`
the naive bound gives `kappa_2 = floor(7/2) = 3`, but the instance
`sum = 20` needs `c_2 = 5`: the incoming carry of `3` adds to the outgoing one.
Theorem 2 gives `kappa_2 = floor((7+3)/2) = 5`, which is correct. Every
verification that uses the naive bound under-counts on overlapping levels, and
would report false infeasibility.

**Corollary 2.1.** `kappa_j = 0` for every `j` exactly in the strictly
separated case, where `Sigma_j < M_j`. So the strictly separated block structure
of the previous session is the `kappa = 0` slice of this one.

## 4. Multiplier size

**Theorem 3 (size bound).** The composed multiplier of Corollary 1.1 has at
most

```text
sum_{j} prod_{i <= j} (kappa_i + 1)  <=  K * prod_j (kappa_j + 1)
```

nodes, and each node stores one level index, one carry value, and one digit,
so `O(K * prod(kappa_j + 1) * L)` bits.

*Proof.* The elimination tree has one node per (level, reachable carry) pair.
At level `j` the reachable carries are bounded by `kappa_j` by Theorem 2, so
level `j` contributes at most `prod_{i<=j}(kappa_i + 1)` nodes; summing over
levels gives the first bound and the crude bound follows. Each node's stored
data is an index below `K` and two integers below `max(Sigma_j, M_j)`, whose bit
length is at most `L`. Square.

**Comparison with the prior bounds.** On a `kappa = 0` structure the size is
`O(K)`, independent of `n` and of the coefficient magnitude. The two prior
branches give `O(6^n (s+1))` and `O((s+1) 2^n)`. The measured contrast at
`n = 64` with 53 levels: the composed multiplier needs at most 53 nodes while
the multilinear normal form has `2^64 = 1.8 * 10^19` coefficients, a ratio of
`3.5 * 10^17`. So the exponent moves from the variable count to the carry
overlap.

**Honest scope of the improvement.** `prod_j (kappa_j + 1)` can itself be
exponential: for a single level with `n` units the product is 1 but the level is
one big terminal oracle, and for deeply overlapping levels it grows. The claim
is not that the bound is polynomial universally. It is that the bound is
`O(K)` exactly when the blocks separate, is computable in advance from the
instance, and is the correct parameter — which is what lets the construction
cover overlapping blocks at a cost proportional to the overlap.

## 5. Terminal oracles remove the fixed-column-type restriction

**Theorem 4 (terminal kinds).** Each of the following is a constant-time digit
oracle inside a level, so each gives a constant-time node in the chain:

1. a single unit `v`, digit set `{0, v}`;
2. a complete sequence, meaning the sorted units `c` satisfy `c_1 = 1` and
   `c_i <= 1 + sum_{i'<i} c_{i'}`, digit set `[0, sum]`;
3. a geometric capacity ladder, `c` copies of `1, r, ..., r^{k-1}` with `r > c`,
   digit set read by base-`r` digits against the capacity;
4. an enumerated block of at most `B` arbitrary units, digit set stored
   explicitly as a set with a witness mask.

*Proof.* (1) and (2) are immediate and classical. (3) `r > c` makes every digit
at most `c` a legal base-`r` digit, so the representation is the base-`r`
expansion. (4) is a table lookup. Square.

Kind 4 is what removes the fixed-column-type restriction: any block of at most
`B` arbitrary values becomes an oracle, so the admissible coefficient values are
no longer restricted to powers of a radix or to interval-generating sequences.
Measured: `[4, 7, 30, 60, 120, 240]` is decidable only with `B >= 6`, since it is
not single, not complete (7 > 1+4), and not a ladder; it is decided as one
enumerated oracle with 64 subsets. `[2, 3, 5, 7, 210, 420, 840]` likewise.

**Cost.** An enumerated oracle stores `2^B` subset sums, so `B` is a declared
constant (16 in the candidate). The construction is polynomial in `n` for each
fixed `B`, and `B` is part of the statement, not hidden.

## 6. Exact decision over overlapping blocks

**Theorem 5 (carry decision).** For a level structure with the divisibility
chain only, membership of `t` is decided exactly by the following walk, which
costs at most `prod_j (kappa_j + 1)` states in the worst case and is `O(K)` when
every `kappa_j = 0`.

```text
frontier := {0}                      # carry values entering level 1
for j = 1 .. K:
    next := {}
    for each incoming carry c in frontier:
        for each admissible digit s with s + c = d_j (mod M_j):
            add (s + c - d_j)/M_j to next
    frontier := next
answer := (frontier is nonempty)
```

*Proof.* Soundness and completeness follow from Theorem 1 plus Theorem 2: every
satisfying carry vector is generated because the digit is determined up to its
residue class, and every generated state is realised by a genuine digit. The
state count is bounded by the carry bounds. Square.

The gap-only walk of the previous session is the special case `kappa = 0`, where
each frontier has one element and the residue class has one member.

## 7. Certificates

**Theorem 6 (rejection certificate).** When the chain is unsatisfiable, the
elimination tree is a certificate: a `chain` node lists every carry in
`[0, kappa_j]` together with the digit it forces, and a `local` node asserts
that the forced digit is outside the level's digit set. Verification
recomputes each node's residue class, digit, and membership from the instance
and costs `O(size)` — no rational inversion, no monomial expansion, no orbit
enumeration, no evaluation at random points.

*Proof.* A `chain` node covers every admissible carry by construction, and each
child is checked at the next level; a `local` node is a single membership test.
So acceptance means every branch of the exact search is a genuine dead end.
Square.

The verifier checks 1,024,933 such certificates over all multisets with at most
seven elements of value at most 12, plus 47,022 over random overlapping
structures, with a maximum realised size exactly equal to the product bound and
no failure.

## 8. What this session establishes and what it does not

**Established.**

- The carry-chain factorisation of the equality ideal, with the telescoping
  proof (Theorem 1).
- The accumulating carry bound, with the explicit counterexample to the naive
  bound (Theorem 2).
- An `O(K * prod(kappa_j + 1))`-node multiplier, `O(K)` in the separated case,
  against `O(6^n)` and `O((s+1)2^n)` in the two prior branches (Theorem 3).
- A terminal-oracle family that removes the fixed-column-type restriction at a
  declared constant cost (Theorem 4).
- An exact decision procedure over overlapping levels (Theorem 5) and a
  checkable rejection certificate (Theorem 6).

**Not established.**

- No polynomial-time algorithm for unrestricted BIP. `prod(kappa_j + 1)` is not
  bounded in general, the level structure exists only for structured coefficient
  multisets, and the construction says nothing about instances with no
  divisibility chain.
- No circuit-size lower bound, and no claim that the composed multiplier is
  optimal. The comparison with `2^n` is between this construction and the
  multilinear normal form, not a separation of complexity classes.
- No claim that the normal form can be tested deterministically in polynomial
  time. Theorem 6 checks a certificate; it does not construct one without the
  carry search, whose cost is the carry product.
- No novelty claim for carry-save decomposition, Tseitin projection, or mixed
  radix digits, all of which are classical. The specific composition, the
  accumulating bound, and the size statement are what this session records.

## 9. Computational evidence

Commands, all in the session worktree:

```sh
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
python3 -B research/algebraic/experiments/verify_bip_algebra.py
python3 -B research/sessions/20261129T160902Z-compositional-block-certificates/verify_compose.py
```

- Combinatorial suite: 277 tests, `OK`, 4 skipped for missing SciPy, including
  35 new tests for this session.
- Top-level suite: 13 tests, `OK`; algebraic verifier 105,840 exhaustive cases
  and 600 random instances passed.
- Session verifier: exit 0. 1,286 terminal kinds with 28,312 membership and
  46,296 residue-class checks; 77,519 level structures and 3,178,318 carry
  decisions against enumeration; 47,022 certificates with a maximum realised
  size equal to the product bound; 72 tamper rejections; 4,959 overlapping
  families with 104,869 decisions; 99 witness reconstructions.
- Carry-ideal checks: 3,178,318 chain decisions and 1,024,933 verified
  multipliers with zero failures, and `size/bound <= 1` throughout.
- The `n = 64` separated instance: 53 levels, carry product 1, 53-node
  multiplier, dense normal form `2^64`.

Defects found in my own work, recorded because each was caught only by the
checks:

- The carry bound ignored accumulation, giving `kappa_2 = 3` where the correct
  value is `5`; this produced false infeasibility on `sum = 20` for the family
  `(1,[1,6]) (2,[1,6]) (4,[1])`. Fixed to the recursive bound of Theorem 2.
- The level builder searched prefixes from longest to shortest, which made it
  exponential and hung the verifier; switching to shortest-first made it linear
  on structured families (400 units in 0.03 s).
- The rejection checker rejected non-divisible residuals at non-terminal levels
  although the decision legitimately emits them; the checker's case analysis
  was wrong, not the decision.
- Several test families were chosen so that every target was reachable, so the
  assertions passed vacuously; they were replaced with families having genuine
  holes.

## 10. Next steps

- Bound `prod_j (kappa_j + 1)` structurally. It is the exact cost parameter, so
  characterising the instances where it is polynomial is the concrete remaining
  question, and it is a property of the coefficient multiset rather than of `n`.
- Compose with the bounded-distinct-value count of the earlier session: a level
  whose units have few distinct values has a polynomial local multiplier even
  when `Sigma_j` is large, which would decouple the carry product from the block
  size.
- Replace the greedy level search with an exact search for the structure
  minimising `prod(kappa_j + 1)`; the objective is computable in polynomial time
  from a candidate structure, so the question is whether the search is.
