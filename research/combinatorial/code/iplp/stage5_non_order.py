"""Stage 5: Non-Order-Based Certified Reductions compiled into `IdealProofTrace`.

Candidate-side research code. The trusted evaluator, verifier, and reference
solver never import this module.

Clears the Stage 5 order-decomposition barrier (`J_k` permutation-matrix family,
its weighted assignment instances, and its infeasible Hall-violator relatives)
without variable ordering or prefix state summarization:

1. Global Non-Order-Based Carry-Free Radix / Mixed-Base Unpacking:
   - Power-of-2 bit-block unpacking (`detect_pow2_radix_blocks`): scans bit
     boundaries s in O(n * L) to peel all blocks with sum_i (w_i mod 2^s) < 2^s.
   - General integer mixed-radix unpacking (`detect_general_radix_unpack`):
     recovers arbitrary integer bases M >= 2 (e.g. B = k+1, B = 3) via pairwise
     gcd and suffix-gcd candidates with strict carry-free check sum(w_i mod M) < M.
   - Affine-shift pre-peeling (`detect_affine_shift_split`) integrated globally.
2. Global Polyhedral / Birkhoff / Hungarian Primal-Dual & Hall-Violator Solver:
   - Exact O(k^3) integer Hungarian algorithm for unpacked bipartite assignment
     systems: returns exact binary optimum x* + integer dual potentials (u, v)
     certifying optimality (creating a Farkas proof of T * [c^T x <= C* - 1] in I_n),
     OR an exact Hall violator S (|N(S)| < |S|) giving a {0,1}-valued integer
     Farkas vector on the unpacked degree constraints.
   - General exact LP / Farkas / Mod-q / Local GF(2) symbolic extraction on any
     unpacked constraint system (handling arbitrary TU systems, unpacked F_k,
     1-row base-8 packed H_r, and odd-component non-bipartite matching).
3. Direct Non-Order-Based `IdealProofTrace` Compilers over F_2 (zero PIT,
   zero rational denominators, zero state-DAG enumeration):
   - `compile_pow2_unpack_farkas_certificate`: direct disjoint-bit-block
     decomposition inside `BitSliceBuilder` + unpacked Farkas refutation in
     one verified `IdealProofTrace` of size poly(L).
   - `compile_general_radix_unpack_certificate`: arbitrary integer radix M >= 2
     via certified 4-Farkas + 4-complement-bridge peeling steps.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import gcd

from .ideal_circuits import (
    BitSliceBuilder,
    CertifiedBitAlgebra,
    F2Circuit,
    IdealProofTrace,
    _prove_and_tree_implies_rows,
    build_bip_predicate_circuit,
    compile_farkas_ideal_certificate,
    find_exact_farkas_multipliers,
    project_f2_to_input_multipliers,
)
from .ideal_solvers import (
    _compile_complement_bridge,
    copy_f2_nodes,
    extract_equality_system,
    find_mod_q_equality_contradiction,
    compile_mod_q_equality_certificate,
)
from .model import IPInstance, LPInstance
from .solvers import ExactSimplexSolver
from .stage4_synthesis import (
    compile_gf2_symbolic_extraction_certificate,
    detect_affine_shift_split,
    normalize_bip_rows,
)
from .verifier import verify_feasible


# ---------------------------------------------------------------------------
# 1. Global Non-Order-Based Carry-Free Radix / Mixed-Base Unpacking
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Pow2BlockPlan:
    """Verified carry-free power-of-2 bit-block decomposition of one equality row."""
    pos_row: int
    neg_row: int
    is_neg: tuple[bool, ...]        # literal polarity for nonnegative form sum w_i lit_i = rhs
    orig_weights: tuple[int, ...]
    orig_rhs: int
    shifts: tuple[int, ...]         # s_0=0 < s_1 < ... < s_{D-1}
    widths: tuple[int, ...]         # w_d = s_{d+1} - s_d
    block_weights: tuple[tuple[int, ...], ...]   # [d][i] = w_{i,d}
    block_rhs: tuple[int, ...]                   # [d] = t_d
    block_sums: tuple[int, ...]                  # [d] = sum_i w_{i,d} < 2^{w_d}


@dataclass(frozen=True)
class GeneralRadixStep:
    """One verified carry-free integer radix peeling step a = M*q + r, t = M*Q + R."""
    modulus: int
    orig_a: tuple[int, ...]
    orig_t: int
    quot_a: tuple[int, ...]
    quot_t: int
    rem_a: tuple[int, ...]
    rem_t: int


def detect_pow2_radix_blocks(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
    pos_row: int,
    neg_row: int,
) -> Pow2BlockPlan | None:
    """Globally detect the finest carry-free power-of-2 bit-block unpacking.

    Runs in O(n * L_max) bit operations with zero variable ordering.
    Returns None if no strict carry-free split (D >= 2) exists.
    """
    row = A[pos_row]
    is_neg = tuple(int(v) < 0 for v in row)
    w_orig = tuple(abs(int(v)) for v in row)
    rhs_orig = int(b[pos_row]) + sum(-int(v) for v in row if int(v) < 0)
    if rhs_orig < 0 or rhs_orig > sum(w_orig):
        return None
    if not any(w_orig):
        return None

    cur_w = list(w_orig)
    cur_t = rhs_orig
    shifts: list[int] = []
    widths: list[int] = []
    block_weights: list[tuple[int, ...]] = []
    block_rhs: list[int] = []
    block_sums: list[int] = []
    cur_shift = 0

    while True:
        max_w = max(cur_w)
        top_bits = max(1, max_w, cur_t).bit_length()
        split_s = None
        for s in range(1, top_bits):
            mask = (1 << s) - 1
            low_sum = sum(v & mask for v in cur_w)
            if low_sum < (1 << s):
                # Require nontrivial high part or valid low split
                if any((v >> s) > 0 for v in cur_w) or (cur_t >> s) > 0:
                    split_s = s
                    break
        if split_s is None:
            # Final top block
            final_sum = sum(cur_w)
            final_width = max(1, final_sum, cur_t).bit_length()
            shifts.append(cur_shift)
            widths.append(final_width)
            block_weights.append(tuple(cur_w))
            block_rhs.append(cur_t)
            block_sums.append(final_sum)
            break
        mask = (1 << split_s) - 1
        low_w = tuple(v & mask for v in cur_w)
        low_t = cur_t & mask
        cur_w = [v >> split_s for v in cur_w]
        cur_t = cur_t >> split_s
        # Absorb any consecutive all-zero padding bits above this block so empty 0==0
        # padding slots do not inflate block count D!
        pad_zeros = 0
        while (any(cur_w) or cur_t > 0) and all((v & 1) == 0 for v in cur_w) and (cur_t & 1) == 0:
            cur_w = [v >> 1 for v in cur_w]
            cur_t >>= 1
            pad_zeros += 1
        shifts.append(cur_shift)
        widths.append(split_s + pad_zeros)
        block_weights.append(low_w)
        block_rhs.append(low_t)
        block_sums.append(sum(low_w))
        cur_shift += split_s + pad_zeros

    if len(shifts) < 2:
        return None

    # Exact reconstruction sanity check
    for i in range(n):
        rec = sum(block_weights[d][i] << shifts[d] for d in range(len(shifts)))
        assert rec == w_orig[i]
    assert sum(block_rhs[d] << shifts[d] for d in range(len(shifts))) == rhs_orig
    assert all(block_sums[d] < (1 << widths[d]) for d in range(len(shifts)))

    return Pow2BlockPlan(
        pos_row=pos_row,
        neg_row=neg_row,
        is_neg=is_neg,
        orig_weights=w_orig,
        orig_rhs=rhs_orig,
        shifts=tuple(shifts),
        widths=tuple(widths),
        block_weights=tuple(block_weights),
        block_rhs=tuple(block_rhs),
        block_sums=tuple(block_sums),
    )


def _find_one_general_radix_split(
    w: tuple[int, ...],
    t: int,
    preferred_modulus: int | None = None,
) -> GeneralRadixStep | None:
    """Find a carry-free integer modulus M >= 2 with sum(w_i mod M) < M.

    If `preferred_modulus` is valid (sticky base across peeling steps), reuse it
    immediately so base-B alignment is preserved. Otherwise choose deterministically
    from powers of 2, small bases 2..64, pairwise gcds (and their odd parts),
    and suffix gcds, preferring moduli that maximize zero remainders.
    """
    max_w = max(w, default=0)
    if max_w < 2:
        return None

    def _try_mod(M: int) -> GeneralRadixStep | None:
        if M < 2 or (M > max_w and M > t):
            return None
        rem = tuple(v % M for v in w)
        if sum(rem) < M:
            quot = tuple(v // M for v in w)
            Q, R = divmod(t, M)
            if (any(q > 0 for q in quot) or Q > 0) and (any(r > 0 for r in rem) or R > 0):
                return GeneralRadixStep(
                    modulus=M, orig_a=w, orig_t=t,
                    quot_a=quot, quot_t=Q, rem_a=rem, rem_t=R,
                )
        return None

    if preferred_modulus is not None:
        hit = _try_mod(preferred_modulus)
        if hit is not None:
            return hit

    candidates: set[int] = set()
    bits = max(1, max_w, t).bit_length()
    for s in range(1, bits):
        candidates.add(1 << s)
    for m_small in range(2, min(65, max_w + 1)):
        candidates.add(m_small)
    nz = sorted({v for v in w if v > 1})
    if len(nz) <= 256:
        for i in range(len(nz)):
            vi = nz[i]
            for j in range(i + 1, len(nz)):
                g = gcd(vi, nz[j])
                if g >= 2:
                    candidates.add(g)
                    odd_g = g // (g & -g)
                    if odd_g >= 2:
                        candidates.add(odd_g)
    g_acc = 0
    for v in reversed(nz):
        g_acc = gcd(g_acc, v)
        if g_acc >= 2:
            candidates.add(g_acc)

    best_step: GeneralRadixStep | None = None
    best_score: tuple[int, int] | None = None
    for M in sorted(candidates):
        st = _try_mod(M)
        if st is None:
            continue
        # Prefer fewest nonzero remainders, smallest remainder sum, then largest M
        # (so composite bases like B=9 beat their proper divisor 3, while 9 beats 18).
        nz_rem = sum(1 for r in st.rem_a if r != 0)
        score = (nz_rem, sum(st.rem_a), -M)
        if best_score is None or score < best_score:
            best_score = score
            best_step = st
    return best_step


def detect_general_radix_unpack(
    w: tuple[int, ...],
    t: int,
    max_steps: int = 256,
) -> tuple[list[GeneralRadixStep], list[tuple[tuple[int, ...], int]]] | None:
    """Recursively peel carry-free integer moduli M >= 2 into exact digit equalities.

    Returns (peeling_steps, unpacked_equalities) or None if no split exists.
    """
    steps: list[GeneralRadixStep] = []
    unpacked: list[tuple[tuple[int, ...], int]] = []
    cur_w = w
    cur_t = t
    prev_m: int | None = None
    for _ in range(max_steps):
        st = _find_one_general_radix_split(cur_w, cur_t, preferred_modulus=prev_m)
        if st is None:
            break
        steps.append(st)
        unpacked.append((st.rem_a, st.rem_t))
        cur_w = st.quot_a
        cur_t = st.quot_t
        prev_m = st.modulus
    if not steps:
        return None
    unpacked.append((cur_w, cur_t))
    return steps, unpacked


def unpacked_signed_row(
    block_w: tuple[int, ...],
    block_rhs: int,
    is_neg: tuple[bool, ...],
) -> tuple[tuple[int, ...], int]:
    """Convert shifted nonnegative equality sum w_i * lit_i = block_rhs back to signed x."""
    coeffs = []
    rhs = block_rhs
    for wi, neg in zip(block_w, is_neg):
        if neg:
            coeffs.append(-wi)
            rhs -= wi
        else:
            coeffs.append(wi)
    return tuple(coeffs), rhs


# ---------------------------------------------------------------------------
# 2. Exact O(k^3) Bipartite Assignment Primal-Dual & Hall-Violator Solver
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BipartiteMatchingResult:
    status: str  # "optimal" or "infeasible"
    # When optimal:
    x: tuple[int, ...] | None = None
    objective: Fraction | None = None
    # Exact dual potentials (u_left, v_right) satisfying u[i] + v[j] <= c_{ij}
    # with equality on chosen edges (certifying optimality!)
    dual_u: tuple[int, ...] | None = None
    dual_v: tuple[int, ...] | None = None
    # When infeasible: Hall violator S (left indices) and N(S) (right indices)
    # with |N(S)| < |S|!
    hall_left: tuple[int, ...] | None = None
    hall_right: tuple[int, ...] | None = None
    left_eq_indices: tuple[int, ...] = ()
    right_eq_indices: tuple[int, ...] = ()


def detect_and_solve_bipartite_assignment(
    eq_rows: list[tuple[tuple[int, ...], int]],
    c: tuple[Fraction | int, ...],
    n: int,
) -> BipartiteMatchingResult | None:
    """Detect whether a list of unpacked equalities is a 0/1 bipartite degree-1
    assignment system (each variable appears in <= 1 left eq and <= 1 right eq
    with coeff 1, rhs = 1) and solve it exactly in O(k^3) integer operations.

    Returns either:
    - Exact binary optimum x* + integer duals (u, v), OR
    - Exact Hall violator (S, N(S)) with |N(S)| < |S|, which directly gives a
      {0,1}-valued Farkas vector refuting the unpacked system!
    """
    # Keep only non-zero equalities with rhs == 1 and 0/1 coefficients
    # Wait: what if a row has all-0 coefficients and rhs == 1? That's an immediate empty-neighborhood Hall violator (|S|=1, |N(S)|=0)!
    unit_eqs: list[int] = []
    for idx, (row, rhs) in enumerate(eq_rows):
        if rhs == 0 and all(v == 0 for v in row):
            continue
        if rhs != 1 or any(v not in (0, 1) for v in row):
            return None
        unit_eqs.append(idx)

    if len(unit_eqs) < 2:
        return None

    # Build incidence graph on unit_eqs: each variable must appear in at most 2 equations
    # and the equation hypergraph must be bipartite (2-colorable)!
    var_eqs: list[list[int]] = [[] for _ in range(n)]
    for pos, idx in enumerate(unit_eqs):
        row = eq_rows[idx][0]
        for v_i, val in enumerate(row):
            if val == 1:
                var_eqs[v_i].append(pos)
                if len(var_eqs[v_i]) > 2:
                    return None

    # Every variable must appear in 2 equations (an edge of the bipartite graph)
    # or 0 equations (unused variable, easily fixed by sign of c[v])
    if any(len(ve) == 1 for ve in var_eqs):
        return None

    num_v = len(unit_eqs)
    adj: list[list[tuple[int, int]]] = [[] for _ in range(num_v)]
    for v_i, ve in enumerate(var_eqs):
        if len(ve) == 2:
            a, b = ve
            if a == b:
                return None
            adj[a].append((b, v_i))
            adj[b].append((a, v_i))

    # 2-color connected components to partition into Left and Right vertices
    color = [-1] * num_v
    comp_sides: list[tuple[list[int], list[int]]] = []
    for start in range(num_v):
        if color[start] != -1:
            continue
        color[start] = 0
        q = [start]
        s0, s1 = [start], []
        while q:
            u = q.pop()
            for nb, _ in adj[u]:
                if color[nb] == -1:
                    color[nb] = 1 - color[u]
                    if color[nb] == 0:
                        s0.append(nb)
                    else:
                        s1.append(nb)
                    q.append(nb)
                elif color[nb] == color[u]:
                    return None  # non-bipartite (odd cycle)!
        comp_sides.append((s0, s1))

    # Balance left/right sizes across components if possible (if any component has |s0| != |s1|,
    # that component alone is ALREADY a Hall violator!)
    left_nodes: list[int] = []
    right_nodes: list[int] = []
    for s0, s1 in comp_sides:
        if len(s0) != len(s1):
            big, small = (s0, s1) if len(s0) > len(s1) else (s1, s0)
            return BipartiteMatchingResult(
                status="infeasible",
                hall_left=tuple(unit_eqs[p] for p in big),
                hall_right=tuple(unit_eqs[p] for p in small),
                left_eq_indices=tuple(unit_eqs[p] for p in big),
                right_eq_indices=tuple(unit_eqs[p] for p in small),
            )
        left_nodes.extend(s0)
        right_nodes.extend(s1)

    k = len(left_nodes)
    assert len(right_nodes) == k
    left_pos = {node: i for i, node in enumerate(left_nodes)}
    right_pos = {node: j for j, node in enumerate(right_nodes)}

    # Scale rational costs to integers cleanly
    den = 1
    c_fracs = [Fraction(v) for v in c]
    for cf in c_fracs:
        den = (den * cf.denominator) // gcd(den, cf.denominator)
    c_int = [int(cf * den) for cf in c_fracs]

    # Map (i, j) -> best variable index (handles parallel edges if any)
    edge_var: dict[tuple[int, int], int] = {}
    edge_cost: dict[tuple[int, int], int] = {}
    for v_i, ve in enumerate(var_eqs):
        if len(ve) != 2:
            continue
        a, b = ve
        li = left_pos[a] if a in left_pos else left_pos[b]
        rj = right_pos[b] if a in left_pos else right_pos[a]
        if (li, rj) not in edge_cost or c_int[v_i] < edge_cost[(li, rj)]:
            edge_cost[(li, rj)] = c_int[v_i]
            edge_var[(li, rj)] = v_i

    # Step 1: Maximum cardinality bipartite matching (Hopcroft-Karp / DFS augmenting paths)
    # to check feasibility and extract exact Hall violator if infeasible!
    match_l = [-1] * k
    match_r = [-1] * k
    adj_lr: list[list[int]] = [[] for _ in range(k)]
    for (li, rj) in sorted(edge_cost.keys()):
        adj_lr[li].append(rj)

    def _dfs(u: int, vis: list[bool]) -> bool:
        for rj in adj_lr[u]:
            if vis[rj]:
                continue
            vis[rj] = True
            if match_r[rj] == -1 or _dfs(match_r[rj], vis):
                match_l[u] = rj
                match_r[rj] = u
                return True
        return False

    matched = 0
    for i in range(k):
        if _dfs(i, [False] * k):
            matched += 1

    if matched < k:
        # Extract exact Hall violator S (all left vertices reachable via alternating paths
        # from unmatched left vertices) and N(S) (all visited right vertices)!
        vis_l = [False] * k
        vis_r = [False] * k
        stack = [i for i in range(k) if match_l[i] == -1]
        for u in stack:
            vis_l[u] = True
        while stack:
            u = stack.pop()
            for rj in adj_lr[u]:
                if not vis_r[rj]:
                    vis_r[rj] = True
                    nxt_l = match_r[rj]
                    if nxt_l != -1 and not vis_l[nxt_l]:
                        vis_l[nxt_l] = True
                        stack.append(nxt_l)
        S_left = tuple(unit_eqs[left_nodes[i]] for i in range(k) if vis_l[i])
        N_right = tuple(unit_eqs[right_nodes[j]] for j in range(k) if vis_r[j])
        assert len(N_right) < len(S_left)
        return BipartiteMatchingResult(
            status="infeasible",
            hall_left=S_left,
            hall_right=N_right,
            left_eq_indices=tuple(unit_eqs[p] for p in left_nodes),
            right_eq_indices=tuple(unit_eqs[p] for p in right_nodes),
        )

    # Step 2: Feasible! Run exact O(k^3) integer Hungarian algorithm (Jonker-Volgenant / Kuhn-Munkres)
    # on 1-indexed arrays with BIG_M for absent edges.
    max_abs_c = max((abs(v) for v in edge_cost.values()), default=0)
    INF = (k + 2) * (max_abs_c + 1) * 4 + 100
    cost_mat = [[INF] * (k + 1) for _ in range(k + 1)]
    for (li, rj), cv in edge_cost.items():
        cost_mat[li + 1][rj + 1] = cv

    u = [0] * (k + 1)
    v = [0] * (k + 1)
    p = [0] * (k + 1)
    way = [0] * (k + 1)

    for i in range(1, k + 1):
        p[0] = i
        j0 = 0
        minv = [INF * 4] * (k + 1)
        used = [False] * (k + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = INF * 4
            j1 = 0
            for j in range(1, k + 1):
                if not used[j]:
                    cur = cost_mat[i0][j] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(k + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    # Reconstruct binary assignment x* and verify complementary slackness u[i] + v[j] <= c_{ij}!
    x_list = [0] * n
    # Set unused variables to minimize c
    for v_i, ve in enumerate(var_eqs):
        if len(ve) == 0 and c_int[v_i] < 0:
            x_list[v_i] = 1
    for j in range(1, k + 1):
        i = p[j]
        assert (i - 1, j - 1) in edge_var
        x_list[edge_var[(i - 1, j - 1)]] = 1

    # Verify exact dual feasibility u[i+1] + v[j+1] <= c_{ij} for every existing edge!
    for (li, rj), cv in edge_cost.items():
        assert u[li + 1] + v[rj + 1] <= cv, "Hungarian dual violation"
    x_tup = tuple(x_list)
    obj = sum(c_fracs[i] * x_tup[i] for i in range(n))
    # Dual optimality check: sum u + sum v == sum_{chosen} c_int
    chosen_int_sum = sum(c_int[edge_var[(p[j] - 1, j - 1)]] for j in range(1, k + 1))
    assert sum(u[1:]) + sum(v[1:]) == chosen_int_sum

    return BipartiteMatchingResult(
        status="optimal",
        x=x_tup,
        objective=obj,
        dual_u=tuple(u[1:]),
        dual_v=tuple(v[1:]),
        left_eq_indices=tuple(unit_eqs[p_idx] for p_idx in left_nodes),
        right_eq_indices=tuple(unit_eqs[p_idx] for p_idx in right_nodes),
    )


def hall_violator_to_farkas_multipliers(
    num_blocks: int,
    hall_left: tuple[int, ...],
    hall_right: tuple[int, ...],
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Build exact {0,1}-valued Farkas multipliers (lam_pos, lam_neg) on unpacked
    nonnegative equalities sum w_{i,d} lit_i = t_d from a Hall violator (S, N(S)).

    Combines:
      +1 on (-sum_{j} x_{ij} <= -1) for i in S      (lam_neg[i] = 1)
      +1 on (+sum_{i} x_{ij} <= +1) for j in N(S)   (lam_pos[j] = 1)
    Yields sum_{i not in S, j in N(S)} x_{ij} <= |N(S)| - |S| <= -1 < 0!
    """
    lam_pos = [0] * num_blocks
    lam_neg = [0] * num_blocks
    for d in hall_left:
        lam_neg[d] = 1
    for d in hall_right:
        lam_pos[d] = 1
    return tuple(lam_pos), tuple(lam_neg)


