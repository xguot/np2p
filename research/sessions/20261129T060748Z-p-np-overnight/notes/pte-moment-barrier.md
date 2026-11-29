# Barrier: bounded-degree symmetric statistics cannot decide Subset Sum

Session 20261129T060748Z-p-np-overnight, iteration 3. Status of every claim is
labeled at first use. This note complements the iteration-2 barrier
(`modular-query-barrier.md`), which rules out fixed-modulus residue
fingerprints. The model here covers the disjoint class of raw-value
compressed representations built from exact symmetric statistics of bounded
degree (power sums, elementary symmetric hashes, moment normal forms).

## Model

A symmetric-statistic procedure is a deterministic decision procedure for
Subset Sum whose every query value is determined by the instance only
through the exact power sums

    s_m(a) = sum_i a_i^m,   m = 0, 1, ..., k

for a fixed degree budget k, together with the target t; branches and the
final output may be arbitrary functions of all queried values (adaptivity is
allowed). The query functions are fixed by the procedure, independent of the
instance. This model subsumes every query of the form "f of the multiset,
where f is any symmetric polynomial of total degree <= k", by the Newton
identities recorded below. It escapes the iteration-2 model because exact
power sums are not functions of fixed-modulus residues.

## Master lemma (proved here; folklore adversary pairing)

Lemma. Let pi be any function on instances and P a deterministic procedure
whose transcript (sequence of query values, branch choices, output) depends
on the input only through pi(input). If pi(I1) = pi(I2) but the correct
answers differ on I1 and I2, then P errs on I1 or I2. Proof: induction on
the transcript; each query returns the same value on both inputs because its
value is a fixed function of pi(input), so the same path and output result
for both. The correct outputs differ, so one is wrong.

## Newton's identities (externally established, elementary; restated here)

For indeterminates x_1..x_n, write e_j for the elementary symmetric
polynomials and s_j = sum_i x_i^j. The Newton identities give
s_j - e_1 s_{j-1} + e_2 s_{j-2} - ... + (-1)^j j e_j = 0, hence by
induction s_j lies in Z[e_1..e_j] and e_j lies in Q[s_1..s_j].
Consequently, as functions on integer multisets, agreement of two multisets
on s_0..s_k implies agreement on every symmetric polynomial of total degree
<= k. So the model above is exactly "queries are functions of symmetric
statistics of degree <= k".

## Prouhet-Thue-Morse pairs (classical, Prouhet 1851; re-proved here)

Fix k >= 0 and N = 2^{k+1}. For j in {0,...,N-1} let eps(j) = (-1)^popcount(j)
and put A = {j : eps(j) = +1}, B = {j : eps(j) = -1}. Then |A| = |B| = 2^k.

Claim 1 (proved). For 0 <= m <= k, sum_{a in A} a^m = sum_{b in B} b^m.
Proof: P(x) := prod_{i=0}^{k} (1 - x^{2^i}) = sum_j eps(j) x^j. Each factor
(1 - x^{2^i}) = (1-x)(1 + x + ... + x^{2^i - 1}), so P(x) = (1-x)^{k+1} Q(x)
with Q in Z[x] and Q(1) = 2^{k(k+1)/2} != 0. Applying the operator
(x d/dx)^m at x = 1 sends sum_j c_j x^j to sum_j c_j j^m, and it annihilates
any polynomial divisible by (1-x)^{k+1} whenever m <= k. Hence
sum_j eps(j) j^m = 0, i.e. the power sums agree. Sharpness: the same
computation at m = k+1 gives (x d/dx)^{k+1} P(1) = (-1)^{k+1} (k+1)! Q(1),
which is nonzero (the operator extracts the lowest-order term; the sign is
irrelevant to sharpness). Hence s_{k+1}(A) != s_{k+1}(B) (proved).

Correction (audit): an earlier draft dropped the (-1)^{k+1} factor. Checked
against the exact values: k = 0 gives -1, k = 2 gives -48, k = 4 gives
-122880, all matching (-1)^{k+1}(k+1)! 2^{k(k+1)/2}.

Claim 2 (proved). The Subset Sum answers differ at target 1: 1 is in B
(popcount(1) = 1 is odd), so B answers YES. For k >= 1 the smallest positive
element of A is 3 (popcount(1) = popcount(2) = 1 puts 1 and 2 in B), so no
subset of A sums to 1, and A answers NO. For k = 0, A = {0}, B = {1}, again
NO versus YES.

## Theorem (proved): the bounded-degree moment barrier

For every degree budget k >= 0 there are two Subset Sum instances of size
n = 2^k, with coefficients in [0, 2^{k+1} - 1] and the same target 1,
which agree on s_0..s_k (hence on every symmetric statistic of degree <= k)
but have opposite answers. Therefore every symmetric-statistic procedure
with degree budget k errs on one of them.

Correction (iteration 6): earlier drafts of this section wrote the instance
size as n = 2^{k+1}. The pair has |A| = |B| = 2^k while the value range is
[0, 2^{k+1} - 1], so the size is 2^k. The bound stated next is corrected
accordingly; the barrier itself is unaffected.

Proof: take the Prouhet-Thue-Morse pair. Claim 1 gives agreement on all
queried values; the master lemma (with pi = the map to (s_0..s_k, t)) forces
equal outputs; Claim 2 says the outputs should differ. Contradiction.

