# Stage 5 adversarial audit and sharpened J_k bounds

**Verdict.** No theorem of
[Stage 5](stage5-order-decomposition-limits.md) broke under adversarial
testing. Two presentation defects are corrected here: the distinctness step
of Lemma 2.2 is justified incorrectly, and Remark 4.2 is false as written.
The Stage 5 verifier contains one tautological check and one self-referential
regression; both are replaced by independent checks below. The barrier itself
is strengthened: the exact balanced-cut rank of the permutation family is
`2^{Theta(k)}` in every measured order, with an exact binomial formula for
the row-major order, so the Stage 5 open question between `2^{Theta(k)}` and
`2^{Theta(k log k)}` is resolved in favour of `2^{Theta(k)}`. The
`J_k` benchmark gate is packaged in
[`jk_filter.py`](../experiments/jk_filter.py).

## 1. Scope and method

The audited artifacts are the four theorems of Stage 5 (`Corollary 2.3`,
`Theorem 3.2`, `Theorem 5.1`, `Theorem 6.2`) and
`verify_stage5.py`. The audit used three independent methods:

1. exhaustive enumeration of the local combinatorial core and of every
   non-monochromatic 4x4 coloring;
2. direct Gaussian elimination on the cut matrix for `k = 3,4,5`, independent
   of the subset-sum counting and matching code;
3. an exact rank algorithm based on digit vectors and bipartite matching,
   validated against brute-force subset enumeration on random orders and
   against Gaussian elimination.

All commands and outputs are in Section 8.

## 2. Theorem-by-theorem verdict

### 2.1 Corollary 2.3 and Lemmas 2.1-2.2: holds

**Local core, exhaustive.** A `2 x 2` block has 16 colorings, 14 of them
non-monochromatic. For each coloring and each pair `(alpha, beta)` of matching
bits, the union of `matching(alpha) ∩ P` and `matching(beta) ∩ Q` is a perfect
matching on the block exactly when `alpha = beta`. The audit checked all
`14 * 4 = 56` cases. The case analysis is complete: with `a = |P ∩ block|`,
the union has odd size when `a` is 1 or 3; when `a = 2` and the two `P` cells
share a row or column the union is two cells in one line; when `a = 2` and the
`P` cells are diagonal the union is empty or all four cells. In no case is it
a perfect matching. This is the load-bearing local claim of Lemma 2.2.

**Global greedy.** For `k = 12..2000` the survival inequalities
`4k(r-1) < k^2/3` and `k - 2(r-1) >= 5` hold with `r = floor(k/12)`. The
greedy found `r` row- and column-disjoint mixed blocks on 210 structured
partition cases for `k = 12..200`, including row-major, column-major,
checkerboard, cross, corner, and random partitions. Every block met both
colors.

**Boundary cases.** `k = 12..23` has `r = 1`; the relevant statement is that
every non-monochromatic grid has a mixed `2 x 2`, which the audit checked
exhaustively for all 65,534 non-monochromatic `4 x 4` colorings and proved
for general `k` by the rook-graph connectivity argument. `k < 12` has
`r = 0`, so the statement is vacuous. The barrier is asymptotic in `k`; no
claim is made for `k < 12`, and none is needed.

**Adversarial orders.** The lemma quantifies over every partition with
`|P|, |Q| >= k^2/3`. The cut after `ceil(k^2/3)` produces such a partition for
every order, because the two sides have `ceil(k^2/3)` and `k^2 - ceil(k^2/3)`
cells and both are at least `k^2/3` for `k >= 2`. No variable order can evade
the lemma.

**Presentation defect (Lemma 2.2 distinctness).** The note says that the two
matchings intersect `P` in different sets "because `P ∩ alpha_s` and
`P ∩ beta_s` cannot coincide without one of them being empty, which would put
all four block cells on one side". The conclusion is right but the reasoning
is garbled. The clean argument is:

> The two matchings of a block are disjoint and partition its four cells. If
> the two intersections with `P` were equal, that common set would lie in the
> intersection of the two matchings, which is empty; so both intersections
> would be empty, and the block would lie entirely in `Q`. That contradicts
> the block meeting `P`. Hence the two intersections differ, and distinct
> `alpha` give distinct prefix assignments on that block.

The same argument applies to `Q` and `beta`. This is a wording defect, not a
mathematical gap; the exhaustive local check confirms the conclusion.