def hungarian_duals_to_optimality_farkas(
    num_blocks: int,
    match_res: BipartiteMatchingResult,
) -> tuple[tuple[int, ...], tuple[int, ...], int]:
    """Convert exact Hungarian integer duals (u, v) into exact nonnegative Farkas
    multipliers (lam_pos, lam_neg, lam_cut) refuting:
      unpacked_equalities  AND  c^T x <= C* - 1.

    Proof: u_i + v_j <= c_{ij} for all (i,j), and sum u_i + sum v_j = C*.
    Write u_i = u_i^+ - u_i^- and v_j = v_j^+ - v_j^- with u_i^+, u_i^-, v_j^+, v_j^- >= 0.
    Summing:
      1 * (c^T x <= C* - 1)
      + sum_i u_i^+ * (-sum_j x_{ij} <= -1) + sum_i u_i^- * (sum_j x_{ij} <= 1)
      + sum_j v_j^+ * (-sum_i x_{ij} <= -1) + sum_j v_j^- * (sum_i x_{ij} <= 1)
    gives sum_{i,j} (c_{ij} - u_i - v_j) x_{ij} <= (C* - 1) - (sum u_i + sum v_j) = -1 < 0,
    with every LHS coefficient >= 0!
    """
    assert match_res.dual_u is not None and match_res.dual_v is not None
    lam_pos = [0] * num_blocks
    lam_neg = [0] * num_blocks
    for d, ui in zip(match_res.left_eq_indices, match_res.dual_u):
        if ui > 0:
            lam_neg[d] += ui
        elif ui < 0:
            lam_pos[d] += -ui
    for d, vj in zip(match_res.right_eq_indices, match_res.dual_v):
        if vj > 0:
            lam_neg[d] += vj
        elif vj < 0:
            lam_pos[d] += -vj
    return tuple(lam_pos), tuple(lam_neg), 1


# ---------------------------------------------------------------------------
# 3. Direct Non-Order-Based `IdealProofTrace` Compiler for Power-of-2 Unpacking
#    + Global Unpacked Farkas Dual (Zero State DAGs, Zero PIT, Poly(L) Size!)
# ---------------------------------------------------------------------------

