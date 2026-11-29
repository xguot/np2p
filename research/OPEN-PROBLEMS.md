# Open problems and roadmap

The primary objective is an exact deterministic polynomial-time algorithm
for unrestricted binary integer programming, equivalently proving P = NP.
Every restricted result is a tool only if its hypotheses can be removed or
its algorithm generalized with a polynomial worst-case bit bound.

## Primary problem: unrestricted BIP

Solve
    min {c^T x : A x <= b, x in {0,1}^n}
with a deterministic algorithm that is universally correct and uses a
number of bit operations polynomial in the complete binary input length.
The algorithm must handle the rank-one two-row SUBSET-SUM encoding with
arbitrary binary coefficients. Account for every oracle, iteration,
intermediate bit length, and witness reconstruction step.

## Geometric and combinatorial directions

- Find a constructive algorithm or complexity obstruction for general
  fixed-Delta Triangle Vertex Deletion. C8d, C8g, and C8i are refuted;
  C8h is open unconditionally and incompatible with UGC under the
  assumptions stated in geometric note 13.
- Derive a decomposition depending only on Delta, or refute one, for
  arbitrary numbers of core triangles. The known 3^q branching, Kober
  fixed-(D,q) reduction, private-triple-plus-pair solver, ring DP, matching
  reduction, and supplied bounded-interface algorithms retain extra
  hypotheses.
- Resolve C8e and C8f as defined in the geometric and combinatorial audits.
  Do not infer bounded transversal, treewidth, or LP exactness from Delta.
- For CG methods, seek an alternative computational representation or
  inference system with polynomial construction and query bit complexity.
  Pudlak rules out polynomial sequential CG proof length on its hard family;
  first-closure optimization is NP-hard. Any proposal must state clearly
  which barrier it avoids and why.

## Algebraic direction

Find a compressed exact representation for subset sums or general BIP with
polynomial representation size, evaluation, bit length, and decision cost.
The current generating-function and lattice identities are valuable, but
known modular aliasing and exponential state-space failures must be
addressed.

Fixed finite-modulus fingerprints and degree-`k` exact symmetric-moment
views are excluded by indistinguishable Subset Sum pairs. The moment view is
proved incomplete for `k <= floor(log2 n)` at every item count `n`. Ideal PTE
solutions are known for sizes `n <= 10` and `n = 12`, which gives the maximal
`n-1` barrier at those sizes; padding the size-12 pair gives a degree-11
barrier for every `n>=12`. Thus the missing frontier is `n=11, k=10` and, for
`n>=13`, `max(11,floor(log2 n)) < k < n`. Both are open: no ideal solution is
known at those sizes and no nonexistence proof exists, and the bounded
repository searches are not used as evidence. Do not extend the session's
bounded search through `[0,40]` to an unbounded claim. See the
[audited barrier note](algebraic/investigations/moment-and-residue-barriers.md).

One tempting direction is refuted, not merely unattempted. Exact extraction
of `[z^t] product_i (1+z^(a_i))` is exactly the number of subsets summing to
`t`, so deciding whether it is nonzero is Subset Sum itself: an extraction
routine with a polynomial worst-case bit bound would already prove `P = NP`.
Do not adopt that as an easier subproblem. Further progress needs a genuinely
different encoding, and no candidate is registered.

## Proof and verification requirements

For every proposed unrestricted method establish: (1) a precise
input/output problem; (2) universal correctness; (3) deterministic
polynomial operation count; (4) polynomial bounds on all intermediate bit
lengths; (5) explicit oracle and reconstruction costs; and (6) independent
finite checks used only to find bugs, never as a substitute for proof.
