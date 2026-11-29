# Corrections and block circuits: rings, cube identities, and where the obstruction actually lives

Session `20261129T155455Z-ring-correction-and-block-circuits`. Claims use the
labels of `research/PROTOCOL.md`. No `P = NP` claim is made. This session
corrects three claims from session `20261129T152900Z`, proves a reframing that
makes the circuit question precise, and adds a decision procedure that covers
instances where orbit enumeration is exponentially large.

Everything below about the previous session refers to branch
`research/session/20261129T152900Z-circuit-constructions-and-verification`,
whose note is preserved unmodified there. The corrected statements here
supersede it.

## 1. Correction: the coefficient ring

The previous session stated the unit criterion over `Z`:

> `f` is a unit of `Z[x]/(x_i^2 - x_i)` exactly when the instance is
> infeasible.

That is false as written, and the gap is not cosmetic.

**Theorem 1 (the quotient ring).** Let `A = Z[x_1..x_n]/(x_i^2 - x_i)`.

1. `A` is a free `Z`-module with basis the `2^n` squarefree monomials.
2. The evaluation map `p -> (p(v))` for `v` in `{0,1}^n` is a ring
   isomorphism `A -> Z^{2^n}`.
3. The units of `A` are exactly the polynomials `p` with `p(v) in {-1, +1}`
   for every cube point `v`.

*Proof.* (1) and (2) together, by induction on the number of variables. In one
variable, `x_1^2 - x_1 = x_1 (x_1 - 1)` and the two factors are comaximal
because `x_1 - (x_1 - 1) = 1`, so the Chinese remainder theorem gives

```text
Z[x_1]/(x_1^2 - x_1) = Z[x_1]/(x_1) x Z[x_1]/(x_1 - 1) = Z x Z.
```

Tensoring over `Z` with the one-variable quotient for `x_2`, and iterating,
gives `A = Z^{2^n}` as a ring. Under that identification the squarefree monomial
`x_S` maps to the indicator of `S`, so those `2^n` elements form a basis, which
is (1); the identification is (2). (3) A unit of a product of rings is a tuple
of units, and the units of `Z` are `{-1, +1}`. Square.

**Corollary 1.1 (the previous statement is false).** Take `a = (2, 3)` and
`t = 1`. The instance is infeasible, but `f = 2x_1 + 3x_2 - 1` takes the values
`-1, 1, 2, 4` on the cube, so `f` is not a unit of `A`. Its inverse in the
rational quotient is

```text
h = -1 + 2 x_1 + (3/2) x_2 - (9/4) x_1 x_2,
```

whose coefficients do not all lie in `Z`.

**Theorem 2 (the correct criterion over a field).** Let `F` be any field and
`A_F = F[x]/(x_i^2 - x_i)`. Then `f` is a unit of `A_F` if and only if the
instance is infeasible, and then the multilinear inverse is unique and equals
`1/f(v)` at each cube point `v`.

*Proof.* Theorem 1 holds with `Z` replaced by `F`, since the Chinese remainder
argument is ring-theoretic. A unit of `F^{2^n}` is a tuple of nonzero elements,
and `f(v) = 0` exactly when the support of `v` sums to `t`. Uniqueness is the
unique squarefree normal form. Square.

So the criterion that the previous session used, and that I verified there with
exact rational arithmetic, is a statement over `Q`. The verification did not
catch the error because `Fraction` arithmetic computes in `Q`; the stated ring
was wrong, not the computation.

**What the integral version buys.** The integral statement is strictly
stronger and is *not* about feasibility:

```text
f is a unit of Z[x]/(x_i^2 - x_i)  <=>  |f(v)| = 1 for every cube point.
```

The verifier checks the implication on 16632 `(multiset, target)` pairs, with
12494 cases where the integral criterion fails while the field criterion holds, and records that `(2,)` at target one is an
integral unit while `(2, 2)` and every longer all-two family is not. The
integral route is therefore useless as a feasibility certificate, which is a
second reason to work over `Q`.

## 2. Correction: cube identity testing is not formal polynomial identity testing