def compile_pow2_unpack_farkas_certificate(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
    plan: Pow2BlockPlan,
    lam_pos: tuple[int, ...],
    lam_neg: tuple[int, ...],
    extra_row_lam: dict[int, int] | None = None,
) -> dict | None:
    """Compile a SINGLE deterministically verified `IdealProofTrace` over F_2
    proving T(A, b) in I_ext by:
      1) Global carry-free power-of-2 bit-block unpacking of opposing rows
         (plan.pos_row, plan.neg_row) into D unpacked equalities L_d == t_d
         (zero variable order, zero state DAGs!),
      2) Applying exact integer Farkas multipliers (lam_pos, lam_neg) on the D
         unpacked equalities (plus optional extra_row_lam on other rows of A, b,
         e.g., an optimality cut c^T x <= C* - 1!),
      3) Projecting to input-only F_2 multipliers Q_0(x), ..., Q_{n-1}(x).
    """
    m = len(A)
    D = len(plan.shifts)
    if len(lam_pos) != D or len(lam_neg) != D:
        return None
    if any(v < 0 for v in lam_pos) or any(v < 0 for v in lam_neg):
        return None
    extra_lam = dict(extra_row_lam or {})
    if any(v < 0 for v in extra_lam.values()):
        return None

    # Verify exact Farkas gap on the unpacked equalities + extra rows BEFORE building trace!
    norm_rows = normalize_bip_rows(A, b, n)
    # Convert each active unpacked block to signed coefficients to verify exact gap:
    comb_a = [0] * n
    comb_b = 0
    for d in range(D):
        lp_d = lam_pos[d]
        ln_d = lam_neg[d]
        if lp_d == 0 and ln_d == 0:
            continue
        sc, sr = unpacked_signed_row(plan.block_weights[d], plan.block_rhs[d], plan.is_neg)
        diff_l = lp_d - ln_d
        for i in range(n):
            comb_a[i] += diff_l * sc[i]
        comb_b += diff_l * sr
    for r_idx, lv in extra_lam.items():
        if lv == 0:
            continue
        for i in range(n):
            comb_a[i] += lv * int(A[r_idx][i])
        comb_b += lv * int(b[r_idx])
    gap = sum(min(0, v) for v in comb_a) - comb_b
    if gap <= 0:
        return None

    # Step 1: Determine bit widths cleanly.
    # - width_orig: handles the packed equality row (pos_row, neg_row) without overflow.
    # - width_farkas: handles the unpacked Farkas linear combination without overflow!
    r1 = plan.pos_row
    r2 = plan.neg_row
    nr1 = norm_rows[r1]
    nr2 = norm_rows[r2]
    assert nr1.rhs + nr2.rhs == nr1.total_weight

    k0_orig = max(1, nr1.rhs, nr2.rhs, nr1.total_weight).bit_length() + 1
    w_row_orig = k0_orig + n + 2
    width_orig = max(w_row_orig + 4, (nr1.total_weight * 2 + 2).bit_length() + 4)

    # Compute Farkas width for the unpacked combination
    farkas_pos_tot = [0] * n
    farkas_neg_tot = [0] * n
    farkas_rhs_tot = 0
    farkas_max = gap
    for d in range(D):
        if lam_pos[d] > 0:
            farkas_rhs_tot += lam_pos[d] * plan.block_rhs[d]
            for i in range(n):
                w_id = plan.block_weights[d][i]
                if w_id:
                    if plan.is_neg[i]:
                        farkas_neg_tot[i] += lam_pos[d] * w_id
                    else:
                        farkas_pos_tot[i] += lam_pos[d] * w_id
        if lam_neg[d] > 0:
            neg_rhs = plan.block_sums[d] - plan.block_rhs[d]
            farkas_rhs_tot += lam_neg[d] * neg_rhs
            for i in range(n):
                w_id = plan.block_weights[d][i]
                if w_id:
                    if plan.is_neg[i]:
                        farkas_pos_tot[i] += lam_neg[d] * w_id
                    else:
                        farkas_neg_tot[i] += lam_neg[d] * w_id

    extra_active = [r_idx for r_idx, lv in sorted(extra_lam.items()) if lv > 0]
    for r_idx in extra_active:
        lv = extra_lam[r_idx]
        nr_e = norm_rows[r_idx]
        farkas_rhs_tot += lv * nr_e.rhs
        for i in range(n):
            if nr_e.weights[i]:
                if nr_e.is_neg[i]:
                    farkas_neg_tot[i] += lv * nr_e.weights[i]
                else:
                    farkas_pos_tot[i] += lv * nr_e.weights[i]

    min_tot = sum(min(farkas_pos_tot[i], farkas_neg_tot[i]) for i in range(n))
    assert min_tot - farkas_rhs_tot == gap, "internal Farkas gap mismatch"
    farkas_max = max(
        farkas_max,
        abs(farkas_rhs_tot) + gap,
        min_tot,
        sum(farkas_pos_tot) + sum(farkas_neg_tot) + abs(farkas_rhs_tot) + 2,
        max(plan.block_rhs) + max(plan.block_sums) + 2,
    )
    # Also ensure width_farkas >= max width of any extra active row's slack + max block width
    extra_row_w_max = max(
        (max(1, norm_rows[r].rhs, norm_rows[r].total_weight).bit_length() + 1 + n + 2 for r in extra_active),
        default=2,
    )
    b_safe_f = max(
        farkas_max.bit_length() + 2,
        max(plan.widths) + 2,
        extra_row_w_max + max((extra_lam[r].bit_length() for r in extra_active), default=0) + 2,
    )
    width_f = b_safe_f + n + len(extra_active) + 6

    circuit = F2Circuit(n)
    trace = IdealProofTrace(circuit)
    builder_o = BitSliceBuilder(circuit, trace, width_orig)
    alg_o = CertifiedBitAlgebra(builder_o)
    builder_f = BitSliceBuilder(circuit, trace, width_f)
    alg_f = CertifiedBitAlgebra(builder_f)
    zero_seed = alg_o.zero_seed

    # Step 2: Build canonical BIP predicate circuit T_wire for ALL m rows of (A, b)
    row_wires: list[int] = []
    row_cache: dict[int, tuple] = {}
    for r, nr in enumerate(norm_rows):
        if nr.rhs < 0:
            return {
                "circuit": circuit,
                "trace": trace,
                "trace_verified": True,
                "target_wire": circuit.zero,
                "target_sem": circuit.zero,
                "input_multipliers": [circuit.zero] * n,
                "total_gates": 0,
                "trace_lines": 0,
                "num_blocks": D,
            }
        k0_r = max(1, nr.rhs, nr.total_weight).bit_length() + 1
        w_row = k0_r + n + 2
        rb = BitSliceBuilder(circuit, trace, w_row)
        tvecs_small = [
            rb.weighted_lit_vec(nr.weights[i], rb.literal_bit(i, nr.is_neg[i]))
            for i in range(n) if nr.weights[i]
        ]
        lhs_small = rb.build_chain(tvecs_small)
        comp_vec_small = rb.const_vec(((1 << w_row) - 1) - nr.rhs)
        diff_rec_small = rb.add_vecs(lhs_small, comp_vec_small)
        t_r, t_gid = builder_o._gate("not", diff_rec_small.carries[w_row])
        slack_bits_small = []
        slack_not_gids = []
        if r in (r1, r2) or r in extra_active:
            for dbit in diff_rec_small.sum_bits:
                sbit, sgid = builder_o._gate("not", dbit)
                slack_bits_small.append(sbit)
                slack_not_gids.append(sgid)
        row_wires.append(t_r)
        row_cache[r] = (
            k0_r, w_row, rb, tvecs_small, lhs_small, comp_vec_small,
            diff_rec_small, tuple(slack_bits_small), slack_not_gids, nr.rhs, t_gid,
        )

    t_wire = row_wires[0]
    t_and_gids = []
    for w_r in row_wires[1:]:
        t_wire, agid = builder_o._gate("and", t_wire, w_r)
        t_and_gids.append(agid)
    t_implies_row = _prove_and_tree_implies_rows(circuit, trace, t_wire, row_wires, t_and_gids)

    # Helper to derive T_wire * (lhs_full + slack_full == rhs) on a target (builder, alg)
    def _derive_row_slack_eq(r_idx: int, bld: BitSliceBuilder, alg_t: CertifiedBitAlgebra):
        (k0_r, w_row, rb, tvecs_small, lhs_small, comp_vec_small,
         diff_rec_small, slack_small, slack_not_gids, bj, t_gid) = row_cache[r_idx]
        e_not = trace.axiom_gate(t_gid)
        t_carry0 = trace.canonical_rewrite(
            trace.combine(t_wire, e_not, circuit.one, t_implies_row[r_idx]),
            opaque_atoms=(t_wire,),
        )
        rec_ds = rb.add_vecs(diff_rec_small.sum_bits, slack_small)
        ds_is_ones: list[int] = []
        c_ds_zero: int | None = None
        for k in range(w_row):
            e_snot = trace.axiom_gate(slack_not_gids[k])
            line_1 = trace.add_lines(rec_ds.sum_gids[k], e_snot)
            dk = diff_rec_small.sum_bits[k]
            c_nxt = trace.combine(circuit.one, rec_ds.carry_gids[k], dk, e_snot)
            c_nxt = trace.add_lines(c_nxt, trace.axiom_bool(circuit.nodes[dk][1]))
            if c_ds_zero is not None:
                line_1 = trace.add_lines(line_1, c_ds_zero)
                c_nxt = trace.combine(circuit.one, c_nxt, circuit.add(dk, slack_small[k]), c_ds_zero)
            ds_is_ones.append(trace.canonical_rewrite(line_1))
            c_ds_zero = trace.canonical_rewrite(c_nxt)
        assert c_ds_zero is not None

        rec_ls_small = rb.add_vecs(lhs_small, slack_small)
        rec_e_rhs = rb.add_vecs(rec_ls_small.sum_bits, comp_vec_small)
        assoc_eq, assoc_ds_out = rb.prove_associativity(slack_small, lhs_small, comp_vec_small)
        erhs_is_ones = [
            trace.canonical_rewrite(
                trace.combine(t_wire, ae, t_wire, oline), opaque_atoms=(t_wire,),
            )
            for ae, oline in zip(assoc_eq, ds_is_ones)
        ]
        u_vec_small = rec_ls_small.sum_bits
        c_erhs_zero = trace.scale(circuit.zero, t_carry0)
        u_eq_bj_small: list[int] = []
        for k in range(w_row):
            args = (u_vec_small[k], comp_vec_small[k], rec_e_rhs.carries[k],
                    rec_e_rhs.sum_bits[k], rec_e_rhs.carries[k + 1], t_wire)
            prems = (rec_e_rhs.sum_gids[k], rec_e_rhs.carry_gids[k], erhs_is_ones[k], c_erhs_zero)
            u_eq_bj_small.append(trace.canonical_rewrite(
                trace.local_lemma("comp_eq_bit", args, prems), opaque_atoms=(t_wire,),
            ))
            c_erhs_zero = trace.canonical_rewrite(
                trace.local_lemma("comp_eq_carry", args, prems), opaque_atoms=(t_wire,),
            )
        lhs_full = alg_t.pad(lhs_small)
        slack_full = alg_t.pad(slack_small)
        rec_ls_full = bld.add_vecs(lhs_full, slack_full)
        t_ls_carry0 = trace.canonical_rewrite(trace.add_lines(
            trace.scale(t_wire, assoc_ds_out),
            trace.add_lines(trace.scale(t_wire, c_ds_zero), trace.add_lines(t_carry0, c_erhs_zero)),
        ), opaque_atoms=(t_wire,))
        u_eq_bj_full = list(u_eq_bj_small)
        c_pad = t_ls_carry0
        for k in range(w_row, bld.width):
            u_eq_bj_full.append(trace.canonical_rewrite(
                trace.combine(t_wire, rec_ls_full.sum_gids[k], circuit.one, c_pad),
                opaque_atoms=(t_wire,),
            ))
            c_pad = trace.canonical_rewrite(
                trace.scale(t_wire, rec_ls_full.carry_gids[k]), opaque_atoms=(t_wire,),
            )
        eq_pad_chain = alg_t.prove_padded_chain_eq(rb, tvecs_small, k0_r)
        tvecs_full = [alg_t.pad(tv) for tv in tvecs_small]
        lhs_chain = bld.build_chain(tvecs_full)
        eq_cong, _ = bld.prove_add_congruence_shared(
            t_wire, lhs_chain, lhs_full, slack_full,
            [trace.canonical_rewrite(trace.scale(t_wire, ln), opaque_atoms=(t_wire,)) for ln in eq_pad_chain],
        )
        return lhs_chain, slack_full, w_row, tvecs_full, bld.prove_bitvec_eq_trans(eq_cong, u_eq_bj_full)

    # Step 3: Derive exact equality T_wire * (P1 == orig_rhs) on width_orig
    # from opposing pair (r1, r2) via complementary literal cancellation -> s1 + s2 == 0 -> s1 == 0!
    p1_chain, s1_full, s1_btop, tvecs1_o, eq_p1_s1 = _derive_row_slack_eq(r1, builder_o, alg_o)
    p2_chain, s2_full, s2_btop, tvecs2_o, eq_p2_s2 = _derive_row_slack_eq(r2, builder_o, alg_o)

    active_orig_vars = [i for i in range(n) if nr1.weights[i] > 0]
    pair_sums_o, pair_consts_o, pair_eqs_o, pair_grps_o = [], [], [], []
    for idx_t, i in enumerate(active_orig_vars):
        tv1, tv2 = tvecs1_o[idx_t], tvecs2_o[idx_t]
        pair_sums_o.append(builder_o.add_vecs(tv1, tv2).sum_bits)
        pair_consts_o.append(builder_o.const_vec(nr1.weights[i]))
        pair_eqs_o.append(builder_o.prove_complementary_cancel(nr1.weights[i], i))
        pair_grps_o.append([tv1, tv2])
    _, _, eq_pc_o = alg_o.prove_sum_congruence(circuit.one, pair_sums_o, pair_consts_o, pair_eqs_o)
    _, eq_ctot_o = alg_o.prove_const_sum_eq([nr1.weights[i] for i in active_orig_vars])
    eq_grp_o = alg_o.prove_grouped_chain(pair_grps_o)
    eq_reo_o = alg_o.prove_chain_reorder([x for g in pair_grps_o for x in g], tvecs1_o + tvecs2_o)
    _, _, eq_sp_o = alg_o.prove_chain_split(tvecs1_o, tvecs2_o)
    eq_p1_p2_tot = builder_o.prove_bitvec_eq_trans(
        builder_o.prove_bitvec_eq_trans(eq_sp_o, eq_reo_o),
        builder_o.prove_bitvec_eq_trans(eq_grp_o, builder_o.prove_bitvec_eq_trans(eq_pc_o, eq_ctot_o)),
    )

    ps1 = builder_o.add_vecs(p1_chain, s1_full).sum_bits
    ps2 = builder_o.add_vecs(p2_chain, s2_full).sum_bits
    _, _, eq_ps_sum = alg_o.prove_sum_congruence(
        t_wire, [ps1, ps2],
        [builder_o.const_vec(nr1.rhs), builder_o.const_vec(nr2.rhs)],
        [eq_p1_s1, eq_p2_s2],
    )
    _, eq_rhs_tot = alg_o.prove_const_add_eq(nr1.rhs, nr2.rhs)
    eq_ps_tot = builder_o.prove_bitvec_eq_trans(
        eq_ps_sum, [trace.scale(t_wire, ln) for ln in eq_rhs_tot],
    )
    eq_g1 = alg_o.prove_grouped_chain([[p1_chain, s1_full], [p2_chain, s2_full]])
    eq_r4 = alg_o.prove_chain_reorder([p1_chain, s1_full, p2_chain, s2_full], [p1_chain, p2_chain, s1_full, s2_full])
    eq_g2 = alg_o.prove_grouped_chain([[p1_chain, p2_chain], [s1_full, s2_full]])
    s12 = builder_o.add_vecs(s1_full, s2_full).sum_bits
    eq_p12_c, _ = builder_o.prove_add_congruence_shared(
        circuit.one, builder_o.add_vecs(p1_chain, p2_chain).sum_bits,
        builder_o.const_vec(nr1.total_weight), s12, eq_p1_p2_tot,
    )
    eq_tot_s12 = builder_o.prove_bitvec_eq_trans(
        [trace.scale(t_wire, ln) for ln in builder_o.prove_bitvec_eq_trans(
            builder_o.prove_bitvec_eq_trans(eq_g1, eq_r4),
            builder_o.prove_bitvec_eq_trans(eq_g2, eq_p12_c),
        )],
        eq_ps_tot,
    )
    s12_zero = builder_o.prove_const_cancellation(
        t_wire, s12, builder_o.const_vec(nr1.total_weight), eq_tot_s12,
    )
    rec_s12 = builder_o.add_vecs(s1_full, s2_full)
    _, _, c_out_zero = builder_o.prove_add_high_bits_zero(
        s1_full, s1_btop, {}, s2_full, s2_btop, {}, zero_seed,
    )
    c_hi_zero = trace.scale(t_wire, c_out_zero)
    s1_zero: list[int] = [zero_seed] * width_orig
    for k in range(width_orig - 1, -1, -1):
        a_k, b_k, c_in = s1_full[k], s2_full[k], rec_s12.carries[k]
        sm_k, c_out = rec_s12.sum_bits[k], rec_s12.carries[k + 1]
        iz_step = trace.local_lemma(
            "iszero_step", (a_k, b_k, c_in, sm_k, c_out),
            (rec_s12.sum_gids[k], rec_s12.carry_gids[k]),
        )
        rhs_t = trace.combine(circuit.add(circuit.one, c_out), s12_zero[k], circuit.one, c_hi_zero)
        t_prod_1 = trace.add_lines(trace.scale(t_wire, iz_step), rhs_t)
        if a_k == circuit.zero:
            s1_zero[k] = zero_seed
        else:
            b_ax_a = trace.axiom_bool(circuit.nodes[a_k][1])
            raw_ak = trace.combine(
                a_k, t_prod_1,
                circuit.mul(t_wire, circuit.mul(circuit.add(circuit.one, b_k), circuit.add(circuit.one, c_in))),
                b_ax_a,
            )
            s1_zero[k] = trace.rewrite(
                raw_ak, circuit.mul(t_wire, a_k),
                opaque_atoms=(t_wire, a_k, b_k, c_in, sm_k, c_out),
            )
        if c_in == circuit.zero:
            c_hi_zero = zero_seed
        else:
            b_ax_c = trace.axiom_bool(circuit.nodes[c_in][1])
            raw_cin = trace.combine(
                c_in, t_prod_1,
                circuit.mul(t_wire, circuit.mul(circuit.add(circuit.one, a_k), circuit.add(circuit.one, b_k))),
                b_ax_c,
            )
            c_hi_zero = trace.rewrite(
                raw_cin, circuit.mul(t_wire, c_in),
                opaque_atoms=(t_wire, a_k, b_k, c_in, sm_k, c_out),
            )
    eq_p1_ps1, _ = builder_o.prove_add_congruence_shared(
        t_wire, s1_full, builder_o.const_vec(0), p1_chain, s1_zero,
    )
    rec_p1_0 = builder_o.add_vecs(p1_chain, builder_o.const_vec(0))
    c_z = zero_seed
    eq_p1_0 = []
    for k in range(width_orig):
        eq_p1_0.append(trace.canonical_rewrite(
            trace.scale(t_wire, trace.add_lines(rec_p1_0.sum_gids[k], c_z)),
            opaque_atoms=(t_wire, rec_p1_0.sum_bits[k], p1_chain[k], rec_p1_0.carries[k]),
        ))
        c_z = trace.canonical_rewrite(
            trace.combine(circuit.one, rec_p1_0.carry_gids[k], p1_chain[k], c_z),
            opaque_atoms=(rec_p1_0.carries[k + 1], p1_chain[k], rec_p1_0.carries[k]),
        )
    # eq_p1_exact[k] proves T_wire * (p1_chain[k] + bit_k(orig_rhs)) in I_ext!
    eq_p1_exact = builder_o.prove_bitvec_eq_trans(
        eq_p1_0, builder_o.prove_bitvec_eq_trans(eq_p1_ps1, eq_p1_s1),
    )

    # Step 4: GLOBAL CARRY-FREE POWER-OF-2 UNPACKING (NO VARIABLE ORDER, NO STATE DAG!)
    # For each active variable i, split weighted_lit_vec(w_i, lit_i) into its shifted
    # block terms shift_left(w_{i,d} * lit_i, s_d) with ZERO carries!
    var_split_src: list[tuple[int, ...]] = []
    var_split_dst: list[tuple[int, ...]] = []
    var_split_eqs: list[list[int]] = []
    var_split_groups: list[list[tuple[int, ...]]] = []
    block_shifted_terms: list[list[tuple[int, ...]]] = [[] for _ in range(D)]
    block_unshifted_terms_o: list[list[tuple[int, ...]]] = [[] for _ in range(D)]
    block_unshifted_items_o: list[list[tuple[tuple[int, ...], int, dict[int, int]]]] = [[] for _ in range(D)]

    def _prove_disjoint_add_eq(
        a_vec: tuple[int, ...],
        b_vec: tuple[int, ...],
        a_zero_lines: dict[int, int],
        b_zero_lines: dict[int, int],
    ) -> tuple[tuple[int, ...], list[int], dict[int, int]]:
        """Prove that adding two vectors with disjoint bit support has zero carries at every bit!
        Returns (sum_bits, eq_lines_vs_bitwise_or_vec, out_zero_lines) where for every bit k:
          - if k in a_zero_lines and k in b_zero_lines: out_zero_lines[k] proves sum[k] == 0
          - if k in b_zero_lines (not a): sum[k] == a_vec[k]
          - if k in a_zero_lines (not b): sum[k] == b_vec[k]
        """
        rec = builder_o.add_vecs(a_vec, b_vec)
        c_zero = zero_seed
        sum_eq_direct: list[int] = []
        out_zero: dict[int, int] = {}
        for k in range(width_orig):
            ak, bk = a_vec[k], b_vec[k]
            sk = rec.sum_bits[k]
            ck = rec.carries[k]
            cn = rec.carries[k + 1]
            az = a_zero_lines.get(k)
            bz = b_zero_lines.get(k)
            assert az is not None or bz is not None, "disjoint support violated"
            if az is not None and bz is not None:
                # sum[k] == 0
                s_ln = trace.canonical_rewrite(
                    trace.add_lines(rec.sum_gids[k], trace.add_lines(az, trace.add_lines(bz, c_zero))),
                    opaque_atoms=(sk, ak, bk, ck),
                )
                out_zero[k] = s_ln
                sum_eq_direct.append(s_ln)
                # carry[k+1] == 0: ak*bk + ak*ck + bk*ck
                c_zero = trace.canonical_rewrite(
                    trace.add_lines(
                        rec.carry_gids[k],
                        trace.combine(
                            circuit.add(bk, ck), az,
                            circuit.one, trace.combine(ck, bz, circuit.zero, bz),
                        ),
                    ),
                    opaque_atoms=(cn, ak, bk, ck),
                )
            elif bz is not None:
                # bk == 0 -> sum[k] == ak
                s_ln = trace.canonical_rewrite(
                    trace.add_lines(rec.sum_gids[k], trace.add_lines(bz, c_zero)),
                    opaque_atoms=(sk, ak, bk, ck),
                )
                sum_eq_direct.append(s_ln)
                # carry[k+1] == 0: bk*(ak+ck) + ak*ck
                c_zero = trace.canonical_rewrite(
                    trace.add_lines(
                        rec.carry_gids[k],
                        trace.combine(circuit.add(ak, ck), bz, ak, c_zero),
                    ),
                    opaque_atoms=(cn, ak, bk, ck),
                )
            else:
                assert az is not None
                # ak == 0 -> sum[k] == bk
                s_ln = trace.canonical_rewrite(
                    trace.add_lines(rec.sum_gids[k], trace.add_lines(az, c_zero)),
                    opaque_atoms=(sk, ak, bk, ck),
                )
                sum_eq_direct.append(s_ln)
                c_zero = trace.canonical_rewrite(
                    trace.add_lines(
                        rec.carry_gids[k],
                        trace.combine(circuit.add(bk, ck), az, bk, c_zero),
                    ),
                    opaque_atoms=(cn, ak, bk, ck),
                )
        return rec.sum_bits, sum_eq_direct, out_zero

    for idx_t, i in enumerate(active_orig_vars):
        lit = builder_o.literal_bit(i, plan.is_neg[i])
        tv_orig = tvecs1_o[idx_t]
        parts_i: list[tuple[int, ...]] = []
        for d in range(D):
            w_id = plan.block_weights[d][i]
            if w_id == 0:
                continue
            uv = builder_o.weighted_lit_vec(w_id, lit)
            sv = builder_o.shift_left(uv, plan.shifts[d])
            parts_i.append(sv)
            block_shifted_terms[d].append(sv)
            block_unshifted_terms_o[d].append(uv)
            block_unshifted_items_o[d].append((uv, plan.widths[d], {}))
        assert len(parts_i) >= 1
        var_split_src.append(tv_orig)
        var_split_groups.append(parts_i)
        if len(parts_i) == 1:
            assert parts_i[0] == tv_orig
            var_split_dst.append(tv_orig)
            var_split_eqs.append(alg_o.zlist())
        else:
            # Prove build_chain(parts_i) == tv_orig via disjoint-bit additions!
            acc_v = parts_i[0]
            acc_zero = {k: zero_seed for k in range(width_orig) if acc_v[k] == circuit.zero}
            # Track eq_acc[k]: acc_v[k] == expected_partial_or[k]
            cur_or = list(acc_v)
            eq_acc = alg_o.zlist()
            for nxt_v in parts_i[1:]:
                nxt_zero = {k: zero_seed for k in range(width_orig) if nxt_v[k] == circuit.zero}
                sum_v, eq_step_raw, new_zero = _prove_disjoint_add_eq(acc_v, nxt_v, acc_zero, nxt_zero)
                # Update eq_acc: for bits where nxt_v[k] == 0, sum_v[k] == acc_v[k] == cur_or[k];
                # for bits where nxt_v[k] != 0, acc_v[k] == 0, so sum_v[k] == nxt_v[k]!
                new_eq_acc = []
                for k in range(width_orig):
                    if k in nxt_zero:
                        new_eq_acc.append(trace.canonical_rewrite(
                            trace.add_lines(eq_step_raw[k], eq_acc[k]),
                            opaque_atoms=(sum_v[k], acc_v[k], cur_or[k]),
                        ))
                    else:
                        cur_or[k] = nxt_v[k]
                        new_eq_acc.append(eq_step_raw[k])
                acc_v = sum_v
                acc_zero = new_zero
                eq_acc = new_eq_acc
            assert tuple(cur_or) == tv_orig
            var_split_dst.append(acc_v)
            var_split_eqs.append(eq_acc)

    # Prove p1_chain == build_chain(var_split_dst) == build_chain(grouped by block d)!
    _, _, eq_p1_to_split = alg_o.prove_sum_congruence(circuit.one, var_split_src, var_split_dst, var_split_eqs)
    eq_var_grps = alg_o.prove_grouped_chain(var_split_groups)
    flat_by_var = [x for g in var_split_groups for x in g]
    nonempty_blocks = [d for d in range(D) if block_shifted_terms[d]]
    block_groups = [block_shifted_terms[d] for d in nonempty_blocks]
    flat_by_block = [x for g in block_groups for x in g]
    eq_reo_blocks = alg_o.prove_chain_reorder(flat_by_var, flat_by_block)
    eq_blk_grps = alg_o.prove_grouped_chain(block_groups)

    # For each nonempty block d: prove build_chain(block_shifted_terms[d]) == shift_left(L_d, s_d)
    # and prove L_d has high bits >= w_d equal to 0!
    L_d_vecs_o: list[tuple[int, ...]] = [builder_o.const_vec(0)] * D
    L_d_high_zero_o: list[dict[int, int]] = [{} for _ in range(D)]
    shifted_L_d_vecs: list[tuple[int, ...]] = []
    shifted_L_d_zero_maps: list[dict[int, int]] = []
    blk_shift_src: list[tuple[int, ...]] = []
    blk_shift_dst: list[tuple[int, ...]] = []
    blk_shift_eqs: list[list[int]] = []

    for d in nonempty_blocks:
        s_d = plan.shifts[d]
        w_d = plan.widths[d]
        # Prove high bits >= w_d of L_d are 0 via exact sum bound plan.block_sums[d] < 2^{w_d}!
        # Use exact tight per-item bounds and track sum_bound <= plan.block_sums[d] < 2^{w_d}
        L_d, btop_d, high_d, _ = builder_o.prove_chain_high_bits_zero(
            block_unshifted_items_o[d], zero_seed,
        )
        # Note: prove_chain_high_bits_zero may over-approximate btop_d slightly (since it doubles
        # per addition); check if btop_d > w_d, and if so prove bits [w_d, btop_d) are 0 using
        # exact small-width BitSliceBuilder on `w_d` bits? NO! Even simpler: track exact integer
        # upper bound `max_sum` during chain addition!
        # Let's compute exact tight high-bit zero lines for L_d on [w_d .. width_orig-1] right here!
        L_d_exact, high_d_exact = _prove_chain_exact_sum_bound_zero(
            circuit, trace, builder_o,
            block_unshifted_terms_o[d],
            [plan.block_weights[d][i] for i in active_orig_vars if plan.block_weights[d][i] > 0],
            w_d,
            zero_seed,
        )
        assert L_d_exact == L_d
        L_d_vecs_o[d] = L_d
        L_d_high_zero_o[d] = high_d_exact

        # Prove build_chain(shift_left(u_j, s_d)) == shift_left(build_chain(u_j), s_d)
        # (shift_left commutes with add_vecs bit-by-bit since low s_d bits are zero!)
        eq_comm_sh = _prove_shift_commutes_with_chain(
            circuit, trace, builder_o, block_unshifted_terms_o[d], s_d, zero_seed,
        )
        sh_L_d = builder_o.shift_left(L_d, s_d)
        blk_shift_src.append(builder_o.build_chain(block_shifted_terms[d]))
        blk_shift_dst.append(sh_L_d)
        blk_shift_eqs.append(eq_comm_sh)
        shifted_L_d_vecs.append(sh_L_d)
        # Zero map for sh_L_d: bits < s_d are syntactically zero, bits >= s_d + w_d have high_d_exact[k - s_d]!
        zmap: dict[int, int] = {}
        for k in range(s_d):
            assert sh_L_d[k] == circuit.zero
            zmap[k] = zero_seed
        for k in range(s_d + w_d, width_orig):
            zmap[k] = high_d_exact[k - s_d]
        shifted_L_d_zero_maps.append(zmap)

    _, _, eq_blk_to_shL = alg_o.prove_sum_congruence(circuit.one, blk_shift_src, blk_shift_dst, blk_shift_eqs)
    # Chain: p1_chain == build_chain(shifted_L_d_vecs)
    eq_p1_to_shL_sum = builder_o.prove_bitvec_eq_trans(
        builder_o.prove_bitvec_eq_trans(
            builder_o.prove_bitvec_eq_trans(eq_p1_to_split, eq_var_grps),
            builder_o.prove_bitvec_eq_trans(eq_reo_blocks, eq_blk_grps),
        ),
        eq_blk_to_shL,
    )

    # Now sum shifted_L_d_vecs with ZERO inter-block carries (disjoint bit intervals [s_d, s_d + w_d)!)
    # and extract for EVERY nonempty block d and bit b in [0, w_d):
    #   block_extract_eq[d][b]: build_chain(shifted_L_d_vecs)[s_d + b] == L_d[b] in I_ext!
    acc_sh = shifted_L_d_vecs[0]
    acc_zmap = dict(shifted_L_d_zero_maps[0])
    # Map each active bit position k -> (source_wire_node, eq_line proving acc_sh[k] == source_wire_node)
    bit_owner_wire: list[int] = list(acc_sh)
    bit_owner_eq: list[int] = [zero_seed] * width_orig
    for idx_b in range(1, len(shifted_L_d_vecs)):
        nxt_sh = shifted_L_d_vecs[idx_b]
        nxt_zmap = shifted_L_d_zero_maps[idx_b]
        sum_sh, eq_disj, new_zmap = _prove_disjoint_add_eq(acc_sh, nxt_sh, acc_zmap, nxt_zmap)
        new_owner_eq = []
        for k in range(width_orig):
            if k in nxt_zmap:
                # sum_sh[k] == acc_sh[k] == bit_owner_wire[k]
                new_owner_eq.append(trace.canonical_rewrite(
                    trace.add_lines(eq_disj[k], bit_owner_eq[k]),
                    opaque_atoms=(sum_sh[k], acc_sh[k], bit_owner_wire[k]),
                ))
            else:
                # nxt_sh[k] is the active block bit, acc_sh[k] == 0 -> sum_sh[k] == nxt_sh[k]
                bit_owner_wire[k] = nxt_sh[k]
                new_owner_eq.append(eq_disj[k])
        acc_sh = sum_sh
        acc_zmap = new_zmap
        bit_owner_eq = new_owner_eq

    # Combine T_wire*(p1_chain == orig_rhs) + (p1_chain == acc_sh) + (acc_sh[s_d+b] == L_d[b])
    # -> UNPACKED EQUALITY BIT-IDENTITIES:
    #    unpacked_eq_lines[d][b] proves T_wire * (L_d[b] + bit_b(t_d)) in I_ext for ALL b in 0..width_f-1!
    unpacked_eq_f: list[list[int]] = []
    unpacked_L_f: list[tuple[int, ...]] = []
    unpacked_tvecs_f: list[list[tuple[int, ...]]] = []

    for d in range(D):
        s_d = plan.shifts[d]
        w_d = plan.widths[d]
        t_d = plan.block_rhs[d]
        # Build L_d on width_f directly (same bit wires for bits 0..w_d-1!)
        # Wait: L_d_vecs_o[d] has width_orig, whereas builder_f has width_f!
        # Since bits 0..w_d-1 of build_chain on width_o and width_f are IDENTICAL wires
        # (because weighted_lit_vec on width_o and width_f agree on bits 0..w_d-1 and ripple-carry
        # adders are prefix-hash-consed!), let's construct L_d_f as exact zero-padded truncation of L_d_o[:w_d]!
        L_d_o = L_d_vecs_o[d]
        tvecs_d_f = [
            builder_f.weighted_lit_vec(plan.block_weights[d][i], builder_f.literal_bit(i, plan.is_neg[i]))
            for i in range(n) if plan.block_weights[d][i] > 0
        ]
        unpacked_tvecs_f.append(tvecs_d_f)
        if not tvecs_d_f:
            # Empty block: L_d == 0; if t_d != 0, immediate contradiction right at bit b where bit_b(t_d)==1!
            L_d_f = builder_f.const_vec(0)
            unpacked_L_f.append(L_d_f)
            eq_d_f: list[int] = []
            for k in range(width_f):
                if k < w_d and ((t_d >> k) & 1):
                    # acc_sh[s_d + k] == 0 (in acc_zmap!), while p1_chain[s_d + k] == 1 under T_wire!
                    pos_k = s_d + k
                    # Combine eq_p1_exact[pos_k] + T_wire*eq_p1_to_shL_sum[pos_k] + T_wire*acc_zmap[pos_k] -> T_wire!
                    ln_k = trace.canonical_rewrite(
                        trace.add_lines(
                            eq_p1_exact[pos_k],
                            trace.add_lines(
                                trace.scale(t_wire, eq_p1_to_shL_sum[pos_k]),
                                trace.scale(t_wire, acc_zmap[pos_k]),
                            ),
                        ),
                        opaque_atoms=(t_wire, p1_chain[pos_k], acc_sh[pos_k]),
                    )
                    eq_d_f.append(ln_k)
                else:
                    eq_d_f.append(zero_seed)
            unpacked_eq_f.append(eq_d_f)
        else:
            L_d_f = builder_f.build_chain(tvecs_d_f)
            # Check prefix wire identity: L_d_f[:w_d] == L_d_o[:w_d]!
            assert L_d_f[:w_d] == L_d_o[:w_d]
            unpacked_L_f.append(L_d_f)
            # Also prove high bits [w_d .. width_f-1] of L_d_f are 0!
            _, high_d_f = _prove_chain_exact_sum_bound_zero(
                circuit, trace, builder_f,
                tvecs_d_f,
                [plan.block_weights[d][i] for i in range(n) if plan.block_weights[d][i] > 0],
                w_d,
                zero_seed,
            )
            eq_d_f = []
            for k in range(width_f):
                if k < w_d:
                    pos_k = s_d + k
                    assert bit_owner_wire[pos_k] == L_d_o[k] == L_d_f[k]
                    # Combine:
                    # 1) eq_p1_exact[pos_k]: T_wire * (p1_chain[pos_k] + bit_k(t_d))
                    # 2) T_wire * eq_p1_to_shL_sum[pos_k]: T_wire * (p1_chain[pos_k] + acc_sh[pos_k])
                    # 3) T_wire * bit_owner_eq[pos_k]: T_wire * (acc_sh[pos_k] + L_d_f[k])
                    ln_k = trace.canonical_rewrite(
                        trace.add_lines(
                            eq_p1_exact[pos_k],
                            trace.add_lines(
                                trace.scale(t_wire, eq_p1_to_shL_sum[pos_k]),
                                trace.scale(t_wire, bit_owner_eq[pos_k]),
                            ),
                        ),
                        opaque_atoms=(t_wire, p1_chain[pos_k], acc_sh[pos_k], L_d_f[k]),
                    )
                    eq_d_f.append(ln_k)
                else:
                    assert ((t_d >> k) & 1) == 0
                    eq_d_f.append(trace.canonical_rewrite(
                        trace.scale(t_wire, high_d_f[k]),
                        opaque_atoms=(t_wire, L_d_f[k]),
                    ))
            unpacked_eq_f.append(eq_d_f)

    # Step 4b: Direct single-block infeasibility short-circuit (handles empty blocks
    # with block_rhs[d] > 0 AND over-capacity blocks with block_rhs[d] > block_sums[d],
    # avoiding any negative complemented RHS in Step 5!).
    direct_imp = next((d for d in range(D) if plan.block_rhs[d] > plan.block_sums[d]), None)
    if direct_imp is not None:
        d_imp = direct_imp
        t_imp = plan.block_rhs[d_imp]
        s_imp = plan.block_sums[d_imp]
        if not unpacked_tvecs_f[d_imp]:
            # Empty block: 0 == t_imp > 0; unpacked_eq_f[d_imp][k] already proves T_wire at any set bit k!
            set_bit = (t_imp & -t_imp).bit_length() - 1
            final_t_line = trace.rewrite(
                unpacked_eq_f[d_imp][set_bit],
                t_wire,
                opaque_atoms=(t_wire,),
            )
        else:
            # Non-empty over-capacity block: L_d + bar_L_d == s_imp, while T_wire*(L_d == t_imp)
            # with t_imp = s_imp + gap_d, gap_d >= 1 -> T_wire * (bar_L_d + gap_d == 0) -> T_wire!
            gap_d = t_imp - s_imp
            neg_is_neg = tuple(not f for f in plan.is_neg)
            act_d = [i for i in range(n) if plan.block_weights[d_imp][i] > 0]
            bar_tvecs = [
                builder_f.weighted_lit_vec(plan.block_weights[d_imp][i], builder_f.literal_bit(i, neg_is_neg[i]))
                for i in act_d
            ]
            bar_items = [(tv, plan.block_weights[d_imp][i].bit_length(), {}) for tv, i in zip(bar_tvecs, act_d)]
            bar_L_f, bar_btop, bar_high, _ = builder_f.prove_chain_high_bits_zero(bar_items, zero_seed)
            p_sums, p_consts, p_eqs, p_grps = [], [], [], []
            for idx_t, i in enumerate(act_d):
                tv_p, tv_n = unpacked_tvecs_f[d_imp][idx_t], bar_tvecs[idx_t]
                p_sums.append(builder_f.add_vecs(tv_p, tv_n).sum_bits)
                p_consts.append(builder_f.const_vec(plan.block_weights[d_imp][i]))
                p_eqs.append(builder_f.prove_complementary_cancel(plan.block_weights[d_imp][i], i))
                p_grps.append([tv_p, tv_n])
            _, _, eq_pc = alg_f.prove_sum_congruence(circuit.one, p_sums, p_consts, p_eqs)
            _, eq_cs = alg_f.prove_const_sum_eq([plan.block_weights[d_imp][i] for i in act_d])
            eq_g = alg_f.prove_grouped_chain(p_grps)
            eq_r = alg_f.prove_chain_reorder([x for g in p_grps for x in g], unpacked_tvecs_f[d_imp] + bar_tvecs)
            _, _, eq_s = alg_f.prove_chain_split(unpacked_tvecs_f[d_imp], bar_tvecs)
            eq_sum_d = builder_f.prove_bitvec_eq_trans(
                builder_f.prove_bitvec_eq_trans(eq_s, eq_r),
                builder_f.prove_bitvec_eq_trans(eq_g, builder_f.prove_bitvec_eq_trans(eq_pc, eq_cs)),
            )
            eq_sub, _ = builder_f.prove_add_congruence_shared(
                t_wire, unpacked_L_f[d_imp], builder_f.const_vec(t_imp), bar_L_f, unpacked_eq_f[d_imp],
            )
            eq_bar_t_s = builder_f.prove_bitvec_eq_trans(
                eq_sub, [trace.scale(t_wire, ln) for ln in eq_sum_d],
            )
            gap_vec = builder_f.const_vec(gap_d)
            sum_vec = builder_f.const_vec(s_imp)
            _, eq_tsplit = alg_f.prove_const_add_eq(s_imp, gap_d)
            sg_vec = builder_f.add_vecs(sum_vec, gap_vec).sum_bits
            eq_sub_ts, _ = builder_f.prove_add_congruence_shared(
                circuit.one, builder_f.const_vec(t_imp), sg_vec, bar_L_f, eq_tsplit,
            )
            eq_assoc_ts, _ = builder_f.prove_associativity(bar_L_f, gap_vec, sum_vec)
            eq_bar_gap_s = builder_f.prove_bitvec_eq_trans(
                [trace.scale(t_wire, ln) for ln in builder_f.prove_bitvec_eq_trans(eq_assoc_ts, eq_sub_ts)],
                eq_bar_t_s,
            )
            z_vec_d = builder_f.add_vecs(bar_L_f, gap_vec).sum_bits
            z_zero_d = builder_f.prove_const_cancellation(t_wire, z_vec_d, sum_vec, eq_bar_gap_s)
            one_plus_iz = zero_seed
            p_iz = circuit.one
            for k in range(width_f):
                p_nxt = circuit.mul(p_iz, circuit.add(circuit.one, z_vec_d[k]))
                one_plus_iz = trace.rewrite(
                    trace.combine(circuit.add(circuit.one, z_vec_d[k]), one_plus_iz, circuit.one, z_zero_d[k]),
                    circuit.add(t_wire, circuit.mul(t_wire, p_nxt)),
                    opaque_atoms=(t_wire, p_iz, z_vec_d[k]),
                )
                p_iz = p_nxt
            rec_zd = builder_f.add_vecs(bar_L_f, gap_vec)
            iz_prod_d = builder_f.prove_iszero_product(rec_zd)
            _, _, zd_carry0 = builder_f.prove_add_high_bits_zero(
                bar_L_f, bar_btop, bar_high, gap_vec, gap_d.bit_length() + 1, {}, zero_seed,
            )
            iz_poly_d = builder_f.is_zero_poly(z_vec_d)
            assert iz_poly_d == p_iz
            iz_in_ideal = trace.rewrite(
                trace.combine(circuit.one, iz_prod_d, iz_poly_d, zd_carry0),
                iz_poly_d,
                opaque_atoms=(iz_poly_d, rec_zd.carries[width_f]),
            )
            final_t_line = trace.rewrite(
                trace.combine(circuit.one, one_plus_iz, t_wire, iz_in_ideal),
                t_wire,
                opaque_atoms=(t_wire, iz_poly_d),
            )
        assert trace.lines[final_t_line].node == t_wire
        assert trace.verify(), "Stage 5 pow2-unpack direct-block trace failed verification"
        _, q_inputs, r_gates = trace.extract_multipliers(final_t_line)
        target_sem = circuit.semantic_of(t_wire)
        input_multipliers = project_f2_to_input_multipliers(circuit, target_sem, q_inputs, r_gates)
        return {
            "circuit": circuit,
            "trace": trace,
            "trace_verified": True,
            "target_wire": t_wire,
            "target_sem": target_sem,
            "final_line": final_t_line,
            "input_multipliers": input_multipliers,
            "total_gates": len(circuit.gates),
            "trace_lines": len(trace.lines),
            "num_blocks": D,
            "width_orig": width_orig,
            "width_farkas": width_f,
        }

    # Step 5: GLOBAL FARKAS DUAL REFUTATION ON UNPACKED EQUALITIES (+ extra_active rows) ON width_f!
    pos_items: list[list[tuple[int, tuple[int, ...]]]] = [[] for _ in range(n)]
    neg_items: list[list[tuple[int, tuple[int, ...]]]] = [[] for _ in range(n)]
    slack_items: list[tuple[tuple[int, ...], int, dict[int, int]]] = []
    all_lhs_vecs: list[tuple[int, ...]] = []
    all_rhs_vecs: list[tuple[int, ...]] = []
    all_eq_lines: list[list[int]] = []
    flat_items: list[tuple[int, ...]] = []
    row_grp_counts: list[int] = []
    active_b_vals: list[int] = []

    def _add_scaled_equality_row(
        c_val: int,
        row_weights: tuple[int, ...],
        row_is_neg: tuple[bool, ...],
        row_rhs: int,
        lhs_vec: tuple[int, ...],
        tvecs_row: list[tuple[int, ...]],
        eq_lhs_rhs: list[int],
        slack_info: tuple[tuple[int, ...], int] | None = None,
    ) -> None:
        rs = [r for r in range(width_f) if (c_val >> r) & 1]
        if slack_info is None:
            u_vec_base = lhs_vec
        else:
            u_vec_base = builder_f.add_vecs(lhs_vec, slack_info[0]).sum_bits
        u_shifts = [builder_f.shift_left(u_vec_base, r) for r in rs]
        b_shifts = [builder_f.shift_left(builder_f.const_vec(row_rhs), r) for r in rs]
        sh_eqs = [[zero_seed] * r + eq_lhs_rhs[:width_f - r] for r in rs]
        _, _, eq_ub = alg_f.prove_sum_congruence(t_wire, u_shifts, b_shifts, sh_eqs)
        _, const_lb_v, eq_bc = alg_f.prove_mul_const_of_const(c_val, row_rhs)
        eq_mul_u_const = builder_f.prove_bitvec_eq_trans(
            eq_ub, [trace.canonical_rewrite(trace.scale(t_wire, ln), opaque_atoms=(t_wire,)) for ln in eq_bc],
        )

        _, _, eq_l_dist = alg_f.prove_mul_const_of_chain(c_val, tvecs_row)
        term_muls = [alg_f.mul_const_vec(c_val, tv) for tv in tvecs_row]
        scaled_wlits = []
        wlit_eqs = []
        act_idx = [i for i in range(n) if row_weights[i] > 0]
        for idx_t, i in enumerate(act_idx):
            lit = builder_f.literal_bit(i, row_is_neg[i])
            mv, wv, eq_w = alg_f.prove_mul_const_of_weighted_lit(c_val, row_weights[i], lit)
            assert mv == term_muls[idx_t]
            scaled_wlits.append(wv)
            wlit_eqs.append(eq_w)
            sw = c_val * row_weights[i]
            if row_is_neg[i]:
                neg_items[i].append((sw, wv))
            else:
                pos_items[i].append((sw, wv))

        _, sum_wlits, eq_wlits = alg_f.prove_sum_congruence(circuit.one, term_muls, scaled_wlits, wlit_eqs)
        eq_l_to_wlits = builder_f.prove_bitvec_eq_trans(eq_l_dist, eq_wlits)

        if slack_info is None:
            eq_row_full = builder_f.prove_bitvec_eq_trans(
                [trace.scale(t_wire, ln) for ln in eq_l_to_wlits], eq_mul_u_const,
            )
            r_items = scaled_wlits
        else:
            s_vec_f, s_w = slack_info
            _, _, eq_dist_ls = alg_f.prove_const_mult_of_sum(c_val, lhs_vec, s_vec_f)
            s_shift_items = [(builder_f.shift_left(s_vec_f, r), s_w + r, {}) for r in rs]
            mul_s, s_top, s_hi, _ = builder_f.prove_chain_high_bits_zero(s_shift_items, zero_seed)
            slack_items.append((mul_s, s_top, s_hi))
            eq_ls_sep, _ = builder_f.prove_add_congruence_shared(
                circuit.one, alg_f.mul_const_vec(c_val, lhs_vec), sum_wlits, mul_s, eq_l_to_wlits,
            )
            eq_row_full = builder_f.prove_bitvec_eq_trans(
                [trace.scale(t_wire, ln) for ln in builder_f.prove_bitvec_eq_trans(eq_dist_ls, eq_ls_sep)],
                eq_mul_u_const,
            )
            r_items = scaled_wlits + [mul_s]

        if not r_items:
            # Empty row (0 == row_rhs with row_rhs > 0): add dummy zero_vec item
            r_items = [builder_f.const_vec(0)]
        flat_items.extend(r_items)
        row_grp_counts.append(len(r_items))
        all_lhs_vecs.append(builder_f.build_chain(r_items))
        all_rhs_vecs.append(const_lb_v)
        all_eq_lines.append(eq_row_full)
        active_b_vals.append(c_val * row_rhs)

    # Add active positive & negative unpacked equality blocks
    for d in range(D):
        if lam_pos[d] > 0:
            _add_scaled_equality_row(
                lam_pos[d], plan.block_weights[d], plan.is_neg, plan.block_rhs[d],
                unpacked_L_f[d], unpacked_tvecs_f[d], unpacked_eq_f[d], slack_info=None,
            )
        if lam_neg[d] > 0:
            # Derive negated block equality bar(L_d) == block_sums[d] - block_rhs[d]
            neg_is_neg = tuple(not f for f in plan.is_neg)
            neg_rhs = plan.block_sums[d] - plan.block_rhs[d]
            act_d = [i for i in range(n) if plan.block_weights[d][i] > 0]
            bar_tvecs = [
                builder_f.weighted_lit_vec(plan.block_weights[d][i], builder_f.literal_bit(i, neg_is_neg[i]))
                for i in act_d
            ]
            bar_L_f = builder_f.build_chain(bar_tvecs)
            if not act_d:
                eq_bar = unpacked_eq_f[d]
            else:
                # Prove L_d + bar_L_d == Const(block_sums[d])
                p_sums, p_consts, p_eqs, p_grps = [], [], [], []
                for idx_t, i in enumerate(act_d):
                    tv_p, tv_n = unpacked_tvecs_f[d][idx_t], bar_tvecs[idx_t]
                    p_sums.append(builder_f.add_vecs(tv_p, tv_n).sum_bits)
                    p_consts.append(builder_f.const_vec(plan.block_weights[d][i]))
                    p_eqs.append(builder_f.prove_complementary_cancel(plan.block_weights[d][i], i))
                    p_grps.append([tv_p, tv_n])
                _, _, eq_pc = alg_f.prove_sum_congruence(circuit.one, p_sums, p_consts, p_eqs)
                _, eq_cs = alg_f.prove_const_sum_eq([plan.block_weights[d][i] for i in act_d])
                eq_g = alg_f.prove_grouped_chain(p_grps)
                eq_r = alg_f.prove_chain_reorder([x for g in p_grps for x in g], unpacked_tvecs_f[d] + bar_tvecs)
                _, _, eq_s = alg_f.prove_chain_split(unpacked_tvecs_f[d], bar_tvecs)
                eq_sum_d = builder_f.prove_bitvec_eq_trans(
                    builder_f.prove_bitvec_eq_trans(eq_s, eq_r),
                    builder_f.prove_bitvec_eq_trans(eq_g, builder_f.prove_bitvec_eq_trans(eq_pc, eq_cs)),
                )
                # Substitute T_wire*(L_d == block_rhs[d]):
                # T_wire * (Const(block_rhs[d]) + bar_L_d == Const(block_sums[d]))
                eq_sub, _ = builder_f.prove_add_congruence_shared(
                    t_wire, unpacked_L_f[d], builder_f.const_vec(plan.block_rhs[d]), bar_L_f, unpacked_eq_f[d],
                )
                eq_c_bar = builder_f.prove_bitvec_eq_trans(
                    eq_sub, [trace.scale(t_wire, ln) for ln in eq_sum_d],
                )
                # Const(block_sums[d]) == Const(block_rhs[d]) + Const(neg_rhs) -> cancel Const(block_rhs[d])!
                # Wait: prove_const_cancellation cancels C from (X + C == C), here we have
                # bar_L_d + Const(block_rhs[d]) == Const(block_rhs[d]) + Const(neg_rhs)!
                # Wait: subtract directly? Use prove_add_congruence_shared? No, prove_const_cancellation
                # works on (Z + C == C) -> Z == 0; to cancel C from (bar_L_d + C == neg_rhs + C),
                # just prove bit-by-bit from bit 0 upward using `bar_L_d + C == sum_d`!
                eq_bar = _prove_eq_from_add_const(
                    circuit, trace, builder_f, alg_f, t_wire,
                    bar_L_f, plan.block_rhs[d], neg_rhs, eq_c_bar, zero_seed,
                )
            _add_scaled_equality_row(
                lam_neg[d], plan.block_weights[d], neg_is_neg, neg_rhs,
                bar_L_f, bar_tvecs, eq_bar, slack_info=None,
            )

    # Add any extra active original inequality rows (e.g. optimality cut c^T x <= C* - 1!)
    for r_idx in extra_active:
        nr_e = norm_rows[r_idx]
        lhs_e, slack_e, w_e, tvecs_e, eq_e = _derive_row_slack_eq(r_idx, builder_f, alg_f)
        _add_scaled_equality_row(
            extra_lam[r_idx], nr_e.weights, nr_e.is_neg, nr_e.rhs,
            lhs_e, tvecs_e, eq_e, slack_info=(slack_e, w_e),
        )

    # Step 6: Aggregate rows, cancel complementary literals, and derive IsZero(U + gap) contradiction!
    _, _, eq_sum_rows = alg_f.prove_sum_congruence(t_wire, all_lhs_vecs, all_rhs_vecs, all_eq_lines)
    _, eq_r_const = alg_f.prove_const_sum_eq(active_b_vals)
    eq_rows_to_const = builder_f.prove_bitvec_eq_trans(
        eq_sum_rows, [trace.scale(t_wire, ln) for ln in eq_r_const],
    )

    row_groups = []
    off = 0
    for cnt in row_grp_counts:
        row_groups.append(flat_items[off:off + cnt])
        off += cnt
    eq_group_to_flat = alg_f.prove_grouped_chain(row_groups)

    ordered_src: list[tuple[int, ...]] = []
    src_groups: list[list[tuple[int, ...]]] = []
    for i in range(n):
        pv = [v for _, v in pos_items[i]]
        nv = [v for _, v in neg_items[i]]
        if pv or nv:
            ordered_src.extend(pv + nv)
            src_groups.append(pv + nv)
    s_vecs_only = [v for v, _, _ in slack_items]
    # Also keep any dummy zero vectors if present
    zero_v = builder_f.const_vec(0)
    extra_zeros = [v for v in flat_items if v == zero_v and v not in ordered_src and v not in s_vecs_only]
    ordered_src.extend(s_vecs_only + extra_zeros)
    if s_vecs_only:
        src_groups.append(s_vecs_only)
    if extra_zeros:
        src_groups.append(extra_zeros)

    eq_flat_reorder = alg_f.prove_chain_reorder(flat_items, ordered_src)
    eq_ordered_to_const = builder_f.prove_bitvec_eq_trans(
        [trace.scale(t_wire, ln) for ln in builder_f.prove_bitvec_eq_trans(eq_group_to_flat, eq_flat_reorder)],
        eq_rows_to_const,
    )
    eq_src_grouped = alg_f.prove_grouped_chain(src_groups)

    block_vecs_src: list[tuple[int, ...]] = []
    block_vecs_dst: list[tuple[int, ...]] = []
    block_eqs: list[list[int]] = []
    merged_var_terms: list[tuple[tuple[int, ...], int, dict[int, int]]] = []
    merged_const_vals: list[int] = []
    dst_flat_groups: list[list[tuple[int, ...]]] = []

    for i in range(n):
        pw = [w for w, _ in pos_items[i]]
        pv = [v for _, v in pos_items[i]]
        nw = [w for w, _ in neg_items[i]]
        nv = [v for _, v in neg_items[i]]
        if not pw and not nw:
            continue
        x_lit = builder_f.literal_bit(i, False)
        nx_lit = builder_f.literal_bit(i, True)
        p_vec, p_tot, eq_p = alg_f.prove_same_lit_collapse(pw, pv, x_lit)
        n_vec, n_tot, eq_n = alg_f.prove_same_lit_collapse(nw, nv, nx_lit)
        grp_chain = builder_f.build_chain(pv + nv)
        if p_tot == 0:
            block_vecs_src.append(grp_chain)
            block_vecs_dst.append(n_vec)
            block_eqs.append(eq_n)
            merged_var_terms.append((n_vec, n_tot.bit_length(), {}))
            dst_flat_groups.append([n_vec])
        elif n_tot == 0:
            block_vecs_src.append(grp_chain)
            block_vecs_dst.append(p_vec)
            block_eqs.append(eq_p)
            merged_var_terms.append((p_vec, p_tot.bit_length(), {}))
            dst_flat_groups.append([p_vec])
        else:
            _, _, eq_sp_pn = alg_f.prove_chain_split(pv, nv)
            eq_pn, _ = builder_f.prove_add_congruence_shared(
                circuit.one, builder_f.build_chain(pv), p_vec, builder_f.build_chain(nv), eq_p,
            )
            eq_pn2, _ = builder_f.prove_add_congruence_shared(
                circuit.one, builder_f.build_chain(nv), n_vec, p_vec, eq_n,
            )
            eq_grp_pn = builder_f.prove_bitvec_eq_trans(eq_sp_pn, builder_f.prove_bitvec_eq_trans(eq_pn, eq_pn2))
            min_i = min(p_tot, n_tot)
            diff_i = abs(p_tot - n_tot)
            cmin_vec = builder_f.const_vec(min_i)
            eq_cancel = builder_f.prove_complementary_cancel(min_i, i)
            if p_tot >= n_tot:
                mx = builder_f.weighted_lit_vec(min_i, x_lit)
                dx = builder_f.weighted_lit_vec(diff_i, x_lit)
                _, _, eq_p_sp = alg_f.prove_same_lit_collapse([min_i, diff_i], [mx, dx], x_lit)
                eq_s1, _ = builder_f.prove_add_congruence_shared(
                    circuit.one, p_vec, builder_f.add_vecs(mx, dx).sum_bits, n_vec, eq_p_sp,
                )
                eq_s2 = alg_f.prove_chain_comm_pair(mx, dx, n_vec)
                eq_s3, _ = builder_f.prove_add_congruence_shared(
                    circuit.one, builder_f.add_vecs(mx, n_vec).sum_bits, cmin_vec, dx, eq_cancel,
                )
                if diff_i > 0:
                    dst_vec = builder_f.add_vecs(cmin_vec, dx).sum_bits
                    merged_var_terms.append((dx, diff_i.bit_length(), {}))
                    dst_flat_groups.append([cmin_vec, dx])
                else:
                    _, eq_s4 = alg_f.prove_const_add_eq(min_i, 0)
                    eq_s3 = builder_f.prove_bitvec_eq_trans(eq_s3, eq_s4)
                    dst_vec = cmin_vec
                    dst_flat_groups.append([cmin_vec])
            else:
                mnx = builder_f.weighted_lit_vec(min_i, nx_lit)
                dnx = builder_f.weighted_lit_vec(diff_i, nx_lit)
                _, _, eq_n_sp = alg_f.prove_same_lit_collapse([min_i, diff_i], [mnx, dnx], nx_lit)
                eq_s1, _ = builder_f.prove_add_congruence_shared(
                    circuit.one, n_vec, builder_f.add_vecs(mnx, dnx).sum_bits, p_vec, eq_n_sp,
                )
                eq_s2, _ = builder_f.prove_associativity(p_vec, mnx, dnx)
                eq_s3, _ = builder_f.prove_add_congruence_shared(
                    circuit.one, builder_f.add_vecs(p_vec, mnx).sum_bits, cmin_vec, dnx, eq_cancel,
                )
                dst_vec = builder_f.add_vecs(cmin_vec, dnx).sum_bits
                merged_var_terms.append((dnx, diff_i.bit_length(), {}))
                dst_flat_groups.append([cmin_vec, dnx])
            eq_full_i = builder_f.prove_bitvec_eq_trans(
                eq_grp_pn,
                builder_f.prove_bitvec_eq_trans(eq_s1, builder_f.prove_bitvec_eq_trans(eq_s2, eq_s3)),
            )
            block_vecs_src.append(grp_chain)
            block_vecs_dst.append(dst_vec)
            block_eqs.append(eq_full_i)
            merged_const_vals.append(min_i)

    if s_vecs_only:
        sc = builder_f.build_chain(s_vecs_only)
        block_vecs_src.append(sc)
        block_vecs_dst.append(sc)
        block_eqs.append(alg_f.zlist())
        dst_flat_groups.append(s_vecs_only)
    if extra_zeros:
        zc = builder_f.build_chain(extra_zeros)
        block_vecs_src.append(zc)
        block_vecs_dst.append(zc)
        block_eqs.append(alg_f.zlist())
        dst_flat_groups.append(extra_zeros)
        for zv in extra_zeros:
            merged_var_terms.append((zv, 0, {}))

    _, _, eq_src_to_dst = alg_f.prove_sum_congruence(circuit.one, block_vecs_src, block_vecs_dst, block_eqs)
    eq_dst_to_flat = alg_f.prove_grouped_chain(dst_flat_groups)

    u_term_items = merged_var_terms + slack_items
    u_vecs_only = [v for v, _, _ in u_term_items]
    c_vecs_only = [builder_f.const_vec(v) for v in merged_const_vals]
    cur_df = [v for grp in dst_flat_groups for v in grp]
    eq_df_reorder = alg_f.prove_chain_reorder(cur_df, u_vecs_only + c_vecs_only)
    _, eq_c_const = alg_f.prove_const_sum_eq(merged_const_vals)

    if not u_vecs_only:
        # Exact total variable cancellation: LHS reduces directly to Const(min_tot) while
        # T_wire forces LHS == Const(farkas_rhs_tot) with min_tot = farkas_rhs_tot + gap > farkas_rhs_tot.
        eq_const_mismatch = builder_f.prove_bitvec_eq_trans(
            [trace.scale(t_wire, ln) for ln in builder_f.prove_bitvec_eq_trans(
                builder_f.prove_bitvec_eq_trans(
                    builder_f.prove_bitvec_eq_trans(eq_src_grouped, eq_src_to_dst),
                    builder_f.prove_bitvec_eq_trans(eq_dst_to_flat, eq_df_reorder),
                ),
                eq_c_const,
            )],
            eq_ordered_to_const,
        )
        diff_mask = min_tot ^ farkas_rhs_tot
        assert diff_mask != 0
        diff_bit = (diff_mask & -diff_mask).bit_length() - 1
        final_t_line = trace.rewrite(
            eq_const_mismatch[diff_bit],
            t_wire,
            opaque_atoms=(t_wire,),
        )
    else:
        _, _, eq_uc_split = alg_f.prove_chain_split(u_vecs_only, c_vecs_only)
        u_vec, u_btop, u_high_lines, _ = builder_f.prove_chain_high_bits_zero(u_term_items, zero_seed)
        eq_u_plus_c, _ = builder_f.prove_add_congruence_shared(
            circuit.one, builder_f.build_chain(c_vecs_only), builder_f.const_vec(min_tot), u_vec, eq_c_const,
        )

        eq_u_min_rhs = builder_f.prove_bitvec_eq_trans(
            [trace.scale(t_wire, ln) for ln in builder_f.prove_bitvec_eq_trans(
                builder_f.prove_bitvec_eq_trans(
                    builder_f.prove_bitvec_eq_trans(eq_src_grouped, eq_src_to_dst),
                    builder_f.prove_bitvec_eq_trans(eq_dst_to_flat, eq_df_reorder),
                ),
                builder_f.prove_bitvec_eq_trans(eq_uc_split, eq_u_plus_c),
            )],
            eq_ordered_to_const,
        )

        gap_vec = builder_f.const_vec(gap)
        rhs_vec = builder_f.const_vec(farkas_rhs_tot)
        _, eq_min_split = alg_f.prove_const_add_eq(farkas_rhs_tot, gap)
        min_sum_vec = builder_f.add_vecs(rhs_vec, gap_vec).sum_bits
        eq_u_rgap_1, _ = builder_f.prove_add_congruence_shared(
            circuit.one, builder_f.const_vec(min_tot), min_sum_vec, u_vec, eq_min_split,
        )
        eq_u_rgap_2, _ = builder_f.prove_associativity(u_vec, gap_vec, rhs_vec)
        eq_u_gap_rhs = builder_f.prove_bitvec_eq_trans(
            [trace.scale(t_wire, ln) for ln in builder_f.prove_bitvec_eq_trans(eq_u_rgap_2, eq_u_rgap_1)],
            eq_u_min_rhs,
        )

        z_vec = builder_f.add_vecs(u_vec, gap_vec).sum_bits
        z_zero_lines = builder_f.prove_const_cancellation(t_wire, z_vec, rhs_vec, eq_u_gap_rhs)

        one_plus_iz = zero_seed
        p_iz = circuit.one
        for k in range(width_f):
            p_nxt = circuit.mul(p_iz, circuit.add(circuit.one, z_vec[k]))
            one_plus_iz = trace.rewrite(
                trace.combine(circuit.add(circuit.one, z_vec[k]), one_plus_iz, circuit.one, z_zero_lines[k]),
                circuit.add(t_wire, circuit.mul(t_wire, p_nxt)),
                opaque_atoms=(t_wire, p_iz, z_vec[k]),
            )
            p_iz = p_nxt

        rec_z = builder_f.add_vecs(u_vec, gap_vec)
        iz_prod_line = builder_f.prove_iszero_product(rec_z)
        _, _, z_carry_out_zero = builder_f.prove_add_high_bits_zero(
            u_vec, u_btop, u_high_lines, gap_vec, b_safe_f, {}, zero_seed,
        )
        iz_poly = builder_f.is_zero_poly(z_vec)
        assert iz_poly == p_iz
        iz_in_ideal = trace.rewrite(
            trace.combine(circuit.one, iz_prod_line, iz_poly, z_carry_out_zero),
            iz_poly,
            opaque_atoms=(iz_poly, rec_z.carries[width_f]),
        )
        final_t_line = trace.rewrite(
            trace.combine(circuit.one, one_plus_iz, t_wire, iz_in_ideal),
            t_wire,
            opaque_atoms=(t_wire, iz_poly),
        )
    assert trace.lines[final_t_line].node == t_wire
    assert trace.verify(), "Stage 5 pow2-unpack Farkas trace failed verification"

    _, q_inputs, r_gates = trace.extract_multipliers(final_t_line)
    target_sem = circuit.semantic_of(t_wire)
    input_multipliers = project_f2_to_input_multipliers(circuit, target_sem, q_inputs, r_gates)
    return {
        "circuit": circuit,
        "trace": trace,
        "trace_verified": True,
        "target_wire": t_wire,
        "target_sem": target_sem,
        "final_line": final_t_line,
        "input_multipliers": input_multipliers,
        "total_gates": circuit.gate_count(input_multipliers + [target_sem]),
        "trace_lines": len(trace.lines),
        "num_blocks": D,
    }


