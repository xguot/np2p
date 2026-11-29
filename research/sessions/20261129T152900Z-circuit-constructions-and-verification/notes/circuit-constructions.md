# Circuit constructions for binary feasibility: what verifies, what decides, and where the two differ

Session `20261129T152900Z-circuit-constructions-and-verification`. Claims use
the labels of `research/PROTOCOL.md`. No `P = NP` claim is made. The session
reviews the compact-certificate work of sessions `20261129T133305Z` and
`20261129T140645Z`, corrects two of its scope claims, and then builds two
constructions: an explicit polynomial-size certificate circuit with exact
polynomial-time verification on bounded-distinct-value instances, and a
linear-time exact decision procedure for a class whose reachable set needs
exponentially many pieces in every representation studied in this repository.

## 1. What the reviewed work claimed

Two sessions established the following, which this session re-derived and
checked independently.

- **Unit criterion.** For `f(x) = a.x - t` and the Boolean quotient ring
  `R = Z[x]/(x_i^2 - x_i)`, `f` is a unit of `R` exactly when the instance is
  infeasible, and then its multilinear inverse `h` satisfies `f h = 1` and
  `h(p) = 1/f(p)` at every cube point `p`.
- **Density.** For `a = (2, 3, 2, ..., 2)` and target `1`, the multilinear
  inverse has all `2^n` squarefree coefficients nonzero, with the closed form
  `c_S = (-1)^{|S|+1} (1 + integral_0^1 (1 - prod_{i in S}(1 - u^{a_i}))/u^2 du)`.
- **Circularity.** The only compact description offered for `h` was `1/f`
  itself, which presupposes invertibility, so the route supplied no
  construction.
- **Not a circuit bound.** The `2^n` support count bounds expanded monomial
  lists, not arithmetic circuits.

Sections 2 and 3 confirm all four, then record two corrections: the density
formula is tied to the target `1`, and the claim that randomised
polynomial-time verification is available for these certificates is false.
Section 4 supplies the construction that the reviewed work left open. Section
5 supplies the decision procedure.

## 2. Independent verification

**Theorem 1 (unit criterion).** Let `a` be positive integers, `t >= 0`, and
`f(x) = sum_i a_i x_i - t`. In `R = Z[x_1..x_n]/(x_i^2 - x_i)`, `f` is a unit
if and only if no binary point satisfies `a.x = t`. The inverse is unique in
multilinear form and equals `1/f(p)` at each cube point.

*Proof.* `R` is a free `Z`-module with basis the squarefree monomials, so it is
isomorphic to the ring of all functions `{0,1}^n -> Z` by evaluation, both
sides being free of rank `2^n`. A function is a unit of that ring exactly when
it vanishes nowhere. And `f(p) = 0` exactly for those `p` whose support sums to
`t`, so `f` is a unit exactly when there is no such `p`. The multilinear
representative is unique because the reduction `x_i^2 -> x_i` is confluent and
produces a unique squarefree normal form, and evaluating `f h = 1` at `p` gives
`h(p) = 1/f(p)`. Square.

The session verifier checks Theorem 1 by exact rational arithmetic on every
multiset with at most seven elements of value at most seven and every target,
84084 pairs: the inverse exists exactly on the infeasible pairs, and the orbit
table of Section 4 is empty exactly on the feasible pairs.

**Theorem 2 (closed form, restated with its scope).** Fix the target `1`. For a
squarefree `S`, the coefficient of `x_S` in `h` is

```text
c_S = (-1)^(|S|+1) (1 + integral_0^1 (1 - prod_{i in S}(1 - u^{a_i})) / u^2 du).
```

The formula requires `a_i >= 2` for every `i` in `S`.

*Proof.* Expanding `1/f` on the cube and applying Möbius inversion over the
subset lattice gives `c_S = sum_{T subset S} (-1)^(|S|-|T|)/(sum_{i in T} a_i - 1)`.
The identity `1/(m-1) = integral_0^1 u^{m-2} du` for `m >= 2` turns the sum into
the displayed integral after expanding the product, and the substitution is
valid exactly when every partial sum is at least two, which holds when every
`a_i >= 2`. Square.

