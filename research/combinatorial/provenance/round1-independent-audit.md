<!-- Extracted verbatim from the final report in the ignored intprog .codewhale transcript. The tool transcript itself is not copied. -->

# Round 1 audit report (skeptical referee, read-only)

## Claim-by-claim verification (a)

| Claim | Verdict | One-line justification |
|---|---|---|
| Soundness lemma (01:18-25) | ✅ correct | Contraposition argument is valid; R_i defined exactly as claimed. |
| Theorem 1 (01:30-48) | ✅ correct | x*_j = [a_ij < 0] attains L_i, so cell (L_i mod p) ∈ R_i is nonempty whenever b_i ≥ L_i; converse vacuous. |
| Theorem 2, "every strict subset of its rows is satisfiable" (01:56) | ❌ FALSE | Deleting only pigeon 2's upper-bound row from PHP(2) (keeping all other 7 rows) is infeasible by total occupancy (≥3 demand vs 2 capacity); brute force confirms 7 of 254 strict subsets infeasible at k=2. |
| Theorem 2, "no residue certificate over a strict subset of rows fires for any modulus" (01:56-57) | ❌ FALSE | PHP(2), subset {P0⁻,P1⁻,P2⁻,H0,H1} (5 rows), modulus 5: all residue cells empty → certificate fires; fires for every p ≥ k+2 (k=2: p=5,7,11,13 on 7 subsets; k=3: p=5,7 on 15 subsets). |
| Theorem 2, pair (P_p⁺, P_p⁻) with p=3 (brief item 2) | Partially true | 3 of 4 cells are empty, but cell (1,2) has count 32 → certificate does NOT fire; in fact no *pair* certificate ever fires on pigeonhole (k=2..5, all 6 certifier primes, verified exhaustively). Satisfiability of row subsets ≠ residue-cell attainability — the doc conflates them. |
| Theorem 3 (01:81-108) | ✅ correct | T1 solvable (x=(1,1)), T2 unsolvable (values 0,2,3,5 ≠ 4); residue identity for p | M holds; all row-subset group tables identical (verified); 1/2-error claim valid. |
| Theorem 4 formula (01:110-122) | ❌ FALSE as stated | For w outside the weight span the formula computes #{x : a·x ≡ w (mod p)} ≠ C(w). Counterexample: a=(1,2), p=5, q=11, ω=3, w=6 → formula=1, C(6)=0. Missing hypothesis: w ∈ [Σ min(0,a_j), Σ max(0,a_j)]. The code restricts to the span, so the code is correct (120/120 fuzz vs brute force, mixed signs, incl. b<lo and b≥hi). |
| Theorem 4, "q > 2^n suffices" (01:121) | ✅ correct | 0 ≤ C(w) ≤ 2^n < q determines the integer count from its F_q residue. |
| Theorem 4 complexity (01:130-135) | ⚠️ loose | See complexity section; doc's O(np)/O(n²p) need the iterative-power trick (code does pow() per term → extra log p); O(np²) full-range bound is valid but loose (actual O(p²) over ≤ p weights). |
| O1 (01:138-152) | ⚠️ misattributed | "q ∈ [2^n, 2^n+O(p^5.2)] exists by Linnik-type bounds" is false (Linnik gives q ≤ Cp^5.2, not short-interval existence); scan of the AP terms costs O(p^4.2)=O(2^0.81n), not O(p^5.2). Correctly labeled conditional/exponential either way. |
| 02: JointResidueCertifier design/correctness | ✅ code sound | Both convolution branches kept (candidates.py:202-207); fires only when a pair is jointly infeasible (lemma). |
| 02: "Theorem 2 shows pigeonhole instances can never be certified from a strict row subset" / "proven limit of the information model" | ❌ FALSE | Theorem 2 is false; more sharply, for M=2 the certifier *does* separate the twins (T2 → infeasible via pair (0,1) mod 11, T1 → unknown). The unresolved verdicts are artifacts of pair-only checking and of M=30030, not theorems. |
| 02: SuperincreasingGreedy correctness | ⚠️ unsound edge | Exchange argument is correct for feasible instances, but b < 0 returns x=(0,…,0) as "optimal" on an infeasible instance (verified: A=((1,2,4),), b=(-1,) → optimal, infeasible). Violates the one-sided-never-wrong discipline; no generator/test triggers it. |
| 02/03: guard limits, incident, per-candidate numbers | ✅ verified | MAX_N=22, MAX_P=512, MAX_Q_SCAN=5000 match code (candidates.py:237-239); store experiments 5-7 reproduce every number in 03 (2/33, 19/5, 13/4; primes 152717/160397; rows 1,6 & 2,5 mod 11 both brute-force infeasible). |
| 03: "zero wrong verdicts, no counterexamples" | ✅ verified | Round-1 runs contain only correct/unresolved; 0 counterexample rows tied to the three candidates (all 73 are zero_point). |
| 03: "71 tests pass" | ⚠️ nearly | 71 ran, 4 skipped (scipy-gated). |
| 03: store totals (101/7/260/50) | ✅ accurate at write time | Timestamps show the later selftest (12:30:19, after the 12:29 doc) added 90 runs + 23 counterexamples; store now 8 experiments/350 runs/73 counterexamples. |
| 00: C2 "status: proven" (00:84-88) | ❌ FALSE | Consequence of Theorem 2 being false on both clauses. |
| 00: C4 "requires a field exceeding 2^n" (00:98-101) | ⚠️ overstrong | CRT over several small fields would also decode the count; only this single-field construction requires q > 2^n. |
| Evaluator/verifier/solvers untouched | ✅ imports clean, ⚠️ history unverifiable | evaluator.py:12-16 imports only counterexamples/model/solvers/tracking/verifier; no git repo exists, so "never modified" cannot be verified against history. |