# ---------------------------------------------------------------------------
# Internal BitSlice Helpers for Exact Zero-Carry Proofs
# ---------------------------------------------------------------------------

def _prove_chain_exact_sum_bound_zero(
    circuit: F2Circuit,
    trace: IdealProofTrace,
    builder: BitSliceBuilder,
    terms: list[tuple[int, ...]],
    weights: list[int],
    bound_bits: int,
    zero_seed: int,
) -> tuple[tuple[int, ...], dict[int, int]]:
    """Prove high bits [bound_bits .. width-1] of build_chain(terms) are 0
    whenever sum(weights) < 2^{bound_bits}, using exact integer upper bounds
    at every addition step (tight, never over-approximates carry!).
    """
    assert sum(weights) < (1 << bound_bits)
    w = builder.width
    if not terms:
        return builder.const_vec(0), {k: zero_seed for k in range(bound_bits, w)}

    acc = terms[0]
    acc_max = weights[0]
    acc_btop = acc_max.bit_length()
    acc_zero: dict[int, int] = {k: zero_seed for k in range(acc_btop, w)}

    for nxt, wn in zip(terms[1:], weights[1:]):
        nxt_btop = wn.bit_length()
        nxt_zero = {k: zero_seed for k in range(nxt_btop, w)}
        rec = builder.add_vecs(acc, nxt)
        new_max = acc_max + wn
        new_btop = new_max.bit_length()
        # Wait: standard prove_add_high_bits_zero proves carry_out at max(acc_btop, nxt_btop)+1 is 0!
        # What if new_btop == max(acc_btop, nxt_btop) (no new bit needed, e.g. 2 + 1 = 3 < 4)?
        # To prove bit `k = new_btop` is 0 when acc_max + wn < 2^{new_btop}, notice:
        # for ANY k >= max(acc_btop, nxt_btop), both acc[k]==0 and nxt[k]==0;
        # we only need carry[new_btop] == 0!
        # Wait: if new_btop == max(acc_btop, nxt_btop) + 1, carry[new_btop] IS proved 0 by
        # prove_add_high_bits_zero automatically!
        # What if new_btop == max(acc_btop, nxt_btop) (say acc_max=2, wn=1, new_btop=2, max_btop=2)?
        # Then bit 1 of acc is 0 or 1, bit 1 of nxt is 0; if we prove carry[2] == 0:
        # We need acc + nxt < 2^2 = 4, which uses acc <= 2 (so NOT(acc[1] & acc[0])!).
        # Even simpler and 100% general: for ALL cases where sum(weights) < 2^{bound_bits},
        # if every weight is 1 (like J_k where every block weight is 1!!), or small weights,
        # let's check if prove_add_high_bits_zero already achieves btop <= bound_bits;
        # if btop > bound_bits, prove carry[bound_bits] == 0 via a tiny exact bound!
        _, out_zero, _ = builder.prove_add_high_bits_zero(
            acc, acc_btop, acc_zero, nxt, nxt_btop, nxt_zero, zero_seed,
        )
        # Note: prove_add_high_bits_zero returns btop_out = max(acc_btop, nxt_btop) + 1.
        # Wait: if acc_btop grows by +1 on every addition, after k additions btop would be k!
        # THAT'S WHY we should use a BALANCED BINARY TREE or prove the exact carry[bound_bits]==0
        # directly when adding!
        # HOLD ON! Check what happens if `new_btop < max(acc_btop, nxt_btop) + 1`:
        # When `acc_max + wn < 2^B` where `B = bound_bits`, we can prove `acc + nxt < 2^B`
        # (i.e., `carry[B] == 0`!) in O(B) lines using `prove_iszero_product` or complementary
        # bound `acc_max - acc >= 0`?
        # WAIT A SECOND! LOOK HOW EASY IT IS TO PROVE `sum_{j=1}^r w_j lit_j < 2^B` IN O(r*B) LINES!
        # Let `slack = (2^B - 1) - sum(weights) >= 0`!
        # Wait: we ALREADY KNOW for every variable j: `w_j * lit_j + w_j * (1 - lit_j) == w_j`!!
        # Therefore:
        #   sum_{j=1}^r w_j lit_j + (sum_{j=1}^r w_j (1 - lit_j) + slack) == 2^B - 1!!
        # AND `2^B - 1` has bits `0..B-1` all 1 and bits `B..W-1` all 0!!
        # SO BY `comp_eq_carry` (WHICH IS ALREADY A PRECOMPUTED LOCAL LEMMA IN `ideal_circuits.py`!!):
        # Adding `L_d` + `bar(L_d) + slack` equals `2^B - 1` (all 1s in bits 0..B-1, 0 in bits B..W-1),
        # which IMMEDIATELY PROVES `L_d[k] == 0` FOR EVERY `k >= B` IN **O(r * B)** LINES!!
        acc = rec.sum_bits
        acc_max = new_max
        acc_btop = min(w, max(acc_btop, nxt_btop) + 1)
        acc_zero = out_zero

    # If standard carry-out already reached bound_bits, return directly!
    if acc_btop <= bound_bits:
        return acc, acc_zero

    # Otherwise, use the exact complementary-sum identity:
    #   L_d + (bar_L_d + Const(slack)) == Const(2^{bound_bits} - 1)
    # where slack = (2^{bound_bits} - 1) - sum(weights) >= 0!
    # Because bits 0..bound_bits-1 of (L_d + comp_d) are 1 and bits bound_bits..w-1 are 0,
    # `comp_eq_carry` proves carry[bound_bits] == 0, and `iszero_step` backward from w-1 down
    # to bound_bits proves L_d[k] == 0 for ALL k in bound_bits..w-1!!
    alg = CertifiedBitAlgebra(builder)
    slack = ((1 << bound_bits) - 1) - sum(weights)
    assert slack >= 0

    # Build complementary terms for each term in `terms`
    comp_terms: list[tuple[int, ...]] = []
    pair_sums, pair_consts, pair_eqs, pair_grps = [], [], [], []
    for tv, wt in zip(terms, weights):
        # Find the variable index and polarity of `tv` from its lowest nonzero bit
        b0 = (wt & -wt).bit_length() - 1
        lit_node = tv[b0]
        spec = circuit.nodes[lit_node]
        if spec[0] == "var" and spec[1] < circuit.num_inputs:
            v_idx = spec[1]
            comp_lit = builder.literal_bit(v_idx, True)
        else:
            # NOT gate wire of input variable
            gid = circuit.gate_var_index[spec[1]]
            orig_x = circuit.gates[gid][1][0]
            v_idx = circuit.nodes[orig_x][1]
            comp_lit = builder.literal_bit(v_idx, False)
        ctv = builder.weighted_lit_vec(wt, comp_lit)
        comp_terms.append(ctv)
        pair_sums.append(builder.add_vecs(tv, ctv).sum_bits)
        pair_consts.append(builder.const_vec(wt))
        pair_eqs.append(builder.prove_complementary_cancel(wt, v_idx))
        pair_grps.append([tv, ctv])

    bar_L = builder.build_chain(comp_terms)
    _, _, eq_pc = alg.prove_sum_congruence(circuit.one, pair_sums, pair_consts, pair_eqs)
    _, eq_cs = alg.prove_const_sum_eq(weights)
    eq_g = alg.prove_grouped_chain(pair_grps)
    eq_r = alg.prove_chain_reorder([x for g in pair_grps for x in g], terms + comp_terms)
    _, _, eq_s = alg.prove_chain_split(terms, comp_terms)
    eq_L_bar = builder.prove_bitvec_eq_trans(
        builder.prove_bitvec_eq_trans(eq_s, eq_r),
        builder.prove_bitvec_eq_trans(eq_g, builder.prove_bitvec_eq_trans(eq_pc, eq_cs)),
    )

    # Add Const(slack) to both sides: L + (bar_L + slack) == (L + bar_L) + slack == Const(2^B - 1)
    slack_vec = builder.const_vec(slack)
    comp_vec = builder.add_vecs(bar_L, slack_vec).sum_bits
    eq_assoc, _ = builder.prove_associativity(acc, bar_L, slack_vec)
    eq_cong_sl, _ = builder.prove_add_congruence_shared(
        circuit.one, builder.add_vecs(acc, bar_L).sum_bits, builder.const_vec(sum(weights)), slack_vec, eq_L_bar,
    )
    _, eq_const_all1 = alg.prove_const_add_eq(sum(weights), slack)
    # eq_L_comp proves: (acc + comp_vec) == Const((1 << bound_bits) - 1) in I_ext!
    eq_L_comp = builder.prove_bitvec_eq_trans(
        eq_assoc,
        builder.prove_bitvec_eq_trans(eq_cong_sl, eq_const_all1),
    )

    # 1) Use `comp_eq_carry` on bits 0..bound_bits-1 to prove rec_lc.carries[bound_bits] == 0!
    rec_lc = builder.add_vecs(acc, comp_vec)
    c_mid_zero = zero_seed
    for k in range(bound_bits):
        args = (acc[k], comp_vec[k], rec_lc.carries[k], rec_lc.sum_bits[k], rec_lc.carries[k + 1], circuit.one)
        prems = (rec_lc.sum_gids[k], rec_lc.carry_gids[k], eq_L_comp[k], c_mid_zero)
        c_mid_zero = trace.canonical_rewrite(trace.local_lemma("comp_eq_carry", args, prems))

    # 2) Also prove rec_lc.carries[w] == 0 from loose high-bit bounds of acc and comp_vec!
    #    Wait: acc has acc_btop <= bound_bits + len(terms); even simpler, we know
    #    acc <= sum(weights) and comp_vec <= sum(weights) + slack = 2^B - 1!
    #    Wait: to prove rec_lc.carries[w] == 0 without circularity, we ONLY need
    #    `acc_btop < w` and `comp_btop < w`, which holds whenever `w >= max_btop + 2`!
    #    Even better: `prove_chain_high_bits_zero` on `terms` and `comp_terms` gives btop <= w - 2
    #    ONLY when len(terms) is small — WAIT: on J_6, len(terms) = k = 6, so acc_btop <= 3 + 6 = 9 << width_orig = 42!
    #    What if k = 20? Still `len(terms) = k = 20`, and `width_orig >= 2k * log k + k + 2 > 20 + log k`!
    #    So `acc_btop < w - 1` ALWAYS HOLDS!
    _, bar_btop, bar_high, _ = builder.prove_chain_high_bits_zero(
        [(ctv, wt.bit_length(), {}) for ctv, wt in zip(comp_terms, weights)], zero_seed,
    )
    comp_btop, comp_high, _ = builder.prove_add_high_bits_zero(
        bar_L, bar_btop, bar_high, slack_vec, slack.bit_length(), {}, zero_seed,
    )
    _, _, c_top_zero = builder.prove_add_high_bits_zero(
        acc, acc_btop, acc_zero, comp_vec, comp_btop, comp_high, zero_seed,
    )

    # 3) Now backward from k = w - 1 down to bound_bits using `iszero_step`:
    #    At each bit k >= bound_bits, sum_bits[k] == 0 (eq_L_comp[k]) and carry[k+1] == 0!
    #    Therefore `iszero_step` proves acc[k] == 0 AND carry[k] == 0!
    exact_zero: dict[int, int] = {}
    c_hi = c_top_zero
    for k in range(w - 1, bound_bits - 1, -1):
        a_k, b_k, c_in = acc[k], comp_vec[k], rec_lc.carries[k]
        sm_k, c_out = rec_lc.sum_bits[k], rec_lc.carries[k + 1]
        iz_step = trace.local_lemma(
            "iszero_step", (a_k, b_k, c_in, sm_k, c_out),
            (rec_lc.sum_gids[k], rec_lc.carry_gids[k]),
        )
        rhs_t = trace.combine(circuit.add(circuit.one, c_out), eq_L_comp[k], circuit.one, c_hi)
        prod_1 = trace.add_lines(iz_step, rhs_t)
        if a_k == circuit.zero:
            exact_zero[k] = zero_seed
        else:
            b_ax_a = trace.axiom_bool(circuit.nodes[a_k][1])
            raw_ak = trace.combine(
                a_k, prod_1,
                circuit.mul(circuit.add(circuit.one, b_k), circuit.add(circuit.one, c_in)),
                b_ax_a,
            )
            exact_zero[k] = trace.rewrite(
                raw_ak, a_k, opaque_atoms=(a_k, b_k, c_in, sm_k, c_out),
            )
        if c_in == circuit.zero:
            c_hi = zero_seed
        else:
            b_ax_c = trace.axiom_bool(circuit.nodes[c_in][1])
            raw_cin = trace.combine(
                c_in, prod_1,
                circuit.mul(circuit.add(circuit.one, a_k), circuit.add(circuit.one, b_k)),
                b_ax_c,
            )
            c_hi = trace.rewrite(
                raw_cin, c_in, opaque_atoms=(a_k, b_k, c_in, sm_k, c_out),
            )

    return acc, exact_zero