The previous session claimed that randomised polynomial-time verification of a
circuit certificate is unavailable, and supported it by proving that identity
testing on the Boolean cube is `coNP`-complete. The theorem is right; the
framing conflated two different problems, and the distinction is what the
constructive direction needs.

Define two decision problems for an arithmetic circuit `D` with `n` variables:

```text
CUBE-ZERO(D):  D(v) = 0 for every v in {0,1}^n          (identity on the cube)
PIT(D):        D = 0 as a formal polynomial            (identity over F[x])
```

**Theorem 3 (`CUBE-ZERO` is `coNP`-complete).** Membership is immediate.
Hardness: from a CNF with clauses `C`, build

```text
D = prod over C of ( 1 - prod over literals L of C of (1 - L) ),
```

where a negative literal `not x_j` denotes `1 - x_j`. At a cube point the inner
product is one exactly when no literal of the clause holds, so the clause
factor is one exactly when the clause is satisfied, and `D(v) = 1` exactly when
`v` satisfies every clause. Hence `D` vanishes on the cube exactly when the
formula is unsatisfiable, and the circuit has one gate per literal occurrence.

**Theorem 4 (`PIT` is not the same problem).** `PIT` over a field of zero
characteristic is in `coRP` by the Schwartz-Zippel bound: evaluating at a
uniform point of `S^m` with `|S| >= 2d` detects a nonzero polynomial of degree
at most `d` with probability at least `1/2`. `CUBE-ZERO` is `coNP`-complete by
Theorem 3. If `CUBE-ZERO` were in `BPP` then `coNP` would be contained in
`BPP`. Since `PIT` is in `coRP` and is not known to be `coNP`-hard, the two
problems are different.

**Theorem 5 (the two coincide on multilinear-form circuits).** Suppose `D` is
written as a `Z`-linear combination of squarefree monomials, `D = sum_S c_S x_S`,
with no repeated variable inside any term. Then

```text
D(v) = 0 for every v in {0,1}^n   <=>   c_S = 0 for every S.
```

*Proof.* Evaluating `x_S` at the indicator of `T` gives `[S subseteq T]`. The
matrix `([S subseteq T])` is triangular with unit diagonal in any linear order
that extends inclusion, hence invertible, so the values at the cube determine
the coefficients and vanishing everywhere forces every `c_S = 0`. Square.

**Consequence, and the correction.** All of the hardness lives in the
*reduction modulo* `x_i^2 - x_i`. If a circuit is already in multilinear
normal form, cube testing is formal identity testing and inherits the `coRP`
algorithm. If it is not, reducing it can fill the whole monomial basis: the
verifier records, for the Codex family at `n = 16`, a circuit with 17 gates
whose multilinear normal form has 65536 nonzero coefficients. So the honest
statement is:

> Verification of a circuit certificate is hard for exactly one reason: the
> verifier is handed a circuit that is not in multilinear normal form, and
> computing that normal form can cost `2^n`. It is not hard because identity
> testing is hard; it is hard because the cube identity is a weaker object than
> the formal one and cannot be tested by random evaluation.

This also restores the reviewed session's `2^n` support theorem to its natural
role: it is a statement about the cost of the *normal form*, not about
circuit size.

## 3. Correction: the orbit bound, refined

The previous session stated `N = prod_j (m_j + 1) >= 2^k` and concluded that
the orbit method is polynomial "only for `k = O(log n)`". The lower bound is
right and the conclusion was wrong, because `2^k` bounds `N` from below.

**Theorem 6 (exact orbit maximum).** Let `m_1, ..., m_k >= 1` with
`sum_j m_j = n`, and `N = prod_j (m_j + 1)`. Then

```text
2^k <= N <= ((n + k)/k)^k,
```

and the upper bound is attained exactly when the `m_j` differ by at most one.

*Proof.* `m_j >= 1` gives `m_j + 1 >= 2`, hence the lower bound. For the upper
bound put `t_j = m_j + 1 >= 2`; then `sum_j t_j = n + k` and the
arithmetic-geometric mean inequality gives `prod_j t_j <= ((n+k)/k)^k`, with
equality exactly when all `t_j` are equal. Square.

