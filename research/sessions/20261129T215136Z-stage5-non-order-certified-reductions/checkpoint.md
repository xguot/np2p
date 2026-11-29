# Resume checkpoint

- **Session:** `20261129T215136Z-stage5-non-order-certified-reductions`
- **Branch:** `research/session/20261129T215136Z-stage5-non-order-certified-reductions`
- **Base:** `main` (`0f9228b1a413f136857c596b4488bacca2238962`)
- **Status:** Stage 5 non-order certified unpacking compiler proved, implemented, registered (`stage5_non_order_certifier`), verified end-to-end with `IdealProofTrace.verify()` and the untouched trusted evaluator (`0` wrong verdicts), and documented with the next concrete separating family inside `P` (`T_r`, Tutte-barrier non-bipartite matching).
- **Primary artifacts:**
  - Formal monograph: `research/algebraic/investigations/stage5-non-order-certified-reductions.md`
  - Implementation: `research/combinatorial/code/iplp/stage5_non_order.py`
  - Candidate registration: `research/combinatorial/code/iplp/candidates.py` (`Stage5NonOrderCertifier`)
  - Unit tests: `research/combinatorial/tests/test_stage5_non_order.py`
  - Standalone verifier: `research/sessions/20261129T215136Z-stage5-non-order-certified-reductions/verify_stage5_non_order.py`
  - Reproducible experiment: `research/sessions/20261129T215136Z-stage5-non-order-certified-reductions/experiments/stage5-non-order.json` and `experiments/runs/stage5-non-order/summary.json`
- **Next open research step:** Construct a polynomial-time non-order certified compiler for rank-1 Edmonds odd-set / blossom inequalities `sum_{e in delta(U)} x_e >= 1` (`|U|` odd) into `IdealProofTrace` over `F_2` to clear the `T_r` separating family inside `P`, and investigate non-order certified reductions for carry-entangled Subset Sum and high-treewidth non-affine 3-SAT.