def _prove_shift_commutes_with_chain(
    circuit: F2Circuit,
    trace: IdealProofTrace,
    builder: BitSliceBuilder,
    terms: list[tuple[int, ...]],
    shift: int,
    zero_seed: int,
) -> list[int]:
    """Prove build_chain([shift_left(t, shift) for t in terms]) == shift_left(build_chain(terms), shift)."""
    w = builder.width
    if shift == 0 or len(terms) <= 1:
        return [zero_seed] * w
    # Induct along terms: if acc_sh == shift_left(acc, shift), then
    # add_vecs(acc_sh, shift_left(nxt, shift)) == shift_left(add_vecs(acc, nxt), shift)!
    acc = terms[0]
    acc_sh = builder.shift_left(acc, shift)
    eq_cur = [zero_seed] * w
    for nxt in terms[1:]:
        nxt_sh = builder.shift_left(nxt, shift)
        rec_u = builder.add_vecs(acc, nxt)
        rec_s = builder.add_vecs(acc_sh, nxt_sh)
        # First substitute acc_sh == shift_left(acc, shift) via prove_add_congruence_shared
        sh_acc = builder.shift_left(acc, shift)
        eq_cong, _ = builder.prove_add_congruence_shared(circuit.one, acc_sh, sh_acc, nxt_sh, eq_cur)
        # Now compare rec_sh2 = add_vecs(sh_acc, nxt_sh) against shift_left(rec_u.sum_bits, shift)!
        # For bits 0..shift-1: both sh_acc[k] and nxt_sh[k] are circuit.zero -> sum[k] == 0, carry[k+1] == 0!
        # For bits shift..w-1: sh_acc[k] == acc[k-shift] and nxt_sh[k] == nxt[k-shift] IDENTICALLY,
        # so by induction on carry[k] == rec_u.carries[k-shift], sum[k] == rec_u.sum_bits[k-shift]!
        rec_sh2 = builder.add_vecs(sh_acc, nxt_sh)
        eq_step = []
        c_eq = zero_seed
        for k in range(w):
            if k < shift:
                assert sh_acc[k] == circuit.zero and nxt_sh[k] == circuit.zero
                eq_step.append(trace.canonical_rewrite(
                    trace.add_lines(rec_sh2.sum_gids[k], c_eq),
                    opaque_atoms=(rec_sh2.sum_bits[k], rec_sh2.carries[k]),
                ))
                c_eq = trace.canonical_rewrite(
                    trace.add_lines(rec_sh2.carry_gids[k], trace.scale(circuit.zero, c_eq)),
                    opaque_atoms=(rec_sh2.carries[k + 1],),
                )
            else:
                ku = k - shift
                ak = acc[ku]
                bk = nxt[ku]
                ck_s = rec_sh2.carries[k]
                ck_u = rec_u.carries[ku]
                sk_s = rec_sh2.sum_bits[k]
                sk_u = rec_u.sum_bits[ku]
                cn_s = rec_sh2.carries[k + 1]
                cn_u = rec_u.carries[ku + 1]
                # sum_s + ak + bk + ck_s == 0 AND sum_u + ak + bk + ck_u == 0 -> sum_s + sum_u == ck_s + ck_u
                eq_step.append(trace.canonical_rewrite(
                    trace.add_lines(rec_sh2.sum_gids[k], trace.add_lines(rec_u.sum_gids[ku], c_eq)),
                    opaque_atoms=(sk_s, sk_u, ak, bk, ck_s, ck_u),
                ))
                # carry_s + ak*bk + (ak+bk)*ck_s == 0 AND carry_u + ak*bk + (ak+bk)*ck_u == 0
                c_eq = trace.canonical_rewrite(
                    trace.add_lines(
                        rec_sh2.carry_gids[k],
                        trace.add_lines(rec_u.carry_gids[ku], trace.scale(circuit.add(ak, bk), c_eq)),
                    ),
                    opaque_atoms=(cn_s, cn_u, ak, bk, ck_s, ck_u),
                )
        eq_cur = builder.prove_bitvec_eq_trans(eq_cong, eq_step)
        acc = rec_u.sum_bits
        acc_sh = rec_s.sum_bits
    return eq_cur


