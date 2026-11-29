# Final report

Session 20261129T140645Z-compact-bip-circuit-certificates, branch
`research/session/20261129T140645Z-compact-bip-circuit-certificates`. Claims use
`research/PROTOCOL.md` vocabulary. No `P = NP` claim is made.

## Question and claim

The objective asked which exact BIP feasibility certificates admit compact
arithmetic-circuit representations, whether they can be constructed and verified
in polynomial time, and whether any candidate yields a decision algorithm. This
session answers all three, and adds a constructive mechanism with a sharp
boundary.

Answers, all proved:

1. A certificate system with polynomial-size certificates and deterministic
   polynomial-time verification gives `NP = coNP`; if the certificates are also
   constructible in polynomial time, it gives `P = NP`. So the direction is not
   a weakening of the objective.
2. The canonical inverse-Nullstellensatz candidate is circular: for
   `f(x) = sum_i a_i x_i - t` the inverse exists in the Boolean quotient ring
   exactly when the instance is infeasible, and the only available compact
   description is `1/f`, which presupposes invertibility. It therefore supplies
   no decision procedure.
3. No candidate yields a decision algorithm in this session. The exact reason
   for the canonical one is the circularity above, not the `2^n` support bound.

Constructive addition: an exact reduction of SUBSET-SUM to a windowed subproblem
whose width is the completeness radius, giving a polynomial-time exact algorithm
on a class, plus a proof that the residual case is NP-hard, so the mechanism
cannot be extended past it.

## Classification

- Theorem 1 (certificate system gives `NP = coNP`; construction gives `P = NP`):
  proved.
- Theorem 2 (unit iff infeasible; unique multilinear inverse equals `1/f`):
  proved.
- Corollary 2.1 (compact candidate circular): proved.
- Corollary 2.2 (support bound is not a circuit bound): proved.
- Lemma 1 (`sum(B) = [0, R]`): proved; complete-sequence criterion checked on
  24,309 multisets independently.
- Theorem 3 (exact radius reduction): proved; checked on 686,867 pairs.
- Corollary 3.1 (`|C| = O(log n)` or `sum(C)` polynomial gives polynomial time):
  proved.
- Lemma 2 (absorption starts only at a unit): proved.
- Theorem 4, Corollaries 4.1 and 4.2 (NP-hard residual; falsification test):
  proved; `T_p` checked on 2,001 instances.
- Deterministic polynomial-time verification of general circuit identities:
  open, inherited from polynomial identity testing.
- A polynomial-time algorithm for unrestricted BIP: not achieved.

## Correctness argument

Theorem 1. Infeasible instances are decided by guessing a certificate and
running `R`, so infeasibility is in `NP`; BIP feasibility is `NP`-complete, so
`NP = coNP`. With a polynomial-time constructor, compute the certificate, verify
it, and answer accordingly: soundness makes acceptance mean infeasible, and
completeness plus the constructor makes infeasibility always accepted. So
infeasibility is in `P`, hence feasibility too.

Theorem 2. The Boolean quotient ring is isomorphic to all functions on the
cube by evaluation, since both have dimension `2^n` over `F`. So `f` is a unit
iff it is nowhere zero on the cube. And `f(p) = 0` for a Boolean `p` exactly
when the support of `p` sums to `t`. Uniqueness of the multilinear
representative follows from the terminating rewrite `x_i^2 -> x_i`, and
evaluating `f h = 1` at `p` gives `h(p) = 1/f(p)`.

Theorem 3. Subsets split uniquely into a `B` part and a `C` part, so
`sum(a) = sum(B) + sum(C)`. Lemma 1 makes `sum(B) = [0, R]` exactly, so
`t = b + s` is possible iff `s` can be chosen in `[t - R, t]`.

Lemma 1. Absorbed elements satisfy `b_1 = 1` and `b_j <= 1 + sum_{i<j} b_i` by
the absorption rule, so the classical complete-sequence criterion gives
`[0, R] <= sum(B)`; the reverse inclusion is trivial.