**Corollary 3.1 (the correct classification).**

```text
k = O(1)          N <= (n + 1)^k = poly(n)
k = Theta(log n)  log N <= log n * log(1 + n/log n) = Theta(log^2 n),
                  so N = n^{Theta(log n)} is super-polynomial
k = n             N = 2^n exactly.
```

So the orbit construction is polynomial for *bounded* numbers of distinct
values, quasi-polynomial at `k = Theta(log n)`, and exponential at `k = n`. The
previous session's "logarithmic" threshold was an error in the direction of the
inequality.

**Theorem 7 (coefficient barrier in this basis).** In the basis
`prod_j e_{d_j}(X_j)` the expansion `h = sum_d alpha_d prod_j e_{d_j}` has
exactly `N` coefficients, and `alpha = M^{-1} h_O` with `M` unit triangular, so
no coefficient is forced to vanish by triangularity. The verifier records that
all `N` coefficients are nonzero for `(2, 3, 2, 2)` at target one. Any
representation *in this basis* therefore needs `Omega(N)` coefficients, and
Theorem 6 shows that is exponential at `k = Theta(n)`.

This is a barrier for the basis, not for circuits, and Section 4 shows the
basis is not the right object.

## 4. The reframing: circuit size is never the obstruction

**Theorem 8 (universal linear-size certificate circuit).** For every instance
with `t` not a subset sum of `a`, the rational function

```text
h(x) = 1 / (a.x - t)
```

is the multilinear inverse over `Q`, and it is computed by a circuit with
`n - 1` additions for the linear form, one subtraction, and one division: at
most `n + 1` gates.

*Proof.* `a.x - t` is a linear form, built with `n - 1` additions. The
subtraction and the reciprocal give `h`. That `h` is the inverse follows from
Theorem 2: at each cube point `a.v - t` is a nonzero rational, and
`(a.x - t) * h = 1` holds as an identity of rational functions, hence on the
cube. Square.

**Consequence.** Compact circuits exist for *every* instance, so "find a compact
arithmetic circuit" is not the research problem. The obstruction is entirely in
the second half of the usual pair of requirements: *verifying* that the
division is defined on the cube. By Theorem 5 the verifier can do that in
polynomial time exactly when it has a polynomial-time way to see that
`a.x != t` on the cube, which is the original question.

The verifier records the sizes: at `n = 16` the universal circuit has 17 gates,
the orbit circuit has 1048592 gates, and the multilinear normal form has 65536
coefficients. The universal circuit is smaller than every structured
alternative by orders of magnitude, and it is also useless on its own, because
verifying it is the problem.

So the productive question is: **for which classes of instances can the
non-vanishing of `a.x - t` on the cube be certified in polynomial time?** Each
positive answer is a decision algorithm. Sections 5 is one such answer, and it
is strictly larger than what the previous session had.

## 5. A new class: hierarchical block decomposition

**Theorem 9 (block digit walk).** Let `a` be a nonnegative multiset partitioned
into blocks `A_1, ..., A_D`, with weights `w_1 = 1`, `w_j | w_{j+1}`, and, for
`j < D`,

```text
(C1)  w_j divides every element of A_j;
(C2)  sum of A_j  <  w_{j+1}.
```

Write `R_j = { sum_{i in A_j} (a_i / w_j) x_i : x in {0,1}^{|A_j|} }` and
`M_j = w_{j+1}/w_j`. Then

1. `R(a) = { sum_j w_j s_j : s_j in R_j }` and the representation is unique, so
   `|R(a)| = prod_j |R_j|`;
2. `t` is reachable if and only if the walk

```text
state := t
for j = 1 .. D-1:
    s_j := state mod M_j
    if s_j not in R_j: return NO
    state := (state - s_j) // M_j
return YES iff state in R_D
```

   returns YES;
3. the walk costs `D` membership queries, and the extreme reachable value in an
   interval costs `O(D)` block-level queries;