**Constant.** The exponent constant `1/12` is not tight. The survival
argument is conservative; the true maximum number of disjoint mixed blocks is
larger for every structured family tested. The barrier only needs any
exponential, so the looseness is not a defect. The audit did not attempt to
improve the every-order constant, because the exact order-specific values in
Section 5 already dominate it for the orders tested.

### 2.2 Theorem 3.2: holds

The proof is three lines: two prefixes in the same state have identical cut
rows, the rank is at most the number of distinct rows, so the number of states
is at least the rank. Nothing in the argument depends on how states are
represented, so the theorem is robust to hashing, set-valued states,
algebraic states, infinite state sets, and arbitrary transition functions.

**Scope limits, all stated in Stage 5.** Bounded-error Monte Carlo is
outside: a branch may be wrong, so the exactness hypothesis fails.

**Adaptive branching is not covered.** A deterministic algorithm that
branches on input variables and then runs a different exact decomposition on
each branch is a decision tree, not a single decomposition. Each leaf is
covered by Theorem 3.2, but the rank of the restricted function can drop, so
the theorem does not yield a lower bound on the tree. For `J_k`, fixing one
variable restricts to a permutation predicate on a smaller grid, whose rank
is smaller; a full tree has at least `k!` leaves at the sizes where the
barrier bites, so this does not evade the barrier asymptotically, but that is
an observation, not a theorem. The Stage 5 note leaves polynomial extensions
open, and this audit keeps that scope.

### 2.3 Lemma 4.1 and Theorem 5.1: holds, but Remark 4.2 is false

**Slice lemma.** The audit checked 216 random cases covering interleaved,
leading-auxiliary, and trailing-auxiliary orders, auxiliary counts 1 and 2,
and widths 1 and 2. The slice program matched the full program on the
fixed-auxiliary half in every case, and every slice block was a `w x w`
matrix. The lemma is correct for every position pattern, not only interleaved
ones.

**Support-rectangle step.** The step "a rank-`w` matrix's 1-set is covered by
`w` combinatorial rectangles" was checked on 40 random rank-`r` matrices with
`r <= 3` and dimensions up to `12 x 12`. Every 1-entry lay in one of the `r`
rectangles from the explicit rank decomposition. Together with the union over
the `2^t` slices, this supports `rank H <= 2^t w`.

**Defect in Remark 4.2.** Stage 5 says: "If the auxiliary variables were
required to come after all input variables, the slice would be a single
constant and the bound would be trivial." That is false. A trailing-auxiliary
slice is generally non-constant. The audit's counterexample is a width-one
program over `x_0, x_1, y` with `M_{x_0}(0) = M_y(0) = 1`,
`M_{x_0}(1) = M_y(1) = 0`, `M_{x_1} = 1`, initial row 1, and terminal column
1. With `y = 0` fixed, the slice is `g(x_0, x_1) = not x_0`, whose values over
`(x_0, x_1)` are `1, 1, 0, 0`. The slice lemma remains true and the width
bound remains `w`; only the remark's justification is wrong. The correct
statement is:

> A trailing-auxiliary slice is a width-`w` program over the inputs whose
> terminal column is the product of the trailing auxiliary matrices applied to
> `z`. It is generally non-constant, and its width is at most `w` for the same
> reason as in the interleaved case.

The remark's error does not affect Theorem 5.1, which allows any order and
uses only the slice's width bound.

**Adaptive auxiliary variables.** Theorem 5.1 is a per-extension statement:
one fixed order and one fixed set of auxiliary positions. An adaptive scheme
that chooses different auxiliary variables or a different order on different
branches is a decision tree of extensions. Each leaf is covered, but the union
bound over leaves is `sum_b 2^{t_b} w_b`, which a polynomial number of
polynomial-size leaves satisfies. So Theorem 5.1 does not rule out adaptive
extensions and was not intended to. The Stage 5 note already leaves
polynomial extensions open; the audit makes the scope explicit.

### 2.4 Theorem 6.2 and Corollary 6.3: holds

`J_k` is in `P`: its feasible set is the set of permutation matrices, so
minimum-cost assignment solves the optimisation version in polynomial time,
and feasibility is witnessed by the identity permutation. The Stage 5 rank
bound gives `W(J_k) >= 2^{floor(k/12)}` in every order, so `J_k` is not
cle-solvable. Therefore `CLE` is a strict subset of `P` and no member of the
Stage 4 family decides all of `P`. The definition of `CLE` fixes an order,
but the lower bound is every-order, so the conclusion does not depend on an
order choice. No break.

## 3. Verifier audit

