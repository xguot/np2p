# Algebraic and number-theoretic research

This branch of the `np2p` project studies exact algebraic encodings and
number-theoretic constructions for unrestricted binary integer programming
(BIP). It contains a completed Subset Sum research archive, its proofs and
negative results, small-instance verification code, and a separate audit of
the claims. It does **not** contain a deterministic polynomial-time BIP
algorithm. Exact encodings do not establish polynomial-time solvability.

## Main results and boundaries

- **Proved identities:** a vector generating product keeps one binary
  assignment coupled across all rows; bounded nonnegative slacks represent
  inequalities; mixed-radix weights encode the attainable row vectors
  without aliasing; and exact partial-sum/vector-state recurrences preserve
  completion feasibility.
- **Proved scope-limited state result:** distinct live prefix sums must be
  distinguished by a state policy that is uniform over all suffixes for a
  fixed target. This is not a lower bound for an algorithm that adapts to one
  fixed suffix and target.
- **Disproved relaxations:** independent carry counts, small-modulus
  acceptance, separate row witnesses, and small cyclic DFT/CRT filters all
  have explicit counterexamples. Finite-field counts can also cancel modulo
  the field characteristic.
- **Conditional construction:** under GRH for Dirichlet L-functions, a
  quadratic nonresidue scan constructs an irreducible quadratic over a given
  odd prime field in deterministic polynomial bit time. This construction
  does not yield a BIP solver. The arbitrary-degree Adleman–Lenstra result is
  not shown here to follow from that GRH scope.
- **Unresolved objective:** exact coefficient extraction and exact state
  management still have exponential worst-case size in the binary input
  length. No deterministic, randomized, or conditional polynomial-time
  algorithm for unrestricted BIP is claimed.

- **Proved summary barriers:** fixed finite-modulus residue views and
  bounded-degree exact symmetric-moment views cannot decide Subset Sum in
  their stated models. The Thue–Morse family yields a degree-`k` collision
  with `2^k` items; explicit ideal pairs reach degree `n-1` for `n=2,...,6`,
  while cited PTE constructions extend the barrier through sizes 2–10 and
  size 12. Equal-bit-length residue/moment collisions, proof scope, and
  failed compositions are audited in
  [the barrier investigation](investigations/moment-and-residue-barriers.md).

The [claim audit](AUDIT.md) separates proofs, conditional claims, experiments,
and unresolved questions. The [migration manifest](MIGRATION.md) records the
source archive, file mapping, and preserved Git history. The post-migration
[affine-lattice investigation](investigations/coset-gap.md) proves both an
exact cube-center gap and a homogeneous `1` versus `>=2` SVP-infinity
embedding. These are reductions to algorithmic targets, not BIP algorithms;
the determinant parameter in a known FPT lattice result can be exponential
in the binary input length.

## Layout

- `notes/`: the original theory, number-theory reopening, BIP transfer, and
  attack brief.
- `experiments/`: the imported carry-DAG, exact algebra, lattice/CVP,
  generating-function, local-search, state-separation, and regression
  scripts. They are research checks, not a trusted evaluator.
- `investigations/`: new mathematical directions and their exact limits.
- `investigations/moment-and-residue-barriers.md`: audited Subset Sum
  indistinguishability proofs and corrections to the autonomous session.
- `investigations/adaptive-moduli-barrier.md`: proof that choosing moduli
  adaptively from residue answers gives no extra power, with the size
  accounting that keeps the adversary polynomial.
- `investigations/coset-dual-collapse.md`: refutation of the Smith-normal-form
  plus Farkas separator route, and an exponential expanded-monomial lower bound
  for the inverse Nullstellensatz certificate on a linear-size family.
- `investigations/certificate-limits.md`: what compact infeasibility
  certificates can and cannot buy, and why the inverse-Nullstellensatz
  candidate is circular rather than merely large.
- `investigations/completeness-radius.md`: an exact subset-sum reduction giving
  a polynomial-time algorithm on a natural class, with a proved NP-hard
  residual.
- `investigations/residue-invisibility.md`: proof that for every modulus the
  residual's hard image has a degenerate residue profile, so no modular or
  adaptive-modulus mechanism can decide it; and that the reflection symmetry
  adds no tractable region.
- `experiments/verify_moment_and_residue_barriers.py`: deterministic exact
  arithmetic checks for the witnesses and construction identities.
- `provenance/`: archive ignore rules and a Git bundle containing the
  original two-commit history.
- `AUDIT.md`, `MIGRATION.md`, and `VERIFICATION.md`: claim classifications,
  import inventory, and current check results.

## Running the algebra verifier

From the repository root:

```sh
python3 -B research/algebraic/experiments/verify_bip_algebra.py
```

It compares brute force, vector coefficients, mixed-radix coefficients, and
finite-field indicators on small inputs. Its finite checks support the
implementations; the written proofs establish the identities. No BIP
evaluation framework was present in the `np2p` checkout at migration time,
so this verifier remains isolated under research and does not alter a trusted
evaluator.