4. the witness is the digit vector, and it is unique.

*Proof.* (1) A subset of `a` splits uniquely into one subset per block, so
`R(a)` is the Minkowski sum of the `w_j R_j`. For uniqueness suppose
`sum_j w_j s_j = sum_j w_j s'_j` with `s_j, s'_j in R_j`, and let `j` be the
largest index with `s_j != s'_j`. Then
`(s_j - s'_j) w_j = sum_{i<j} w_i (s'_i - s_i)`, whose right side is bounded in
absolute value by `sum_{i<j} w_i |R_i| <= sum_{i<j} sum_{a in A_i} a < w_j` by
(C2), contradicting `s_j != s'_j` because the left side is a nonzero multiple
of `w_j`.

(2) Reducing `t = sum_j w_j s_j` modulo `w_2 = M_1` kills every term with
`j >= 2`, and `s_1 in [0, M_1)` by (C2), so `s_1 = t mod M_1` is forced.
Subtracting and dividing by `M_1` leaves `s_2 + (w_3/w_2) s_3 + ...`, so the
argument repeats. After the last block the residual must vanish.

(3) One remainder and one division per step, with `L`-bit operands. The extreme
query is the same walk with a digit-floor at the first inadmissible position, as
in the mixed-radix case.

(4) Uniqueness is (1). Square.

**Theorem 10 (the terminal block kinds).** Each of the following gives a
constant-time membership test, hence a constant-time walk step:

1. a single element, `R = {0, value}`;
2. a complete sequence, meaning the sorted units `u` satisfy `u_1 = 1` and
   `u_i <= 1 + sum_{i'<i} u_{i'}`, which gives `R = [0, sum u]`;
3. a geometric capacity ladder, meaning `c` copies of each of
   `1, r, r^2, ..., r^{k-1}` with `r > c`, which gives
   `R = {sum_i d_i r^i : 0 <= d_i <= c}` and membership by reading base-`r`
   digits and testing `d_i <= c`.

*Proof.* (1) is immediate. (2) is the classical complete-sequence criterion: by
induction the prefix reaches `[0, U]`, and adding `u <= U + 1` extends it to
`[0, U + u]`. (3) `r > c` makes the digits below `c` the only legal base-`r`
digits, so the representation is the base-`r` expansion and is unique. Square.

**Theorem 11 (the class meets the obstruction).** The block class contains
instances with `Theta(n)` distinct values, and for those the orbit count is
`2^{Theta(n)}` by Theorem 6 while the walk is `O(n)`.

*Proof.* Take blocks of the form `(w, 2w, 4w)` with weights `1, B, B^2, ...` for
`B > 7|A_j|`, so that each block is complete, the next weight is a multiple of
the previous one, and the gap condition (C2) holds. Every element is distinct,
so `k = n`, and Theorem 6 gives `N >= 2^n`. The walk has one step per block,
`n/3` blocks. Square.

**What this covers.** The mixed-radix capacity class of the previous session is
the special case in which every block is a capacity interval, and the
interval-reachable class is the case in which there is one complete block. The
new class is a proper superset of both, and it is decided by the same walk.

**Honest scope.** The decomposition is found by a greedy that closes a block
when the next element would break terminality and then picks the smallest
multiple of the current weight that divides every remaining value and exceeds
the closed block's sum. The greedy can fail to find a decomposition that
exists, in which case the candidate answers `unknown`. Correctness never
depends on the greedy: the exact conditions (C1) and (C2) are checked after the
fact, and a failed check produces `unknown` rather than a verdict.

## 6. Worst-case bit complexity

- **Block walk.** `D` steps, each one remainder and one division on `L`-bit
  numbers, so `O(D * M(L))` bit operations with `M` the multiplication cost.
  Neither the coefficient magnitude nor the number of distinct values appears.
  The extreme query is the same order. Witness recovery is `O(n)` plus the
  complete-sequence greedy, `O(|A_j| log |A_j|)` per block for the sort.