### 3.1 Tautological width check

`verify_stage5.py`'s `slice_program` returns
`[widths[0]] * (len(blocks) + 1)` as the width profile. The subsequent check
`max(sliced[0]) <= width` is therefore true by construction, for every input.
The audit isolated this with a mutation: reversing the block order keeps the
width check true and changes the slice value. The value check catches the
mutation, so the test still exercises the construction, but the width check
contributes no evidence. The fix is to check that every slice matrix has shape
`w x w`, or to drop the width check and rely on the structural argument. The
audit's `slice_checks` performs the shape check.

### 3.2 Self-referential rank regression

`test_exact_ranks` compares `cut_rank_by_counting` against hardcoded
`5, 6, 19, 20`. Those values were produced by the same counting method, so
the check is a regression test, not an independent verification. The Stage 5
note itself records a Gaussian-elimination cross-check at `k = 3, 4`, which
is independent; the verifier does not repeat it. The audit adds direct
Gaussian elimination on the cut matrix for `k = 3, 4, 5`, which gives
`5, 6, 19` and agrees. The matching-based rank algorithm of
`jk_filter.py` is a third derivation and agrees on all `k = 3..10` and all
cuts tested.

### 3.3 Coverage gaps

- The identity minor is verified by enumerating `2^r x 2^r` pairs only for
  `k <= 40`, i.e. `r <= 3`. For larger `k` the verifier skips the minor
  entirely. The exhaustive local core check (56 cases) plus the disjoint-block
  construction proves the minor for every `r`; the audit adds that check.
- The slice test does not cover zero auxiliary variables, all-auxiliary
  orders, or a leading auxiliary block; the audit adds these.
- The verifier does not test that the `k/12` constant is tight. It is not
  tight, and no test should assert that it is.
- `test_state_count` checks `rank <= #distinct rows`, a theorem rather than an
  implementation property; it is a valid sanity check but not independent
  evidence.
- `test_no_carry`, `test_assignment`, and `test_support_rectangles` are
  genuine independent checks and passed unchanged.

## 4. Which mechanisms escape the prefix barrier?

The barrier has two parts: a hypothesis (exact deterministic prefix
summarisation, or a layered linear program over the original variables) and a
conclusion (no polynomial exact decision on `J_k`). A mechanism can escape the
hypothesis without escaping the conclusion, and that is what the existing
repository mechanisms do.

### 4.1 Candidate registry on small `J_k`

The audit ran every registered candidate through the trusted evaluator on
`J_3` and `J_4`, feasible and infeasible. The reference solver is available
for `n <= 20`, so both sizes are verified.

```text
J_3 feasible (n=9, L=295):   brute_force correct; gomory_cut_solver correct;
                             zero_point false_infeasibility; all others
                             unresolved/unknown.
J_4 feasible (n=16, L=654):  brute_force correct; all others unresolved.
J_3 infeasible:              brute_force correct; zero_point correct only
                             because x=0 is infeasible; all others unknown.
J_4 infeasible:              brute_force correct; zero_point correct only
                             because x=0 is infeasible; all others unknown.
```

The residue certifiers decline on both variants: their runs report no empty
residue class, so they do not decide these instances. `dft_knapsack_solver` and
`superincreasing_greedy` decline on the two-row equality with zero objective.
`cg_closure_solver` declines because the row count is above its budget.
`gomory_cut_solver` solves `J_3` but returns unknown on `J_4` after adding
cuts; its bounded pivot and cut budgets are the likely cause, but the run does
not pin down which limit was hit.

### 4.2 Mechanisms that escape the hypothesis

- **Bit-sliced transfer circuit** (`20261129T174939Z`). This is a
  polynomial-size arithmetic circuit for the feasibility predicate. It is not
  a layered linear program and not a prefix summary, so Corollary 2.3 and
  Theorem 3.2 do not apply. It therefore demonstrates that a polynomial-size
  *representation* of `T_{J_k}` exists. Deciding whether that circuit is
  satisfied is coNP-hard in general, and the circuit does not by itself give a
  decision procedure. On `J_k` the decision is easy by assignment, but that
  uses the permutation structure, not the circuit.
- **Simultaneous Boolean-ideal elimination**
  (`20261129T164431Z`). This constructs the multilinear representative by
  full-cube interpolation, using `O((s+1) 2^n)` gates. It is a global
  construction, not a prefix summary, so it escapes the hypothesis. On `J_k`,
  `n = k^2`, so its size is `2^{k^2}`, far worse than the cut rank. It escapes
  the letter of the barrier and not its cost.
