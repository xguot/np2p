# Final report: affine-coset dual and inverse-certificate attempts

Session `20261129T133305Z-dual-certificate-frontier` began from base commit `a32dbe6f526516788cb679e27486002c63bd799b` after reviewing the research protocol and registers, all three direction audits, the existing algebraic coset-gap notes, and the only prior session branch (`20261129T060748Z-p-np-overnight`). That earlier session studied residue fingerprints and symmetric moments; this session instead tested convex duality and Boolean-ideal certificates for the affine-coset reduction.

## Result classification

- **Refuted candidate:** Smith normal form plus a Farkas separator between an unrestricted integer affine coset and the binary cube does not decide BIP. On interior one-row subset-sum instances, the integer coset is nonempty and its convex hull is the full real hyperplane, which intersects the cube even when no binary solution exists.
- **Proved scoped certificate bound:** the inverse Nullstellensatz multiplier for `f(x)=sum_i a_i x_i-1`, with every `a_i>=2`, has a unique multilinear representative with exactly `2^n` nonzero monomials. This gives an exponential lower bound for explicit expanded monomial-list certificates of the form `1=f h+sum_i q_i(x)(x_i^2-x_i)` on the linear-size gcd-one family `(2,3,2,...,2)`.
- **Unresolved:** no lower bound is established for arithmetic-circuit certificates, circuit verification, other proof systems, or unrestricted algorithms. No P=NP claim is made. The coset infinity-norm reduction remains a reduction, not an algorithm.

## Attempt 1: compose Smith form with convex separation

For positive `a`, let `g=gcd(a)`, `S=sum(a)`, and `g|t`. Smith normal form gives an integer solution to `a^T u=t`. The integer kernel has rank `n-1` and spans the real nullspace, so the convex hull of the affine lattice coset is the full hyperplane `H_t={x:a^T x=t}`. The lattice-basis/floor-ceiling argument is in `algebraic/investigations/coset-dual-collapse.md`.

When `0<t<S`, the fractional point `x=(t/S)1` lies in `H_t∩[0,1]^n`. Hence Farkas' lemma cannot supply an infeasibility certificate for the LP relaxation, and no strict separator exists between the unrestricted integer coset and the cube. The smallest example by maximum coefficient among positive two-item weights is `a=(1,3), t=2`: binary sums are `{0,1,3,4}`, the unrestricted integer point `(2,0)` solves the equality, and `(1/2,1/2)` solves its cube relaxation.

The infinite family `(1,3,2^k), t=2`, `k>=3`, keeps the same failure while the binary encoding grows. More generally, the theorem applies to every gcd-compatible interior target, including no-instances.

Scope: this rules out only certificates that separate the integer affine coset from the cube, or that use inequalities valid on the whole affine coset. It does not rule out cuts or certificates that combine the cube-vertex restriction and lattice structure nonlinearly.

## Attempt 2: inverse Nullstellensatz certificate

Let `f(x)=sum_i a_i x_i-1`, with each `a_i>=2`. Then `f` never vanishes on `{0,1}^n`. In the Boolean quotient algebra, `f` is a unit, so there is a unique multilinear `h` whose value at every Boolean point is `1/f(x)`. The polynomial `fh-1` vanishes on the cube, hence belongs to `<x_i^2-x_i>`, giving a Nullstellensatz identity. The existence proof is exact and does not assume an efficient method for finding the identity.

For `S subseteq [n]`, Möbius inversion gives the squarefree coefficient

```text
c_S = sum_{T subseteq S} (-1)^(|S|-|T|) /
      (sum_{i in T} a_i - 1).
```

If `k=|S|`, expand `product_{i in S}(u^(a_i)-1)` and integrate its nonempty terms to obtain

```text
c_S = (-1)^(k+1) *
      [1 + integral_0^1 (1-product_{i in S}(1-u^(a_i))) / u^2 du].
```

For nonempty `S`, the integrand is nonnegative and integrable because each `a_i>=2`; the empty-set coefficient is `-1`. Thus all `2^n` squarefree coefficients are nonzero. Any explicit sparse polynomial representing `h` has at least `2^n` monomials, since reduction modulo `x_i^2-x_i` maps each monomial to one squarefree monomial and cannot create new support positions.

Take `a=(2,3,2,...,2), t=1`. The input length is `O(n)`, `gcd(a)=1`, `(-1,1,0,...,0)` solves the unrestricted integer equation, and no binary assignment solves it. Its LP relaxation has the exact interior witness `x_i=1/sum(a)`. This single family witnesses both the convex-separation failure and the dense-multiplier lower bound.

Scope: the lower bound counts expanded monomials. It is **not** an arithmetic-circuit lower bound; the family has symmetry that may permit compact circuit descriptions. A circuit route still needs a polynomial-time deterministic method to construct a checkable ideal-identity proof. The result does not rule out CG, split, modular, or other certificates.

## Adversarial verification

The session verifier is `verify_coset_dual_collapse.py`. It uses exact Python integers and `Fraction` arithmetic.

- Exhaustive scan: positive nondecreasing weight vectors of lengths 2–5, entries at most 12, gcd one; 5,595 vectors and 77,058 interior no-instances checked. For each no-instance, it verifies a Bezout integer solution and the exact fractional LP witness.
- Infinite-family checks: 126 values of `k` from 3 through 128 for `(1,3,2^k), t=2`.
- Dense inverse checks: sizes 2 through 16 for `(2,3,2,...,2)`. Exact Möbius inversion found all `2^n` coefficients nonzero with the sign predicted by the proof.
- Trusted framework check: `brute_force` through the candidate-independent evaluator returned `correct` with exact reference status `infeasible` for `(1,3), t=2`. The exact simplex returned `optimal` for the LP relaxation with rational witness `(0,2/3)`; the hand-written witness `(1/2,1/2)` also verifies exactly.
- Regressions: combinatorial suite passed 202 tests (4 skipped because SciPy is unavailable); top-level suite passed 6 tests; `verify_bip_algebra.py` passed 105,840 exhaustive tiny signed instances plus 600 random checks. The new session verifier passed.

These finite checks validate the scripts and examples only. The convex-hull and Möbius/integral arguments establish the universal mathematical claims.

## Complexity and implementation boundary

Computing `gcd(a)`, a Bezout vector, and the fractional witness uses polynomially many bit operations in the input length; each coefficient and the denominator `sum(a)` has polynomial bit length. This is only a diagnostic for the failed certificate model, not a BIP decision algorithm.

The dense inverse multiplier already needs `2^n` monomial entries on the stated family, so it cannot be a polynomial-size certificate in that representation. No complexity claim is made for circuit encodings. `evaluator.py`, `verifier.py`, `solvers.py`, and the candidate registry were not modified.

## Next falsifiable step

For the structured infinity-norm lattice from `coset-gap.md`, test a precisely specified circuit or dual-certificate model that combines Boolean constraints with the lattice equations. It must include (i) a polynomial-size construction, (ii) a deterministic polynomial-time verifier for the identity or inequality certificate, and (iii) exact witness recovery. The current result says ordinary affine-lattice separation and dense inverse multipliers do not meet those requirements; it says nothing about a better circuit proof system.
