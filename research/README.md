# Research index

The repository pursues exact deterministic polynomial-time algorithms for
unrestricted binary integer programming as a route to proving P = NP. The
three directions are complementary research archives; none currently
achieves the unrestricted objective.

- [Algebraic](algebraic/README.md): exact subset-sum identities, generating
  functions, number theory, and lattice embeddings.
- [Geometric](geometric/README.md): determinant structure, covering
  polyhedra, bounded-subdeterminant integer programs, CG rank and proof
  length, and triangle vertex deletion.
- [Combinatorial](combinatorial/README.md): graph and hypergraph
  reductions, core decompositions, finite-state algorithms, and the
  candidate-independent evaluator.

Use the shared [established-results index](ESTABLISHED-RESULTS.md), the
[barrier map](KNOWN-BARRIERS.md), and [open problems](OPEN-PROBLEMS.md) for
current cross-direction status. Historical round notes are not all
simultaneously current: each direction's audit and migration record identify
superseded arguments and the canonical later results.

The [research protocol](PROTOCOL.md) defines the proof and falsification
lifecycle. The [candidate index](CANDIDATES.md) points to executable methods
and records their scope. Reproducible evaluation configs live in
[`experiments/`](experiments/README.md); isolated, resumable sessions use
[`sessions/`](sessions/README.md) and the `tools/np2p_research.py` command.
The Markdown registers are authoritative; experiment databases and logs are
evidence, not theorem records.

The [source removal audit](SOURCE-REMOVAL-AUDIT.md) records the current
availability of the imported source paths, preserved history bundles, and
the linked-worktree condition for the former `intprog`/`intprog-codex` pair.

The [2026-11-29 unified-baseline audit](integrations/20261129-unified-baseline.md)
records the branch-by-branch consolidation, while the
[Boolean-ideal audit](algebraic/investigations/boolean-ideal-baseline.md)
contains the current mathematical scope and implementation review.
