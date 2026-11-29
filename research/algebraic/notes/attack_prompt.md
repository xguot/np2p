# Attack Brief — Polynomial-Time Subset Sum (v3)

## Mission

Find an exact polynomial-time algorithm for SUBSET SUM on arbitrary binary
inputs, or prove that a whole family of approaches cannot yield one. Success
(exact, poly, worst-case) is equivalent to P = NP, so treat every candidate
as guilty until it passes the gauntlet below. Result kinds, all valuable:

- (a) a candidate algorithm with proof and full gauntlet results,
- (b) a quantified collapse of one open attack line,
- (c) a family-level impossibility theorem.

Read theory.org first — it now holds seven failure points, including the
closed Future-Sum Sufficiency Theorem. Read carry_dag_demo.py and
verify_sufficiency.py for the harness. Extend the harness; keep everything
importable as functions.

## Instance and conventions

Input: n numbers a_1..a_n and target t, all in binary; m = max bit length;
input size n*m bits. Question: does there exist x in {0,1}^n with
sum_i x_i a_i = t.

Columns j = 0..m-1, LSB first. Per-column carry equation:

    s_j + c_j = t_j + 2*c_{j+1},   s_j = sum_i x_i * a_{i,j},   c_0 = 0,
    c_j in [0, n].

Carries are the mixed-radix encoding of the running sum — the only channel
carrying magnitude information through the columns. Two exponential
resources compete: 2^n (subsets) and 2^m (magnitude). The hard regime is
n ~ m, where both fire.

## Inherited state — do not rediscover

### Known results

- NP-complete (Karp). A standard 3-SAT reduction exists; use it for hard
  instances.
- Best exact algorithms: meet-in-the-middle O(2^(n/2) * poly); value DP
  O(n*t) pseudo-poly (bitset /64 time, O(t) memory — poly only when t is
  poly).
- Lattice attacks (Lagarias-Odlyzko) solve low-density instances (density
  n/m below ~0.6463) in expected poly time; hardness concentrates at
  density near 1.

### RH/GRH update (2026-11-28)

- Read number_theory_reopening.md before reviving any prime or finite-field
  approach. Alpöge's verified scope is RH for zeta plus GRH for all Dirichlet
  L-functions. It does not include arbitrary Dedekind/Hecke/Artin L-functions.
- Recovered: under this Dirichlet GRH, the least quadratic nonresidue modulo
  odd prime p is O(log^2 p), so a deterministic scan constructs an irreducible
  quadratic in worst-case poly(log p) bit time. This reopens only the
  degree-two finite-field construction.
- The general Adleman–Lenstra exact-degree construction cites an ERH
  prime-selection bound whose zero-family scope has not been shown to be
  Dirichlet-only. Do not claim it is discharged until that implication is
  proved.
- Prime existence, randomized expected construction, and deterministic
  worst-case construction are separate deliverables. A prime bounded by a
  numeric polynomial in q may still require exponentially many deterministic
  trials in log q.
- RH/GRH does not resolve carry identity consistency, graph state explosion,
  modular fingerprint false positives, or CRT/DFT aliasing. Do not reopen
  those lines without a new combinatorial argument.

### Closed failure points (theory.org)

1. Carry-free GF(2) relaxation: poly, unsound — carries carry the magnitude.
2. ILP formulation: exact, NP-hard, carry chain non-convex.
3. Carry-only DAG: O(n*m) nodes, unsound (accepts a=[5], t=4; 271/400 false
   positives).
