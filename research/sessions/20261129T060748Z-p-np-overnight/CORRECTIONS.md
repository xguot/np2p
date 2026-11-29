# Corrections and defect log

Session 20261129T060748Z-p-np-overnight, iteration 6. Every defect found in
iterations 2-5 is listed with the wrong statement, the corrected statement,
and the check that now guards it. Three items (C1-C3) were defects in the
checks themselves; C4 was a wrong formula in a note; C5 changes the *proved
region* and is therefore substantive and favorable.

## C1 Modular verifier tested a statistic outside its own model

File: `verify_modular_query_barrier.py`, iteration 2.

Wrong: the bit probe `(a[i] >> b) & 1` was asserted equal on the colliding
pair while the colliding pair was built from moduli {7, 11, 13}. The lcm 1001
is odd, so `1` and `1 + 1001` differ in bit 1; the assertion failed.

Diagnosis: a bit is a function of `a mod 2^(b+1)`, which was not in the tested
modulus set. The check was exercising a statistic outside the residue model,
not a defect in the barrier.

Fix: build the pair from moduli that include `2^(b+1)`, loop `b` from 0 to 15,
and add a separate model-boundary assertion that bit 1 *does* separate the
pair under {7, 11, 13}.

## C2 PTE verifier branched on a degree it did not have

File: `verify_pte_moment_barrier.py`, iteration 3.

Wrong: at degree budget `k = 0` the adaptive branch statistic was
`(s_1 * 13 + sum(v % L)) % 97`. The pair `{0}` versus `{L}` has `s_1 = 0`
versus `s_1 = L`, so the branch differed even though the model at `k = 0`
contains only `s_0`.

Diagnosis: model violation in the check. `s_1` is not available at budget 0.

Fix: branch on `s_0` (the length) when `k = 0`, and record the `s_1` split as a
boundary assertion instead.

## C3 Iteration-4 verifier had two arithmetic bugs and one bad constant

File: `verify_ideal_pte_barrier.py`, iteration 4 (authored, never executed).

Wrong (i): `elementary()` indexed the wrong end of the coefficient list.
Wrong (ii): `product_poly()` used an incorrect Horner recurrence
(`coeffs = [0] + coeffs; coeffs[i] -= r * coeffs[i-1]`), which mis-builds
`prod(x - r)` for degree >= 2.
Wrong (iii): the n = 4 pair recorded `c = 180`, but `F - G = -180`.

Diagnosis: the script was never run, so all three survived. The first failure
was `AssertionError: ('n=2', 'Newton', [3, 9], [3, 5])`.

Fix: correct constant-term indexing, correct Horner step, corrected table.
All six pairs now pass.

## C4 Sign error in the structure lemma

File: `notes/ideal-pte-barrier.md`, Lemma 1(b), iteration 4.

Wrong: `c = (-1)^n (e_n(B) - e_n(A))`.

Correct: `c = (-1)^n (e_n(A) - e_n(B))`, because the constant term of
`F = prod(x - a)` is `(-1)^n e_n(A)`.

Diagnosis: this is the negation of the true value. It was accompanied by the
C3(iii) table error, so the note contradicted its own displayed polynomials.
Verified exactly at n = 4: `e_4(A) = 0`, `e_4(B) = 180`,
`s_4(A) - s_4(B) = 720 = (-1)^5 * 4 * (0 - 180)`.

## C5 Prouhet-Thue-Morse instance size overstated by a factor of 2

File: `notes/pte-moment-barrier.md`, iteration 3, three places.

Wrong: the PTE collision was stated to have instance size `n = 2^{k+1}`, and
the corollary was stated as "degree budget at most `log2(n) - 1` fails".

Correct: the pair derived from `prod_{i=0}^{k} (1 - x^{2^i})` has value range
`[0, 2^{k+1})` and size `|A| = |B| = 2^k` (the code asserted this all along,
and the printed label was wrong). Hence the barrier excludes
`k <= log2(n)`, not `k <= log2(n) - 1`.

Diagnosis: substantive but favorable — the proved-incomplete region is larger
than claimed. The frontier is now stated as `k <= log2(n)` incomplete,
`k >= n` trivially complete, with `log2(n) < k < n` open for `n >= 7`.

Fix: corrected three statements in the iteration-3 note, the frontier section
of `notes/ideal-pte-barrier.md`, and the report. The new check
`check_frontier_padding` (20 padded collisions) asserts both the size and the
budget explicitly, and `check_pte_padding` asserts `len(A) == len(B) == 2^k`.

## Guard summary

    python3 -B verify_modular_query_barrier.py      # exit 0
    python3 -B verify_pte_moment_barrier.py         # exit 0
    python3 -B verify_ideal_pte_barrier.py          # exit 0 (n = 2..6)
    python3 -B verify_optimal_degree_barrier.py     # exit 0

The trusted evaluator, verifier, and reference solver under
`research/combinatorial/code/iplp/` were not modified. `git diff` against the
session base shows no change there.

## Process note

Iterations 2-5 each authored a verifier and recorded "not executed: gate
denied". An unexecuted check is not evidence, and C3 shows what that costs:
three defects in a single script, plus a sign error it was written to catch.
Run every check before citing it.

## Independent audit (post-session)

