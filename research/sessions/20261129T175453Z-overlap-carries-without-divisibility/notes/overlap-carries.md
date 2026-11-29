# Overlap carries: the carry chain without a divisibility hypothesis

Session `20261129T175453Z-overlap-carries-without-divisibility`. Claims use
`research/PROTOCOL.md` labels. No `P = NP` claim is made.

## 1. What divisibility was doing

The carry chain of session `20261129T160902Z` needs weights
`1 = w_1 | w_2 | ... | w_K` so that a target has unique mixed-radix digits. The
divisibility hypothesis enters in exactly one place: it makes the digit at each
level unique, so the search has one branch per level. It is not used in the
equivalence proof, which telescopes over any weights whose carry terms cancel.

This session removes the hypothesis and pays for it with a measurable branching
factor.

## 2. The overlap recursion

**Setup.** Sort the positive coefficients ascending and cut them into
consecutive blocks `B_1, ..., B_K` with `max B_j < min B_{j+1}`. Write `R_j` for
the subset sums of `B_j`, `cap_j = sum B_j`, and `M_j = cap_1 + ... + cap_j`. No
divisibility is required anywhere.

**Theorem 1 (value-ordered decomposition is exact).** `t` is a subset sum of the
multiset if and only if there are `s_j in R_j` with `sum_j s_j = t`.

*Proof.* The blocks partition the multiset, and the subset sums of a partition
are the Minkowski sum of the parts' subset sums. Square.

**Theorem 2 (overlap recursion).** For residual `r` and top block index `j`:

```text
step(0, r) = [r in R_0]
step(j, r) = OR over s in R_j with 0 <= r - s <= M_{j-1} of step(j-1, r - s)
```

Then `step(K-1, t)` equals reachability, and every failing branch yields a
finite certificate listing at each node the window of admissible `s` values.

*Proof.* Induction on `j`. The lower blocks contribute at most `M_{j-1}`, so a
decomposition of `r` needs `r - s in [0, M_{j-1}]`, and any such `s` with a
feasible residual gives one. The certificate is the negation of the
disjunction, finite because each `R_j` is finite. Square.

**Theorem 3 (branching bound).** Put `omega_0 = 1` and `omega_j` for `j >= 1` as
the maximum over `r` of `|{s in R_j : 0 <= r - s <= M_{j-1}}|`. The certificate
has at most `(K+1) * prod_j omega_j` nodes, and the decision costs that many
window scans. Since a window has width `M_{j-1}`,
`omega_j <= min(|R_j|, M_{j-1} + 1)`.

*Proof.* Every node is a distinct prefix of block choices, at most one per level
per prefix, and each level branches at most `omega_j` ways. Square.

## 3. A sufficient condition that needs no divisibility

**Theorem 4 (gap condition).** Let `delta_j` be the smallest positive difference
between two distinct elements of `R_j`. If `M_{j-1} < delta_j` for every
`j >= 1`, then `omega_j <= 2`, so the decision and its certificate are `O(K)`.

*Proof.* A window of width `M_{j-1} < delta_j` holds at most one element of
`R_j` strictly between its endpoints, because two would differ by less than
`delta_j`; together with the possible endpoint `r` that is at most two values.
Square.

The condition is purely additive. For singleton blocks it reads
`a_j > sum of the earlier values`, which is exactly the classical
superincreasing condition, so Theorem 4 is the block-level generalisation of
that class.

**Corollary 4.1 (strict extension).** The gap condition holds on families with no
divisibility chain. For distinct primes every remainder gcd is one, so no prefix
sum can be exceeded by a common divisor and `build_levels` returns `None`; the
overlap recursion still decides the instance exactly. The verifier checks three
such families with five and six elements.

Measured: `3, 5, 1000, 1000000` has `M_0 = 0 < 3`, `M_1 = 3 < 5`,
`M_2 = 8 < 1000`, `M_3 = 1008 < 1000000`, so its certificate is exactly `K = 4`
nodes. `2, 2, 3, 3, 50` fails at one level (`M = 4 >= delta = 3`) and is still
decided exactly, with a larger certificate.

## 4. Shared subcircuits across carry states

**Theorem 5 (node sharing).** Two subproblems of the recursion share a node
exactly when they have the same `(j, r)`. Memoising on that key gives a DAG with
at most `K * (M_{K-1} + 1)` distinct nodes, whatever the number of block-choice
prefixes.

*Proof.* The recursion's value depends only on `(j, r)`, and `r` lies in
`[0, M_{K-1}]` once it is inside the coverage window, so there are at most that
many keys per level. Square.

The composition therefore enumerates distinct `(level, residual)` pairs, which
is the same object the carry chain calls a carry state, and reuses them across
all prefixes. That is the shared subcircuit, realised as a DAG rather than a
tree.

## 5. Bit complexity

- **Decision:** `O(prod_j omega_j * b)` window scans with `b` the block size, so
  `O(prod_j omega_j * b * M(L))` bit operations with `M` the multiplication cost
  and `L` the input bit length. `O(K)` scans under the gap condition.
- **Certificate:** `(K+1) * prod_j omega_j` nodes, each storing two integers
  below the input bounds, so `O(K * prod_j omega_j * L)` bits.
- **Shared DAG:** `O(K * M_{K-1})` nodes in the worst case, `O(K)` under the gap
  condition.
- **Block construction:** one sort plus one subset-sum enumeration per block,
  `O(n log n + 2^b b)`, polynomial for each fixed block size `b`.

## 6. Established and not established

**Established.** The value-ordered decomposition and the overlap recursion are
exact with no divisibility hypothesis (Theorems 1, 2). The branching bound and
the divisibility-free gap condition give `O(K)` decisions on superincreasing
block families, including ones with no carry chain (Theorems 3, 4,
Corollary 4.1). Memoisation on `(level, residual)` shares subcircuits across all
carry prefixes (Theorem 5).

**Not established.** No polynomial-time algorithm for unrestricted BIP: the
branching product is unbounded in general and the gap condition is a genuine
restriction. No claim that the DAG is smaller than the tree for every family;
the `K * M_{K-1}` bound is pseudo-polynomial. No lower bound.

## 7. Evidence

`verify_overlap.py` exits zero and reports 116,272 value-separated families,
5,170,568 decisions, 1,713,516 verified certificates, 0 failures, and a largest
certificate of 45 nodes; three no-chain families and three gap families are
checked explicitly. The combinatorial, top-level, and algebraic suites pass.

Defects found in my own work, recorded because each was caught only by the
checks: witness reconstruction returned a wrong-length vector when a block
contributed zero; the certificate-size bound was first stated as `K + prod`
where the correct value is `(K+1) * prod`, because a branch node can have a
single child; and two test families were fully reachable so their assertions
were vacuous until replaced.