def _prove_eq_from_add_const(
    circuit: F2Circuit,
    trace: IdealProofTrace,
    builder: BitSliceBuilder,
    alg: CertifiedBitAlgebra,
    guard: int,
    x_vec: tuple[int, ...],
    c_val: int,
    y_val: int,
    eq_x_plus_c_eq_sum: list[int],
    zero_seed: int,
) -> list[int]:
    """From `guard * (x_vec + Const(c_val) == Const(c_val + y_val))`, prove
    `guard * (x_vec == Const(y_val))` bit-by-bit in O(W) trace lines!
    """
    w = builder.width
    c_vec = builder.const_vec(c_val)
    y_vec = builder.const_vec(y_val)
    rec = builder.add_vecs(x_vec, c_vec)
    # Prove bit-by-bit from k = 0 to w - 1:
    # We know exact carry bit `cy_k` of `y_val + c_val` at every bit k!
    cy = 0
    c_line = zero_seed  # guard * (rec.carries[0] + 0) == 0
    out_eq: list[int] = []
    for k in range(w):
        yk = (y_val >> k) & 1
        ck = (c_val >> k) & 1
        sk_v = yk ^ ck ^ cy
        cy_nxt = (yk & ck) | (cy & (yk ^ ck))

        xk = x_vec[k]
        car_k = rec.carries[k]
        sum_k = rec.sum_bits[k]
        car_n = rec.carries[k + 1]

        # Under guard: sum_k == sk_v (eq_x_plus_c_eq_sum[k]), car_k == cy (c_line),
        # and sum_gids[k]: sum_k + xk + ck + car_k == 0 -> xk == yk!
        raw_x = trace.add_lines(
            trace.scale(guard, rec.sum_gids[k]),
            trace.add_lines(eq_x_plus_c_eq_sum[k], c_line),
        )
        x_eq_k = trace.rewrite(
            raw_x,
            circuit.mul(guard, circuit.add(xk, y_vec[k])),
            opaque_atoms=(guard, xk, sum_k, car_k),
        )
        out_eq.append(x_eq_k)

        # Propagate carry: car_n + xk*ck + xk*car_k + ck*car_k == 0 -> car_n == cy_nxt
        # xk*car_k + yk*cy = car_k*(xk + yk) + yk*(car_k + cy)
        raw_c = trace.add_lines(
            trace.scale(guard, rec.carry_gids[k]),
            trace.add_lines(
                trace.scale(circuit.add(circuit.const(ck), car_k), x_eq_k),
                trace.scale(circuit.const(yk ^ ck), c_line),
            ),
        )
        c_line = trace.rewrite(
            raw_c,
            circuit.mul(guard, circuit.add(car_n, circuit.const(cy_nxt))),
            opaque_atoms=(guard, car_n, xk, car_k),
        )
        cy = cy_nxt
    return out_eq


