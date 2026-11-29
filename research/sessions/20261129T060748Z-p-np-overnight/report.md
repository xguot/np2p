# Final report

Session 20261129T060748Z-p-np-overnight. Every claim is labeled with the
status defined in `research/PROTOCOL.md` (proved, externally established,
conditional, conjectural, empirical, refuted, unresolved). Iterations 1-5
were produced by earlier passes over this same session; iteration 6 verified,
corrected, and extended them. Corrections are explicit, never silent.

## Question and claim

Can a compressed exact representation of a Subset Sum instance decide it?
This session studied two candidate families named in OPEN-PROBLEMS.md:

    (A) fixed-modulus residue fingerprints;
    (B) exact symmetric statistics (power sums) of bounded degree k.

Proved (negative, universal within each family):

- No deterministic procedure whose queries are functions of fixed-modulus
  residues decides Subset Sum (iteration 2).
- No deterministic procedure whose queries are functions of exact symmetric
  statistics of degree <= k decides Subset Sum, for every k: Prouhet-Thue-Morse
  pairs of size n = 2^k (iteration 3; size corrected in iteration 6).
- Both combined still fail (iteration 3).
- The symmetric-statistic barrier holds at the MAXIMAL budget n-1 for
  n in {2,3,4,5,6}, via explicit ideal PTE pairs, and budget n-1 is the
  information-theoretic ceiling because s_1..s_n determine the multiset
  (iterations 4-6). The combined residue-plus-statistics barrier extends to
  budget n-1 for these n by scaling by the lcm of the moduli.

No P vs NP statement is claimed anywhere.

## Classification

- Master adversary-pairing lemma: proved (iterations 3-4; Dobkin-Lipton 1979
  style, attributed from memory only).
- Newton identities (s_j <-> e_j over Q): externally established, elementary.
- Prouhet-Thue-Morse power-sum identity and sharpness at m = k+1: proved
  (Prouhet 1851, re-proved in-session).
- Fixed-modulus residue barrier: proved (iteration 2).
- Bounded-degree moment barrier and combined barrier: proved (iteration 3).
  The shift construction (a+L, b+L, t=L+1) is refuted in-session.
- Structure lemma: s_1..s_{n-1} equal iff the monic characteristic
  polynomials differ by a constant c (ideal pairs); s_1..s_n equal iff the
  multisets are equal; ideal pairs are disjoint; translation and scaling
  preserve ideal-ness; linear-case product identity: proved (iteration 4;
  sign in the constant-term formula corrected in iteration 6).
- Ideal pairs for n = 2,3,4,5,6 with opposite answers at t = 1: proved by
  exact integer arithmetic (iterations 4-6). The n = 6 pair is new here.
- Newton cross-check s_n(A) - s_n(B) = (-1)^{n+1} n (e_n(A) - e_n(B)):
  proved, verified exactly for n = 2..6.
- Standard raising moves (symmetric concatenation, product mixing, two-root
  append to a split x R(x^2) + e) fail to produce ideal pairs from ideal
  pairs: proved (iteration 4; re-checked in iteration 6).
- Lemma 3: the naive cartesian combination A + hC vs B + hD agrees on
  s_1..s_min(k,l) (proved), so combining two pairs never exceeds the weaker
  one's budget and cannot build ideal pairs for larger sizes. Sharpness at
  min+1 is empirical on the tested family (24 exact combinations), not
  proved.
- Existence of ideal pairs for every n; instance-adaptive moduli;
  non-symmetric raw-value queries: unresolved.
- Computational verification: EXECUTED in iteration 6. Four scripts pass with
  exit status 0. Three defects found and fixed in the checks, plus one sign
  error in a prior note (details below).

## Correctness argument or counterexample

Iteration 2 (residues): the pair (1,0,...,0) and (1+L,0,...,0) with
L = lcm(moduli) has identical residues and opposite answers at t = 1.

Iteration 3 (moments): P(x) = prod_{i=0}^{k} (1 - x^{2^i}) = (1-x)^{k+1} Q(x),
Q(1) != 0; the operator (x d/dx)^m at x = 1 kills P for m <= k and is nonzero
at m = k+1, so A = {j : eps(j) = +1}, B = {j : eps(j) = -1} agree on s_0..s_k
and differ on s_{k+1}. Opposite answers at t = 1: 1 in B, and the smallest
positive element of A is 3 for k >= 1. Scaling by L = lcm(moduli) with target
L gives the combined barrier.

