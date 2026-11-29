# Research objective and working rules

## Primary objective

The primary objective is to prove P = NP by constructing an exact,
deterministic polynomial-time algorithm for unrestricted binary integer
programming. For integer A, b, and c, the target is

    minimize c^T x subject to A x <= b, x in {0,1}^n.

A successful result must prove universal correctness and a polynomial
worst-case bit-operation bound in the complete binary input length. A
polynomial bound that depends on a fixed determinant, support, treewidth,
or other promise is a restricted result. Randomness, unproved conjectures,
oracles without polynomial construction and query costs, and finite
experiments do not meet the objective. The repository contains no such
unrestricted algorithm or proof that P = NP.

## Research directions

- The algebraic and number-theoretic archive is under research/algebraic/.
- The geometric and bounded-subdeterminant archive is under research/geometric/.
- The combinatorial archive and executable evaluation framework are under
  research/combinatorial/.
- Shared status is in research/ESTABLISHED-RESULTS.md,
  research/KNOWN-BARRIERS.md, and research/OPEN-PROBLEMS.md.

## Mathematical standards

Label each claim as proved, externally established, conditional,
conjectural, experimentally observed, or speculative. State hypotheses,
parameter dependence, and bit complexity. Preserve counterexamples and
failed approaches. Correct old claims in place or add an explicit audit
that supersedes them; do not leave contradictory statements presented as
current results. Keep citations attached to the exact claims they support.
No restricted result or proof-system lower bound is a resolution of P
versus NP.

## Independent verification

The trusted candidate-independent evaluator is
research/combinatorial/code/iplp/evaluator.py, with the independent
verifier and exact reference solver beside it. Do not make the evaluator
import candidate code, trust candidate names, weaken verdict criteria, or
alter the reference solver to make a candidate pass. New candidate
implementations remain separate from the evaluator. Tests and commands are
documented in research/combinatorial/VERIFICATION.md.

Run the combinatorial suite from the repository root with:

    PYTHONPATH=research/combinatorial/code \
      python3 -m unittest discover -s research/combinatorial/tests -v

Run the evaluator self-test with:

    PYTHONPATH=research/combinatorial/code python3 -m iplp selftest

Run the algebraic certificate check with:

    python3 -B research/algebraic/experiments/verify_bip_algebra.py

Finite verification is a bug detector and does not replace universal proof.