Theorem 4. `T_p(a,t) = (2a, p ; 2t)`. Even coefficients plus an odd `p` mean any
subset containing `p` has odd sum, so a subset summing to the even `2t` omits
`p` and corresponds to a subset of `a`. The image has minimum at least 2 and gcd
`gcd(2g, p) = 1`, so by Lemma 2 the greedy absorbs nothing. Hence the residual
case is reachable from any instance, and SUBSET-SUM with no unit and gcd 1 is
NP-hard.

## Worst-case bit complexity

The algorithm is `O(n log n + n * min(2^{|C|}, sum(C)))` in unit-cost steps, and
all arithmetic stays within `O(log(sum(a)))` bits, so the bit complexity is the
same up to polynomial factors in the input length. It is polynomial in the input
length exactly when `|C| = O(log n)` or `sum(C)` is polynomially bounded; both
are decidable from the instance in `O(n log n)`. No claim of polynomial time is
made outside those cases, and Corollary 4.1 shows the outside cannot be reached
by this mechanism.

The certificate results are complexity-structural and have no bit-complexity
content of their own.

## Computational checks and limitations

`verify_certificate_and_radius.py`, exact integer and `Fraction` arithmetic,
exit 0:

- `sum(B) = [0, R]` on 116,279 multisets, `n <= 7`, entries `<= 14`.
- Reduction versus direct enumeration on 686,867 (multiset, target) pairs,
  `n <= 6`, entries `<= 12`: exact agreement.
- `T_p` answer preservation, minimum at least 2, gcd 1, empty absorbed part on
  2,001 instances.
- Invertibility criterion on 28,312 pairs; multilinear inverse equals `1/f` at
  every cube point on four instances.
- Residual sizes for five structured families after gcd normalisation.

Independently, the complete-sequence criterion underlying Lemma 1 was checked on
24,309 multisets with no failures.

Limitations: the exhaustive checks cover small ranges and support the proofs,
which are the actual warrant. The algorithm was validated by exhaustive
comparison rather than through the trusted evaluator, because it is a decision
procedure for the single-row equality form and exhaustive comparison covers that
form more thoroughly than the evaluator's instance families; the evaluator,
verifier and reference solver were not modified.

One defect in my own checking code is recorded: the first version of the `T_p`
test omitted the doubling, so it tested `(a, p ; 2t)` and failed on `a = (1)`,
`t = 1`. The theorem is stated in the corrected form and the check now matches.

## Literature and provenance

No external claim is load-bearing. Theorem 1 is definitional given `NP`-
completeness of BIP feasibility, which is standard. Theorem 2 uses the standard
Boolean-quotient/evaluation isomorphism and is classical in form. Lemma 1 is the
classical complete-sequence criterion. Theorem 4 and its corollaries are
elementary and are proved here. The `2^n` support bound referred to in
Corollary 2.2 is from session `20261129T133305Z`, integrated at commit
`f031ce2`. No citation was fetched for this note, so nothing here depends on an
unverified source.

## Remaining questions

- Is there a certificate system whose certificates are given by a closed-form
  polynomial-time formula on the instance? By Theorem 1 this is the objective.
- Can deterministic polynomial identity testing be avoided by a certificate
  format whose verification is not an identity test? Not addressed here.
- Does the radius mechanism extend to multi-row BIP beyond the single-row form?
  The reduction is stated for one row; a multi-row analogue would need a
  multi-dimensional completeness notion, and the residual would be at least as
  hard by the same `T_p` argument applied row-wise. Unresolved.
- A polynomial-time algorithm for unrestricted BIP: not achieved, and this
  session supplies a sharp reason why the mechanisms studied cannot reach it.

## Integrate before trusting

Re-run the verifier, check Theorems 1 to 4 against `PROTOCOL.md`, then record in
`research/KNOWN-BARRIERS.md` that certificate systems with efficient verification
imply `NP = coNP` and that the inverse-Nullstellensatz candidate is circular, and
record the radius algorithm and its NP-hard residual in
`research/OPEN-PROBLEMS.md` as a tractable class with a proved boundary.