Corollary 1 (proved). The barrier is structural and size-independent: it
holds for any number of queries and any query-value functions, so no
bit-complexity bound on evaluating the statistics can rescue the
representation. Computing s_0..s_k exactly costs poly(n, k log a) bit
operations, so the failure is not an arithmetic-cost limit but an
information-theoretic limit of the encoding.

Corollary 2 (proved). Phrased in terms of the algebraic open problem
(OPEN-PROBLEMS.md: a compressed exact representation for subset sums with
polynomial representation size, evaluation, bit length, and decision cost):
no representation of the form Phi(a) = (s_0(a), ..., s_k(a)) plus arbitrary
derived data of degree <= k is a complete exact representation for
instances of size n = 2^k, for any k, because a decider of the
representation would be a symmetric-statistic procedure. In particular any
procedure whose degree budget on n-element instances is at most log2(n)
fails on the Thue-Morse family of that size, and zero padding extends the
collision to every larger size (see `ideal-pte-barrier.md`).

## Combined barrier (proved): residues plus bounded-degree moments

Model: a deterministic procedure whose queries are arbitrary functions of
(a) the residues of the coefficients and target modulo a fixed FINITE set of
moduli M_j >= 2 (chosen independently of the instance), and
(b) the exact symmetric statistics of degree <= k. This strictly generalizes
the iteration-2 model.

Finiteness is required, not cosmetic (proved; correction from the audit).
If the modulus set is infinite, take I to be all primes. Two instances that
agree modulo every M_j then agree modulo every prime, so M_j divides
a_i - b_i for every prime, which forces a_i = b_i: a nonzero integer has
finitely many prime divisors. So with an infinite modulus set the residue
view is already injective and the lcm in the proof below does not exist.
Residue access modulo infinitely many fixed moduli therefore reveals the
integer exactly and is not a compression at all. The barrier is a statement
about finite modulus sets.

Theorem. For every FINITE modulus set {M_j} and every degree budget k >= 0
there are two instances of size n = 2^k agreeing on all residues mod every
M_j and on all exact symmetric statistics of degree <= k, with opposite
answers.

Proof: let (A0, B0) be the Prouhet-Thue-Morse pair of degree k and let
L = lcm{M_j} (L = 1 if the modulus set is empty). Scale both multisets by
L: A = {L a : a in A0}, B = {L b : b in B0}, and take target t = L on
both (t = L * 1, the scaling of the target 1). Residues: every element of
A and of B is divisible by L, hence congruent to 0 modulo every M_j, and
t = L is also 0 modulo every M_j, so the residue vectors are identical.
Moments: s_m(A) = L^m s_m(A0) = L^m s_m(B0) = s_m(B) for all m <= k.
Answers: multiplication by L >= 1 is a bijection between subset sums, so
1 not in sum(A0) is equivalent to L not in sum(A), and 1 in sum(B0) is
equivalent to L in sum(B). By Claim 2, A answers NO and B answers YES at
target t. The master lemma then forces every procedure of the model to err
on one of the pair.

Note (proved). An earlier shift construction (a + L, b + L, t = L + 1) is
wrong: shifting preserves each element's residue, so it does not create
residue agreement; the PTE pair differs modulo 3, a concrete counterexample
to that construction recorded in this session. Scaling by L repairs the
argument because all scaled residues collapse to zero.

## Coverage and limits

Covered (proved): all decision procedures whose view of the coefficients is
(a) fixed-modulus residues, (b) exact symmetric statistics of degree
<= log2(n), or any combination of both. This includes power-sum and
elementary-symmetric hashes, moment normal forms, sum-of-powers checksums,
and their residues, regardless of query count, modulus sizes, or evaluation
bit budget. (Correction, iteration 6: an earlier draft wrote log2(n) - 1
here; the PTE pair has size 2^k, so the proved region is degree <= log2(n).)

Outside the model (unresolved):
- procedures reading more than log2(n) exact moments. This session pushes the
  frontier to degree n-1 for n <= 6 via explicit ideal pairs
  (`ideal-pte-barrier.md`), so for those sizes only degree >= n survives, and
  degree >= n is trivially complete. For n >= 7 the range
  floor(log2(n)) < k < n is open. The sharpness computation (s_{k+1}
  differs) shows the Thue-Morse pair itself cannot be stretched by this
  argument.
- instance-adaptive moduli (open since iteration 2) and non-symmetric
  raw-value queries (e.g. direct comparisons of coefficients), which
  trivially suffice when unbounded (query the full coefficient vector).

Not implied: nothing here says anything about unrestricted algorithms; no
P vs NP statement is claimed. The results rule out two natural candidate
families of compressed exact representations named in OPEN-PROBLEMS.md.

## Falsification record

A counterexample would be: a procedure using only fixed-modulus residues
plus degree-<=k symmetric statistics that separates the scaled
Prouhet-Thue-Morse pair. None exists by the proof. The computation in
`verify_pte_moment_barrier.py` checks the construction concretely: exact
power-sum agreement for m = 0..k and disagreement at m = k+1, the opposite
answers at the stated targets, the residue agreement after scaling by L,
and transcript equality for simulated moment/elementary/residue query
classes. The script also asserts that the shift variant fails on moduli
containing 3 (recording the refuted construction). See the session report
for run status and seeds.