Verification: the closed form matches the Möbius-inverted inverse exactly on
every multiset with at most seven elements of value between two and seven, and
the support is full for `(2, 3, 2, ..., 2)` at target one up to ten elements.

**Correction 1 (scope of the density theorem).** The closed form is derived for
the target `1`; it is not a formula for general `t`, because the identity
`1/(m-t) = integral u^{m-t-1}` degenerates at `t = 1`. More importantly, on the
family `(2, 3, 2, ..., 2)` with target `1` the instance is infeasible because
every coefficient exceeds the target, which is visible in `O(n)` time from the
minimum coefficient. So the density theorem concerns an instance for which no
certificate is needed, and it does not bear on the cost of certifying
nontrivial infeasibility. This does not weaken the theorem, which is correct as
stated; it restricts what the theorem can be used to argue.

**Correction 2 (verification is not available for free).** The reviewed work
states that randomised polynomial-time verification of a circuit certificate is
available by evaluating at random points over a large field. That is not
correct for this certificate format, for two independent reasons.

**Theorem 3 (cube identity testing is coNP-complete).** Let `CUBE-ZERO` be the
problem: given an arithmetic circuit `D` over the integers with variables
`x_1..x_n`, decide whether `D(p) = 0` for every `p` in `{0,1}^n`. Then
`CUBE-ZERO` is coNP-complete.

*Proof.* Membership: guess `p`, evaluate `D(p)` in time polynomial in the
circuit size, and accept the complement when `D(p) != 0`. Hardness: given a CNF
formula with clauses `C_1..C_m`, build

```text
D = prod over clauses C of ( 1 - prod over literals L of C of (1 - L) ),
```

where the literal `x_j` denotes the variable and `not x_j` denotes `1 - x_j`.
For a cube point `p`, each inner product is `1` exactly when no literal of the
clause is true and `0` otherwise, so the outer factor is `1` exactly when `p`
satisfies the clause. Hence `D(p) = 1` exactly when `p` satisfies every clause,
and `D` vanishes on the cube exactly when the formula is unsatisfiable. The
circuit has one gate per literal occurrence per clause plus `O(m)` gates.
Square.

So a general circuit identity on the cube cannot be checked by any randomised
polynomial-time procedure unless `coNP` is contained in `BPP`. Polynomial
identity testing over a large field does not apply either: the identity is
required only on `{0,1}^n`, so a circuit that differs from `h` off the cube, or
whose multilinear reduction is expensive to form, is not tested by field
evaluation.

**Theorem 4 (sampling is unsound).** A verifier that samples `k` uniform cube
points and checks `f(p) h(p) = 1` accepts a feasible instance with `s` solutions
with probability `(1 - s/2^n)^k`. For instances with one solution this is at
least `1 - k/2^n`, so polynomially many samples accept with probability
`1 - O(poly(n)/2^n)`.

*Proof.* The check passes at a sampled point exactly when `p` is not a solution.
Independent uniform samples avoid the solution set with probability
`(1 - s/2^n)^k`, and the union bound gives the stated form. Square.

The verifier reports the exact fraction for the powers of two: one solution and
`2^{-n}` detection probability, so at `n = 24` a per-sample check succeeds with
probability below `6 * 10^{-8}`.

The correct conclusion is sharper than the reviewed note's: verification is not
merely of unknown complexity, it is `coNP`-hard in general, so any usable
certificate must have structure that makes the identity checkable. Section 4
supplies such a structure.

## 3. Where the reviewed claims stand

- Unit iff infeasible: proved, and verified independently on 84084 pairs.
- Unique multilinear inverse equals `1/f`: proved and verified.
- Closed-form coefficients at target one: proved and verified; requires every
  `a_i >= 2` in the support.
- Full `2^n` support on `(2,3,2,...,2)` at target one: verified to `n = 10`.
- "Density implies no compact circuit": refuted as an implication, because a
  quadratic-size circuit exists (Theorem 5).
- "Randomised polynomial-time verification is available": refuted
  (Theorems 3 and 4).
- "No construction in the reviewed session": confirmed, and Section 4 supplies
  one for a class.

## 4. A compact certificate circuit that verifies exactly in polynomial time

