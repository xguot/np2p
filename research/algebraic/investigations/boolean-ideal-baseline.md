# Boolean-ideal certificates: consolidated audit

## Status and scope

The Boolean-ideal work gives exact algebraic characterizations, exponential
normalizers, and proof-producing algorithms for restricted classes. It does
not give a polynomial-time algorithm for unrestricted BIP. The current
candidate is `boolean_ideal_certifier`; its positive and negative conclusions
are one-sided outside the cases covered by its exact routines, and it returns
`unknown` when those routines do not apply.

This audit consolidates the session branches `20261129T160446Z`,
`20261129T162015Z`, `20261129T163911Z`, `20261129T164431Z`,
`20261129T171913Z`, `20261129T174939Z`, and `20261129T175453Z`, alongside the
circuit and block sessions listed in the [integration audit](../../integrations/20261129-unified-baseline.md).
The user designated commit `5c29e11` as Gemini's Boolean-ideal framework.
Session manifests record commit and branch provenance, but not provider/model
identity; other contributions are therefore cited by session ID rather than
assigned a model name by inference.

## Algebraic core

Work over `F_2` and write

```
I_n = <x_1^2+x_1, ..., x_n^2+x_n>.
```

Evaluation gives an isomorphism
`F_2[x]/I_n ~= product_{a in {0,1}^n} F_2`. Each residue class has a unique
multilinear representative. If `T(x)` is the BIP feasibility predicate, then

```
T is infeasible on the cube  <=>  T is zero on the cube  <=>  T is in I_n.
```

The equivalence gives certificate existence but no bound on multiplier size,
construction time, or verification cost for an arbitrary circuit.

### Exact normalization mechanisms

For one selected variable `z`, every `F_2` arithmetic-circuit gate can be
divided by `z^2+z` while carrying a quotient and a degree-at-most-one
remainder. The gate recurrences are exact formal identities and use constant
overhead per source gate. Repeating over `n` variables constructs

```
T = sum_i Q_i (x_i^2+x_i) + R,
```

where `R` is the unique multilinear representative. The explicit general
bound is `O(6^n (s+1))` gates for an `s`-gate input circuit. A simultaneous
interpolation construction improves this explicit upper bound to
`O((s+1)2^n)` gates. Both constructions are proved and exact; neither has a
polynomial worst-case bound when `n` is unrestricted. No lower bound against
all arithmetic-circuit normalizers follows from these output bounds.

Boolean idempotence is not a zero test: for every circuit `C`,
`C^2+C` belongs to `I_n`; for `C=x_1` this is a generator although `C` is
nonzero on the cube. A compact circuit for a quotient class also does not
decide whether that class is zero.

### Definitional gate variables

Introducing one variable per Boolean-circuit gate and its local gate equation
gives a polynomial-overhead translation between an input-only Boolean-ideal
certificate for `T` and a unit-ideal certificate with gate variables and an
output assertion. The forward and reverse transformations are explicit
arithmetic-circuit operations; they do not require monomial expansion. This
shows that definitional gate variables do not by themselves create a smaller
certificate class. They also do not construct a certificate for a new
instance: the unresolved input-only residual is still `T in I_n`.

### Local proof traces and the `5c29e11` implementation

`ideal_circuits.py` provides hash-consed `F2Circuit`/`ZCircuit` DAGs, gatewise
idempotence multipliers, projection from gate variables to input variables,
and `IdealProofTrace`. The trace rules are Boolean generators, gate equations,
linear combinations, constant-arity local lemmas, and exact bounded ring
rewrites. The verifier expands only the bounded local expressions, so trace
checking is polynomial in the trace length and does not call PIT. Projection
uses the exact gatewise idempotence identities.

Independent review found a verifier hole: a forged `LOCAL_LEMMA` line could
omit its premise references because the checker zipped the two lists without
checking their lengths. The integrated checker now rejects a missing or extra
premise reference and validates the local-lemma arities before using them.
The public Farkas compiler also now rejects negative or malformed multiplier
vectors before constructing a trace. Regression tests cover both findings.

The `boolean_ideal_certifier` candidate composes the trace machinery with:

