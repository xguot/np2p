# Algebraic transfer from Subset Sum to unrestricted binary integer programming

Date: 2026-11-28

## Objective and status

The target problem is unrestricted binary integer programming (BIP), with
integer coefficients encoded in binary. The decision problem is whether

```text
there is x in {0,1}^n such that A x <= b.
```

Equalities and objective-threshold questions are included: replace an
equality by two inequalities, and encode `c^T x >= K` as the row
`-c^T x <= -K`. A deterministic polynomial-time algorithm for this problem
would imply `P = NP`; no such algorithm is established here. The results
below give exact algebraic encodings and state exactly where their bit
complexity remains exponential.

The useful transfer from the Subset Sum work is the separation of three
questions that are easy to conflate:

1. Does a representation use one consistent assignment across every
   constraint?
2. Does it represent integer equality without modular aliases?
3. Can the exact representation be manipulated in polynomial worst-case
   bit time?

The construction below answers the first two questions positively. It does
not answer the third.

## One product preserves the assignment across all rows

Write `A_i` for column `i` of `A` and use Laurent monomials
`y^v = product_j y_j^(v_j)`. For equality constraints, define

```text
F_A(y) = product_{i=1}^n (1 + y^(A_i)).
```

Expanding the product chooses exactly one of the two terms in factor `i`.
The term `1` means `x_i=0`; the term `y^(A_i)` means `x_i=1`. Thus

```text
F_A(y) = sum_{x in {0,1}^n} y^(A x),
[y^b] F_A(y) = #{x in {0,1}^n : A x = b}.
```

This is an exact identity over the integers. A variable choice contributes its
whole column vector, so the row equations cannot silently use different
assignments. Equal exponent vectors collect multiple assignments as a
coefficient; they do not make the count incorrect.

For inequalities, let

```text
l_j = sum_i min(0, A[j,i]),   h_j = sum_i max(0, A[j,i]).
```

If some `b_j < l_j`, the instance is infeasible. Otherwise put
`U_j = b_j - l_j` and add a bounded nonnegative slack variable `s_j`:
`A x + s = b`, with `0 <= s_j <= U_j`. Each feasible `x` has exactly one
slack vector, so

```text
F_(A,b)(y) = product_i (1 + y^(A_i))
              product_j (1 + y_j + ... + y_j^U_j)
[y^b] F_(A,b)(y) = #{x in {0,1}^n : A x <= b}.
```

The identity remains valid for signed coefficients. Its proof is direct:
`A x >= l` rowwise, so for any feasible `x`, the slack `b-Ax` lies in
`[0,U]`; conversely a term with exponent `b` gives `Ax+s=b` with `s>=0`.

This product is a compact *description*, not a compact coefficient
algorithm. The expanded support can contain exponentially many exponent
vectors.

## Deterministic assignment isolation

Introduce one marker variable `z` and define

```text
F_(A,b)(y,z) = product_i (1 + z^(2^(i-1)) y^(A_i))
                product_j (1 + y_j + ... + y_j^U_j).
```

Then

```text
[y^b] F_(A,b)(y,z) = sum_{x : A x <= b} z^code(x),
code(x) = sum_i 2^(i-1) x_i.
```

Binary expansion makes `code` injective on assignments. Each feasible
assignment therefore has a distinct monomial with coefficient one. This is
deterministic algebraic isolation, with marker exponents whose *bit lengths*
are `O(n)` and whose maximum numeric value is `2^n-1`.

The marker does not make feasibility easy. The coefficient polynomial can
have `2^n` terms and degree `2^n-1`. Reading its first nonzero term, or even
deciding whether it is zero, is still the hard operation. Evaluating at a
large integer to preserve all marker digits creates an integer with
exponentially many bits. Reducing modulo a small prime can cancel or alias
terms. Isolation makes assignments distinguishable; it does not locate a
feasible assignment.

