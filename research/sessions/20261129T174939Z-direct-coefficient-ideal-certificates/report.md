# Final report: direct coefficient-based certificate construction

## Question and conclusion

Can arbitrary binary BIP coefficients directly yield compact Boolean-ideal
infeasibility certificates in deterministic polynomial time, without a
supplied state graph, range description, or certificate?

**No unrestricted polynomial-time construction was obtained.** Two direct
coefficient mechanisms were proved:

1. A bit-sliced carry transfer constructs an `O(K*n^3)`-gate arithmetic
   circuit for the exact subset-sum feasibility predicate, where `K` is the
   number of relevant coefficient bits. This avoids assignment and reachable
   sum enumeration, but its zero-on-the-cube problem is coNP-complete.
2. Exact partial-sum enumeration constructs its own graph and a deterministic,
   locally checkable rational unit-ideal certificate for every infeasible
   BIP. After binary slack encoding, its worst-case cost is
   `O(2^N*poly(L))` with `N=poly(L)`. A ternary family forces
   `2^{Omega(sqrt(L))}` graph states, so this constructor is not polynomial.

The first mechanism constructs a compact predicate, not its zero certificate.
The second constructs certificates directly, but can be superpolynomial in
input length. No general deterministic polynomial-time multiplier
construction, identity checker, or BIP decision algorithm follows.

## Classification

- **Proved:** a polynomial-size transfer-matrix arithmetic circuit computes
  the subset-sum feasibility predicate directly from binary coefficient bits.
- **Proved:** zero-testing that circuit family on the Boolean cube is
  coNP-complete: it includes binary Subset Sum and has a Boolean assignment
  witness for nonzero outputs.
- **Refuted:** a carry-only support DP is sound when it can change the same
  item's Boolean choice between bit positions. `3*x=1` is a counterexample.
- **Proved:** a direct deterministic partial-sum graph constructor, with
  binary slack variables, outputs either a feasible assignment or a rational
  Boolean-ideal unit certificate with a locally checkable derivation.
- **Proved:** the constructor's worst-case bit/output bound is
  `O(2^N*poly(L))`, `N=poly(L)`; a two-row ternary subset-sum family forces
  `2^{Omega(sqrt(L))}` explicit states for the chosen variable order.
- **Refuted:** the fraction-field circuit `1/(a^T x-t)` alone certifies
  nonvanishing on the Boolean cube; its denominator may vanish at a feasible
  assignment.
- **Refuted:** exact root-of-unity and positional coefficient filters give
  polynomial worst-case bit complexity for arbitrary binary weights.
- **Unresolved:** whether a different deterministic construction outputs
  polynomial-size, deterministically verifiable Boolean-ideal certificates
  for all BIP no-instances, and whether unrestricted BIP is in P.

## Correctness arguments

The full proofs are in
[`direct-coefficient-certificate-synthesis.md`](../../algebraic/investigations/direct-coefficient-certificate-synthesis.md).

For the carry transfer, `phi_(S,q)` is a circuit for the Boolean indicator
that exactly `q` selected variables in `S` are one. At bit `k`, the matrix
entry from carry `c` to `c'` is the indicator for popcount
`2*c'+t_k-c`. For a fixed assignment and incoming carry there is at most one
such outgoing carry. Thus the matrix product's `(0,0)` entry counts at most
one target-matching carry path and equals one exactly for an exact subset
sum. The popcount circuits cost `O(K*n^2)` gates and the matrix products cost
`O(K*n^3)` gates. The same coefficient-built family has coNP-complete
cube-zero testing, so the compact circuit does not supply its own refutation.

For direct certificate construction, inequalities are first converted to
equalities with polynomially many binary slack bits. The constructor builds
all reachable exact partial row-sum states from those columns. Shared
indicators `I_(i,s)` partition the Boolean assignments at each layer. For
every state and row it propagates an ideal identity for the partial-row
error `I_(i,s)*(partial_sum-s_r)`. At a terminal state different from the
target equality vector, a nonzero row difference converts its indicator to
a multiple of that equality row modulo the Boolean ideal. Summing terminal
identities gives one. All updates use exact local identities for
`(1-y_i)y_i` and `(y_i-1)y_i`, so the derivation is checked structurally
without PIT or monomial expansion.