Iterations 4-6 (ideal pairs, budget n-1). If A, B are n-multisets with monic
polynomials F, G, then s_1..s_{n-1} agree iff F - G is the constant
c = (-1)^n (e_n(A) - e_n(B)); this is Newton's identities read as coefficient
comparisons. Such a pair is ideal when c != 0. The witnesses are:

    n=2  A={0,3}            B={1,2}            F-G = -2
    n=3  A={0,5,7}          B={1,3,8}          F-G = 24
    n=4  A={0,4,7,11}       B={1,2,9,10}       F-G = -180
    n=5  A={0,4,8,16,17}    B={1,2,10,14,18}   F-G = 5040
    n=6  A={0,3,5,11,13,16} B={1,1,8,8,15,15}  F-G = -14400

Each has 0 in A and 1 in B, so at t = 1 the answer is NO for A (its smallest
positive element exceeds 1) and YES for B. Each pair therefore has opposite
answers while agreeing on every symmetric statistic of degree <= n-1.
Newton's identity confirms the degree-n split independently of the products:
s_n(A) - s_n(B) = (-1)^{n+1} n (e_n(A) - e_n(B)). For n = 5, for example,
s_5 differs by -25200 = (-1)^6 * 5 * (-5040). The master lemma then forces
every symmetric-statistic procedure with budget n-1 to err on one of the pair.

Tightness (Lemma 1(c)): agreement on s_1..s_n fixes e_1..e_n, hence the monic
polynomial, hence the multiset. So no pair agrees on n moments and budget n-1
is exactly the largest reachable budget.

## Worst-case bit complexity

Negative results only; no positive algorithm is proposed. The barrier
arguments are information-theoretic: they hold for any query count, modulus
sizes, and evaluation bit budget, so no bit-complexity analysis of the
procedure can rescue the representations. Computing s_0..s_k exactly costs
poly(n, k log a) bit operations, so the failure is not an arithmetic-cost
artifact.

## Exact frontier of the symmetric-statistic model

For a budget-k symmetric-statistic procedure, let n be the instance size.
"Complete" below is information-theoretic: the view determines the answer.

Monotonicity (proved): if two instances agree on s_0..s_K then they agree on
s_0..s_k for every k <= K, so incompleteness at budget K refutes every
budget at most K. The incompleteness set is therefore downward closed and
there is a single threshold K*(n) with incompleteness exactly for k < K*(n):

- K*(n) <= n: at budget k >= n the view determines the multiset by Newton,
  so it carries full information (and only that; the decider is as fast as
  solving Subset Sum on the reconstructed instance).
- K*(n) > floor(log2(n)): the Prouhet-Thue-Morse pair of size 2^k, zero
  padded to size n, collides with opposite answers at every k with
  2^k <= n. (Proved iteration 6. The iteration-3 note wrote the pair size as
  2^{k+1}; it is 2^k, so this region is one degree wider than first stated.)
- K*(n) = n for n in {1,2,3,4,5,6}: the explicit ideal pairs (degree n-1)
  plus monotonicity refute every k <= n-1, and k >= n is complete. So at
  these sizes the model is completely characterized, and symmetric
  statistics of every degree below n are insufficient.
- n >= 7: floor(log2(n)) < K*(n) <= n is open. For n = 7 budgets 3-6 are
  open; for n = 8, budgets 4-7. The exhaustive scans found no ideal pair
  with maximum element <= 40 at n = 7 (62,891,499 signatures) or <= 30 at
  n = 8 (48,903,492 signatures).

So the proved statement is a complete characterization for n <= 6 and a
precise two-sided gap for n >= 7. The gap is not an artifact of a weak
construction: Lemma 3 shows the naive cartesian combination cannot close it,
and the standard raising moves fail at the first step.

## Computational checks and limitations

All four verifiers were executed in iteration 6 from the session worktree:

    python3 -B verify_modular_query_barrier.py     # exit 0
    python3 -B verify_pte_moment_barrier.py        # exit 0
    python3 -B verify_ideal_pte_barrier.py         # exit 0
    python3 -B verify_optimal_degree_barrier.py    # exit 0