**Theorem 5 (orbit certificate).** Let `a` be positive integers with distinct
values in `k` classes of sizes `m_1, ..., m_k`, and let `N = prod_j (m_j + 1)`.
Let `G` be the product of the symmetric groups acting inside the classes, and
suppose the instance is infeasible, so the inverse `h` exists.

1. `h` is invariant under `G`.
2. `h` is determined by one value per orbit, `h_O = 1/(a.r_O - t)` at the
   representative `r_O` choosing the first `d_j` indices of class `j`.
3. `f h = 1` on the cube if and only if `(a.r_O - t) h_O = 1` for every orbit,
   so verification costs `O(N n)` ring operations and no cube enumeration.
4. `h = sum over profiles d of alpha(d) prod_j e_{d_j}(X_j)`, where `e_d` is the
   elementary symmetric polynomial of degree `d` in the variables of one class
   and `alpha = M^{-1} h_O` for the triangular matrix
   `M[d', d] = prod_j C(d'_j, d_j)`. This is an arithmetic circuit with
   `sum_j m_j(m_j+1)/2 + N k` gates and coefficients of polynomial bit length.
5. `N >= 2^k`, so the construction is polynomial-size only for `k = O(log n)`.

*Proof.* (1) Each permutation of `G` fixes `f`, since it permutes variables with
equal coefficients; applying the induced automorphism to `f h = 1` gives
`f sigma(h) = 1`, and uniqueness of the multilinear inverse gives
`sigma(h) = h`.

(2) and (3): `a.x` and `h` are `G`-invariant, so `f h - 1` is too, hence
constant on each orbit; it vanishes on an orbit exactly when it vanishes at one
point of it.

(4) A `G`-invariant multilinear polynomial is a linear combination of the
products `prod_j e_{d_j}(X_j)`. Indeed, at a cube point whose class counts are
`d'`, that product equals `prod_j C(d'_j, d_j)`, which is zero unless `d <= d'`
componentwise and equals one when `d = d'`. The matrix `M` is therefore
triangular with unit diagonal and invertible, so `alpha = M^{-1} h_O` exists and
is unique; the claimed expansion reproduces `h` at every cube point and is
multilinear, hence is `h`. The gate count is one multiply-add per pair in the
elementary-symmetric recurrence plus one product of `k` terms and one addition
per profile. Bit lengths: `M` is unit triangular, so `det M = 1` and `M^{-1}` is an
integer matrix whose entries are signed minors of `M`. The entries of `M` are at
most `2^n`, so every minor is at most `(sqrt(N) 2^n)^N` by Hadamard's bound, a
bit length polynomial in `N` and `n`; `h_O` has denominator `|a.r_O - t|`,
polynomial in the input length. Products and sums keep the bit length
polynomial.

(5) Every `m_j >= 1`, so `m_j + 1 >= 2`. Square.

**Consequence for the reviewed reading.** On `a = (2, 3, 2, ..., 2)` with target
one, the monomial support is `2^n` while `N = 2(m+1) = 2n` and the gate count is
`O(n^2)`. The verifier records 131072 nonzero coefficients against 205 gates at
`n = 17`, and checks the orbit certificate exactly at every size up to `n = 17`.
So the support bound is not an obstruction to a compact circuit, exactly as the
reviewed Corollary 2.2 anticipated, and this section replaces that observation
with an explicit construction.

**What this does not do.** It does not decide anything. Constructing the
certificate requires knowing that no orbit value `a.r_O - t` vanishes, which is
the same information as the answer on this class, and that information is
obtained by enumerating the `N` orbits. The certificate route therefore adds a
compact *proof object* and a cheap *checker*; it adds no decision power beyond
the enumeration it presupposes. Section 5 is where decision power is gained.

## 5. A class decided in linear time whose reachable set has exponential description length

**Theorem 6 (mixed-radix capacity structure).** Let `r_1, ..., r_{K-1} >= 2` and
let `c_1, ..., c_K` satisfy `1 <= c_i <= r_i - 1` for `i < K`. Put
`w_1 = 1` and `w_{i+1} = r_i w_i`, and let `a` be the multiset containing `c_i`
copies of `w_i`. Then