- **Target-specific algebraic certificates**
  (`20261129T171913Z`). These require supplied block ranges and their traces.
  They are not a general algorithm, because supplying the data is the hard
  part. They escape the hypothesis but do not decide `J_k` without a supply.
- **One-sided residue certifiers** (`joint_residue_certifier`,
  `residue_no_certifier`). These are polynomial-time and sound but
  incomplete. They are not prefix summaries and escape the hypothesis; they
  decline on `J_k` and its infeasible relative.
- **Carry-free parity certificate** (Stage 4 note, Section 3). This is a
  global `F_2` identity for a carry-free digit family. On the infeasible
  relative `J_k^-` (one target digit set to zero, so the demands have odd
  sum), it gives polynomial-size multipliers
  `Q_e = M_{row(e)} + M_{col(e)}` with `P = sum_e Q_e (x_e^2 + x_e)`. The
  audit checked the formal identity for `k = 2` over `F_2`: the predicate has
  184 monomials and the residual is exactly zero. This is a genuine escape
  from the prefix barrier on an infeasible subfamily. It is consistent with
  Stage 5, because the barrier applies to the *feasible* predicate, whose cut
  matrix is identically zero on a no-instance and therefore has rank zero.
  Refuting infeasible instances is a different problem from representing the
  feasible set.

### 4.3 Mechanisms that escape the conclusion

None. No existing mechanism is a general exact polynomial-time BIP decision
procedure. The `J_k` family is in `P` by assignment, but assignment exploits
the permutation structure and does not generalise to arbitrary `A, b`. The
barrier does not rule out a future global algorithm; it rules out every
algorithm whose per-prefix summary is exact, and it says a successful
algorithm must not be of that form.

**Conceptual clarification.** The barrier is about width of exact
prefix representations, not about the existence of small circuits. A
polynomial-size circuit for `T_{J_k}` exists (the canonical circuit of Stage 4
is polynomial in `L`). The Stage 4 compiler's exponential is in the
*normalisation* of that circuit to a wide layered program plus ideal trace,
not in the circuit itself. A general algorithm must decide the circuit without
normalising it prefix by prefix.

## 5. Sharpened bounds: the rank is `2^{Theta(k)}`

### 5.1 Universal upper bound

**Theorem 5.1 (upper bound).** For every `k`, every variable order, and every
cut, the cut rank of `T_{J_k}` satisfies

```text
rho_i(T_{J_k}) <= C(2k, k) <= 4^k.
```

**Proof.** Write the prefix digit vector of a live prefix as `(r, c)`, where
`r_i` is the number of selected prefix cells in row `i` and `c_j` the number in
column `j`. The target has digit one in every one of the `2k` positions, and
each digit of the prefix sum is a nonnegative integer, so
`r_i + r_i^suffix = 1` and `c_j + c_j^suffix = 1` force `r_i, c_j in {0,1}`.
Base-`B` digits are unique because every count is at most `k < B`, so distinct
live prefixes have distinct digit vectors. The number of pairs of `0/1`
vectors with `|r| = |c|` is `sum_s C(k,s)^2 = C(2k,k)` by Vandermonde. Hence
the rank is at most `C(2k,k) <= 4^k`.

This bound holds for every order and every cut, including the balanced cut
and the `ceil(k^2/3)` cut. It is tight up to a polynomial factor for the
random and diagonal orders measured in Section 5.3.

### 5.2 Exact row-major formula

**Theorem 5.2 (row-major rank).** Write `cut = f k + c` with
`0 <= c < k`. The cut rank of `T_{J_k}` in the row-major order is

```text
c = 0:   C(k, f)
c > 0:   C(k, f) - [k - f <= c] C(c, k - f)
           + C(k, f+1) - C(k-c, f+1).
```

At the balanced cut:

```text
k even:  C(k, k/2)
k odd:   C(k, h) + C(k, h+1) - 1,   h = (k-1)/2
       = C(k+1, h+1) - 1.
```