The project regression suites also pass:

    PYTHONPATH=research/combinatorial/code python3 -m unittest discover \
        -s research/combinatorial/tests -v        # 202 tests, OK (4 skipped)
    python3 -m unittest discover -s tests -v      # 6 tests, OK
    python3 -B research/algebraic/experiments/verify_bip_algebra.py  # exit 0

Defects found and corrected in iteration 6 (recorded, not hidden):

1. verify_modular_query_barrier.py tested a bit probe against a modulus set
   not containing 2^(b+1), placing the probe outside the residue model. Fixed
   by building the colliding pair from a modulus set that includes 2^(b+1).
2. verify_pte_moment_barrier.py used a degree-1 adaptive statistic at degree
   budget k = 0, outside the model. Fixed by branching on s_0 only at k = 0
   and recording s_1 as a boundary check.
3. verify_ideal_pte_barrier.py (authored iteration 4, never executed) had a
   wrong coefficient index in elementary() and a wrong Horner recurrence in
   product_poly(); it also recorded the n = 4 constant as +180 when F - G is
   -180. All three fixed; the script now passes.

Finite search evidence (empirical only, not proof):

- Size-6 witness from an exhaustive scan of 376,740 multisets of size 6 with
  entries in [0,22]: exactly 8 disjoint colliding pairs. Correction (audit):
  only 3 of the 8 separate at t = 1; all 8 separate at some t <= 24. The
  earlier wording "all separating" was wrong about the target.
- Minimal box-max witnesses: n=3 {0,3,3}/{1,1,4} (max 4, none below);
  n=4 {0,3,4,7}/{1,1,6,6} (max 7, none below); n=5 none with max <= 17.
- Size-7 negative bound: no two 7-multisets with entries in [0,40]
  (62,891,499 signatures) agree on s_1..s_6, so an n=7 ideal pair would need
  a maximum element of at least 41. The reflection ansatz finds nothing for
  c in [10,34].
- Size-8 negative bound: no two 8-multisets with entries in [0,30]
  (48,903,492 signatures) agree on s_1..s_7. Budgets 0..3 at n=8 are already
  excluded by padded PTE pairs, so the first open degree at n=8 is k=4.
- Reflected subfamily at n=7: no reflected pair (A = d + c, B = -d + c with
  odd power sums of d vanishing) for |d| <= 48. The meet-in-the-middle routine
  reproduces known n=5 reflected pairs, so this is a checked negative result
  for one structured family, not for all ideal pairs at n=7.

Limitations: exact brute-force subset sums and moment checks are exact and
complete for the listed instances only. They establish the listed theorem
instances and no universal existence statement. The evaluator, verifier, and
reference solver under research/combinatorial/code/iplp were not modified.

## Literature and provenance

Prouhet-Thue-Morse identity: Prouhet 1851 (re-proved in-session, so the
attribution is non-load-bearing). Ideal PTE solutions (degree n-1): the n=5
pair is a classical Escott-type example; a CECM survey by Borwein ("The
Prouhet-Tarry-Escott problem", 2002) reportedly gives ideal solutions up to
n = 10 and treats existence for all n as open. These citations are from
memory and were NOT verifiable offline in this archive; no network was used.
Dobkin-Lipton 1979 adversary pairing: attributed from memory. Newton
identities: elementary.

## Remaining questions

- Do ideal PTE pairs exist for every n? If yes, budget n-1 barriers hold for
  all n and no symmetric-statistic representation below degree n decides
  Subset Sum. This session settles n <= 6 and leaves n >= 7 open.
- Instance-adaptive moduli (open since iteration 2).
- Non-symmetric raw-value queries (trivially sufficient when unbounded; the
  question is their polynomial query complexity).
- Whether any compressed exact representation outside both families exists
  with polynomial size, evaluation, bit length, and decision cost. This is
  the live open problem; this session proves two natural candidate families
  insufficient and locates the symmetric-statistics ceiling exactly at
  budget n-1 for n <= 6.

## Integrate before trusting

This is a session branch and does not merge automatically. A reviewer should
(i) re-run the four verifiers and the regression suites, (ii) check Lemma 1
and Lemma 2 proofs against `research/PROTOCOL.md`, and (iii) if accepted,
register the barrier in `research/KNOWN-BARRIERS.md` and add the
"ideal pairs for all n" question to `research/OPEN-PROBLEMS.md`. Nothing here
should be presented as establishing P = NP.
