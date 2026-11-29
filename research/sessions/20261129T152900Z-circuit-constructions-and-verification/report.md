# Final report

Session `20261129T152900Z-circuit-constructions-and-verification`, branch
`research/session/20261129T152900Z-circuit-constructions-and-verification`.
Claims use `research/PROTOCOL.md` vocabulary. No `P = NP` claim is made, and no
polynomial-time algorithm for unrestricted binary integer programming is
proposed.

## Question and claim

The request was to review the compact arithmetic-circuit certificate work of
sessions `20261129T133305Z` and `20261129T140645Z`, verify it independently,
and continue its constructive direction with alternative circuit constructions
that avoid count-grid enumeration and reachable-set expansion.

The review confirmed four claims, found two scope errors, and produced two
constructions.

Verified from the reviewed work: the unit criterion (an instance is infeasible
exactly when `f(x) = a.x - t` is a unit of the Boolean quotient ring); uniqueness
of the multilinear inverse; the closed-form coefficients
`c_S = (-1)^{|S|+1}(1 + integral_0^1 (1 - prod_{i in S}(1-u^{a_i}))/u^2 du)`;
and full `2^n` support of the inverse on `(2, 3, 2, ..., 2)` at target one.

Corrections:

1. The closed form is derived for target one and requires every `a_i >= 2` in
   the support, because `1/(m-1) = integral_0^1 u^{m-2} du` degenerates at
   `m = 1`. It is not a formula for general `t`. More substantively, the family
   used for the `2^n` density bound is infeasible because every coefficient
   exceeds the target, which is visible in linear time from the minimum
   coefficient, so the density theorem concerns an instance that needs no
   certificate.
2. The reviewed statement that randomised polynomial-time verification of a
   circuit certificate is available is false. Identity testing on the Boolean
   cube is `coNP`-complete, and sampling verifiers are unsound when solutions
   are rare.

Constructions:

- An explicit certificate for bounded-distinct-value instances: the inverse is
  invariant under permuting variables with equal coefficients, is fixed by one
  value per orbit, and expands in elementary symmetric polynomials as a circuit
  with `O(sum_j m_j^2 + N k)` gates for `N = prod_j (m_j + 1)` orbits. It is
  verified exactly by checking one representative per orbit, with no cube
  enumeration and no reachable-set expansion.
- A linear-time exact decision procedure for mixed-radix capacity instances,
  whose reachable set has `2^K` elements and needs exactly `2^{K-1}`
  arithmetic progressions in every description. This separates decision power
  from representation length within the classes this repository has studied.

## Classification

- **Proved and independently verified (Theorem 1):** `f` is a unit of the
  Boolean quotient ring exactly when the instance is infeasible; the inverse is
  unique and equals `1/f` on the cube.
- **Proved and verified (Theorem 2):** the closed-form coefficients, stated with
  the target-one restriction and the `a_i >= 2` hypothesis that are needed.
- **Proved (Theorem 3):** cube identity testing is `coNP`-complete. This
  refutes the reviewed claim that randomised polynomial-time verification is
  available for general circuit certificates.
- **Proved (Theorem 4):** a sampling verifier accepts a feasible instance with
  `s` solutions with probability `(1 - s/2^n)^k`, so it is unsound with
  overwhelming probability when `s` is small.
- **Proved (Theorem 5):** the orbit certificate: invariance, determination by
  `N` orbit values, exact `O(N n)` verification, an explicit circuit with
  `O(sum m_j^2 + N k)` gates, and the limit `N >= 2^k`.
- **Proved (Theorem 6):** mixed-radix capacity structure: exact reachable set,
  unique digit representation, `O(K)` decision and `O(K)` extreme queries.
- **Proved (Theorem 7):** the base-`b` digit set with `b >= 3` has `2^K`
  elements, contains no nontrivial three-term progression, and needs exactly
  `2^{K-1}` progressions.
- **Proved (Theorem 8):** the mixed-radix class strictly contains instances the
  existing `superincreasing_greedy` declines.
- **Empirical:** the session verifier passes; the evaluator experiment records
  41 instances with zero wrong answers; the repository suites pass.
- **Unresolved:** unrestricted BIP remains open. The certificate route adds a
  compact proof object and a cheap checker but no decision power beyond the
  enumeration it presupposes; the decision procedure covers a class whose
  product structure general instances do not have.
- **Outcome label:** `restricted`. Universal correctness and polynomial bit
  complexity hold for the mixed-radix capacity class and for the certificate
  verification model on bounded-distinct-value instances, not for unrestricted
  BIP.

## Correctness argument or counterexample

**Theorem 1.** The Boolean quotient ring is a free `Z`-module on the squarefree
monomials, hence isomorphic to all functions on the cube by evaluation. A
function is a unit exactly when it vanishes nowhere, and `f(p) = 0` exactly for
the points whose support sums to `t`. Unique normal form under `x_i^2 -> x_i`
gives uniqueness of the multilinear inverse, and `f h = 1` evaluated at `p`
gives `h(p) = 1/f(p)`.