**Proof sketch.** The prefix holds `f` full rows and `c` cells of row `f`.
Rows before `f` have no suffix cells, so their row digit is 1; rows after `f`
have no prefix cells, so their row digit is 0; row `f` is free when `c > 0`.
Columns are free. If `c = 0`, both sides are unions of full rows and every
column pattern of weight `f` is realizable, giving `C(k, f)`. If `c > 0`, the
unused-row case contributes `C(k, f)` column patterns of weight `f`, except
that the suffix rows `f..k-1` must cover the `k-f` free columns, where row `f`
can only use columns `c..k-1`; this fails exactly when every free column lies
in `0..c-1`, which requires `k-f <= c` and contributes `C(c, k-f)` patterns.
The used-row case contributes `C(k, f+1) - C(k-c, f+1)` patterns, because row
`f` needs a column in `0..c-1`, and the suffix rows `f+1..k-1` are full and
impose no further condition. The balanced-cut values follow by substitution.

The formula was checked against the matching rank algorithm for every cut and
every `k = 2..10`, with zero mismatches. The balanced-cut values for
`k = 3..11` are

```text
k       3   4   5   6   7   8   9    10   11
rank    5   6   19  20  69  70  251  252  923
```

which are `C(k, k/2)` for even `k` and `C(k+1, (k+1)/2) - 1` for odd `k`.

### 5.3 Measured ranks and growth

The exact rank algorithm of `jk_filter.py` enumerates the `0/1` digit
vectors and checks two bipartite matchings per vector. It was validated
against brute-force subset enumeration on random orders for `k = 5,6` and
against Gaussian elimination for `k = 3,4,5`.

Balanced cut, `k = 3..11`:

```text
k    L      C(2k,k)  rowmajor  colmajor  diagonal  random0  random1
3    295    20       5         5         5         6        6
4    654    70       6         6         14        21       14
5    1233   252      19        19        42        66       66
6    2086   924      20        20        132       305      221
7    4273   3432     69        69        429       1056     915
8    6332   12870    70        70        1430      4031     4656
9    8969   48620    251       251       4862      20021    26913
10   12256  184756   252       252       16796     91124    95313
11   16265  705432   923       923       58786     328912   413427
```

Random seeds are `k` and `k + 1000`. The third cut `ceil(k^2/3)` was also
measured and is exponential in every order; the full table is in
[`runs/jk_rank_table.txt`](../experiments/runs/jk_rank_table.txt).

**Growth conclusion.** The balanced-cut rank is `2^{Theta(k)}`:

- upper bound `C(2k,k) <= 4^k` for every order and cut (Theorem 5.1);
- lower bound `C(k, k/2) = 2^{k - O(log k)}` for the row-major order
  (Theorem 5.2);
- measured diagonal values are exactly `Catalan(k) = 4^k / (k^{3/2} sqrt(pi))
  (1 + o(1))` for `k = 3..11`;
- measured random values are between `0.2` and `0.65` of `C(2k,k)`
  across `k = 4..11` (between `0.41` and `0.59` for `k = 9..11`), i.e.
  `2^{2k - O(log k)}`.

So the exponent constant lies between 1 and 2 and depends on the order:
row-major is the smallest order tested, diagonal and random are near the
upper bound. This resolves the Stage 5 open question: the growth is
`2^{Theta(k)}`, not `2^{Theta(k log k)}`. The every-order lower bound proved
in Stage 5 remains `2^{k/12}`; the exact every-order minimum is not
determined. The evidence is consistent with the conjecture that the
row-major order minimises the balanced-cut rank, but no proof is attempted
here.

**Effect on the barrier.** None of the Stage 5 conclusions change. The
mechanism's width on `J_k` is at least `2^{k/12}` in every order and at most
`4^k`; the row-major order attains `2^{k-o(k)}`. The strict inclusion
`CLE proper subset P` stands.

## 6. The `J_k` benchmark gate

`research/algebraic/experiments/jk_filter.py` packages the family as a
standalone gate. It does not import the trusted evaluator, the candidate
registry, or the reference solver; `to_ip_instance` lazily imports the public
model only when an evaluator-compatible instance is requested.

Key functions:

```text
build(k, variant)               lightweight J_k instance
witness(k)                      identity permutation
is_permutation(assignment, k)   exact feasibility check
exact_rank(k, cut, order)       exact cut rank by digit vectors and matching
rowmajor_rank(k, cut)           closed form for the row-major order
gate(candidate, k, ...)         run and validate one candidate
to_ip_instance(k, variant)      evaluator-compatible instance
```

The gate returns one of `pass`, `wrong`, `declined`, `error`, or `timeout`.
It checks that a feasible answer is a permutation matrix and, when costs are
supplied, that its objective is optimal. It checks that an infeasible answer
is only accepted on the infeasible relative. A candidate that returns
`unknown` is recorded as declined, not failed.

Usage:

