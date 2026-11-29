# Session log

- 2026-11-29T15:22:32+00:00: session created from `33c7e2933bf9daedfeb94b2e74de0f6fa1948cad` on `research/session/20261129T141710Z-compact-bip-circuit-certificates-v2`.
- Read the protocol, result/barrier/open-problem registers, candidate index, algebraic audit, and the committed fixed-column-type certificate note before choosing a new symbolic direction. Reviewed the active arithmetic-progression session and the newly opened circuit-construction session; their stated scopes are recorded in final provenance.

- Initial candidate: a gatewise Frobenius compiler might turn compact pointwise inverse circuits into full Boolean-ideal certificates. Falsification test: derive the compiler exactly, then test whether its universal identity C^p-C can be cancelled by C to certify C^(p-1)=1. The ring F_p[x]/(x^2-x) with C=x is the adversarial boundary: C^p-C=0 but C^(p-1)-1=x-1 is nonzero.
- Second candidate: encode arbitrary integer residuals as coefficientwise binary digit sums without carries, then use a bounded polynomial range. Smallest falsification instance is 1+1=2: digitwise counts disagree because the carry crosses the target bit. A corrected adder encoding may be compact as a circuit but must not be mistaken for an unsatisfiability proof.

- Updated provenance after reading the completed arithmetic-progression report and the current symmetry-orbit/mixed-radix note in the concurrently active circuit-constructions branch. They address separate representation classes; this session focuses on the Frobenius proof compiler and the missing indicator-equals-one identity.

- Separation check: on NO instances H-1 is in the Boolean ideal by the exact kernel-of-evaluation theorem. This is algebraic certificate existence, distinct from a polynomial-size arithmetic-circuit bound, deterministic construction, deterministic verification, or a BIP decision algorithm. A dense expansion/reduction fallback has a coarse 2^{O(N(s+log(N+2)))} field-operation upper bound for an s-gate circuit in N variables; no polynomial bound is obtained.
- Exact compiler checker: 12 formal identities passed over F_2, F_3, and F_5; digit-carry and zero-divisor counterexamples reproduced.
- Regression checks: combinatorial suite 202 passed and 4 skipped (SciPy unavailable); top-level suite 14 passed; algebraic verifier passed 105,840 exhaustive tiny signed cases plus 300 randomized equality and 300 randomized inequality cases. These are implementation checks only, not universal proofs.
- No candidate code was registered and no trusted evaluator, verifier, reference solver, or verdict criteria were modified.

- 2026-11-29T16:00:00+00:00: checkpoint: Frobenius compiler proved and exactly checked; NO-instance H-1 ideal membership established algebraically with explicit dense exponential bound; polynomial-size construction/verifier and unrestricted BIP decision remain unresolved.

- 2026-11-29T16:00:18+00:00: checkpoint: Frobenius compiler proved and exactly checked; NO-instance H-1 ideal membership established algebraically with explicit dense exponential bound; polynomial-size construction/verifier and unrestricted BIP decision remain unresolved.

- 2026-11-29T16:00:36+00:00: session concluded with outcome `restricted`