## Mathematical errors with counterexamples (b)

1. **Theorem 2, claim 1 — false.** PHP(2), rows = {P0⁺,P0⁻,P1⁺,P1⁻,P2⁺,P2⁻,H0,H1}. Delete only row 4 (P2⁺). Pigeons 0,1 have both rows (exactly one hole each); pigeon 2 has only its lower row (≥ 1 hole); holes ≤ 1 each. Total demand ≥ 3, capacity 2 → infeasible. The proof at 01:62-65 breaks exactly here: "send p0 to a hole whose row is missing" assumes a hole row is also missing, which is not the case. "Minimally unsatisfiable" (01:75) is false for the row encoding.
2. **Theorem 2, claim 2 — false.** PHP(2), S = rows {1,3,5,6,7}, p = 5: R⁻ = {-2,-1} mod 5 = {3,4} per pigeon, holes {0,1}. Any counted point needs s_p ∈ {1,2} per pigeon and occ_h ∈ {0,1} per hole, so Σ occ ≤ 2 < 3 ≤ Σ s_p — contradiction, hence every product cell is empty and the certificate fires. General pattern: fires iff p ≥ k+2 (residues then distinguish all occupancy values); for p ≤ k+1 residue collisions keep cells nonempty. So C2's "proven" status, 01's "consequently…never fires", and 02's "pigeonhole instances can never be certified from a strict row subset" are all false. (The shipped JointResidueCertifier is unaffected: it only builds pair tables, and pairs provably never fire on pigeonhole.)
3. **Theorem 4 statement — false for general w.** a=(1,2), p=5 (p > Σ|a|=3), q=11 (prime, ≡1 mod 5, > 2²), ω=3 (primitive 5th root): the displayed formula yields 1 at w=6 and w=8 while C(6)=C(8)=0. Requires w ∈ [Σ min(0,a_j), Σ max(0,a_j)]. The code (candidates.py:333-354) restricts to [lo, hi], so 02's "Correctness: Theorem 4" citation silently leans on an unstated hypothesis.
4. **"Twins information-theoretically indistinguishable to this machinery" (02:36-41, 03:17-18) — false.** The certifier reads interval bounds, not only residues: for M=2 (coefficients (6,4), bound (8,−8)) it fires pair (0,1) mod 11 on T2 and returns infeasible while T1 stays unknown. Theorem 3 itself is correct and its scope paragraph (01:103-108) is honest; the misapplication in 02/03 is not.
5. **"Exponential in n" (01:60-61, C2) — wrong asymptotics.** p^m = p^{3k+2} = p^{Θ(√n)} (n = k(k+1)) is *sub*exponential in n. Also "needs a table of size p^m" is only true of the naive convolution; exact enumeration computes the product cells in 2^n time.

## Complexity overclaims (c)

- 01:131 "product costs O(n p) multiplications" — code computes `pow(base, k, q)` per (j,k), i.e. O(n p log p) as implemented; O(np) needs the iterative ω^k trick.
- 01:133 "witness recovery O(n² p)" — same log p factor in `_recover_witness` (candidates.py:375-380).
- 01:133 "full weight range costs O(n p²)" — valid but loose upper bound (actual: O(p²) over ≤ p weights after the O(np log p) precompute).
- O1 (01:147): "searching the interval costs O(p^5.2) = O(2^n)" — the number of candidates ≡ 1 mod p in the interval is p^4.2 = 2^0.81n; and the existence claim is not Linnik. Errs conservative, still misstated.

## Severity list (d)