1. `R(a) = {sum_i d_i w_i : 0 <= d_i <= c_i}` and `|R(a)| = prod_i (c_i + 1)`;
2. writing `d_i(t) = (t div w_i) mod r_i` for `i < K` and `d_K(t) = t div w_K`,
   the target `t` is reachable exactly when `d_i(t) <= c_i` for every `i`;
3. membership costs `O(K)` integer operations, and the extreme reachable value
   in an interval costs `O(K)`;
4. the witness is the digit vector, and it is unique.

*Proof.* (1) A sub-multiset is determined by its multiplicities `d_i`, and it
contributes `sum_i d_i w_i`. For injectivity, suppose two distinct admissible
vectors give the same value and let `i` be the largest index at which they
differ; then `(d_i - d'_i) w_i = sum_{j<i} (d'_j - d_j) w_j`, whose right side
is bounded in absolute value by `sum_{j<i} c_j w_j <= sum_{j<i} (r_j - 1) w_j =
w_i - 1 < w_i`, forcing `d_i = d'_i`, a contradiction. So the map is injective
and the cardinality is the number of vectors.

(2) If `t` is reachable then `t = sum_i d_i w_i` with `d_i <= c_i`, and reducing
that equation by the mixed-radix representation gives `d_i(t) = d_i`, since
`d_i <= c_i <= r_i - 1` are legal mixed-radix digits. Conversely, if every
`d_i(t) <= c_i`, then the vector `(d_1(t), ..., d_K(t))` is admissible and sums
to `t`, because the mixed-radix expansion reproduces `t`.

(3) Each digit is one division and one remainder, so `K` digits cost `O(K)`
operations. For the extreme, walk the digits of the bound from the most
significant one; the largest admissible value at most `hi` is either `hi`
itself when all its digits are admissible, or is obtained by lowering the first
inadmissible or lowered position and filling every lower position with its
capacity. Every case is examined once, so the walk is `O(K)`. The verifier
checks this exhaustively against enumeration.

(4) The digit vector is the unique admissible vector summing to `t`, by the
injectivity in (1). Square.

**Theorem 7 (exponential reachable-set description).** Let `b >= 3`,
`r_i = b` and `c_i = 1` for all `i`, so `a = (1, b, b^2, ..., b^{K-1})`. Then
`|R(a)| = 2^K`, `R(a)` contains no three-term arithmetic progression, and the
minimum number of arithmetic progressions whose union is `R(a)` is exactly
`2^{K-1}`.

*Proof.* The reachable set is the set of numbers whose base-`b` digits lie in
`{0,1}`. For the progression claim, suppose `x, y, z` are in the set and
`x + z = 2y`. In base `b >= 3` the digits of `x + z` are `x_i + z_i`, each in
`{0,1,2}`, with no carry, and the digits of `2y` are `2 y_i`, each in `{0,2}`,
again with no carry. Digit-wise equality forces `x_i + z_i = 2 y_i`. If
`y_i = 0` then `x_i = z_i = 0`, and if `y_i = 1` then `x_i = z_i = 1`. Hence
`x = z = y`, so the set contains no nontrivial three-term progression. Every
progression inside a set with no nontrivial three-term progression has at most
two elements, so at least `|R|/2 = 2^{K-1}` progressions are needed. For the
upper bound, every element of `R` has leading digit `0` or `1`; the pairs
`{y, y+1}` with `y` ranging over the elements of `R` whose leading digit is `0`
are disjoint, each is a progression, and their union is `R`, giving `2^{K-1}`.
Square.

**Corollary (decision power is not representation length).** The family of
Theorem 7 is decided in `O(K)` integer operations by Theorem 6, while its
reachable set needs `2^{K-1}` interval components and (by the previous session's
argument, reproduced here) the same number of progressions of any difference.
The family's multilinear inverse is also almost fully supported: the verifier
records `2^n - 1` nonzero coefficients for `(1, 3, 9, ..., )` at target two. So
exponential representation length in each of the three senses studied in this
repository coexists with linear-time decision.

The verifier records the numbers: at `K = 80` the reachable set has `2^80`
elements and needs `2^79` components, while a decision takes about ten
microseconds.

