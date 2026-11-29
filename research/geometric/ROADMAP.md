# Geometric research roadmap

## Relation to the primary objective

The geometric direction supplies structural results and precise barriers,
not a solution to P versus NP. Its log-Delta BIP equivalence means that any
uniform algorithm polynomial in input length and log Delta must already
solve unrestricted BIP. New proposals should be checked against the
rank-one two-row SUBSET-SUM family.

## Triangle Vertex Deletion

The special odd-cycle-transversal route is closed: at Delta = 2, the
required transversal is unbounded. This does not establish hardness of
fixed-Delta TVD. Known constructive islands include private witnesses,
fixed core count, private triples plus pair rows, row/column sparsity,
triangle rings, bounded interaction treewidth, and supplied bounded
interfaces. The later combinatorial notes generalize the cyclic DP to
covering systems whose rows have bounded span.

A general fixed-Delta algorithm would need to exploit shared interactions
without requiring a bounded transversal, global treewidth, or exactness of
the natural covering LP. One candidate is a decomposition of the typed
triangle-variable incidence structure with bounded interfaces; no
Delta-only decomposition theorem is established.

## CG closures and proof systems

Polynomial CG rank controls depth under simultaneous access to every valid
cut. It does not give polynomial work to construct or optimize over those
closures. First-closure optimization is NP-hard, and sequential CG proof
length is superpolynomial on Pudlak's clique-coloring family. A viable
direction must change the proof system or computation model, or avoid
producing a CG refutation, and must state exact construction, query, and
bit costs.

## Algebraic and continuous methods

Exact encodings, lattice embeddings, and proximity bounds are useful only
when coefficient extraction, separation, oracle calls, and intermediate
numbers have polynomial bit complexity. The algebraic audit records
specific failures from modular aliasing and exponential state size.
Objective-specific rank or LP results need a constructive method to find
the required face, cut, or certificate.

## Research protocol

Preserve failed approaches and counterexamples. Mark external results
separately from proved arguments and finite checks. Test every claimed
polynomial bound against arbitrary binary numerical magnitudes. Use the
independent evaluator as a falsification tool, not as proof.
