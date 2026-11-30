# np2p

*An old yet ambitious story of an undergrad CS student trying to fit NP into P.*

Against the usual odds, this multi-agent research workflow did not hallucinate a fake proof of `P = NP`. Instead, anchored by an untouched candidate-independent evaluator, it stayed on a disciplined, machine-verified path to build a unified Extended-Frege-complete $\mathbb{F}_2$ certificate compiler and prove exact mathematical barriers separating order-based methods, LP-unpacking, non-bipartite matching, carry-entangled blossom relaxations, and bilateral cut-grouping.

## Reference Documentation
- **English:** [`docs/np2p-research-summary-en.tex`](docs/np2p-research-summary-en.tex) ([PDF](docs/np2p-research-summary-en.pdf))
- **中文 (Mandarin):** [`docs/np2p-research-summary-zh.tex`](docs/np2p-research-summary-zh.tex) ([PDF](docs/np2p-research-summary-zh.pdf))
- **Registers:** [`ESTABLISHED-RESULTS.md`](research/ESTABLISHED-RESULTS.md) · [`KNOWN-BARRIERS.md`](research/KNOWN-BARRIERS.md) · [`OPEN-PROBLEMS.md`](research/OPEN-PROBLEMS.md) · [`CANDIDATES.md`](research/CANDIDATES.md)
- **License:** [MIT](LICENSE)

## Verification
```sh
PYTHONPATH=research/combinatorial/code python3 -m unittest discover -s research/combinatorial/tests -v
python3 -m unittest discover -s tests -v
python3 -B research/algebraic/experiments/verify_bip_algebra.py
```
