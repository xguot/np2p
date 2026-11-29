# Session log

- 2026-11-29T13:49:00+00:00: session created from `171a3557cceafe5cedf85e67d4fbf7b242b26afe` on `main`.
- Next: read the shared result, barrier, and open-problem registers; record the initial hypothesis and falsification test.

- 2026-11-29T13:53:05+00:00: checkpoint: Proved and verified that bounded subdeterminants cannot capture NP-hardness. Lemma 1: the vertex-cover incidence matrix M_G has a submatrix of absolute determinant 2^m for m vertex-disjoint triangles, so Delta(M_G) >= 2^{floor(n/3)}, exponential in the encoding length. Connected variants retain the bound (m<=4 checked); the triangle-free Petersen graph has Delta=4. Verified exactly for m=1..6 and exhaustively over 33,864 graphs on 3-6 vertices (28,263 non-bipartite, each with an odd-cycle minor of |det| 2). Theorem 1: if Shevchenko holds then P=NP or no NP-hard language reduces to BIP(Delta_0) for any fixed Delta_0, so proving the conjecture would not prove P=NP. Corrected two fallacies: vertex cover does NOT have Delta=2, and 'every row has two ones so determinants are even' is false. Verified the Delta=2 attribution against the primary Artmann-Weismantel-Zenklusen abstract via Crossref and OpenAlex. Recorded the precise open question: does any NP-hard problem admit a polynomial-size bounded-Delta formulation? A delegated literature search exhausted budget and its automated summaries gave fabricated arXiv IDs; all citations re-verified directly. Verifier exits 0.

- 2026-11-29T13:53:09+00:00: session concluded with outcome `proved`
