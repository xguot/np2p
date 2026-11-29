# Resume checkpoint

Stage 5 is complete. `research/algebraic/investigations/stage5-order-decomposition-limits.md` proves:

- the mixed-block constant improves to `k/12`, giving an identity minor of order `2^{floor(k/12)}` at the balanced cut in every order;
- every exact deterministic prefix decomposition along any order has `|Q_i| >= rank H_i(f)`, so `J_k` needs `2^{Omega(k)}` states in every order regardless of state representation;
- fixing auxiliary bits of an interleaved layered program preserves width (slice lemma), giving `t + log_2 w >= floor(k/12)` for exact existential extensions;
- the mechanism's polynomial-time domain is a strict subset of `P`, since `J_k` is solved by minimum-cost assignment.

Measured exact balanced-cut ranks: 5, 6, 19, 20 for k = 3,4,5,6. The proved bound is loose there; growth rate beyond k = 6 is unresolved.

Verifier: `verify_stage5.py` passed all checks. Project suites passed. Only the concluding commit remains.
