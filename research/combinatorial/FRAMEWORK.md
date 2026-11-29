# Evaluation and implementation framework

The reusable BIP framework lives under research/combinatorial/code/iplp/.
The package metadata is in that code directory's pyproject.toml. Its unit
tests and the candidate-independent reference path are documented in the
[combinatorial research index](README.md).

## Components

- The immutable IP and LP models in code/iplp/model.py store integer or
  rational coefficients and are JSON serializable. Rational inputs are
  normalized by exact common-denominator scaling. `CandidateResult` carries
  the candidate status, solution, and objective; `Formulation` records the
  size of a candidate's LP or extended formulation.
- Solver backends in code/iplp/solvers.py share one interface. The
  brute-force reference enumerates all binary points and is exact for at
  most 20 variables. The optional SciPy/HiGHS backend uses floating point
  and is advisory only.
- Deterministic generators in code/iplp/generators.py cover random,
  planted, knapsack, 3-SAT, pigeonhole, matching, odd-cycle, vertex-cover,
  and gap families. Generator metadata may record known witnesses or
  optima, but the evaluator never reads that metadata.
- Candidate implementations use the `CandidateAlgorithm` interface and
  registry in code/iplp/candidates.py. The registered examples include
  `brute_force`, `zero_point`, and `lp_relax_round`; deliberately weak
  candidates remain useful controls for checking that the evaluator rejects
  false claims.
- Exact feasibility and objective checks are in code/iplp/verifier.py.
  The candidate-independent evaluator in code/iplp/evaluator.py accepts
  candidate objects through the interface, imports no candidate
  implementations, and trusts no candidate name. A regression test gives a
  candidate the name `brute_force` and verifies that the name itself grants
  no trusted status.
- Mismatches are preserved in code/iplp/counterexamples.py and the SQLite
  record store in code/iplp/records.py. Instance sizes, formulation sizes,
  and scaling summaries are recorded by code/iplp/tracking.py. Runtime
  artifacts belong under code/data/.

The deterministic generator families include random, planted, knapsack,
3-SAT, pigeonhole, matching, odd-cycle, vertex-cover, and gap instances.
Generation metadata can record planted witnesses, independently known
optima, and LP-gap witnesses; the evaluator does not consult that metadata.

## Verification invariants

All verdict-relevant arithmetic is exact. Floating-point results cannot
decide a verdict. Above 20 variables, the reference does not guess: absent
an exact reference backend, the result remains unverified. Every generator
is seeded for reproducibility. Failed candidate results retain their
instance, candidate and reference outcomes, and provenance.

Every non-correct verdict with an exact reference is archived with the
instance, both outcomes, and timestamps. The reference solver's finite range
is a testing limitation, not evidence about instances it cannot verify.

The regression suite includes a candidate named brute_force that is still
evaluated by its behavior; naming cannot grant trusted status.

From the repository root, run:

    PYTHONPATH=research/combinatorial/code python3 -m unittest discover -s research/combinatorial/tests -v

The end-to-end self-test writes to the SQLite store under
research/combinatorial/code/data/. The algebraic verifier is a separate
research check and does not feed claims to this evaluator.

## Extension guide

- Add a solver by implementing the SolverBackend interface and declaring
  whether it is exact. Only an exact backend should participate in
  reference selection.
- Add a family by registering a deterministic factory that returns
  IPInstance objects and stores its generating parameters as metadata.
- Add a candidate by implementing CandidateAlgorithm.solve and optionally
  its formulation-size reporting method. Do not change evaluator
  independence or verdict criteria.
- Record conjectures and failed approaches with the RecordStore API.
  `RecordStore.add_conjecture` and `RecordStore.add_approach` create the
  records; update conjecture status as evidence accumulates. Preserve negative
  results rather than deleting unsuccessful experiments.

The framework is a testing and falsification tool, not a proof system. Its
finite reference range, candidate results, and experiment records establish
no universal theorem or polynomial-time bound.