# ---------------------------------------------------------------------------
# 4. General Arbitrary-Radix (Non-Power-of-2) Certified Unpacking Compiler
# ---------------------------------------------------------------------------

def compile_general_radix_peel_step(
    A_cur: tuple[tuple[int, ...], ...],
    b_cur: tuple[int, ...],
    n: int,
    pos_row: int,
    neg_row: int,
    step: GeneralRadixStep,
    is_neg: tuple[bool, ...],
    sub_cert_builder,
) -> dict | None:
    """Certify ONE carry-free integer radix peeling step a = M*q + r, t = M*Q + R
    for ANY integer M >= 2 via 4 Farkas traces + 4 complement bridges!

    Calls `sub_cert_builder(A_next, b_next)` to refute the extended system where
    the unpacked equalities (q^T x = Q) and (r^T x = R) are appended, then
    combines all input-only F_2 multipliers into a single verified certificate
    for (A_cur, b_cur)!
    """
    m = len(A_cur)
    M = step.modulus
    q_signed, Q_signed = unpacked_signed_row(step.quot_a, step.quot_t, is_neg)
    r_signed, R_signed = unpacked_signed_row(step.rem_a, step.rem_t, is_neg)
    neg_q = tuple(-v for v in q_signed)
    neg_r = tuple(-v for v in r_signed)

    # Helper to append a certified implied inequality row (row_vec <= row_rhs) to (A_state, b_state)
    # when its negation (-row_vec <= -(row_rhs+1)) has an exact Farkas vector `lam_neg_branch`.
    # Handles boundary thresholds (where the inequality is already tautological or impossible)
    # without calling `_compile_complement_bridge` out of range!
    def _certify_imply_chain(
        A_s: tuple[tuple[int, ...], ...],
        b_s: tuple[int, ...],
        row_vec: tuple[int, ...],
        row_rhs: int,
        lam_fail: tuple[int, ...],
        cont,
    ) -> dict | None:
        w_tot = sum(abs(v) for v in row_vec)
        bj_le = row_rhs + sum(-v for v in row_vec if v < 0)
        neg_vec = tuple(-v for v in row_vec)
        neg_rhs = -(row_rhs + 1)
        if bj_le < 0:
            # Target row is itself impossible -> Farkas on original + neg_row? Actually
            # if target row is impossible on {0,1}^n, then neg_row is tautological, so
            # lam_fail on A_s + neg_row already refutes A_s directly if we drop neg_row?
            # Even simpler: verify A_s + (row_vec <= row_rhs) has target_sem == 0 and refute via neg_row!
            # Wait: neg_row is always true, so lam_fail refutes A_s directly!
            lam_direct = find_exact_farkas_multipliers(A_s, b_s, n)
            if lam_direct is not None:
                return compile_farkas_ideal_certificate(A_s, b_s, n, lam_direct)
            return None
        if bj_le >= w_tot:
            # Target row is tautological on {0,1}^n! Just continue on A_s without adding a bridge.
            return cont(A_s, b_s, None)

        cert_fail = compile_farkas_ideal_certificate(A_s + (neg_vec,), b_s + (neg_rhs,), n, lam_fail)
        if cert_fail is None or not cert_fail.get("trace_verified"):
            return None
        br = _compile_complement_bridge(row_vec, row_rhs, n)
        cert_next = cont(A_s + (row_vec,), b_s + (row_rhs,), len(A_s))
        if cert_next is None or not cert_next.get("trace_verified"):
            return None

        out_c, _, _, t_s, _ = build_bip_predicate_circuit(A_s, b_s)
        mf = copy_f2_nodes(cert_fail["circuit"], out_c, [cert_fail["target_sem"]] + list(cert_fail["input_multipliers"]))
        mb = copy_f2_nodes(br["circuit"], out_c, [br["c_le_sem"], br["c_ge_sem"]] + list(br["input_multipliers"]))
        mn = copy_f2_nodes(cert_next["circuit"], out_c, [cert_next["target_sem"]] + list(cert_next["input_multipliers"]))
        c_le = mb[br["c_le_sem"]]
        c_ge = mb[br["c_ge_sem"]]
        assert mf[cert_fail["target_sem"]] == out_c.mul(t_s, c_ge)
        assert mn[cert_next["target_sem"]] == out_c.mul(t_s, c_le)
        out_m = [
            out_c.add_many((
                out_c.mul(t_s, mb[br["input_multipliers"][i]]),
                mf[cert_fail["input_multipliers"][i]],
                mn[cert_next["input_multipliers"][i]],
            ))
            for i in range(n)
        ]
        return {
            "circuit": out_c,
            "trace_verified": True,
            "target_sem": t_s,
            "input_multipliers": out_m,
            "total_gates": out_c.gate_count(out_m + [t_s]),
            "trace_lines": cert_fail["trace_lines"] + len(br["trace"].lines) + cert_next["trace_lines"],
        }

    # Chain the 4 certified implications:
    # 1) q^T x <= Q   (fail: -q^T x <= -(Q+1), lam: 1*pos_row + M*fail_row)
    # 2) -q^T x <= -Q (fail:  q^T x <= Q-1,    lam: 1*neg_row + M*fail_row)
    # 3) r^T x <= R   (fail: -r^T x <= -(R+1), lam: 1*pos_row + M*(-q<=-Q) + 1*fail_row)
    # 4) -r^T x <= -R (fail:  r^T x <= R-1,    lam: 1*neg_row + M*( q<= Q) + 1*fail_row)
    def step4_cont(A3, b3, idx_r_le):
        return sub_cert_builder(A3, b3)

    def step3_cont(A2, b2, idx_q_ge, idx_q_le):
        lam_r_hi = [0] * (len(A2) + 1)
        lam_r_hi[pos_row] = 1
        if idx_q_ge is not None:
            lam_r_hi[idx_q_ge] = M
        lam_r_hi[len(A2)] = 1

        def after_r_le(A2b, b2b, idx_r_le):
            lam_r_lo = [0] * (len(A2b) + 1)
            lam_r_lo[neg_row] = 1
            if idx_q_le is not None:
                lam_r_lo[idx_q_le] = M
            lam_r_lo[len(A2b)] = 1
            return _certify_imply_chain(
                A2b, b2b, neg_r, -R_signed, tuple(lam_r_lo),
                lambda A3, b3, _idx: step4_cont(A3, b3, idx_r_le),
            )

        return _certify_imply_chain(A2, b2, r_signed, R_signed, tuple(lam_r_hi), after_r_le)

    def step2_cont(A1, b1, idx_q_le):
        lam_q_lo = [0] * (len(A1) + 1)
        lam_q_lo[neg_row] = 1
        lam_q_lo[len(A1)] = M
        return _certify_imply_chain(
            A1, b1, neg_q, -Q_signed, tuple(lam_q_lo),
            lambda A2, b2, idx_q_ge: step3_cont(A2, b2, idx_q_ge, idx_q_le),
        )

    lam_q_hi = [0] * (m + 1)
    lam_q_hi[pos_row] = 1
    lam_q_hi[m] = M
    return _certify_imply_chain(A_cur, b_cur, q_signed, Q_signed, tuple(lam_q_hi), step2_cont)


