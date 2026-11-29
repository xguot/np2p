# Verification

## Test suite

Run from the repository root:

```sh
PYTHONPATH=research/combinatorial/code \
    python3 -m unittest discover -s research/combinatorial/tests
```

Latest receipt (2026-11-28, after the pre-migration corrections):

```
Ran 202 tests in 133.947s
OK (skipped=4)
```

The same suite ran in the source repository before migration with
the identical result (202 tests, 4 skipped, OK), so the migrated
code, data, and tests are behaviourally identical to the source.

## What the suite pins

- The independent evaluator, verifier, and reference solver
  self-tests, including counterexample archiving.
- The ring determinant structure: det, rank, null space, maximal
  minor factorization, the Delta = 2 / 3 values, and irreducibility
  for k >= 7.
- The corrected span window DP: random span instances (arbitrary
  row subsets of cyclic windows) against brute force; the
  interleaved-order solution of chorded rings with one and two
  chords in unit and random weights; the octahedron at span 3.
- The transversal identity for vertex cover on all 33,861 graphs
  with at most six vertices, and the ocp = 1 census constant 3.
- The penalty link TVD = mvc = identity value on small
  triangle-free graphs.
- The chord K_4 block lower bound (det 3 per chord, block diagonal
  9 for two chords).
- The refutations of C8d, C8g, C8i, the treewidth barrier, and the
  block multiplicativity correction, all with explicit
  certificates.

## Provenance bundle

`provenance/intprog-main.bundle` verified with
`git bundle verify`; it contains the complete source history
(13 commits) with ref `refs/heads/main` at
`93f67299dc3b2afb81cf55a6437a4e365b65304f`. To inspect:

```sh
git clone provenance/intprog-main.bundle /tmp/intprog-archive
```

## Untouched arbiter

`code/iplp/evaluator.py`, `code/iplp/verifier.py`, and
`code/iplp/solvers.py` (the exact reference) are byte-for-byte
identical to the source copies and were never modified by the
corrections; the corrections touched analysis tooling and research
notes only.