- exact integer Farkas certificates when the LP relaxation is infeasible;
- bounded-treewidth dynamic programming and separator refutations, with cost
  exponential in the supplied treewidth bound;
- explicit opposing-row equalities with a verified modular contradiction and
  comparator split, when the coefficient and trace guards are met; and
- a tiny-prime carry filter that can prove infeasibility on some equality
  systems.

The Farkas condition is exact: for `lambda >= 0`, if
`sum_i min(0, (lambda^T A)_i) - lambda^T b > 0`, the minimum of the weighted
left side over `[0,1]^n` exceeds its right side. The modular compiler splits
integer values into the complementary cases `w^T x <= Q` and `w^T x >= Q+1`;
each branch receives its own checked Farkas trace, and an exact Boolean-ideal
bridge combines the branches. The treewidth DP is exact at fixed width.

These are restricted compilers, not a complete proof system. The tiny-prime
routine is a one-sided filter: it returns `infeasible`, `feasible` only after
reconstructing and checking a complete assignment, or `unknown`. It does not
decide every arbitrary-bit equality system. The candidate's finite evaluator
results are empirical checks only. Its trace objects are candidate-side
Python objects, not a serialized certificate format independently checked by
the trusted evaluator.

## Other constructive mechanisms consolidated here

### Coefficient-bit carry circuits

For a single Subset Sum row, a bit-sliced transfer matrix gives a deterministic
`poly(L)`-size `F_2` circuit for the feasibility predicate from binary
coefficients. The same variable is used at every bit position, preserving the
identity of each item. A carry-only walk that makes fresh item choices at
different bits is unsound (`3x=1` is the smallest example). The transfer
circuit is a compact predicate representation; zero-testing this restricted
circuit family is already coNP-complete because it includes binary
Subset Sum. Multiple rows introduce a product carry state whose dimension
depends on the row count.

An exact partial-sum graph can construct a locally checkable rational
Boolean-ideal certificate directly from arbitrary coefficients, but its
worst-case size is exponential. A ternary-weight family forces
`2^{Omega(sqrt(L))}` states for the specified variable order; this is a lower
bound for that explicit graph constructor, not for arbitrary algorithms.

### Block, arithmetic-progression, and overlap methods

The arithmetic-progression and mixed-radix sessions prove exact decision
procedures on named structured classes, with complexity depending on the
number of progressions, levels, or block states. The divisibility-free
overlap recursion is exact for a supplied partition into blocks: reachable
sums form the Minkowski sum of the block reachable sets, and a top-down step
tests only block values in the residual window. If every lower-block coverage
is smaller than the minimum positive gap in the next block's reachable set,
each window contains at most one value, giving a linear-in-block-count walk.
This class remains restricted; its branching product can be large.

The archived `overlap.py` implementation is not promoted in this baseline.
Its rejection verifier accepts a `local` leaf at a noninitial level without
checking whether lower blocks can complete the residual, and its witness
function does not enforce its declared work budget. These are implementation
defects, not refutations of the block-partition theorem. The carry-chain
bound must also include incoming carry: the safe recurrence is
`c_j <= floor((sum(U_j)+c_{j-1})/M_j)`. A bound using only the current block's
sum is not valid once a previous carry is positive.

## Resolved claims and scope corrections

1. **Cube zero versus formal PIT.** `CUBE-ZERO` for arithmetic circuits asks
   whether a circuit vanishes on every Boolean input and is coNP-complete by a
   direct CNF construction. Formal PIT asks whether the unrestricted formal
   polynomial is zero and has a randomized polynomial-time test. They coincide
   on a multilinear output circuit, but producing that normal form can itself
   be exponential. Random sampling from the cube is not a sound substitute:
   a feasible set may contain a single point.
2. **Uniformity matters.** A polynomial-size normalizer for each individual
   input circuit, with no efficient way to construct it, does not by itself
   imply a standard uniform complexity-class collapse. A deterministic
   polynomial-time constructor for multilinear normal forms, with polynomial
   bit-length constants, would yield a randomized coRP test by evaluating the
   degree-`n` output over an extension field of size greater than `2n`.
   Similarly, a uniformly constructible polynomial-bit `Q` normalizer permits
   modular evaluation and CRT recovery of `#SAT` from its value at
   `(1/2,...,1/2)`. These are conditional consequences of the uniform
   constructor; no nonuniform collapse claim is used here.
