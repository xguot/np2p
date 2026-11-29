# Session log

- 2026-11-29T13:33:05+00:00: session created from `a32dbe6f526516788cb679e27486002c63bd799b` on `research/20261129-0125-overnight`.
- Next: read the shared result, barrier, and open-problem registers; record the initial hypothesis and falsification test.


- 2026-11-29: Started a new manual research line on affine-coset dual certificates. Proved `conv({u in Z^n : a^T u=t}) = {x in R^n : a^T x=t}` when `gcd(a)|t`; exact counterexample `(1,3), t=2` refutes strict convex separation as an infeasibility proof.
- 2026-11-29: Follow-up algebraic attempt: the inverse Nullstellensatz multiplier exists for any Boolean no-root instance. Derived an exact integral formula showing all `2^n` multilinear coefficients are nonzero for `f=sum_i a_i x_i-1` with each `a_i>=2`. This refutes polynomial-size expanded monomial certificates on `(2,3,2,...,2)`, but does not address circuit compression.
- Verification: `verify_coset_dual_collapse.py` passed; trusted evaluator/reference reports `(1,3),t=2` infeasible; exact simplex reports the LP relaxation feasible. Regression commands passed: combinatorial 202 tests (4 skipped), top-level 6 tests, and the algebraic checker.
- No candidate implementation was added; evaluator, verifier, reference solver, and candidate registry are unchanged. Next: state and test a circuit certificate model with a deterministic verifier for the structured infinity-norm lattice.

- 2026-11-29T13:59:06+00:00: checkpoint: Proofs and adversarial checks complete: ordinary SNF/Farkas separation fails for interior one-row subset-sum; the inverse Nullstellensatz multiplier has 2^n dense monomial support on (2,3,2,...,2). Circuit compression and unrestricted BIP remain unresolved.

- 2026-11-29T13:59:14+00:00: session concluded with outcome `restricted`