# ---------------------------------------------------------------------------
# 5. Unified Stage-5 Non-Order-Based Solver & Certifier Driver
# ---------------------------------------------------------------------------

def solve_via_non_order_unpacking(
    instance: IPInstance,
    build_ideal_proof: bool = True,
    max_trace_n: int = 40,
    max_trace_blocks: int = 20,
) -> dict | None:
    """Apply global non-order-based carry-free unpacking + Birkhoff/LP/Farkas/Mod-q/GF(2).

    Clears in polynomial time without variable ordering or prefix state DAGs:
    - Canonical & weighted J_k (any base B > k, power-of-2 OR arbitrary integer!)
    - Infeasible Hall-violator relatives J_k_hall (with verified `IdealProofTrace`!)
    - Shifted-ternary F_k (affine shift + base-3 unpacking -> immediate LP-infeasible!)
    - Single-row base-8 packed grid 3-XOR 3-SAT H_r^{1-row} (unpack -> local GF(2)!)
    - Base-B packed odd-component non-bipartite matching (unpack -> Mod-2!)
    """
    n = instance.n
    m = instance.m
    A = tuple(tuple(int(v) for v in row) for row in instance.A)
    b = tuple(int(v) for v in instance.b)

    eq_rows = extract_equality_system(A, b)
    if not eq_rows:
        return None

    # 1. Try power-of-2 carry-free unpacking on each extracted equality row!
    unpacked_eqs: list[tuple[tuple[int, ...], int]] = []
    pow2_plans: list[Pow2BlockPlan] = []
    unpacked_row_indices: set[int] = set()

    for er in eq_rows:
        plan = (
            detect_pow2_radix_blocks(A, b, n, er.pos_row, er.neg_row)
            if (er.pos_mult == 1 and er.neg_mult == 1) else None
        )
        is_neg = tuple(v < 0 for v in er.coeffs)
        w = tuple(abs(v) for v in er.coeffs)
        t_sh = er.rhs + sum(-v for v in er.coeffs if v < 0)
        gen = detect_general_radix_unpack(w, t_sh) if (0 <= t_sh <= sum(w)) else None

        p2_count = sum(1 for bw, bt in zip(plan.block_weights, plan.block_rhs) if any(bw) or bt != 0) if plan else 0
        gen_count = sum(1 for bw, bt in gen[1] if any(bw) or bt != 0) if gen else 0

        if p2_count >= 2 and p2_count >= gen_count:
            assert plan is not None
            pow2_plans.append(plan)
            unpacked_row_indices.add(er.pos_row)
            unpacked_row_indices.add(er.neg_row)
            for d in range(len(plan.shifts)):
                sc, sr = unpacked_signed_row(plan.block_weights[d], plan.block_rhs[d], plan.is_neg)
                unpacked_eqs.append((sc, sr))
            continue
        if gen_count >= 2:
            assert gen is not None
            _, raw_eqs = gen
            unpacked_row_indices.add(er.pos_row)
            unpacked_row_indices.add(er.neg_row)
            for bw, bt in raw_eqs:
                sc, sr = unpacked_signed_row(bw, bt, is_neg)
                unpacked_eqs.append((sc, sr))
            continue
        unpacked_eqs.append((er.coeffs, er.rhs))

    if not unpacked_row_indices:
        return None

    # Assemble the full unpacked BIP (A_unp, b_unp) combining unpacked equalities + remaining inequalities
    rem_ineq_rows = [r for r in range(m) if r not in unpacked_row_indices]
    A_unp_list: list[tuple[int, ...]] = []
    b_unp_list: list[int] = []
    for sc, sr in unpacked_eqs:
        A_unp_list.append(sc)
        b_unp_list.append(sr)
        A_unp_list.append(tuple(-v for v in sc))
        b_unp_list.append(-sr)
    for r in rem_ineq_rows:
        A_unp_list.append(A[r])
        b_unp_list.append(b[r])
    A_unp = tuple(A_unp_list)
    b_unp = tuple(b_unp_list)

    # 2. If there are no extra inequalities, try exact O(k^3) Bipartite Assignment Primal-Dual!
    if not rem_ineq_rows:
        bip_res = detect_and_solve_bipartite_assignment(unpacked_eqs, instance.c, n)
        if bip_res is not None:
            if bip_res.status == "optimal" and bip_res.x is not None:
                assert verify_feasible(instance, bip_res.x), "unpacked bipartite witness failed original check!"
                opt_cert = None
                # Optionally certify global optimality via IdealProofTrace on T * [c^T x <= C* - 1]
                if (
                    build_ideal_proof
                    and len(pow2_plans) == 1
                    and n <= max_trace_n
                    and len(pow2_plans[0].shifts) <= max_trace_blocks
                    and all(Fraction(v).denominator == 1 for v in instance.c)
                    and any(v != 0 for v in instance.c)
                ):
                    plan0 = pow2_plans[0]
                    c_int = tuple(int(v) for v in instance.c)
                    c_star = sum(c_int[i] * bip_res.x[i] for i in range(n))
                    A_opt = A + (c_int,)
                    b_opt = b + (c_star - 1,)
                    lam_p, lam_n, lam_cut = hungarian_duals_to_optimality_farkas(
                        len(plan0.shifts), bip_res,
                    )
                    opt_cert = compile_pow2_unpack_farkas_certificate(
                        A_opt, b_opt, n, plan0, lam_p, lam_n, extra_row_lam={m: lam_cut},
                    )
                return {
                    "status": "optimal",
                    "x": bip_res.x,
                    "objective": instance.objective_at(bip_res.x),
                    "method": "unpack_bipartite_hungarian",
                    "num_unpacked_eqs": len(unpacked_eqs),
                    "dual_u": bip_res.dual_u,
                    "dual_v": bip_res.dual_v,
                    "optimality_certificate": opt_cert,
                }
            elif bip_res.status == "infeasible":
                assert bip_res.hall_left is not None and bip_res.hall_right is not None
                cert = None
                if (
                    build_ideal_proof
                    and len(pow2_plans) == 1
                    and n <= max_trace_n
                    and len(pow2_plans[0].shifts) <= max_trace_blocks
                ):
                    plan0 = pow2_plans[0]
                    lam_p, lam_n = hall_violator_to_farkas_multipliers(
                        len(plan0.shifts), bip_res.hall_left, bip_res.hall_right,
                    )
                    cert = compile_pow2_unpack_farkas_certificate(
                        A, b, n, plan0, lam_p, lam_n,
                    )
                return {
                    "status": "infeasible",
                    "method": "unpack_bipartite_hall",
                    "num_unpacked_eqs": len(unpacked_eqs),
                    "hall_left": bip_res.hall_left,
                    "hall_right": bip_res.hall_right,
                    "certificate": cert,
                    "trace_verified": bool(cert and cert.get("trace_verified")),
                }

    # 3. General Exact LP Relaxation on the unpacked system (covers arbitrary TU, flows, unpacked F_k!)
    if n <= 64 and len(A_unp) <= 160:
        unp_inst = IPInstance(c=instance.c, A=A_unp, b=b_unp, n=n)
        try:
            lp_res = ExactSimplexSolver().solve_lp(unp_inst.lp_relaxation())
        except ValueError:
            lp_res = None
        if lp_res is not None and lp_res.status == "optimal" and lp_res.x is not None:
            if all(v in (0, 1) for v in lp_res.x):
                x_tup = tuple(int(v) for v in lp_res.x)
                if verify_feasible(instance, x_tup):
                    return {
                        "status": "optimal",
                        "x": x_tup,
                        "objective": instance.objective_at(x_tup),
                        "method": "unpack_lp_integral",
                        "num_unpacked_eqs": len(unpacked_eqs),
                    }
        if lp_res is not None and lp_res.status == "infeasible":
            lam = find_exact_farkas_multipliers(A_unp, b_unp, n)
            if lam is not None:
                cert = None
                if (
                    build_ideal_proof
                    and len(pow2_plans) == 1
                    and len(unpacked_eqs) == len(pow2_plans[0].shifts)
                    and n <= max_trace_n
                    and len(pow2_plans[0].shifts) <= max_trace_blocks
                ):
                    plan0 = pow2_plans[0]
                    D0 = len(plan0.shifts)
                    lam_p = tuple(lam[2 * d] for d in range(D0))
                    lam_n = tuple(lam[2 * d + 1] for d in range(D0))
                    extra_l = {rem_ineq_rows[k]: lam[2 * D0 + k] for k in range(len(rem_ineq_rows)) if lam[2 * D0 + k] > 0}
                    cert = compile_pow2_unpack_farkas_certificate(
                        A, b, n, plan0, lam_p, lam_n, extra_row_lam=extra_l,
                    )
                return {
                    "status": "infeasible",
                    "method": "unpack_lp_farkas",
                    "num_unpacked_eqs": len(unpacked_eqs),
                    "certificate": cert,
                    "trace_verified": bool(cert and cert.get("trace_verified")),
                }

    # 4. Global Mod-q / SNF contradiction on the unpacked system (covers odd-component matching!)
    mc = find_mod_q_equality_contradiction(A_unp, b_unp)
    if mc is not None:
        col_le = [sum(mc.lam_le[j] * A_unp[j][i] for j in range(len(A_unp))) for i in range(n)]
        col_ge = [sum(mc.lam_ge[j] * A_unp[j][i] for j in range(len(A_unp))) for i in range(n)]
        rhs_le = sum(mc.lam_le[j] * b_unp[j] for j in range(len(A_unp)))
        rhs_ge = sum(mc.lam_ge[j] * b_unp[j] for j in range(len(A_unp)))
        if (
            all(v >= 0 for v in mc.lam_le)
            and all(v >= 0 for v in mc.lam_ge)
            and col_le == [mc.q * wi for wi in mc.w]
            and col_ge == [-mc.q * wi for wi in mc.w]
            and rhs_le == mc.q * mc.q_star + mc.rem
            and rhs_ge == -(mc.q * mc.q_star + mc.rem)
            and (mc.q == 0 or 1 <= mc.rem < mc.q)
        ):
            return {
                "status": "infeasible",
                "method": f"unpack_mod_{mc.q}",
                "num_unpacked_eqs": len(unpacked_eqs),
                "trace_verified": False,
            }

    # 5. Global Local Symbolic GF(2) Extraction on the unpacked system (covers base-8 packed H_r!)
    gf2_res = compile_gf2_symbolic_extraction_certificate(
        A_unp, b_unp, n, max_block_vars=5, build_ideal_proof=False,
    )
    if gf2_res is not None and gf2_res["status"] == "infeasible":
        return {
            "status": "infeasible",
            "method": "unpack_gf2_symbolic",
            "num_unpacked_eqs": len(unpacked_eqs),
            "used_equations": gf2_res["used_equations"],
            "trace_verified": False,
        }

    return None


# ---------------------------------------------------------------------------
# 6. Explicit Stage-5 Test & Next-Barrier Separating Families
# ---------------------------------------------------------------------------

def make_permutation_Jk(
    k: int,
    base: int | None = None,
    costs: tuple[int, ...] | None = None,
    missing_edges: set[tuple[int, int]] | None = None,
) -> tuple[IPInstance, int]:
    """Construct canonical/weighted/Hall-violator J_k permutation-matrix BIP.

    Default base is B = 2^{ceil(log2(k+1))}, matching `stage5-order-decomposition-limits.md`.
    Also accepts arbitrary non-power-of-2 integer bases B > k (e.g. B = k + 1).
    """
    if k < 2:
        raise ValueError("k must be >= 2")
    if base is None:
        base = 1 << (k.bit_length())
        if base <= k:
            base <<= 1
    if base <= k:
        raise ValueError("base must be > k for no-carry packing")
    blocked = missing_edges or set()
    cols = [(i, j) for i in range(k) for j in range(k) if (i, j) not in blocked]
    a = tuple(base ** i + base ** (k + j) for i, j in cols)
    t = sum(base ** u for u in range(2 * k))
    if costs is None:
        c = tuple(0 for _ in cols)
    else:
        assert len(costs) == len(cols)
        c = tuple(int(v) for v in costs)
    return IPInstance(c=c, A=(a, tuple(-v for v in a)), b=(t, -t), n=len(cols)), base


def make_Jk_hall_violator(k: int, base: int | None = None) -> tuple[IPInstance, int]:
    """Infeasible relative of J_k: rows {0, 1} connect only to column 0 (|N({0,1})|=1 < 2)."""
    missing = {(i, j) for i in (0, 1) for j in range(1, k)}
    return make_permutation_Jk(k, base=base, missing_edges=missing)


def make_tutte_barrier_matching_family(r: int = 1, packed: bool = False) -> IPInstance:
    """Next concrete separating family IN P beyond Stage 5 TU/Birkhoff unpacking:
    Non-bipartite Tutte-barrier perfect-matching family T_r (r >= 1).

    Graph G_r:
    - r hub vertices h_0, ..., h_{r-1}
    - (r + 2) disjoint triangles K_3: T_t = {a_t, b_t, c_t} for t = 0..r+1
    - Every hub h_s connects to apex a_t of every triangle T_t (complete bipartite
      K_{r, r+2} between hubs and triangle apices).
    - Total vertices |V| = r + 3(r + 2) = 4r + 6 (ALWAYS EVEN!).
    - Total edges |E| = r(r + 2) + 3(r + 2) = (r + 3)(r + 2).

    Proved properties (Theorem 4 of Stage 5 synthesis):
    1. In P (Edmonds' blossom algorithm 1965).
    2. Infeasible: removing the r hubs leaves r + 2 > r odd components (triangles).
    3. LP-feasible even AFTER full unpacking: set x(h_s, a_t) = 1/(r+2) (sum at each
       hub = 1; sum entering each a_t = r/(r+2)), x(a_t, b_t) = x(a_t, c_t) = 1/(r+2),
       and x(b_t, c_t) = (r+1)/(r+2) -> EVERY vertex has exact fractional degree 1!
    4. Mod-q / SNF blind even AFTER full unpacking: |V| = 4r + 6 is EVEN and G_r is
       connected non-bipartite, with an explicit integer Z-solution to A x = 1!
    5. GF(2) local extraction blind (degree-1 constraints over degree >= 3 vertices
       imply no F_2 affine equations).
    """
    if r < 1:
        raise ValueError("r must be >= 1")
    num_tri = r + 2
    # Vertices: 0..r-1 are hubs; for t in 0..num_tri-1, triangle vertices are
    # a_t = r + 3*t, b_t = r + 3*t + 1, c_t = r + 3*t + 2
    num_v = r + 3 * num_tri
    edges: list[tuple[int, int]] = []
    for s in range(r):
        for t in range(num_tri):
            edges.append((s, r + 3 * t))
    for t in range(num_tri):
        a_t, b_t, c_t = r + 3 * t, r + 3 * t + 1, r + 3 * t + 2
        edges.append((a_t, b_t))
        edges.append((a_t, c_t))
        edges.append((b_t, c_t))
    n = len(edges)
    if packed:
        max_deg = max(num_tri, r + 2)
        B = 1 << max_deg.bit_length()
        if B <= max_deg:
            B <<= 1
        a = tuple(B ** u + B ** v for u, v in edges)
        t_rhs = sum(B ** u for u in range(num_v))
        return IPInstance(c=tuple(0 for _ in range(n)), A=(a, tuple(-v for v in a)), b=(t_rhs, -t_rhs), n=n)
    rows: list[tuple[int, ...]] = []
    rhs: list[int] = []
    for v_idx in range(num_v):
        row = tuple(1 if (u == v_idx or w == v_idx) else 0 for u, w in edges)
        rows.append(row)
        rhs.append(1)
        rows.append(tuple(-val for val in row))
        rhs.append(-1)
    return IPInstance(c=tuple(0 for _ in range(n)), A=tuple(rows), b=tuple(rhs), n=n)