3. **Coefficient ring matters.** The Boolean-quotient unit criterion holds
   over a field. Over `Z`, a function is a unit only when every cube value is
   `+1` or `-1`; the infeasible instance `2x_1+3x_2=1` has values with absolute
   value greater than one. Rational inverse circuits using a division gate
   such as `1/(a^T x-t)` are not division-free polynomial ideal certificates:
   certifying that the denominator is nonzero on the cube is the original
   decision problem.
4. **Rational denominator bound.** The prime-denominator lower bound from
   `5c29e11` applies to division-free `Q`-circuits with rational constants
   whose bit lengths are charged, on its stated rank-one family. It rules out
   that certificate representation with polynomial total constant bits; it
   does not rule out `F_2` traces, circuits with division gates, or other proof
   systems.
5. **Base-8 carry observation.** In the standard disjoint-digit
   `3-SAT` encoding, each digit sum is below eight, so the elementary carry
   variables vanish on every Boolean assignment. A transfer of a
   Polynomial Calculus degree lower bound to the exact ideal-circuit trace
   system requires an explicit degree-preserving reduction. The archived
   session report does not provide that transfer, so no such lower bound is
   promoted here.

## Main bottleneck and research direction

The strongest constructive mechanism is the combination of a compact
coefficient-bit predicate circuit with a deterministic, locally checked
Boolean-ideal proof trace. The first component avoids unary expansion and
preserves each variable across all coefficient bits; the second avoids generic
PIT when a proof can be compiled from a structured decomposition. Current
compilers need LP infeasibility, bounded treewidth, explicit modular row
relations, or a small carry/state structure.

The central unresolved problem is to construct and verify a polynomial-size
refutation trace for every infeasible coefficient-bit BIP predicate, with
polynomial worst-case bit complexity and no hidden cube enumeration or
coNP-hard zero test. A coherent next direction is:

1. Specify one-row binary Subset Sum transfer circuits and local carry
   equations as the first target; keep each item bit shared across all of its
   coefficient bits.
2. Build a proof-trace compiler for infeasible transfer circuits and prove
   soundness, completeness, construction time, and all intermediate bit
   bounds separately. Start with arbitrary signed binary coefficients after
   the exact sign split.
3. Stress the compiler on single-solution and no-solution families, including
   `3x=1`, ternary sparse sums, and dense random cases. Require the exact
   verifier to reject malformed traces and make budget exhaustion explicit.
4. Only after a polynomial bound is proved for one row should the method be
   lifted to several rows; account for the dimension of the joint carry state
   rather than assuming the one-row bound composes.

Any complete deterministic polynomial-time version would solve unrestricted
BIP and therefore the project's P-versus-NP objective. Until such a proof is
complete, all class restrictions and unknown outcomes remain explicit.

## Source sessions

The original session reports, checkpoints, verifier scripts, and experiment
receipts are preserved under `research/sessions/`. In particular:

- `20261129T160446Z-constructive-f2-ideal-multipliers` — one-variable
  division and gate-variable identities;
- `20261129T163911Z-boolean-ideal-multipliers` — the implementation audited
  above;
- `20261129T164431Z-simultaneous-boolean-elimination` — simultaneous
  interpolation bound;
- `20261129T171913Z-target-specific-auxiliary-certificates` — gate-auxiliary
  simulation and conditional state-DAG certificates;
- `20261129T174939Z-direct-coefficient-ideal-certificates` — bit-sliced
  transfer circuit and exponential exact state construction; and
- `20261129T175453Z-overlap-carries-without-divisibility` — exact overlap
  theorem and the implementation defects noted above.

The accepted status of each mathematical claim is recorded in
[`ESTABLISHED-RESULTS.md`](../../ESTABLISHED-RESULTS.md),
[`KNOWN-BARRIERS.md`](../../KNOWN-BARRIERS.md), and
[`OPEN-PROBLEMS.md`](../../OPEN-PROBLEMS.md).
