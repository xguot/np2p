# Geometric and bounded-subdeterminant research

This direction studies exact integer optimization through determinant
structure, covering polyhedra, CG methods, proof complexity, and triangle
vertex deletion. It is a partial research direction and does not prove P = NP.

## Current status

- [Claim audit](AUDIT.md) separates proved, cited, conditional, computed,
  refuted, and open claims.
- [Roadmap](ROADMAP.md) connects the structural results to unrestricted BIP.
- [Migration record](MIGRATION.md) explains the source-branch crosswalk,
  provenance, and integration choices.
- [Verification record](VERIFICATION.md) lists destination checks and
  their limits.
- [Notes](notes/README.md) preserve the unique continuation of the Codex
  geometric branch; the earlier overlapping rounds remain available in its
  source bundle and the canonical later combinatorial archive.
- [References](references/README.md) contains all three source-branch PDFs
  and their SHA-256 hashes.
- [Source history](provenance/intprog-codex.bundle) preserves the exact
  research/codex-c8d branch and ancestry.

The candidate-independent evaluator was already integrated with the
combinatorial archive at
[research/combinatorial/code/iplp](../combinatorial/code/iplp); this
migration does not create a second evaluator or alter the trusted one.

## Key findings

C8d, C8g, and C8i are refuted by a private-witness construction from
triangle-free graphs. The special-cycle-transversal route to fixed-Delta
TVD is invalid. Objective-preserving stable-set, matching, finite-state,
bounded-core, and interface algorithms remain useful restricted results.
A deterministic exact BIP algorithm polynomial in input length and log
Delta exists if and only if P = NP.

The standard of proof is universal correctness and polynomial worst-case
bit complexity. Finite censuses and random tests remain diagnostic evidence.