```sh
python3 research/algebraic/experiments/jk_filter.py --self-test
python3 research/algebraic/experiments/jk_filter.py --k 10 --rank
python3 research/algebraic/experiments/jk_filter.py --candidate mymodule:solve --k 8
python3 research/algebraic/experiments/jk_filter.py --sweep mymodule:solve --kmin 3 --kmax 12
```

A candidate that takes an `IPInstance` can be wrapped in five lines with
`to_ip_instance`; the audit used such an adapter for `brute_force`, which
passed `k = 3,4` and errored at `k = 5` because the brute-force solver refuses
`n > 20`. Returning `unknown` at that point would record a decline instead.

## 7. What a candidate must do

The barrier and the filter give a cheap necessary condition:

```text
J_k:  k^2 variables,  L = Theta(k^3 log k),
      feasible set = permutation matrices,
      every exact prefix summary needs 2^Omega(k) states,
      every layered linear program over the original variables
      needs 2^Omega(k) width,
      every exact extension with t auxiliary bits and width w
      obeys t + log_2 w >= Omega(k).
```

A candidate that constructs prefix states, a layered cut-rank program, or a
bounded-auxiliary extension fails the gate by construction. A candidate that
avoids all three is not a member of the Stage 4 family and must be argued on
its own terms. Passing the gate is necessary, not sufficient: the family is
easy by assignment, so a matching-specific algorithm passes without solving
the general problem.

## 8. Commands and results

```text
python3 research/algebraic/experiments/jk_filter.py --self-test
  self-test passed

PYTHONPATH=research/algebraic/experiments \
  python3 research/algebraic/experiments/probe_jk_rank.py --check
  table for k = 3..11, identity and bound checks passed

PYTHONPATH=research/algebraic/experiments \
  python3 research/algebraic/experiments/stage5_audit_checks.py
  local 2x2 core: 56 cases
  survival arithmetic: k=12..2000
  exhaustive k=4 mixed 2x2: 65534 colorings
  structured greedy: 210 partition cases
  slice checks: 216 cases
  trailing slice values: [0, 1]
  tautology mutation changes value: True
  independent ranks: {3: 5, 4: 6, 5: 19}
  support-rectangle cases: 40
  parity certificate k=2: 184 monomials, identity holds
  all adversarial checks passed

python3 -m unittest discover -s tests
  Ran 28 tests, OK

PYTHONPATH=research/combinatorial/code \
  python3 -m unittest discover -s research/combinatorial/tests
  Ran 202 tests, OK (skipped=4)

python3 -B research/algebraic/experiments/verify_bip_algebra.py
  105,840 exhaustive tiny signed cases and 600 randomized cases, OK
```

The trusted evaluator, verifier, reference solver, candidate registry, and
verdict criteria were not modified. The candidate runs in Section 4.1 used the
existing evaluator read-only with `preserve=False`.

## 9. Verdict

**(a) Did any Stage 5 claim break?** No. The four theorems hold. Two
presentation defects are corrected: the distinctness justification in Lemma
2.2 and Remark 4.2. The Stage 5 verifier has one tautological width check and
one self-referential rank regression; both are replaced by independent checks
in the audit. No numerical value in the Stage 5 report is wrong: `5, 6, 19`
are confirmed by direct Gaussian elimination, and `20` by the matching
algorithm and the exact closed form `C(6,3)`.

**(b) Which mechanisms escape the prefix barrier?** None escapes the
*conclusion*. Several escape the *hypothesis* and pay elsewhere: the
bit-sliced transfer circuit is polynomial-size but its zero test is hard in
general; simultaneous Boolean-ideal elimination is global but `2^{k^2}` on
`J_k`; target-specific certificates need supplied data; the residue
certifiers are one-sided and decline; the carry-free parity certificate is a
polynomial global refutation for the infeasible relative only. The barrier is
about exact prefix representations, not about the existence of small circuits.

**(c) New `k >= 7` rank data.** Exact balanced-cut ranks are now known for
`k = 7..11`: row-major `69, 70, 251, 252, 923`; diagonal `429, 1430, 4862,
16796, 58786` (Catalan); random orders between `915` and `413427`, growing
like `4^k`. The third-cut ranks are also exponential. The true growth is
`2^{Theta(k)}`, with proved upper bound `C(2k,k) <= 4^k` and exact row-major
lower bound `C(k, floor(k/2)) = 2^{k-o(k)}`. This sharpens the Stage 5
empirical bound and resolves its growth-rate question.
