# Unified research baseline audit

Date: 2026-11-29
Base: `main` at `f70b77d` (`Close the modular route to the residual`)
Integration branch: `research/integration-20261129-unified-baseline`

## Integration result

This baseline was assembled in a dedicated worktree from `main`. Research
branches were audited by their session records and final reports; they were not
merged wholesale. The committed baseline retains each session's report,
checkpoint, verifier, experiment configuration, and recorded run output under
`research/sessions/<id>/`. The 21 session directories were imported from their
branch tips (181 files total). Original branch refs were left intact.

The user-designated Gemini Boolean-ideal framework at `5c29e11` was selected
for code integration. Its candidate-side implementation and tests were copied
and independently reviewed. The audit found and fixed two implementation
issues: the local-lemma trace verifier now checks exact premise arity, and the
Farkas compiler rejects negative or malformed multiplier vectors. The trusted
evaluator, verifier, and reference solver were not changed.

Other overlapping code proposals remain available on their original branch
refs. Their validated mathematical conclusions are summarized in the
authoritative registers and linked below. Implementations with certificate
verification defects were not promoted as candidates.

## Review findings

### Accepted mathematical results

- The Boolean quotient characterization, exact one-variable division,
  simultaneous interpolation, and gate-variable simulation are proved for
  their stated circuit models. Their explicit general normalizers have
  exponential output bounds.
- `CUBE-ZERO` is coNP-complete. A compact input circuit or a compact quotient
  representation does not make zero-testing easy.
- The `5c29e11` local trace rules give exact, deterministic checking in time
  polynomial in their own trace length after the premise-arity fix. The
  reviewed compilers cover LP-infeasible instances with an exact Farkas
  vector, bounded-treewidth instances, guarded explicit modular equalities,
  and one-sided low-arity carry refutations. No unrestricted completeness or
  polynomial worst-case bound is established.
- A bit-sliced transfer matrix gives a polynomial-size circuit for one-row
  binary Subset Sum feasibility while preserving shared item variables across
  all coefficient bits. Its zero test is coNP-complete; it is a representation,
  not a solver.
- The block-overlap recursion is exact for its stated partition and branching
  conditions. The constant-branching proof is sharpened: if lower-block
  coverage is smaller than the next block's minimum positive gap, a window
  contains at most one reachable block value, so a full such chain takes
  `O(K)` steps.
- Exact subset-sum methods based on arithmetic progressions, mixed-radix
  capacity, complete blocks, and bounded block states are restricted
  algorithms. Their parameter dependence is part of each claim.

### Corrections and excluded claims

- The `5c29e11` report's complexity consequence from mere per-instance
  polynomial-size normalizers was too broad. This baseline uses only the
  uniform, polynomial-time constructible version, with polynomial-bit
  constants, when deriving randomized or `#P` consequences.
- Gatewise idempotence does not certify a zero function; `C=x_1` is a direct
  counterexample. `1/(a^T x-t)` with a division gate is not a division-free
  polynomial ideal certificate because nonvanishing of the denominator on the
  cube is the decision problem.
- The prime-denominator lower bound applies only to division-free
  `Q`-circuits with rational constants charged by bit length and to the stated
  family. It is not a lower bound on `F_2` traces or arbitrary proof systems.
- Vanishing base-8 carries on Boolean assignments do not alone transfer a
  Polynomial Calculus degree lower bound to the integrated trace system. An
  explicit degree-preserving reduction is missing, so that lower-bound claim
  is not included in the registers.
- The tiny-prime carry routine is incomplete and returns `unknown` when its
  linear and bounded-support deductions stall.
- The archived `overlap.py` verifier accepts a noninitial `local` rejection
  leaf without checking the remaining blocks; `witness()` does not enforce its
  declared budget. These defects block code promotion but do not invalidate
  the partition/Minkowski-sum proof. Earlier carry bounds also omitted the
  incoming carry; use the recurrence including the previous carry.
- Claims about compact rational inverses, arithmetic-circuit existence,
  verifier complexity, and decision power are kept separate. A short circuit
  description is not a proof that a polynomial circuit can be constructed or
  deterministically checked.

## Branch inventory

The session outcome column records the original branch's self-reported
conclusion; current mathematical status is determined by this audit and the
research registers.

