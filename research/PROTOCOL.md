# Mathematical research protocol

The target is an exact deterministic polynomial-time algorithm for
unrestricted binary integer programming. A session contributes to that target
only if it proves universal correctness and polynomial worst-case bit
complexity in the complete binary input length.

## Research cycle

1. **Select a live question.** Read `ESTABLISHED-RESULTS.md`,
   `KNOWN-BARRIERS.md`, `OPEN-PROBLEMS.md`, and the relevant direction's
   audits. Search existing notes, tests, counterexamples, and session reports
   before reopening a direction. Cite primary literature for external claims.
2. **State a falsifiable conjecture.** Record the exact input class,
   hypotheses, quantifiers, predicted conclusion, and a smallest plausible
   counterexample. Mark whether the claim is universal or restricted.
3. **Construct a candidate.** Keep algorithm code separate from the trusted
   evaluator, verifier, and reference solver. Specify input, output, witness
   reconstruction, and behavior when it cannot decide.
4. **Attempt the proof before scaling experiments.** Prove soundness and
   completeness separately. Bound operation counts, oracle costs, all
   intermediate bit lengths, and witness recovery. Dependence on a numeric
   coefficient, determinant, treewidth, or fixed support is not polynomial
   in the unrestricted input length unless proved so.
5. **Try to break it.** Use the exact reference evaluator where available,
   adversarial families, boundary cases, randomized generators with fixed
   seeds, and small exhaustive scans. Preserve every counterexample with the
   instance and both outcomes. A pass is a bug check, never a proof.
6. **Update shared knowledge.** Add proofs to the relevant direction archive;
   update the authoritative result, barrier, open-problem, or candidate index.
   Mark refuted approaches explicitly and link the counterexample or proof.
7. **Close or checkpoint the session.** Record completed work, exact commands,
   seeds, references, proof gaps, and the next falsifiable step. A session may
   conclude as unresolved. “Complete” describes the session report, not the
   P-versus-NP objective.

## Claim labels

- **Proved:** a complete argument with stated hypotheses.
- **Externally established:** a cited theorem, with the exact version and
  assumptions recorded.
- **Conditional:** follows only under named assumptions.
- **Conjectural:** a precise statement still lacking proof or refutation.
- **Empirical:** observed on a finite, specified computation.
- **Refuted:** a counterexample or proof of negation is recorded.
- **Unresolved:** the current evidence establishes neither claim nor negation.

Keep implementations and evidence with their scope. A proof for a restricted
class is valuable, but must not be promoted to an unrestricted solver claim.

## Iterative discovery

The project borrows the task-local contract and independent evaluator pattern
from [Andi Gu's `uncompute` repository](https://github.com/andigu/uncompute),
which organizes algorithm tasks with references, graders, executable results,
and proofs for claims that need them. Here, each research task is a mathematical
claim with a proof obligation, complexity obligation, exact verifier path, and
an explicit falsification record. Benchmark improvement alone is not a
research success criterion.

## Trusted evaluation

The canonical exact BIP evaluator is
`research/combinatorial/code/iplp/evaluator.py`; its verifier and exact
reference solver are adjacent. They do not import the candidate registry.
Reuse their public interfaces and keep candidate code outside the trusted
modules. The reference solver is exact only through its documented finite
range. Larger instances without an exact reference are unverified.

Run reproducible finite experiments through the JSON interface documented in
[`experiments/README.md`](experiments/README.md). Keep configurations, seeds,
candidate versions, outputs, and generated counterexamples together. Do not
weaken verdicts to accommodate a candidate.