An adversarial audit recomputed every witness with fresh arithmetic, without
running the session verifiers. All central claims reproduced: the five ideal
pairs, the Newton cross-check, the Thue-Morse family, the modular pair, the
composition cap, and the signature counts (376,740 = C(28,6),
62,891,499 = C(47,7), 48,903,492 = C(38,8)). Five further defects were found.

## C6 The modular barrier was stated for arbitrary index sets

File: `notes/pte-moment-barrier.md`, combined-barrier model and theorem.

Wrong: "moduli M_j >= 2 (any index set, chosen independently of the
instance)" and "for every modulus set {M_j}".

Correct: the statement holds for every FINITE modulus set. If the set is
infinite, take all primes: agreeing modulo every prime forces every
a_i = b_i, because a nonzero integer has finitely many prime divisors. So an
infinite modulus view is injective and the proof's lcm does not exist.
Verified: no distinct pair below 60 agrees modulo the first 40 primes.

Status: fixed. This is a scope correction, not a weakening of the barrier;
finiteness was already assumed in `modular-query-barrier.md`.

## C7 "8 disjoint colliding pairs, all separating" overstated the target

File: `report.md`, finite-search section.

Wrong: the size-6 scan's 8 disjoint colliding pairs were described as "all
separating", which reads as separating at the recorded target.

Correct: 3 of the 8 separate at t = 1; all 8 separate at some t <= 24. The
recorded n=6 witness does separate at t=1. Reproduced independently.

## C8 Sign slip in the sharpness computation

File: `notes/pte-moment-barrier.md`, Claim 1.

Wrong: `(x d/dx)^{k+1} P(1) = (k+1)! Q(1)`.

Correct: `(-1)^{k+1} (k+1)! Q(1)`. Checked against exact values: k=0 gives
-1, k=2 gives -48, k=4 gives -122880. Nonzero either way, so sharpness is
unaffected.

## C9 Product-mixing degree

File: `notes/ideal-pte-barrier.md`, raising move (2).

Wrong: `F* - G* = c(G(x-t) - G(x))` described as degree n.

Correct: degree n-1 for t != 0. For n=2 and t != 0 the difference is 4x - 8.
The "never constant" conclusion is unaffected.

## C10 Linear-case product identity needs disjointness

File: `notes/ideal-pte-barrier.md`, Lemma 2(c).

Wrong: the identity was stated without a disjointness hypothesis.

Correct: it requires A and B disjoint. A={0,2}, B={1,2} has F-G = x-2 and
both products 0, because the shared root 2 kills the linear factor. All ideal
pairs are disjoint by Lemma 2(a), so every use of the identity in this
session was in the valid case.

## Novelty withdrawal

The n=6 witness `{0,3,5,11,13,16} =_5 {1,1,8,8,15,15}`, described in
`report.md` and `notes/ideal-pte-barrier.md` as "new in iteration 6", is
printed verbatim as the worked example in T. Caley, *The Prouhet-Tarry-Escott
problem for Gaussian integers*, arXiv:1011.1262, Introduction. It was found
here by an independent exhaustive scan, but it is a published classical
example. The novelty label is withdrawn. The size-3 and size-4 witnesses are
also classical.

## Novelty withdrawal, second finding

The same size-6 exhaustive scan that produced the recorded witness also
produced `{0,5,6,16,17,22} =_5 {1,2,10,12,20,21}`. That is Tarry's 1912
solution, printed in the standard equal-sums-of-like-powers tables. The scan
therefore rediscovered two published examples at once. This strengthens the
withdrawal above: nothing in the witness set is novel.

## Citation correction, and an overcorrection to it

The first draft of the integration note cited "Coppersmith et al. (2024)"
at DOI 10.1090/mcom/3917 with a size-11 search "through height 3500". The DOI
and the height were both wrong, so the citation was withdrawn. The subsequent
literature audit located the actual paper and it is now restored:

  D. Coppersmith, M. J. Mossinghoff, D. Scheinerman, J. M. VanderKam,
  Ideal solutions in the Prouhet-Tarry-Escott problem,
  Math. Comp. 93 (2024) 2473-2501, arXiv:2304.11254.

Verified verbatim from the arXiv abstract and full text:

- "Ideal solutions in the PTE problem over Z are known for n <= 10 and
  n = 12."
- "no symmetric ideal solutions with size n = 11 exist with height at most
  2000" (Borwein, Lisonek and Percival, quoted there; height = largest
  absolute value).
- The abstract also defines a PTE solution as two DISJOINT multisets of size
  n with identical kth moments for 1 <= k <= m, and says "in the ideal case
  one requires m = n-1, which is maximal". That independently confirms both
  the disjointness convention and the n-1 ceiling used in Lemma 1(c).

The height is 2000, not 3500, and the bound is symmetric-search-only, which
is why size 11 remains open rather than refuted.

## Reproduced scans

`explore_degree7_dfs.py 7 40` was rerun in the audit pass and reproduced
exactly: 62,891,499 distinct signatures, 0 disjoint collisions, matching
C(47,7). This confirms the n=7 negative bound that the earlier record listed
as not independently reproduced. The n=8 R=30 scan was run once in the audit
pass and reported 48,903,492 signatures with no collision, matching C(38,8);
a second confirmation run was abandoned for time and is not claimed. The n=7
reflected meet-in-the-middle search found no pair for |d| <= 48.
