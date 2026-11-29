# Verification record

Run date: 2026-11-28. Commands were run with `python3 -B` from the repository
root. These are research scripts, not a formal test suite.

## Passed checks

- `experiments/verify_moment_and_residue_barriers.py` (independent post-session
  verifier): exact Thue–Morse moment identities for `k=0..9`; fixed finite
  modulus and combined equal-bit-length collision witnesses; ideal moment
  pairs and Newton/polynomial signs for sizes 2–6 plus both alternate
  size-3/4 witnesses; the translation theorem, turning every ideal pair into
  equal-length instances with opposite answers on all singleton targets;
  diagonal and signed cross-composition examples; the weight-span check, which
  confirms a raw span separates the modular pair but not residues plus moments;
  and no degree-6 collision among 116,280 size-7 multisets in `[0,14]`. These
  checks validate the listed instances and arithmetic only.
- Autonomous session verifiers, re-run independently after its fixes:
  `verify_modular_query_barrier.py`, `verify_pte_moment_barrier.py`,
  `verify_ideal_pte_barrier.py`, and `verify_optimal_degree_barrier.py` all
  exited 0. The combinatorial suite ran 202 tests successfully; 4 SciPy
  adapter tests were skipped because the optional `scipy` dependency was not
  installed. The repository-level suite ran 6 tests successfully, and
  `verify_bip_algebra.py` passed.
- The largest session scan (`n=7`, entries `[0,40]`) was rerun during this
  audit and reproduced exactly: 62,891,499 distinct degree-6 signatures over
  7-multisets, matching `C(47,7)`, with no collision. It is a checked negative
  result for that box only, not a general bound. The `n=8` `[0,30]` scan was
  run once in this audit and reported 48,903,492 signatures with no collision,
  matching `C(38,8)`; a second confirmation run was abandoned for time. The
  `n=7` reflected search found no pair with `|d| <= 48`.

- `experiments/verify_adaptive_moduli.py`: exact arithmetic over seven
  residue-adaptive strategies (fixed primes, answer-dependent selection,
  perturbed-coefficient-only, per-coordinate, deferred inspection, composite
  moduli, single round), the never-inspected case, the value-dependent
  sharpness direction, and the `bitlength(lcm) <= sum of bitlengths` bound over
  1,819 modulus sets. Confirms the adversary construction and its size
  accounting; the universal statement is proved in
  [the adaptive-moduli note](investigations/adaptive-moduli-barrier.md).

- `experiments/verify_coset_dual_collapse.py`: exact integer and `Fraction`
  arithmetic. Exhaustively checked 5,595 gcd-one positive weight vectors of
  lengths 2-5 with entries at most 12, covering 77,058 interior no-instances,
  each with a Bezout integer solution and the exact fractional LP witness
  `x = (t/sum(a)) 1`; checked the growing family `(1,3,2^k), t=2` for
  `k = 3..128`; and checked all `2^n` squarefree coefficients of the inverse
  multiplier for `n = 2..16` on the dense family. The script states its own
  scope: finite checks corroborate, they do not prove, the theorem.

- `experiments/verify_certificate_and_radius.py`: exact integer and `Fraction`
  arithmetic. Confirmed `sum(B) = [0, R]` on 116,279 multisets; the
  completeness-radius reduction agreeing with direct enumeration on 686,867
  (multiset, target) pairs; the answer-preserving map `T_p` on 2,001 instances
  with minimum element at least 2, gcd 1, and empty absorbed part; the
  invertibility criterion on 28,312 pairs; and that the multilinear inverse
  equals `1/f` at every cube point on four instances.

- `experiments/verify_residue_invisibility.py`: exact integer arithmetic.
  Confirmed the residue map `(a,t) -> (qa, p; qt)` preserves answers on 858,847
  `(q, instance, target)` triples for eleven moduli, that the image has exactly
  one element non-zero modulo `q` on 57,906 cases, that images stay in the
  residual, and that the reflected window equals the forward window on 226,798
  pairs.

- `experiments/verify_bip_algebra.py`: 105,840 exhaustive tiny signed BIP
  cases matched brute force for vector and mixed-radix coefficients;
  equality cases also matched the Fermat indicator. An additional 300 random
  equality and 300 random inequality cases passed. The script's counterexample
  witnesses for modular aliasing and finite-field count cancellation passed.