Random small weights offer a different isolation guarantee: the
Valiant–Vazirani reduction isolates a satisfying witness with a probability
bound under randomized choices. It is a randomized reduction, not a
deterministic worst-case BIP algorithm, and it still requires a solver for the
isolated instance. See the [original paper](https://ics.uci.edu/~vazirani/ValVaz.pdf).

## Collision-free scalar encoding of all rows

The vector exponent can be converted to one integer exponent without modular
arithmetic. This is a useful exact transfer of mixed-radix carry reasoning.

For inequalities, use the equality-with-slack form above. The possible total
in row `j` lies in `[l_j, h_j+U_j]`, an interval of width

```text
D_j = h_j - l_j + U_j = sum_i |A[j,i]| + U_j.
```

Define positive weights

```text
W_1 = 1,
W_(j+1) = (2 D_j + 1) W_j,
E(v) = sum_j W_j v_j.
```

**Lemma (no alias on the feasible range).** If vectors `u` and `v` both lie
in the row box `[l_j, h_j+U_j]` and `E(u)=E(v)`, then `u=v`.

**Proof.** Let `d=u-v`, so `|d_j|<=D_j`. If `k` is the largest index with
`d_k != 0`, then `|d_k W_k| >= W_k`, while

```text
sum_(j<k) |d_j| W_j <= sum_(j<k) D_j W_j = (W_k - 1)/2 < W_k.
```

The largest nonzero coordinate cannot be canceled by lower coordinates.
Therefore `E(u)-E(v) != 0`, a contradiction. ∎

Consequently, the coefficient at `E(b)` in

```text
product_i (1 + z^(E(A_i)))
product_j (1 + z^W_j + ... + z^(U_j W_j))
```

is exactly the number of feasible BIP assignments. Signed `E(A_i)` give a
Laurent polynomial; multiply by
`z^C`, where `C = -sum_i min(0,E(A_i))`, to obtain an ordinary polynomial
and query exponent `E(b)+C`. If a row fails the preliminary bound
`b_j >= l_j`, return infeasible first.

This encoding eliminates cross-row and modular aliasing with a deterministic
construction. Its bit lengths are polynomial: `log W_j` is at most
`sum_(r<j) log(2D_r+1)`, and every `D_r` has polynomial bit length in the
input. But the *numeric degree* can be as large as a product of the row
ranges, which is exponential in the binary input length. A dense coefficient
array therefore remains exponentially long. The scalar map preserves every
distinct attainable vector total as a distinct exponent; on instances with
distinct assignment sums, such as paired-tag inputs, the sparse expansion
therefore has one term per assignment. Scalar encoding changes the exponent
labels but does not compress that support. A slack factor can be written
succinctly as the exact quotient
`(1-z^((U_j+1)W_j))/(1-z^W_j)` when `U_j` is numerically large; this compact
factor description still leaves coefficient extraction to solve.

For equality-only constraints, first reject any target with `b_j` outside
`[l_j,h_j]`, then set `U_j=0` and `D_j=sum_i |A[j,i]|` in the same lemma. A
convenient direct experimental implementation of the vector and scalar
identities is in
[`verify_bip_algebra.py`](../experiments/verify_bip_algebra.py).

## Exact vector states and their bit complexity

Order the variables and let `A_[k]` contain the first `k` columns. Define

```text
R_k = {A_[k] x : x in {0,1}^k}.
R_(k+1) = R_k union {v + A_(k+1) : v in R_k}.
```

For fixed remaining columns, two prefixes with the same vector sum have
identical feasible completions: for any suffix `y`, the full left-hand side
is `A_[k]x + A_>k y`, so it depends on the prefix only through `A_[k]x`.
Include the objective row as another constraint when solving a threshold
decision problem. This proves an exact, deterministic state recurrence for
general BIP.

The recurrence has at most `2^k` states at layer `k`. Each coordinate label
has polynomial bit length, but the number of labels need not be polynomial.
The paired-tag Subset Sum instances from the earlier work already produce
`2^(n/2)` distinct prefix sums; Subset Sum is a special case of this BIP
recurrence. Thus exact vector DP transfers correctness, not a polynomial
state bound. Its state equivalence theorem is scoped to this prefix DP; it is
not a lower bound against every possible algorithm on a fixed instance.

## Why the modular and finite-field variants do not close the gap

**One modulus is a relaxation.** For `a=[5,7,11]`, target `4`, and modulus
`8`, subset `{5,7}` has sum `12 == 4 (mod 8)` although no subset sums to 4.
The exact DFT identity is

```text
1/N sum_(k=0)^(N-1) omega_N^(-kt) product_i(1+omega_N^(k a_i))
  = sum_r [z^(t+rN)] product_i(1+z^a_i).
```

It sums all coefficients in a residue class. The earlier claim that the
aliasing noise is approximately `2^n/N` is only an expectation under a
uniform-residue model, not a worst-case theorem. The example above is a
worst-case false positive. A single exact cyclic transform needs a modulus
larger than the full exponent range; that modulus can have polynomial bit
length while its transform length is numerically exponential.

**Testing rows separately loses the shared assignment.** For one binary
variable, the two equations `x=0` and `x=1` each have a witness, but no one
assignment satisfies both. A positive answer from each independent row
filter does not establish a common witness. The vector product avoids this
error because each factor chooses the complete column `A_i` once.

**CRT removes only bounded aliases.** With `a=[1157,100,200]`, target 2,
and moduli 3, 5, 7, 11, the false witness 1157 is congruent to 2 modulo every
listed modulus because `1157-2=3*5*7*11`. If the product modulus exceeds the
entire possible sum range, this alias is excluded, but the associated state
space or transform has that product as its numerical size.

**Finite-field counts can cancel.** With two unconstrained binary variables,
the number of assignments is 4, which is 0 modulo 2 despite feasibility.
A prime larger than `2^n` prevents this particular count cancellation if
the exact coefficient has already been computed. It does not provide a
polynomial method for computing that coefficient. Likewise, a finite field
can test a hash of an assignment sum, but a small hash is not an exact
future-feasibility state.

These are deterministic counterexamples to the stated relaxations. They do
not rule out a new algebraic algorithm that proves an exact, polynomial-size
way to extract the coefficient.

## A finite-field indicator that keeps the variables coupled

For an equality system, let `g_j(x)=(A x-b)_j` and work in a prime field
`F_p`. Fermat's theorem gives the exact indicator

```text
delta_p(g) = 1 - g^(p-1) = 1 if g=0, and 0 otherwise.
N_p = sum_{x in {0,1}^n} product_j delta_p(g_j(x)) in F_p.
```

Each summand uses one whole assignment `x` in every row, so this avoids the
separate-witness error. It counts common assignments satisfying
`A x=b (mod p)`, modulo `p`. If a prime `p` is supplied with
`p > max_{j,x in {0,1}^n} |(A x-b)_j|`, then modular equality is equivalent
to integer equality for each assignment. If also `p>2^n`, the count modulo
`p` determines the exact number of integer solutions, since that count is at
most `2^n`.

This is an exact algebraic identity, but its displayed sum has `2^n` terms.
Expanding the indicator polynomial and reducing modulo `x_i^2-x_i` puts it
in the squarefree basis `x_S=product_{i in S}x_i`, which has `2^n` monomials.
Indeed, `sum_{x in {0,1}^n} x_S = 2^(n-|S|)`. A polynomial-size arithmetic
description of the indicators does not itself give a polynomial-time way to
apply this summation functional. Inequalities can be written with bounded
slacks, but their range indicators also need an exact representation.

Thus large characteristic can prevent both residual aliases and count
cancellation after the exact common-assignment count has been formed. It
does not remove the exponential summation step. The claim is conditional on
a suitable prime being supplied; constructing finite fields is not the
remaining BIP objective.

## Deterministic, randomized, and conditional status

| Method | Status | What it establishes |
|---|---|---|
| Vector generating product and exact vector DP | Deterministic, unconditional | Exact common-assignment semantics; the explicit support/state set can be exponential. |
| Mixed-radix scalar encoding | Deterministic, unconditional | No integer-vector alias within the proven range; polynomial exponent bit lengths, but potentially exponential degree and extraction work. |
| Powers-of-two assignment marker | Deterministic, unconditional | Every assignment gets a unique monomial; the marker range is exponential as a number. |
| Small-modulus / finite-field filter | Deterministic for chosen moduli | Necessary condition only; counterexamples above show false positives or count cancellation. |
| Fermat indicator sum | Exact for a supplied prime larger than the residual range and `2^n` | Counts common assignments without alias or count wrap, but the direct sum has `2^n` terms. |
| Valiant–Vazirani isolation | Randomized reduction | A unique-witness instance is obtained with inverse-polynomial success probability; this is not a worst-case deterministic solver. |
| Quadratic nonresidue construction in `number_theory_reopening.md` | Deterministic polynomial bit time under Dirichlet GRH | Constructs a degree-two irreducible over a supplied prime field. It supplies no BIP coefficient extractor. |

No randomized, conditional, or unconditional polynomial-time algorithm for
unrestricted BIP is claimed here.

## Worst-case complexity boundary

For one equality row, `F_A(z)=product_i(1+z^a_i)` is the Subset Sum counting
polynomial. Deciding whether `[z^t]F_A` is nonzero is NP-complete; computing
the coefficient is #P-hard. Therefore a deterministic polynomial-bit
coefficient extractor for these succinct products would solve the primary
problem (and an exact counting extractor would solve its counting analogue).
This is a conditional hardness statement about coefficient extraction, not
an unconditional proof that polynomial-time extraction is impossible.

The deliverable still missing for `P=NP` is a uniform deterministic
polynomial worst-case bit algorithm to decide nonzeroness and recover a
witness for this exact coefficient on unrestricted binary inputs. A compact
product, a prime bound, a unique marker, a short description of a graph, or
an experimentally small state set is not that algorithm.

The exact count coefficient is #P-hard because it includes #SubsetSum; the
counting complexity is summarized, with the parsimonious completeness
reference, by [Haase and Kiefer (2016)](https://archive.model.in.tum.de/um/bibdb/kiefer/16HK-IPL.pdf).

## Audit of the existing Subset Sum notes and code

The exact sum-state sufficiency proof and the fixed-target uniform-prefix
separation lemma transfer to vector sums as described above. Their scope is
the specified state model; neither rules out instance-specific algorithms.
The carry-DAG examples correctly expose assignment-identity loss in a
carry-only graph. The DFT implementation uses floating-point complex
arithmetic, so it is illustrative and not an exact arithmetic proof; the
alias identity itself is exact. Its reported `2^n/N` noise estimate is a
random-residue heuristic and should not be described as a universal SNR
bound.

The old three-frontier section in `theory.org` is experimental, not a
complexity theorem. Value-DP memory growth, a low-density LLL success rate,
and finite samples of solver behavior do not prove an exponential hard core
or rule out polynomial algorithms. Likewise, a short non-hypercube lattice
kernel vector defeats a uniqueness argument but does not prove that every
LLL run returns that vector.

One prior verification harness also used a generic `Counterexample found`
label when its state-count profiles differed. The exact-sum and
identity-carry DAGs can have different node counts while agreeing on
acceptance, so the harness now reports decision mismatches, state-profile
differences, same-sum failures, and carry-formula failures separately. An
interrupted run of the old 5,000-instance script printed that generic label;
it did not establish 5,000 counterexamples to the sufficiency theorem.

The new algebra verifier checked 105,840 exhaustive tiny signed BIP cases
(matrix shapes through 2-by-2, coefficients in `[-2,2]`, targets in
`[-4,4]`) and 300 additional random cases for each of equality and
inequality constraints. Vector and mixed-radix coefficient counts matched
brute force; Fermat-indicator counts also matched for the equality cases
using `p=17` in the exhaustive sweep and `p=257` in the random sweep. These
finite checks validate the implementation on those inputs; the proofs above
establish the identities for all inputs.

## External claimed resolution checked during this pass

A recent arXiv manuscript claims a polynomial-time Subset Sum solver and
`P=NP` ([Bollepalli, *Geometry of the Subset Sum Problem—Part I*](https://arxiv.org/abs/2510.24806)). In its proof of Proposition 9.45, it bounds the number of prefixes reaching a middle configuration by `mu_0^r`, bounds the number of suffixes leaving it by `mu_0^(k-r)`, and then uses the smaller of these bounds to upper-bound complete zero paths. For paths through a fixed middle configuration, the direct generic bound is the **product** of prefix and suffix counts, because each compatible prefix can pair with each compatible suffix. The smaller bound does not follow from the two separate estimates. A layered graph with `2^r` prefixes and `2^r` suffixes meeting at one state has `2^(2r)` complete paths through that state, not at most `2^r`.

This identifies a gap in that stated argument; it is not presented as a proof that the claimed theorem is false unless the manuscript supplies an additional property that enforces injective pairing. Since its subsequent polynomial graph-size bound uses Proposition 9.45, that bound needs an independent proof before the P=NP claim can be relied on.

## Source Git provenance

The source archive's history is preserved in
[`../provenance/subset-sum-research.bundle`](../provenance/subset-sum-research.bundle).
It contains the original `main` ref at `e3c285d` and its parent checkpoint
`b037e96`. The migrated notes are reviewed copies; consult the bundle for
the exact source snapshots and commit metadata.
