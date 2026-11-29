# Session log

- 2026-11-29T16:04:47+00:00: session created from `d6a6ad40086fc6d675483282425c338c1f344279` on `research/20261129-0125-overnight`.
- Read the protocol and shared result, barrier, open-problem, candidate, and algebraic-audit records. Reviewed the prior Frobenius session report and the still-active ring-correction/block-circuit branch before selecting the narrower construction question; no other branch is being edited.

- Candidate 1: compose local F2 gate equations and output idempotence into a no-instance ideal proof without normalizing the output circuit. Falsification boundary: the one-input function T(x)=x is idempotent in F2[x]/(x^2+x) but is not zero, so local Booleanity cannot by itself provide a constant-zero proof.
- Candidate 2: symbolically divide an arithmetic circuit by one Boolean generator at a time, carrying quotient and remainder circuits. This gives a constructive exact decomposition without dense coefficient arrays. The open check is whether iterating over all variables has polynomial rather than exponential worst-case circuit growth; derive gate recurrences and an explicit cost bound before making any algorithmic claim.
- Candidate 3: use a small number of Boolean-cube samples or linear fingerprints to detect a nonzero predicate. Adversarial instance: a BIP system with a unique feasible assignment, whose feasibility predicate is a point indicator of support 1 among 2^n inputs.

- Prior-branch distinction: the previous Frobenius compiler proves C^2-C in the Boolean ideal, and the ring-correction note distinguishes cube-zero from formal PIT and gives restricted block walks. This session tests circuit-level ideal elimination and its deterministic decision cost; it does not claim a new proof of certificate existence or alter those session branches.

- Proved a one-coordinate division compiler over F_2. Each circuit gate carries a quotient and an affine remainder in the selected variable; multiplication uses x^2=x+(x^2+x). The local trace is O(s) gates and deterministically checkable.
- Iterating those divisions yields T=sum_i Q_i(x_i^2+x_i)+R with R the unique multilinear representative. R is zero exactly when the original predicate vanishes on the cube. The explicit recurrence has s_(i+1)<=6s_i+2 and total certificate/trace size O(6^n(s+1)); the algorithm is constructive but exponential in n.
- Compositional gate-variable equations have O(s^2)-gate semantic-difference proofs. Eliminating gate variables leaves T in the input Boolean ideal, so this local composition does not decide unsatisfiability.
- Refuted local-idempotence as a zero certificate with T=x, and refuted cube-query sampling as a polynomial worst-case decision method using singleton-feasible BIP instances. The latter is strictly a black-box query lower bound.
- Initial exact checker run exposed a short-vector-padding bug in the test harness for parent gate multipliers; padding was fixed, and the exact gate-composition identity then passed. The quotient checker passes 7 small circuits, formal polynomial identities, multilinearity of the remainder, and truth-table agreement.
- Full project checks: combinatorial suite 202 passed, 4 SciPy-dependent tests skipped; top-level suite 13 passed; algebraic verifier passed 105,840 exhaustive tiny signed cases plus 300 randomized equality and 300 randomized inequality cases. These checks are implementation evidence only.
- Provenance update: the ring-correction/block-circuit session concluded restricted during this investigation. Two other separate sessions, 20261129T160902Z-compositional-block-certificates and 20261129T162015Z-symbolic-ideal-multipliers, were active at final review; their objectives/status were reviewed read-only, but their work-in-progress claims were not incorporated or merged.

- 2026-11-29T16:37:17+00:00: checkpoint: Proved an O(s)-gate one-variable Boolean-ideal division with local trace; iterating yields exact multipliers plus multilinear residual in O(6^n(s+1)) gates. Gate-variable elimination leaves the coNP-complete residual. Refuted idempotence and cube-sampling shortcuts. All required suites pass; unrestricted polynomial construction/decision remain unresolved.

- 2026-11-29T16:39:14+00:00: checkpoint: Corrected session provenance wording after finish validator rejected a marker substring; research artifacts and full validation suites are complete. Finalizing the dedicated branch without merging it.

- 2026-11-29T16:39:25+00:00: session concluded with outcome `restricted`