- `investigations/verify_coset_gap.py`: all 513 slack bounds from 0 through
  512 had every integer slack representable; 10,068 signed-inequality
  assignment checks agreed with the encoding; 235 scalar/vector center checks
  satisfied the distance gap, including the `(2,3), t=1` SNF/LP trap. A
  further 3,500 sampled integer vectors from small kernel lattices matched
  the homogeneous SVP-infinity embedding's norm-one versus norm-at-least-two
  characterization. The finite checks exercise the construction; the
  universal claim is proved in `investigations/coset-gap.md`.
- `experiments/verify_sufficiency.py`: 5,000 seeded random instances had zero
  same-sum feasibility failures, zero carry-formula failures, and zero
  sound-DAG/sum-DAG decision mismatches. State-count profiles differed in
  2,401 cases; this is a representation difference, not a semantic failure.
- `experiments/harness.py`: completed after a safety guard was added around
  value-DP calls with enormous numeric targets. Its 5,000-case brute-force
  gauntlet, 450 planted cases, relaxation traps, 2,005 sum-state checks, and
  phase-grid experiment completed. The hash detector found divergences in
  26/200 cases (64 groups). The type DAG matched the sound DAG within 1% in
  10/10 planted `n=m=16` samples. The corrected paired-tag experiment
  verified `2^(n/2)` midpoint states for `n=8,...,20` at target
  `1+sum(a_i)`. Its value-DP section skipped 47-, 90-, and 130-bit targets
  because bitset DP is pseudo-polynomial.
- `experiments/carry_dag_demo.py`: the carry-only graph accepted the known
  false witness `a=[5], t=4` and had 271 false positives in 400 random
  instances; the identity graph had zero mismatches against brute force.
- Manual test scripts `test_lll.py` and `test_lattice_gauntlet.py` completed.
  The latter now distinguishes vanishing embedding coordinates from a
  verified binary witness.
- The generating-function, state-separation, permutation, monotone-closure,
  rank, degree, lattice, CVP, local-search, sign-split, sorting,
  two-pointer, pruning-receipt, phase-grid, and higher-density scripts all
  completed with exit status 0. Their measurements remain limited to their
  stated finite samples.
- `git bundle verify` accepted the archived Subset Sum bundle. A manifest
  audit found all 29 tracked source files represented: 10 are byte-identical,
  six differ only by whitespace normalization, and 13 contain reviewed
  wording, safety, or reporting adaptations. The exact source versions
  remain in the bundle.

## Failed or incomplete checks

- The first full `harness.py` run was killed with exit 137. Its final 3-SAT
  section attempted to construct a value-DP bitset whose length was the
  numeric target. The target's bit length was only tens to hundreds of bits,
  but its numeric value was enormous. The research harness now skips such
  cases above a 2,000,000 target cap; the subsequent full run completed.
- `experiments/archival_tools/patch_demo.py` was not run because it rewrites
  `carry_dag_demo.py` in place. It is preserved as an archival tool.
- At the time this algebraic archive was imported, np2p had no BIP
  evaluator or standard test suite. The later combinatorial import added the
  independent iplp evaluator and suite under research/combinatorial/; the
  algebra verifier remains separately scoped under research/algebraic/ and
  does not modify or feed claims to that trusted evaluator.
- No local Lean/Mathlib project or RH/GRH proof sources were imported. The
  number-theory note preserves external proof-checking references; this
  migration did not rebuild or independently replay those proofs.

## Numerical and scope limits

- The DFT alias examples use floating-point complex arithmetic; the exact
  residue-class alias identity is mathematical, but those numeric runs are
  demonstrations.
- The LLL/CVP scripts use floating-point Gram–Schmidt. The affine-CVP kernel
  routine uses a fixed penalty, and the sphere counter omits the component of
  its target orthogonal to the kernel span. Their outputs are not certified
  exact lattice calculations or worst-case bounds.
- The phase-grid script deliberately skips oversized value-DP cases. It does
  not measure memory failures at those points or establish a complexity
  phase transition.
- Exhaustive and randomized checks validate finite implementations only.
  General mathematical claims rely on the written proofs and assumptions in
  `notes/` and `investigations/`.