**Theorem 8 (the class extends the existing structured solvers).** The multiset
`(1, 1, 5, 5)` satisfies the hypotheses of Theorem 6 with `r_1 = 5`,
`c_1 = c_2 = 2`, but the repository's `superincreasing_greedy` declines on it,
because that solver requires each coefficient to exceed the sum of all smaller
ones and `1` does not exceed `1`. The radix solver decides it in `O(1)`.

*Proof.* `w_1 = 1`, `w_2 = 5`, `r_1 = 5 >= max(2, c_1 + 1) = 3`, so Theorem 6
applies. The greedy candidate sorts to `(1, 1, 5, 5)` and rejects at the second
element because `1 <= 1`. Square.

## 6. What the session establishes and what it does not

**Established.**

- The reviewed unit criterion, uniqueness, closed form, and support claims are
  correct; the closed form is target-one-specific and needs `a_i >= 2`.
- General circuit identity testing on the cube is `coNP`-complete, and sampling
  verifiers are unsound when solutions are rare (Theorems 3, 4).
- On bounded-distinct-value instances the inverse has an explicit circuit with
  `O(sum_j m_j^2 + N k)` gates, constructible and verifiable in polynomial time
  without cube enumeration or reachable-set expansion (Theorem 5).
- The mixed-radix capacity class is decided in linear time, its witness is
  unique, and its reachable set has exponential description length in every
  sense used in this repository (Theorems 6, 7).
- The class strictly contains instances that the existing superincreasing solver
  declines (Theorem 8).

**Not established.**

- No polynomial-time algorithm for unrestricted BIP. The radix class is decided
  by exploiting a product structure that general instances do not have; the
  general two-row instance remains the hard case.
- No `P = NP` conclusion, and none is implied by the certificate discussion:
  Theorem 5 is a verification result on a class, and by the reviewed Theorem 1 a
  complete polynomial-time certificate scheme would be the objective itself.
- No claim that the orbit construction extends beyond bounded distinct values.
  `N >= 2^k` is the exact limit of the method, and it coincides with the known
  enumeration bound, which is the honest finding of Section 4.
- No claim of novelty in the literature for orbit reduction or mixed-radix
  digit reading, both of which are elementary; the specific combination, the two
  corrections, and the separation are what this session records.

## 7. Computational evidence

`verify_circuit_constructions.py` runs with exact integers and rationals, exits
zero, and reports:

- 84084 `(multiset, target)` pairs confirming the unit criterion and the
  orbit-table emptiness criterion;
- the closed form matching the Möbius-inverted inverse on every multiset with
  at most seven elements of value between two and seven at target one;
- full support on `(2, 3, 2, ..., 2)` at target one up to ten elements;
- orbit certificate acceptance and single-entry tamper rejection on the
  symmetry families, and basis-expansion equality with the inverse at every cube
  point for four families and every infeasible target;
- 1765240 exhaustive decision, extreme, and witness checks over 11110
  mixed-radix families;
- three-term-progression freeness of the digit sets for bases three, four, and
  five up to depth six, and the exact minimum progression cover `|R|/2` up to
  depth four;
- the candidate through the trusted evaluator on standard families, on equality
  forms, on a signed direction, and on a 60-column instance whose target has 91
  bits, where the reference is unavailable and the witness is checked directly;
- the evaluator experiment over 41 instances: the capacity solver decides six
  and declines thirty-five with `unknown`, which is the expected behaviour of a
  class solver, and it produces no wrong answer.

Reproducible evaluator configuration:
`experiments/circuit-constructions.json` with its recorded run.

## 8. Next steps

- The orbit construction is limited by `N >= 2^k`. A construction that beats it
  must find a smaller invariant ring, for example by exploiting a group larger
  than the value-class symmetry, or a representation that is not invariant-based
  at all.
- The radix class is limited by its product structure. A natural question is
  whether a *perturbed* product structure, for example `w_{i+1} = r_i w_i + s_i`
  with small `s_i`, admits a digit-like decision; the gap lemma of the previous
  session suggests the perturbation can be absorbed only while the offsets stay
  below the next weight.
- Theorem 3 says verification must exploit structure. Characterising which
  certificate structures give polynomial-time exact checking is the concrete
  replacement for "polynomial identity testing is open", and it is the question
  a future construction should answer.
