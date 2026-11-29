# Resume checkpoint

The session is complete and concluded with outcome `restricted`. Read
`report.md` first, then `notes/circuit-constructions.md` for the proofs.

State of the work:

- `research/combinatorial/code/iplp/certificates.py` holds the Boolean-quotient
  side: the Mobius-inverted inverse, the target-one closed form, the orbit
  table, exact verification by orbit representatives, and the
  elementary-symmetric circuit size.
- `research/combinatorial/code/iplp/radix.py` holds the mixed-radix capacity
  class: detection, digit decisions, the extreme walk, witness expansion, and
  the parallel-row reduction.
- `research/combinatorial/code/iplp/candidates.py` registers
  `radix_capacity_solver`.
- `research/combinatorial/tests/test_circuit_constructions.py` covers both
  modules, the separation families, the signed-direction witness, and the
  candidate through the evaluator.
- `verify_circuit_constructions.py` is the exact evidence script: 84084 unit
  criterion pairs, the closed form against Mobius inversion, orbit certificate
  acceptance and tamper rejection, 408 cube-point basis checks, 4680 CNF
  formulas for the cube-identity reduction, sampling fractions, and 1765240
  mixed-radix decisions over 11110 families.
- `experiments/circuit-constructions.json` with `experiments/runs/` is the
  reproducible evaluator record: 41 instances, 6 correct and 35 `unknown` for
  the class solver, 41 correct for the baseline, no counterexamples.

Verified commands at conclusion: the combinatorial suite (222 tests, `OK`, 4
skipped for missing SciPy), the top-level suite (13 tests, `OK`), the algebraic
verifier (105840 exhaustive cases and 600 random instances), the session
verifier (exit 0), and the evaluator run above.

Main results: cube identity testing is coNP-complete so circuit certificate
verification needs structure; the orbit certificate is an explicit
`O(sum m_j^2 + N k)`-gate circuit verified exactly in `O(N n L)` bit operations
with `N = prod(m_j + 1) >= 2^k`; the mixed-radix capacity class is decided in
`O(K)` digit operations while its reachable set has `2^K` elements and needs
exactly `2^{K-1}` progressions.

Open threads: a smaller invariant ring than the value-class symmetry; a
characterisation of certificate structures that verify in polynomial time; a
perturbed product structure `w_{i+1} = r_i w_i + s_i`; and composition of the
radix class with the separated-block family.

Do not merge this branch without an independent review of the proofs and the
candidate. Nothing here is progress on `P = NP`.
