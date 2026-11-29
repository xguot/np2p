# Claim audit

This audit classifies every substantive claim in the migrated
combinatorial record. It was performed before migration; the source
repository received the corresponding corrections in commit
`93f6729`. Classes: PROVED (analytic argument), COMPUTED (exact
computation, no proof), REFUTED (explicit counterexample),
CITED (rests on published literature), OPEN.

## The two corrections

### Theorem 5.16: the Erdos-Posa premise was false

The pre-audit record claimed that Reed's theorem gives the
Erdos-Posa property for odd cycles, i.e. that odd cycle packing at
most p forces an odd cycle transversal of bounded size, and derived
polynomial-time vertex cover from it.

That premise is REFUTED. Lovasz and Schrijver observed that there
are n-vertex graphs with odd cycle packing 1 and odd cycle
transversal Omega(sqrt n); these are the Escher walls, and the
source's own round 5 phase 1 audit had already recorded the family
(ocp = 1, oct arbitrarily large, from Fiorini, Joret, Weltge and
Yuditsky). The pre-audit Theorem 5.16 contradicted that earlier
record.

What Reed actually proved is the correct dichotomy: graphs with
ocp <= k and oct >= f(k, h) contain an Escher wall of height h for
some computable f. What makes the penalty family tractable is
CITED: Fiorini, Joret, Weltge and Yuditsky, arXiv:2106.05947,
Theorem 1 and its core, that weighted stable set (hence vertex
cover) on graphs with at most k vertex-disjoint odd cycles is
polynomial for every constant k, previously known only for k <= 1;
their small-oct case uses the Kawarabayashi-Reed OCT algorithm and
exactly the transversal identity below, and the Escher wall case is
handled by graph minor structure.

The transversal identity itself is PROVED and self-contained: for
any odd cycle transversal X of H, mvc(H) equals the minimum over
T subset of X with X - T independent of
|T| + |N(X-T) outside X| + bipartite mvc(H - X - N(X - T)), by
Konig. It is verified against brute force on all 33,861 graphs with
at most six vertices (zero failures), and the census shows ocp = 1
implies oct <= 3 at n <= 6 with K_5 the worst case; the census
constant does not extend, because Escher walls are large.

### The bandwidth claim: intervals were too strict

The pre-audit record claimed that no cyclic vertex order makes the
chorded ring C_k^2 + (0,3) a bounded-bandwidth instance, and
concluded Theorem 5.14 does not cover it. The exhaustive search
(no cyclic order makes every row a cyclic interval of length at
most 5, for k = 8, 9) is CORRECT as a statement about
cyclic-interval orders. But the DP never needed intervals: it is
exact whenever every row either has span at most the window width
or meets only the two boundary windows.

With the interleaved order 0, 1, k-1, 2, k-2, 3, k-3, ... every
edge of C_k^2 has span at most 4 and every chord (a, a+3) has span
at most 6, so every triangle of any chorded ring has span at most
6. The corrected window DP at span 6 therefore solves every
chorded ring directly and unconditionally: PROVED span bound,
COMPUTED exactness against brute force for k = 7..12 with one
chord and k = 12, 15, 16 with two chords (unit and random
weights, zero failures). The interval-only claim in the earlier
record is retracted as stated; it survives as a fact about
cyclic-interval orders. The guessed-deletion DP and the chord K_4
lower bound (Delta >= 3^c) remain true but are superseded for this
family.

## Classification of the main claims

- Ring determinants (Theorem 5.12a-d): PROVED (eigenvalues, null
  space, column differences, maximal minor factorization).
- Delta(C_k^2) values (5.12e): PROVED as lower bounds (special
  5-cycle determinant 2; full determinant 3); COMPUTED as upper
  bounds (exhaustive k <= 9; partial with all maximal minors and
  sampling through k = 18). The non-maximal minor bound is an open
  analytic gap, stated explicitly.
- Irreducibility of C_k^2 for k >= 7 (5.12f): PROVED.
- Peeling rules, block decomposition, edge cover, clique bound,
  span window DP, guessed-deletion DP, chord K_4 blocks: PROVED,
  with computational verification in the tests.
- Penalty family polynomial at fixed Delta (5.16): CITED (FJWH),
  with the identity PROVED and the EP premise REFUTED.
- C8d, C8g, C8i, bounded core size, bounded treewidth at Delta =
  2, LP exactness at Delta = 2, phase 2 union argument, Lemma 5.6
  line graph claim: REFUTED with certificates in the notes.
- C8h (tau_spec <= 3 tau*_spec): survives every instance tested,
  worst ratio 25/16; OPEN (no proof).
- C8, C0, condition (S'), representation question (R): OPEN.

## Verification scope

The evaluator, verifier, and reference solver are the arbiter for
every empirical statement and were never modified. The migrated
suite runs 202 tests, all passing; receipts are in
VERIFICATION.md. The bundle in provenance/ preserves the full
pre-correction history, including the retracted statements, so no
negative result is lost.
