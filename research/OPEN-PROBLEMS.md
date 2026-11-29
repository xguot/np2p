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

- Find a polynomial-size Tseitin or carry extension with a polynomial-width
  order for every BIP, or prove a lower bound against the extended class.
  The permutation-matrix cut-rank barrier applies only to the original
  variables; it does not settle an auxiliary-variable mechanism.
- Certify the projection step of such an extension deterministically in
  polynomial time, without deciding the original coNP-complete zero test.

## Proof and verification requirements

For every proposed unrestricted method establish: (1) a precise
input/output problem; (2) universal correctness; (3) deterministic
polynomial operation count; (4) polynomial bounds on all intermediate bit
lengths; (5) explicit oracle and reconstruction costs; and (6) independent
finite checks used only to find bugs, never as a substitute for proof.