4. Sound identity DAG: exact, 2^(n/2) mid states on paired-tag
   a_i = 2^(i//2) + 2^(n+i).
5. Count-per-type compression: CLOSED. Distinctness horizon
   j ~ m - 2*log2 n (birthday over {0,1}^(m-j)); type DAG is >99.9%
   identical to the sound DAG on planted n=m=16, 1:1 on paired-tag.
6. Hash sufficiency (carry, |X|, sum mod q): CLOSED as an exact state summary.
   Mod-q erases exact magnitude; real backward-reachability detector finds
   divergences on 26/200 random instances (n=10). A summary claimed to preserve
   every suffix continuation cannot merge distinct live sums. A filter may
   still be used if every collision is retained and exactly verified; the
   open question is whether that workflow can prune enough in the worst case.
7. Future-Sum Sufficiency Theorem: CLOSED, with exact scope.
   - Sufficiency (proved): at a fixed stage, same partial sum => same
     future feasibility. Depends on X only through S_X = sum_{i in X} a_i;
     in the column DP the carry is reconstructed from selected low residues,
     c_j = (sum_{i in X} (a_i mod 2^j) - (t mod 2^j)) / 2^j.
     This carry is not determined by the full partial sum.
   - Minimality (proved for uniform prefix-only policies): for fixed
     nonnegative target t, distinct prefix sums in [0,t] are separated by a
     one-item nonnegative suffix, including the boundary case S=t; all sums
     >t are dead and may merge. This is a family bound over suffixes, not a
     lower bound on every fixed instance, since an instance-adaptive solver
     can use suffix and target information.
   - The exact partial sum is a sufficient state for item-order or
     least-set-bit-order DP. The usual value DP has at most min(2^k,t+1)
     states after k items. The carry-identity state is finer: equal partial
     sums can have different carries (178/400 measured node-count
     differences; example {3,3,3,1}, t=8 is in theory.org).
   - Witness: paired-tag has all 2^n subset sums distinct (high tags
     uniquely encode X); every n/2 prefix has 2^(n/2) raw sums. The
     uniform-policy lower bound uses t=1+sum(a_i) and separating suffixes
     padded with zeros (or values >t if items must be positive) to the same
     remaining length; the target-0 carry-DAG demo is only a forward
     graph-size measurement.
   - Decomposed verification: sufficiency 0/400 failures, carry-pinning
     0/400, counts-equality 178/400 failures (that last check is a
     refinement statement, not a counterexample).
   - Meaning: equal exact partial sums at one fixed stage have the same
     future feasibility because the undecided suffix is common. The carry
     formula uses selected low residues; equal total sums do not force equal
     carries. For fixed nonnegative target t, sums above t are dead and may
     merge. State lower bounds must specify whether the machine is uniform
     over suffixes/targets or adaptive to the fixed instance.

### Trust rules (apply to your own work too)

- Never conflate checks. Every empirical claim must be decomposed: which
  check failed on which instances, with the failing instances printed.
  theory.org once said "zero counterexamples" while the harness printed
  thousands — the counts-equality check had been conflated with
  sufficiency. Decompose before you cite.
- Wire every number in theory.org into the harness; re-run before citing.
- A "theorem" with an unproved converse is not a theorem: state the exact
  direction and the model (prefix-determined vs adaptive).

## Open attack lines (non-DP mechanisms, in priority order)

1. Algebraic / Smith normal form. sum_i x_i a_i = t is one linear equation
   over the 0/1 cube. What does the unimodular (SNF) structure of
   (a_1..a_n, t) say about existence of a 0/1 solution? Expected collapse:
   SNF solves the lattice version and ignores the hypercube constraint —
   locate the exact point where the cube re-enters.

2. Generating function / coefficient extraction. The carry chain is
   schoolbook multiplication: prod_i (1 + z^{a_i}) is the counting version,
   and the carry DAG is an evaluation strategy for it. Ask whether any
   factorization (root-of-unity filters, CRT over z, divide-and-conquer
   products) extracts the z^t coefficient without ~2^m work. Counting is
   #P-hard; find the decision-level obstacle precisely, and check whether
   the carry structure gives any factorization the DFT lacks.

3. Filter-vs-magnitude tradeoff. The fixed-target state-separation lemma
   rules out merging distinct live sums when the summary itself must preserve
   every suffix continuation. It does not rule out a filter that retains all
   colliding candidates and verifies them. Such a summary needs as many
   states as distinct reachable sums in [0,t] (at most min(2^k,t+1) after
   k items), but no lower bound on filter-and-verify runtime follows. Measure
   survivor counts and seek a worst-case bound before making an impossibility
   claim.

4. Certificate geometry. Every YES instance has an n-bit certificate. Ask
   whether the carry equations give local moves on the hypercube with a
   short path to a certificate (gradient-like structure). theory.org claims
   the carry chain is non-convex — verify independently with actual
   experiments, do not trust the claim. Any local-search candidate must
   survive planted n ~ m instances.

5. Phase-transition measurement. With the DAG variants in the harness, map
   exact node counts against (n, m, density). Locate the boundary where the
   exact state space becomes polynomial and check whether it coincides with
   the known poly regimes (m = O(log n), low density) or extends them.
   Coincidence supports the sufficiency theorem; extension is a new solver.

6. Quantum and other models. theory.org section 4 documents the Ising
   spectral-gap failure. Revisit only with a mechanism that addresses the
   gap directly; otherwise leave closed.

## Mandatory falsification gauntlet

Every candidate passes all of these before being called a result:

- Brute-force agreement on at least 10^4 random instances, n <= 22,
  mixed m.
- Reject the relaxation traps a=[5], t=4 and {3,3,3,1}, t=8: a candidate
  that accepts either is a relaxation, not a solver.
- Any compression: per-column node counts against sound_carry_dag on
  paired-tag and planted n=m=16, wired into the harness. >99.9% identity
  means no compression happened.
- Any equivalence-class or hash candidate: the real backward-reachability
  divergence detector, at least 10^3 random instances (n <= 14), zero
  divergences, plus brute-force agreement.
- Run n = m in {50, 100, 200} with planted subsets: report state counts,
  wall time, and the exact complexity expression. Blowup is data — report
  the measured blowup as the failure point.
- Instances from the standard 3-SAT reduction at n ~ m.
- Self-audit traps: pseudo-poly is not poly; bitsets hide O(t) memory;
  approximate or randomized-with-error answers are not exact; relaxations
  are not solvers; verify-after-guess needs an exact verification step and
  a poly guess generator.

## Deliverables

- (a) An exact polynomial algorithm with proof sketch, complexity
  expression, and complete gauntlet results. Suspect it strongly; re-run
  everything before reporting.
- (b) A precise write-up of the attack line worked, the exact collapse
  point, and measured evidence, in theory.org's failure-point format, with
  decomposed checks and failing instances printed.
- (c) A family-level impossibility theorem (filter-vs-magnitude tradeoff,
  SNF-cube separation, coefficient-extraction obstacle), stated with its
  exact direction and model assumptions, proved, and with witness instances
  wired into the harness.

Priority: (b) and (c) are the mainline — every closed line tightens the
hardness anatomy. Treat (a) as the unlikely jackpot. Produce (b) without
shame — the accumulated failure points are this project's state of the art.
Before adding infrastructure, first recover the quadratic finite-field
construction above and check whether the exact task needs only that
Dirichlet-GRH case. For any more general prime/field construction, prove
correctness and worst-case bit complexity separately from its existence
bound.