| Session | Original outcome | Main contribution |
|---|---|---|
| `20261129T060748Z-p-np-overnight` | unresolved | Moment and finite-residue indistinguishability barriers; corrections preserved |
| `20261129T133305Z-dual-certificate-frontier` | restricted | Affine-coset dual collapse and certificate limits |
| `20261129T134900Z-bounded-delta-cannot-capture-np-hardness` | proved | Fixed-Delta tractability does not transfer to NP-hard BIP formulations |
| `20261129T135512Z-adaptive-moduli-do-not-rescue-residue-views` | proved | Adaptive residue-only view barrier with stated scope |
| `20261129T140645Z-compact-bip-circuit-certificates` | proved | Completeness-radius reduction and its hard residual |
| `20261129T141710Z-compact-bip-circuit-certificates-v2` | restricted | Orbit certificate construction and its verification boundary |
| `20261129T142554Z-residue-views-cannot-see-the-residual` | proved | Residue invisibility on the residual Subset Sum family |
| `20261129T144243Z-summary-compression-floor` | refuted | Residue-class summary compression counterexample; code retained in session history |
| `20261129T151216Z-arithmetic-progression-representations` | restricted | Exact AP representations for named families |
| `20261129T152232Z-symbolic-bip-circuits-beyond-types` | restricted | Symbolic Frobenius and circuit-certificate limits |
| `20261129T152900Z-circuit-constructions-and-verification` | restricted | Orbit and mixed-radix constructions; sampling verification refuted |
| `20261129T155455Z-ring-correction-and-block-circuits` | restricted | Correct coefficient-ring scope and hierarchical block walks |
| `20261129T160446Z-constructive-f2-ideal-multipliers` | restricted | One-variable Boolean-ideal division and exponential iteration |
| `20261129T160902Z-compositional-block-certificates` | restricted | Divisibility-chain carries and compositional block certificates |
| `20261129T162015Z-symbolic-ideal-multipliers` | active/incomplete | Session was started but contains no completed report |
| `20261129T163911Z-boolean-ideal-multipliers` | restricted | Reviewed Boolean-ideal compiler, candidate, and exact local traces |
| `20261129T164431Z-simultaneous-boolean-elimination` | restricted | Simultaneous `O((s+1)2^n)` normalizer and coNP zero-test boundary |
| `20261129T171913Z-target-specific-auxiliary-certificates` | restricted | Gate-auxiliary simulation and conditional supplied-state certificates |
| `20261129T174939Z-direct-coefficient-ideal-certificates` | restricted | Polynomial-size coefficient-bit predicate circuit and exponential direct graph |
| `20261129T175453Z-overlap-carries-without-divisibility` | restricted | Exact overlap recursion; implementation issues recorded above |
| `20261129T184644Z-unified-baseline-review` | active/incomplete | Integration objective and checkpoint preserved |

The `research/codex` branch is an ancestor of `main`; the local `switch` ref
points to the same tip as `research/codex`. The separate
`research/20261129-0125-overnight` tooling branch contains transport-retry
work; the current `main` already has a retry implementation and subsequent
tests, so that branch was not copied over the newer baseline. The entire branch
remains available for comparison.

## Test and implementation record

The selected Boolean-ideal implementation lives in
`research/combinatorial/code/iplp/ideal_circuits.py`,
`ideal_solvers.py`, and `candidates.py`, with regression coverage in
`research/combinatorial/tests/test_boolean_ideal_multipliers.py`. Integration
added two verifier-guard tests. Verification on the integration branch:

```text
PYTHONPATH=research/combinatorial/code python3 -m unittest discover -s research/combinatorial/tests -v
Ran 212 tests in 196.493s — OK (skipped=4; SciPy-dependent)

python3 -m unittest discover -s tests -v
Ran 15 tests in 2.695s — OK

python3 -B research/algebraic/experiments/verify_bip_algebra.py
105,840 exhaustive tiny signed BIP cases and 300 random equality plus
300 random inequality cases passed the checker comparisons.
```

These finite checks establish implementation behavior only, not the universal
mathematical claims.

## Coherent research direction

Start with the one-row coefficient-bit transfer circuit. Preserve each item
variable across every bit position, then seek a deterministic local-trace
compiler for infeasible transfer circuits. Prove completeness and polynomial
construction separately from trace soundness and checking; test first against
singleton solutions, carry-consistency counterexamples such as `3x=1`, sparse
ternary no-instances, and dense cases. Extend to multiple rows only after
accounting for the joint carry-state dimension. A successful unrestricted
polynomial constructor would meet the BIP objective; until such a proof is
complete, no P-versus-NP progress is claimed.