## Worst-case bit complexity and verification

The carry circuit reads coefficient bits, has polynomially many gates and
constant-size `F_2` literals, and is constructed in deterministic polynomial
bit time. This bound is for predicate construction only. Testing whether the
circuit vanishes on the cube remains coNP-complete.

For the certificate constructor, binary slack adds `N-n=poly(L)` variables.
The reachable graph has `V<=2^(N+1)-1` states and fewer than `2V` labelled
edges. State coordinates have polynomial bit length in `L`. Indicator and
row-error multiplier circuits use `O((E+V)*m*(N+1))` gates; each terminal
denominator has `O(L)` bits. Sorting and deduplication can use deterministic
comparison sorting, so full construction, output, and local verification
cost `O(2^N*poly(L))` bit operations. The final identity is checked by
replaying the supplied state and multiplier recurrences, not by generic
arithmetic-circuit identity testing. The exponential graph is part of the
certificate and of the runtime.

The ternary family has weights `3^i`, target `2*3^k`, and opposing inequality
rows to encode equality. Its first `k` original variables already give
`2^k` distinct states. With `k=floor(n/2)`, coefficient encoding length is
`Theta(n^2)`, so this explicit-state construction has superpolynomial output
on a family that also has a short direct ternary argument. This is a lower
bound only for the explicit partial-sum graph representation.

## Failed approaches and adversarial cases

- **Carry state without persistent item bits:** `3*x=1` has a low-bit choice
  `x=1` and a high-bit choice `x=0`, producing a spurious path. The corrected
  polynomial-valued transfer matrix uses the same `x` at all bit positions;
  its circuit is `x*(1+x)=x^2+x` on this example.
- **Fraction-field inverse:** `f=x-1` has the one-division-gate rational
  identity `f*(1/f)=1`, but `f` vanishes at the feasible Boolean point `x=1`.
  The missing denominator-domain check is the original decision problem.
- **Small modular filter:** weights `2M,3M` and target `M` have no exact
  solution, but all terms including the empty subset hit the target residue
  modulo `M`.
- **Large exact filters:** a root-of-unity order greater than the total range
  needs exponentially many evaluations when the range is exponentially large
  in its binary encoding. Evaluating the generating function at base
  `q>2^n` creates an integer with at least `W*log2(q)` bits.

These arguments refute the named shortcuts only. They do not establish a
general lower bound on compact arithmetic-circuit certificates.

No project tests were run because this session changed no executable code.
The counterexamples and constructions above are verified by the written
algebraic recurrences and exact arithmetic arguments, not by finite
experiments.

## Literature and provenance

The coNP-completeness statement uses the externally established NP-completeness
of binary Subset Sum; see Karp, [“Reducibility Among Combinatorial Problems”
(1972)](https://doi.org/10.1007/978-1-4684-2001-2_9), and the project's
[rank-one Subset Sum reduction](../../geometric/notes/16-log-delta-and-the-unrestricted-objective.md).
No number-theoretic or unproved PIT hypothesis is used. The randomized PIT
discussion is only a boundary: the direct certificate constructor supplies
local derivations and avoids it.

Reviewed prior work on one-variable and simultaneous Boolean-ideal
elimination, block/range certificates, symbolic gate/carry compilers, and the
gate-auxiliary p-simulation result. These established restricted bounds and
failed approaches are preserved; no active WIP was promoted to an established
result. No trusted evaluator, verifier, reference solver, candidate registry,
or verdict criterion was changed.

## Remaining questions

1. Can the polynomial-size carry-transfer predicate be given a deterministic
   polynomial-size zero derivation directly from coefficients, without
   solving the embedded subset-sum problem?
2. Can state indicators be represented and terminal contradictions proved
   without enumerating distinct partial sums?
3. Is there a certificate format with polynomially bounded output, a
   deterministic local verifier, and a direct constructor for arbitrary
   binary BIP no-instances?

The unrestricted construction and decision problems remain unresolved.
