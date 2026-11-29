# Session log

- 2026-11-29T06:07:48+00:00: session created from `a32dbe6f526516788cb679e27486002c63bd799b` on `main`.
- Next: read the shared result, barrier, and open-problem registers; record the initial hypothesis and falsification test.

- 2026-11-29T06:11:17+00:00: iteration 1: codewhale, exit=1, elapsed=29.246s, timeout=False, interrupted=False, output_limit=False; log=research/sessions/20261129T060748Z-p-np-overnight/runs/iteration-001.log

- 2026-11-29T06:18:22+00:00: iteration 2: codewhale, exit=0, elapsed=300.443s, timeout=False, interrupted=False, output_limit=False; log=research/sessions/20261129T060748Z-p-np-overnight/runs/iteration-002.log

- 2026-11-29T06:26:39+00:00: iteration 3: codewhale, exit=0, elapsed=497.484s, timeout=False, interrupted=False, output_limit=False; log=research/sessions/20261129T060748Z-p-np-overnight/runs/iteration-003.log

- Iteration 4 (2026-11-29):
  - Closed the iteration-3 gap at the maximal budget. Hand-verified IDEAL
    PTE pairs (s_1..s_{n-1} equal, budget n-1) with opposite Subset Sum
    answers at t = 1 for n = 2..5: {0,3}/{1,2} (c=-2), {0,5,7}/{1,3,8}
    (c=24), {0,4,7,11}/{1,2,9,10} (c=180), {0,4,8,16,17}/{1,2,10,14,18}
    (c=5040), where c = F - G is the monic-product difference. All moment
    equalities and the Newton cross-check s_n(A)-s_n(B) = (-1)^{n+1} n c
    verified by exact hand arithmetic.
  - Proved (notes/ideal-pte-barrier.md): budget n-1 is the information-
    theoretic ceiling (s_1..s_n determine the multiset), ideal pairs are
    disjoint, translation/scaling invariance, product identity for the
    linear case, and that the standard raising moves fail: symmetric
    concatenation raises the budget by exactly 1 (never ideal), product
    mixing leaves degree-n junk, and the reflected family
    (x R(x^2) + e splitting over integers, n odd) is rigid under
    appending any two roots.
  - Combined barrier extended: scaling by L = lcm(moduli) preserves
    moment agreement to budget n-1 and opposite answers at t = L, so
    fixed-modulus residues plus degree-(n-1) statistics still fail for
    n in {2,3,4,5}.
  - Unresolved: ideal pairs for every n (literature memory: known up to
    n = 10, Borwein CECM 2002; unverifiable offline); instance-adaptive
    moduli; non-symmetric raw queries. No P vs NP claim.
  - verify_ideal_pte_barrier.py authored but NOT executed (execution gate
    denied in iterations 2 and 3; not retried). Claims rest on written
    proofs plus hand-checked witnesses.

- 2026-11-29T06:37:52+00:00: iteration 4: codewhale, exit=0, elapsed=672.77s, timeout=False, interrupted=False, output_limit=False; log=research/sessions/20261129T060748Z-p-np-overnight/runs/iteration-004.log

- 2026-11-29T06:55:51+00:00: iteration 5: codewhale, exit=1, elapsed=528.845s, timeout=False, interrupted=False, output_limit=False; log=research/sessions/20261129T060748Z-p-np-overnight/runs/iteration-005.log

- 2026-11-29T12:41:44+00:00: checkpoint: Iteration 6 verified and corrected iterations 2-5. Executed all four verifiers plus combinatorial (202 tests) and top-level (6 tests) suites and the algebraic checker; all pass. Fixed model-legality bugs in the modular and PTE checks, fixed broken product_poly/elementary and the n=4 sign in verify_ideal_pte_barrier.py, corrected the Lemma 1(b) constant-term sign. Added an explicit n=6 ideal pair (budget 5) and finite search bounds: no degree-6 collision among 7-multisets with entries <= 26, minimal box-max witnesses for n=3,4. Barrier now holds at the information-theoretic ceiling n-1 for n=2..6. Remaining: ideal pairs for n>=7, instance-adaptive moduli, non-symmetric queries. No P vs NP claim.

- 2026-11-29T12:48:34+00:00: checkpoint: Iteration 6 second pass: fixed the PTE instance-size error (pair size is 2^k, not 2^(k+1); proved-incomplete region is k <= log2(n)). Proved Lemma 3: naive combination A+hC vs B+hD agrees on exactly s_1..s_min(k,l), so cartesian combination cannot build ideal pairs for larger sizes. Stated the exact frontier: k>=n trivially complete, k<=log2(n) incomplete, k=n-1 incomplete for n=2..6, and log2(n)<k<n open for n>=7. Added n=6 to the ideal verifier and 20 padded-PTE frontier checks. New bounds: no size-7 ideal pair with max element <= 40, none at size 8 with max <= 30. Wrote CORRECTIONS.md logging C1-C5 with the guard for each. All four verifiers exit 0; combinatorial 202 tests OK, top-level 6 OK, algebraic checker exit 0; trusted evaluator/verifier/solver unmodified.

- 2026-11-29T12:51:18+00:00: checkpoint: Iteration 6 third pass: added a monotonicity lemma (agreement on s_0..s_K implies agreement at every k<=K) that makes the incompleteness set downward closed, so a single threshold K*(n) exists. Reframed the frontier as K*(n)<=n, K*(n)>floor(log2(n)) from padded PTE, K*(n)=n for n<=6 (includes n=1), and floor(log2(n))<K*(n)<=n open for n>=7. Clarified that 'complete' is information-theoretic, not computational, since the Newton-induced decider is as fast as solving Subset Sum. Validated the DFS search against known n=4 and n=5 pairs (it reproduces them), so the n=7 (R<=40) and n=8 (R<=30) negative bounds rest on a checked enumerator. Added verifier checks for monotonicity, n=1, and 20 padded-PTE frontier collisions. Fixed the note header's stale log2(n)-1 reference. All four verifiers exit 0.

- 2026-11-29T12:57:28+00:00: checkpoint: Iteration 6 final pass: audited Lemma 3 for the multiset size-collapse concern (none; size is n1*n2 by multiset semantics) and relabeled its sharpness clause as empirical (24 exact combinations) rather than proved, keeping only the capping implication as proved. Corrected the odd 'empirical-plus-proof' label for the n=6 witness to 'proved' since an explicit witness with exact integer moment equalities is a certificate; the search that found it is not part of the proof. Added explicit disjointness assertion for all recorded pairs. Added a meet-in-the-middle reflected-pair search, validated against known n=5 reflected pairs, which finds no n=7 reflected pair for |d| <= 48 (structured subfamily only, not a general bound). Final verification: all four session verifiers plus audit_lemma3.py exit 0; combinatorial 202 tests OK (4 skipped), top-level 6 OK, algebraic checker exit 0; trusted evaluator/verifier/solver unmodified. Proved frontier: K*(n)=n for n<=6; floor(log2 n)<K*(n)<=n open for n>=7.

- 2026-11-29T12:57:46+00:00: checkpoint: Iteration 6 cleanup: propagated the C5 size correction into the iteration-3 note's coverage and limits sections (degree <= log2(n) is now proved incomplete; the old text still said log2(n)-1 and described the open region as n-1 moments). Note now states the frontier correctly: n<=6 settled at K*(n)=n, n>=7 open on floor(log2 n)<k<n. Re-ran verify_pte_moment_barrier.py, exit 0.

- 2026-11-29T12:57:49+00:00: session concluded with outcome `unresolved`