**Theorem 3.** Membership in `coNP` is immediate. Hardness: from a CNF formula,
build `D = prod over clauses C of (1 - prod over literals L of C of (1 - L))`,
where `not x_j` is the polynomial `1 - x_j`. At a cube point each inner product
is one exactly when no literal of the clause holds, so the clause factor is one
exactly when the clause is satisfied, and `D(p) = 1` exactly when `p` satisfies
every clause. Hence `D` vanishes on the cube exactly when the formula is
unsatisfiable. The construction is a circuit of size linear in the number of
literal occurrences.

**Theorem 4.** The check passes at a sampled point exactly when the point is not
a solution; independent uniform samples avoid the solution set with probability
`(1 - s/2^n)^k`.

**Theorem 5.** Permutations of equal-coefficient variables fix `f` and therefore
fix the unique inverse, so `h` is orbit-invariant; `f h - 1` is then constant on
orbits, so one representative per orbit decides the identity. For the expansion,
`prod_j e_{d_j}(X_j)` evaluated at a cube point with class counts `d'` equals
`prod_j C(d'_j, d_j)`, which is zero unless `d <= d'` and one when `d = d'`;
the matrix is triangular with unit diagonal, so `alpha = M^{-1} h_O` exists and
the expansion equals `h` on the cube. Finally `m_j >= 1` gives
`N = prod (m_j + 1) >= 2^k`.

**Theorem 6.** Injectivity of the digit map: if two admissible vectors agree and
`i` is the largest index where they differ, then
`(d_i - d'_i) w_i = sum_{j<i} (d'_j - d_j) w_j`, whose right side is at most
`sum_{j<i} c_j w_j <= sum_{j<i} (r_j - 1) w_j = w_i - 1` in absolute value, a
contradiction. Reachability is then exactly the digit-capacity condition,
because the admissible digits `d_i <= c_i <= r_i - 1` are legal mixed-radix
digits, so the expansion of any admissible vector is itself. The extreme walk
examines the first position at which the bound's digit is lowered and fills
every lower position with capacity; every admissible value at most the bound
arises that way.

**Theorem 7.** Digits of `x + z` are `x_i + z_i` in `{0,1,2}` with no carry for
`b >= 3`, and digits of `2y` are `2y_i` in `{0,2}` with no carry. Digit-wise
equality forces `x_i = z_i = y_i`. So no nontrivial three-term progression
exists, every progression inside the set has at most two elements, and at least
`|R|/2` are needed. The pairs `{y, y+1}` with `y` in the set and leading digit
zero are disjoint progressions covering the set, so exactly `|R|/2` suffice.

All proofs are written out in
[`notes/circuit-constructions.md`](notes/circuit-constructions.md).

## Worst-case bit complexity

- **Orbit certificate.** The certificate object is the orbit table: `N` rational
  values with denominators `|a.r_O - t| <= n max a`, so `O(N L)` bits.
  Verification computes `a.r_O` for each orbit, `O(n L)` bit operations, and one
  multiplication and comparison, giving `O(N n L)` bit operations. The explicit
  circuit has `O(sum_j m_j^2 + N k)` gates and coefficients of bit length
  polynomial in `N`, `n`, and `L`, because `M` is unit triangular and its
  inverse entries are minors bounded by Hadamard's inequality. Since
  `N >= 2^k`, all of this is polynomial exactly when the number of distinct
  values is `O(log n)`.
- **Mixed-radix decision.** `K` digits, each one division and one remainder on
  `L`-bit numbers, so `O(K M(L))` bit operations with `M` the multiplication
  cost; the extreme walk is the same order; the witness is `O(n)` bits. Nothing
  depends on `max a_i`, on the total sum, or on `|R| = 2^K`.
- **Separation.** `|R| = 2^K`, the minimum progression cover is `2^{K-1}`, and
  the interval description needs the same `2^{K-1}` components, by the
  three-term-progression argument. The decision remains `O(K M(L))`.
- **Verification in general.** `coNP`-complete, so no polynomial bit bound
  exists for arbitrary certificates unless `coNP` is in `P`.

## Computational checks and limitations

Commands, all run inside the session worktree:

```sh
PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
python3 -B research/algebraic/experiments/verify_bip_algebra.py
python3 -B research/sessions/20261129T152900Z-circuit-constructions-and-verification/verify_circuit_constructions.py
python3 tools/np2p_research.py experiment run \
  research/sessions/20261129T152900Z-circuit-constructions-and-verification/experiments/circuit-constructions.json \
  --output research/sessions/20261129T152900Z-circuit-constructions-and-verification/experiments/runs/circuit-constructions
```

Results:

- Combinatorial suite: 222 tests, `OK`, 4 skipped because SciPy is absent,
  including 20 new tests for this session.
- Top-level suite: 13 tests, `OK`.
- Algebraic verifier: 105840 exhaustive tiny signed BIP cases and 600 random
  instances passed.