- **BLOCKER** — Theorem 2 claim 1 false (7 counterexamples at k=2; total-occupancy refutation); invalidates C2 as "proven".
- **BLOCKER** — Theorem 2 claim 2 false (PHP(2), rows {1,3,5,6,7}, p=5 fires; fires for all p ≥ k+2); the "pigeonhole rigidity" headline result of the round is wrong on both clauses.
- **MAJOR** — Theorem 4 statement false as written (missing span hypothesis; counterexample above). Code correct.
- **MAJOR** — SuperincreasingGreedy returns an infeasible point as "optimal" for b < 0 (candidates.py:426-435 lacks a b<lo check); breaks the one-sided soundness discipline; untested.
- **MAJOR** — 02/03 "information-theoretically indistinguishable to this machinery / proven limit of the information model" false (M=2 counterexample).
- **MINOR** — "exponential in n" and "needs a table of size p^m" overstatements (subexponential in n; enumeration alternative).
- **MINOR** — O1 Linnik misattribution and O(p^5.2) scan cost (actual O(p^4.2)).
- **MINOR** — Theorem 4 complexity statements vs the pow()-based implementation (log p factors); "requires a field exceeding 2^n" in C4/03.
- **MINOR** — 03 "71 tests pass" (4 skipped); store totals now stale post-selftest (accurate at write time).
- **MINOR** — 00 barrier map: framework knapsack family is single-row optimization, not "exactly" the two-row subset-sum equality shape.
- **NIT** — 02:23 "Theorem 1 lemma" mis-citation (it is the soundness lemma of 01:18-25); test_candidates.py:107-115 asserts the false Theorem 2 as its justification; twin test uses only M=30030; no test for greedy b<0.

Positives worth preserving: the soundness incident description is corroborated (the x_t=0-dropping bug provably fires false certificates: 1463 false infeasibilities among random seeds 0-59, and fires on PHP(2) pair (0,1) mod 3); Theorem 1, Theorem 3, and the soundness lemma are correct; the DFT code, guards, λ-consistency check, and greedy exchange argument (for feasible instances) check out; every evaluation number in 03 matches the record store, and the zero-wrong-verdicts/no-counterexamples claims for round-1 candidates are true.

### SUMMARY

Round 1's empirical hygiene is genuine (evaluator clean of candidate imports, store numbers reproducible, zero wrong verdicts from round-1 candidates, incident description accurate), and three of the four theorem-adjacent constructions (Theorem 1, Theorem 3, the span-restricted DFT code) are correct. But the flagship deliverable — "pigeonhole rigidity" (Theorem 2 / C2 "proven") — is **false on both clauses** with explicit counterexamples (infeasible strict subsets exist; strict-subset residue certificates fire for p ≥ k+2). Theorem 4's statement is false as written without the weight-span hypothesis, SuperincreasingGreedy has an untested b<0 soundness bug, and the "proven limit of the information model" claims misapply Theorem 3 (M=2 separates the twins). Round 1 therefore established far less than the docs claim.

### EVIDENCE

Inspected: docs/research/00-03, iplp/candidates.py, iplp/generators.py, iplp/evaluator.py, iplp/verifier.py, iplp/solvers.py, iplp/model.py, iplp/records.py, iplp/tracking.py, iplp/counterexamples.py, tests/test_candidates.py, tests/test_generators.py, README.md. Ran: full unittest suite (71 tests OK, 4 skipped) via `python3 -B -m unittest` (read_only); 8 read-only python3/sqlite3 probes (Theorem 2 subset scan k=2/3 × moduli, pigeon pair cells mod 3, Theorem 4 counterexample, DFT fuzz 120/120, greedy b<0 case, buggy-branch reproduction, twin/M sweep, round1 store queries). One tool error: an `env`-prefixed command was denied once by the shell policy; rerun with `read_only: true` succeeded. No files were modified (no git repo exists, so historical "never modified" claims are unverifiable).

### CHANGES

None.

### RISKS

- Without git history, the ground rule "evaluator/verifier/solvers are never modified" is only statically verifiable (imports are clean today).
- The false Theorem 2 is cited downstream (C2 status "proven", 02 failure-mode, test message at tests/test_candidates.py:114), so fixing the doc requires rewriting C2 and the round-1 interpretation, not a one-line patch.
- The pair-only JointResidueCertifier remains sound; a future k-row extension would (correctly) start firing on pigeonhole at p ≥ k+2, contradicting the current doc narrative — the docs should say pairs are provably blind, not that row-subset certificates are.

### BLOCKERS

None for this audit; every claim was checkable with the read-only evidence above. The only unavailable capability was git-based provenance (no repository), which affects the "untouched machinery" ground rule and is noted in RISKS.
