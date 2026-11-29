# Barrier: no fixed-modulus fingerprint compression decides Subset Sum

Session 20261129T060748Z-p-np-overnight, iteration 2. Status of every claim is
labeled at first use.

## Claim and model

A modular fingerprint scheme is specified by a finite index set I and a
modulus M_j >= 2 for each j in I (any cardinality, any sizes, chosen
independently of the instance values). A modular-query algorithm is a
deterministic decision procedure that on input (a_1..a_n, t) evaluates
finitely or infinitely many queries, each of the form

    phi_j( (a_1 mod M_j, ..., a_n mod M_j, t mod M_j) )

for arbitrary functions phi_j (adaptively chosen; branches and output may be
arbitrary functions of all queried values). The moduli M_j are fixed.

**Conjecture (universal, negative).** No modular-query algorithm decides
Subset Sum: for every such algorithm there is an instance on which it errs.
Smallest plausible counterexample searched for: a modulus set and query
strategy that separates the colliding pair constructed below.

**Status: proved in this session.** The proof is two paragraphs and does not
use any bound on the number of queries, the size of I, or the moduli. The
statement is an adversary argument in the style of the linear decision tree
literature (Dobkin and Lipton, J. Comput. System Sci. 1979, as commonly
cited); no primary source was verifiable in this archive, so external
novelty remains unresolved.

## Proof

Fix n >= 1 and any modulus set {M_j}_{j in I}, M_j >= 2. Let

    L = lcm{ M_j : j in I }   (L >= 2),
    A   = (1, 0, ..., 0),     t = 1,
    A'  = (1 + L, 0, ..., 0), t' = 1.

Claim 1 (proved): for every j in I, the two inputs are componentwise
congruent modulo M_j. Proof: 1 + L = 1 mod M_j because M_j | L; all other
coordinates and the target are equal.

Claim 2 (proved): the two inputs have different Subset Sum answers.
Proof: the subset sums of A are {0, 1}, so target 1 is feasible (answer
YES). The subset sums of A' are {0, 1 + L} and 1 + L >= 3 > 1, so target 1
is infeasible (answer NO).

Theorem (proved): every modular-query algorithm outputs the same answer on
(A, 1) and (A', 1), hence is wrong on one of them. Proof by induction on the
execution trace: at every step the residue vector seen by the algorithm is
identical on both inputs (Claim 1), so every query returns the identical
value, every branch is taken identically, and the final output is identical.
Claim 2 says the correct outputs differ. Contradiction.

Corollary 1 (proved): no representation Phi(A,t) = ( phi_j((A,t) mod M_j) )_j
with fixed moduli, even with exponentially many coordinates and arbitrary
coordinate functions, is a complete exact representation of Subset Sum:
any decider of the representation would be a modular-query algorithm.

Corollary 2 (proved): the barrier is size-independent. It holds for any
number of queries and moduli, so no worst-case bit-complexity bound on the
fingerprint scheme can rescue it; the failure is structural, not a matter
of too few queries or too small moduli.

## What this covers and what escapes

Covered (proved): all fixed-modulus fingerprinting, including linear hashes
sum w_i a_i mod M, CRT residue tuples, power sums, symmetric polynomial
hashes, bit probing (a bit of a_i is a function of a_i mod 2^{b+1} and
a_i mod 2^b), and the root-of-unity DFT fingerprint: evaluating
prod_i (1 + z^{a_i}) at z of order m is a function of (a_i mod m)_i.
This generalizes the recorded aliasing failure in the algebraic audit
("small moduli can alias distinct sums"), which covered the specific DFT
scheme, to every fixed-modulus fingerprint.

Outside the model (unresolved): moduli chosen as a function of the instance
values (e.g. M = a_1 + 3), and queries that depend on raw values beyond
residues (exact comparisons such as a_1 <= 3). These escape the pairing
argument; extending the barrier to instance-adaptive moduli is an open
question.

Not implied: this barrier says nothing about unrestricted algorithms; no
P vs NP statement is claimed. It only rules out one natural class of
candidate "compressed exact representations" named in OPEN-PROBLEMS.md.

## Falsification record

A counterexample to the conjecture would be a fixed-modulus fingerprint and
decider that separates (A, 1) from (A', 1). None can exist by the proof; the
computation in verify_modular_query_barrier.py confirms the construction on
concrete instances: it enumerates Subset Sum answers by brute force, builds
the colliding pair for several modulus sets, and checks residue equality for
random linear, power-sum, multilinear, bit-probe, and DFT-style statistics.
All checks pass with fixed seed; details in the session report.