- Session verifier: exit 0. 84084 `(multiset, target)` pairs confirm the unit
  criterion with 17121 infeasible and 66963 feasible instances; the closed form
  matches Möbius inversion on 1715 multisets and declines `(1, 3)`; 4 orbit
  certificates accepted and 43 tampered tables rejected; 408 cube-point basis
  checks; 4680 CNF formulas confirm the cube-identity reduction; sampling
  fractions `1/256`, `1/4096`, `1/65536`; 1765240 exhaustive mixed-radix
  decisions over 11110 families; progression freeness for bases 3, 4, 5 to
  depth 6 with the exact cover `|R|/2` to depth 4; full support on the Codex
  family to `n = 10` with 1024 coefficients against 86 gates at `n = 10` and
  131072 coefficients against 205 gates at `n = 17`.
- Evaluator experiment: 41 instances. `radix_capacity_solver` is correct on 6
  and returns `unknown` on 35, which is the expected behaviour of a class
  solver; `brute_force` is correct on 41; zero counterexamples.

Defects found in my own work during the session, recorded because each was
caught only by the checks:

- The signed-direction reduction used only the positive direction entries as
  the free multiset. The correct substitution is `y_j = x_j` on positive
  entries and `y_j = 1 - x_j` on negative ones, so the free multiset is every
  nonzero absolute entry and the witness expansion must complement the negative
  columns. The randomized cross-check found this as 34 false infeasibility
  answers out of 400.
- The digit extractor treated the leading digit as a forbidden overflow instead
  of a capacity position, so every single-value family was misread.
- The extreme query returned a value outside the requested window when the
  nearest admissible digit vector lay beyond the window edge, producing false
  infeasibility on equality instances such as `(1, 3, 9, 27)` with target 14.
- My first verification probe compared the closed form against the inverse at
  arbitrary targets, which produced 11872 spurious mismatches before I noticed
  the formula is target-one-specific. The formula was right; the probe was
  wrong. This is the same scope error as Correction 1.
- Four test expectations were wrong rather than the code: a capacity `2` with
  radix `3` is legal, the orbit count for two classes of sizes three and one is
  eight, `closed_form_inverse` reports `None` rather than raising, and a
  60-column instance exceeds the reference solver so its witness must be
  checked directly.

Limitations. The checks are finite and falsify code and examples only; the
universal statements rest on the proofs. The capacity solver declines with
`unknown` outside its class and above no budget, so its evaluator record covers
only the instances it accepts. The orbit certificate is a verification object,
not a decision procedure. The trusted evaluator, verifier, reference solver, and
verdict criteria were not modified. No agent or provider process was launched;
the session record carries no provider budget and no spending claim.

## Literature and provenance

No external claim is load-bearing. Theorems 1, 3, 4, and 5 are elementary and
proved in this note; Theorem 3 is a self-contained reduction, so the correction
to the reviewed verification claim does not rest on any published hardness
result. Theorems 6 to 8 are elementary. The reviewed claims are cited from
`research/sessions/20261129T133305Z-dual-certificate-frontier` and
`research/sessions/20261129T140645Z-compact-bip-circuit-certificates` on their
own branches; the second of those has an empty `report.md` on a follow-up branch
`20261129T141710Z-compact-bip-circuit-certificates-v2`, whose session produced
no report, which is recorded here as incomplete work rather than as a result.

No citation was fetched during this session, so nothing here depends on an
unverified source, and no novelty in the literature is claimed for orbit
reduction by symmetry or for digit reading of mixed-radix capacities, both of
which are elementary techniques. What this session records is the specific
combination: the explicit circuit with its gate count, the exact verification
by orbit representatives, the two scope corrections, and the separation result.

## Remaining questions

- The orbit construction is limited by `N >= 2^k`. Is there a smaller invariant
  ring, for example under a group larger than the value-class symmetry, that
  still gives polynomial-time exact verification?
- Theorem 3 says verification must exploit structure. Characterising which
  certificate structures admit polynomial-time exact checking is the concrete
  replacement for "polynomial identity testing is open", and it is the question
  a future construction should answer.
- The mixed-radix class has an exact product structure. Does a perturbed
  structure `w_{i+1} = r_i w_i + s_i` with bounded `s_i` still admit a
  digit-like decision, and where exactly does the perturbation break it?
- Does the radix class compose with the separated-block family, so that a
  multiset which is a direct sum of a block-structured part and a
  digit-structured part is decided in polynomial time? Both parts have linear
  or quadratic decision procedures, but their sum does not obviously inherit
  either.

## Integrate before trusting

Re-run the session verifier and the two suites, check Theorems 1 to 8 against
`PROTOCOL.md`, and confirm the two corrections against the reviewed notes on
their branches. Then record in `research/KNOWN-BARRIERS.md` that cube identity
testing is `coNP`-complete, so circuit certificate verification requires
structure, and that the `2^n` monomial support bound does not obstruct a
polynomial-size circuit. Record in `research/OPEN-PROBLEMS.md` that the
mixed-radix capacity class is decidable in linear time while its reachable set
needs exponentially many components, and that the next representation question
is which structures make exact verification polynomial. The candidate is
registered as `radix_capacity_solver`; review `radix.py` and `certificates.py`
independently before integration. Nothing here should be merged into a base
branch without that review, and nothing here should be described as progress on
`P = NP`.