- **Decomposition cost.** The greedy scans the sorted values once and, at each
  block boundary, searches multiples of the current weight up to the gcd of the
  remainder, which costs `O(n log C)` per boundary with `C` the largest
  coefficient; a naive bound is `O(n^2 log C)` bit operations overall. This is
  polynomial, so the detection step does not compromise the bound.
- **Universal circuit.** `n + 1` gates, and verification is the original
  problem.
- **Orbit circuit.** `O(sum_j m_j^2 + N k)` gates with `N <= ((n+k)/k)^k` by
  Theorem 6, polynomial exactly for bounded `k`.
- **Orbit barrier.** `Omega(N)` coefficients in the elementary-symmetric basis
  (Theorem 7).

## 7. What the session establishes and what it does not

**Established.**

- The unit criterion holds over a field and fails over `Z`; the integral
  criterion is `|f(v)| = 1` everywhere, with `a = (2, 3), t = 1` as the
  smallest counterexample (Theorems 1, 2, Corollary 1.1).
- `CUBE-ZERO` is `coNP`-complete, `PIT` is in `coRP` and is not known
  `coNP`-hard, and the two coincide exactly on multilinear-form circuits; the
  hardness is the cost of the multilinear normal form (Theorems 3, 4, 5).
- The orbit count is at least `2^k` and at most `((n+k)/k)^k`, so the method is
  polynomial exactly for bounded `k`, quasi-polynomial at `k = Theta(log n)`,
  and exponential at `k = n` (Theorem 6, Corollary 3.1).
- A universal `O(n)`-gate certificate circuit exists for every instance, so
  circuit size is never the obstruction and verification is the whole problem
  (Theorem 8).
- The block digit walk decides a class containing `Theta(n)`-distinct-value
  instances with exponential orbit count, in `O(D)` walk steps (Theorems 9, 10,
  11).

**Not established.**

- No polynomial-time algorithm for unrestricted BIP and no `P = NP` conclusion.
  The block class is still a product-structured class; general instances have no
  such decomposition, and the walk then has no digits to read.
- No claim that the greedy finds every decomposition that exists.
- No characterisation of which circuits admit polynomial-time exact cube
  verification, which is the question Theorem 8 identifies as central.
- No claim of novelty for digit walks over mixed radices, complete sequences, or
  the Chinese remainder structure of the Boolean quotient, all of which are
  elementary. The specific package, the three corrections, and the reframing are
  what this session records.

## 8. Computational evidence

`verify_corrections_and_blocks.py` exits zero with exact integer and rational
arithmetic and reports:

- the field criterion matching feasibility on every `(multiset, target)` pair
  with at most six elements of value at most six;
- the integral criterion failing on `(2, 3)` at target one while holding on
  `(2,)`, checked against the inverse's denominators;
- the multilinear equivalence for all coefficient assignments in `{0,1,2}` on
  up to three variables, and the CNF reduction on 4680 formulas;
- the orbit maximum against brute force for all `(n, k)` with `n <= 12`;
- block decisions, extremes, and witnesses against enumeration on 8009
  families and 671533 queries;
- candidate evidence through the trusted evaluator over 21 standard instances
  and a 200-instance randomized signed-direction sweep, with no wrong verdict;
- a 600-column block instance with 600 distinct values, whose orbit count has
  181 decimal digits, decomposed into 200 blocks and decided in about half a
  microsecond.

Reproducible evaluator configuration and its recorded run are under
`experiments/`.

## 9. Next steps

- Theorem 8 says verification is the problem. The natural next question is
  whether there is a *verification-friendly* normal form that is cheaper than
  the multilinear one: a representation in which `a.x - t` is provably nonzero
  on the cube and the check is polynomial, without expanding `2^n` coefficients.
- The block decomposition is one way to certify non-vanishing. A second is the
  bounded-distinct-value count, a third is the interval bound. A taxonomy of
  such certificates, with the classes they cover and the cost of each check,
  would be a useful consolidation.
- The greedy decomposition should be replaced by an exact search for the
  coarsest decomposition; the conditions are checkable in polynomial time, so
  the question is whether the search can be made polynomial.
