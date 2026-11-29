"""Stage 4 mathematical synthesis: Certified Compositional Elimination-DAGs (CCED),
Certified Split-and-Reduce, and Local GF(2) Symbolic Extraction compiled into
deterministic F_2 Boolean-ideal proof traces (`IdealProofTrace`).

Candidate-side research code. The trusted evaluator, verifier, and reference
solver never import this module.

Unifies three consolidated research pillars:
1. Symbolic elimination & Tseitin projection (`cone_gated_eliminate_one`,
   `project_f2_to_input_multipliers`, local GF(2) affine extraction from
   small-support nonlinear/clause BIP blocks, and certified Split-and-Reduce).
2. Compositional state DAGs (`CCEDEngine`): XOR-merged shared state wires,
   monotonic inequality SAT-clamping, exact opposing-row overlap window pruning,
   completeness-radius absorption ordering, and modular/gcd carry pruning.
3. Deterministic zero-PIT, zero-denominator Boolean-ideal proof traces
   (`IdealProofTrace` over F_2) with balanced binary XOR segment-tree
   Partition-of-Unity propagation (O(|E| log(|V|+2)) lines, <= 4 atoms/rewrite).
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
    _build_bip_rows_with_gates,
    _compile_complement_bridge,
    _lit_prod_and_step,
    _prove_row_fails_under_bag,
    copy_f2_nodes,
    extract_equality_system,
)
from .model import IPInstance
from .verifier import verify_feasible


# ---------------------------------------------------------------------------
# Helpers: Exact normalized nonnegative BIP rows & block-order selection
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class NormalizedRow:
    """Shifted nonnegative inequality: sum_i weights[i] * lit_i <= rhs_shifted."""
    row_idx: int
    weights: tuple[int, ...]
    is_neg: tuple[bool, ...]
    rhs: int
    total_weight: int


def normalize_bip_rows(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
) -> list[NormalizedRow]:
    rows: list[NormalizedRow] = []
    for r, row in enumerate(A):
        weights = tuple(abs(int(v)) for v in row)
        is_neg = tuple(int(v) < 0 for v in row)
        rhs = int(b[r]) + sum(-int(v) for v in row if int(v) < 0)
        rows.append(NormalizedRow(
            row_idx=r,
            weights=weights,
            is_neg=is_neg,
            rhs=rhs,
            total_weight=sum(weights),
        ))
    return rows


def detect_single_equality_subset_sum(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
) -> tuple[tuple[int, ...], int] | None:
    """Return (a, t) if (A, b) is a two-row equality a^T x = t."""
    if len(A) != 2:
        return None
    a0 = tuple(int(v) for v in A[0])
    a1 = tuple(int(v) for v in A[1])
    b0, b1 = int(b[0]), int(b[1])
    if tuple(-v for v in a0) == a1 and -b0 == b1:
        return a0, b0
    return None


def completeness_radius_split(
    weights: tuple[int, ...],
) -> tuple[list[int], list[int], int]:
    """Split positive weights into absorbed complete prefix B (sum(B)=[0,R]) and C.

    Returns (B_indices, C_indices, R) where B is sorted ascending and C is sorted
    descending so that top-down CCED processes C first and stops at layer |C|
    on every infeasible instance (Theorem 1 / Completeness-Radius corollary).
    """
    nonzero = [i for i, w in enumerate(weights) if w > 0]
    if not nonzero:
        return [], [], 0
    g = 0
    for i in nonzero:
        g = gcd(g, weights[i])
    if g <= 0:
        g = 1
    scaled = [(weights[i] // g, i) for i in nonzero]
    scaled.sort()
    B_idx: list[int] = []
    C_idx: list[int] = []
    R_scaled = 0
    stalled = False
    for val, idx in scaled:
        if not stalled and val <= R_scaled + 1:
            B_idx.append(idx)
            R_scaled += val
        else:
            stalled = True
            C_idx.append(idx)
    C_idx.sort(key=lambda i: weights[i], reverse=True)
    return B_idx, C_idx, R_scaled * g


def select_cced_variable_order(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
) -> tuple[list[int], int]:
    """Select variable order and optional absorbed suffix length for CCED.

    - For 1-row equality Subset Sum: put stalled C descending, then absorbed B
      descending (unifying top-down overlap pruning + completeness-radius
      absorption in one ordering).
    - For general multi-row BIP: order variables to finish small-support rows
      early while placing heaviest weights first (maximizing SAT-clamping and
      row-dropping).
    """
    ss = detect_single_equality_subset_sum(A, b, n)
    if ss is not None:
        a, t = ss
        pos_weights = tuple(abs(v) for v in a)
        B_idx, C_idx, _ = completeness_radius_split(pos_weights)
        zeros = [i for i in range(n) if pos_weights[i] == 0]
        # Only mark B as greedy-decodable suffix if gcd of weights is 1 and all >= 0
        g = 0
        for w in pos_weights:
            g = gcd(g, w)
        B_desc = list(reversed(B_idx))
        order = C_idx + B_desc + zeros
        absorbed_suffix = len(B_desc) if (g == 1 and len(zeros) == 0 and len(B_desc) > 0) else 0
        return order, absorbed_suffix

    # Multi-row ordering: greedy min-active-row-frontier (ties by max total weight)
    row_supp = [set(i for i, v in enumerate(row) if v != 0) for row in A]
    col_weight = [sum(abs(int(row[i])) for row in A) for i in range(n)]
    remaining = set(range(n))
    active_rows: set[int] = set()
    order: list[int] = []
    while remaining:
        best_v = -1
        best_score = None
        for v in sorted(remaining):
            touch = [r for r, s in enumerate(row_supp) if v in s]
            new_open = sum(1 for r in touch if r not in active_rows)
            finished = sum(
                1 for r in touch
                if len(row_supp[r] & remaining) == 1
            )
            score = (new_open - finished, new_open, -col_weight[v], v)
            if best_score is None or score < best_score:
                best_score = score
                best_v = v
        order.append(best_v)
        remaining.remove(best_v)
        for r, s in enumerate(row_supp):
            if best_v in s:
                active_rows.add(r)
        active_rows = {r for r in active_rows if row_supp[r] & remaining}
    return order, 0


# ---------------------------------------------------------------------------
# Component 1: CCED State-DAG Engine (Exact Multi-Row + Overlap + SAT-Clamp)
# ---------------------------------------------------------------------------

@dataclass
class CCEDLayer:
    var_idx: int
    # states: list of state tuples (int or None for SAT-clamped row)
    states: list[tuple[int | None, ...]]
    # live_edges: list of (src_state_idx, bit_val, dst_state_idx)
    live_edges: list[tuple[int, int, int]]
    # pruned_edges: list of (src_state_idx, bit_val, reason_kind, reason_data)
    # reason_kind == "row_overflow": reason_data = (row_idx, overflow_val)
    # reason_kind == "pow2_mod": reason_data = (eq_pos_row, eq_neg_row, bit_pos)
    pruned_edges: list[tuple[int, int, str, tuple]]


@dataclass
class CCEDRunResult:
    status: str  # "optimal", "infeasible", "budget_exceeded"
    order: list[int]
    layers: list[CCEDLayer]
    total_states: int
    total_edges: int
    x: tuple[int, ...] | None = None
    objective: Fraction | None = None
    note: str = ""


def build_cced_dag(
    instance: IPInstance,
    order: list[int] | None = None,
    max_states: int = 20_000,
    enable_pow2_carry_prune: bool = True,
) -> CCEDRunResult:
    """Build exact pruned CCED state DAG with SAT-clamping & overlap pruning.

    For every normalized row r (sum_i w_{r,i} lit_{r,i} <= rhs_r):
    - If partial sum s_r > rhs_r: PRUNED ("row_overflow").
      On opposing rows (w^T x <= t and -w^T x <= -t), this AUTOMATICALLY
      enforces BOTH s <= t AND s + M_{>j} >= t (exact overlap window!).
    - If s_r + M_{r,>j} <= rhs_r: row r is permanently satisfied for all
      future choices and clamped to `None` (SAT-clamping).
    - For equality rows where all remaining weights are divisible by 2^k,
      a mismatch in the lowest k bits is pruned ("pow2_mod").
    """
    n = instance.n
    m = instance.m
    A = tuple(tuple(int(v) for v in row) for row in instance.A)
    b = tuple(int(v) for v in instance.b)
    c = tuple(instance.c)

    if n == 0:
        for r in range(m):
            if b[r] < 0:
                return CCEDRunResult("infeasible", [], [], 0, 0, note="0-var infeasible row")
        return CCEDRunResult("optimal", [], [], 1, 0, x=(), objective=Fraction(0))

    norm_rows = normalize_bip_rows(A, b, n)
    for nr in norm_rows:
        if nr.rhs < 0:
            return CCEDRunResult(
                "infeasible", list(range(n)), [], 0, 0,
                note=f"row {nr.row_idx} shifted rhs {nr.rhs} < 0",
            )

    if order is None:
        order, _ = select_cced_variable_order(A, b, n)
    assert len(order) == n and set(order) == set(range(n))

    # Precompute remaining maximum weight M_{r, >j} after layer j (0-indexed)
    rem_max: list[list[int]] = [[0] * m for _ in range(n + 1)]
    for j in range(n - 1, -1, -1):
        v = order[j]
        for r in range(m):
            rem_max[j][r] = rem_max[j + 1][r] + norm_rows[r].weights[v]

    # Identify opposing equality row pairs for pow2 carry pruning
    eq_pairs: list[tuple[int, int]] = []
    if enable_pow2_carry_prune:
        for r1 in range(m):
            for r2 in range(r1 + 1, m):
                if (
                    all(A[r1][i] == -A[r2][i] for i in range(n))
                    and b[r1] == -b[r2]
                ):
                    eq_pairs.append((r1, r2))

    # Precompute trailing-zero bit count of remaining weights for each equality pair
    rem_tz: list[dict[int, int]] = [{} for _ in range(n + 1)]
    for r1, _ in eq_pairs:
        or_acc = 0
        rem_tz[n][r1] = -1  # all remaining weights are 0
        for j in range(n - 1, -1, -1):
            w_v = norm_rows[r1].weights[order[j]]
            or_acc |= w_v
            if or_acc == 0:
                rem_tz[j][r1] = -1
            else:
                rem_tz[j][r1] = (or_acc & -or_acc).bit_length() - 1

    # Initial state at layer 0 (before any variable)
    init_state_list: list[int | None] = []
    for r in range(m):
        if rem_max[0][r] <= norm_rows[r].rhs:
            init_state_list.append(None)  # already SAT
        else:
            init_state_list.append(0)
    init_state = tuple(init_state_list)

    cur_states: list[tuple[int | None, ...]] = [init_state]
    # DP table for optimal witness: cost[state_idx] = (min_cost, prev_state_idx, bit_val)
    dp_cost: list[list[tuple[Fraction, int, int]]] = [[(Fraction(0), -1, 0)]]
    layers: list[CCEDLayer] = []
    total_states = 1
    total_edges = 0

    for step in range(n):
        v = order[step]
        next_rem = rem_max[step + 1]
        state_to_id: dict[tuple[int | None, ...], int] = {}
        next_states: list[tuple[int | None, ...]] = []
        next_dp: list[tuple[Fraction, int, int]] = []
        live_edges: list[tuple[int, int, int]] = []
        pruned_edges: list[tuple[int, int, str, tuple]] = []

        for src_idx, st in enumerate(cur_states):
            src_cost = dp_cost[step][src_idx][0]
            for bit in (0, 1):
                new_st_list: list[int | None] = []
                pruned_reason: tuple[str, tuple] | None = None

                for r in range(m):
                    cur_val = st[r]
                    if cur_val is None:
                        new_st_list.append(None)
                        continue
                    nr = norm_rows[r]
                    lit_val = (1 - bit) if nr.is_neg[v] else bit
                    nxt_val = cur_val + (nr.weights[v] if lit_val else 0)
                    if nxt_val > nr.rhs:
                        pruned_reason = ("row_overflow", (r, nxt_val))
                        break
                    if nxt_val + next_rem[r] <= nr.rhs:
                        new_st_list.append(None)
                    else:
                        new_st_list.append(nxt_val)

                if pruned_reason is None and eq_pairs:
                    for r1, r2 in eq_pairs:
                        v1 = new_st_list[r1]
                        if v1 is None:
                            continue
                        tz = rem_tz[step + 1][r1]
                        rhs1 = norm_rows[r1].rhs
                        if tz == -1:
                            if v1 != rhs1:
                                diff = v1 ^ rhs1
                                bpos = (diff & -diff).bit_length() - 1
                                pruned_reason = ("pow2_mod", (r1, r2, bpos))
                                break
                        elif tz > 0:
                            mask = (1 << tz) - 1
                            if (v1 & mask) != (rhs1 & mask):
                                diff = (v1 ^ rhs1) & mask
                                bpos = (diff & -diff).bit_length() - 1
                                pruned_reason = ("pow2_mod", (r1, r2, bpos))
                                break

                if pruned_reason is not None:
                    pruned_edges.append((src_idx, bit, pruned_reason[0], pruned_reason[1]))
                    continue

                nxt_st = tuple(new_st_list)
                dst_idx = state_to_id.get(nxt_st)
                cand_cost = src_cost + (c[v] if bit else Fraction(0))
                if dst_idx is None:
                    dst_idx = len(next_states)
                    state_to_id[nxt_st] = dst_idx
                    next_states.append(nxt_st)
                    next_dp.append((cand_cost, src_idx, bit))
                else:
                    if cand_cost < next_dp[dst_idx][0]:
                        next_dp[dst_idx] = (cand_cost, src_idx, bit)
                live_edges.append((src_idx, bit, dst_idx))

        total_states += len(next_states)
        total_edges += len(live_edges) + len(pruned_edges)
        layers.append(CCEDLayer(
            var_idx=v,
            states=next_states,
            live_edges=live_edges,
            pruned_edges=pruned_edges,
        ))
        dp_cost.append(next_dp)
        cur_states = next_states

        if not cur_states:
            return CCEDRunResult(
                status="infeasible",
                order=order,
                layers=layers,
                total_states=total_states,
                total_edges=total_edges,
                note=f"CCED emptied at layer {step + 1}/{n} (states={total_states})",
            )
        if total_states > max_states:
            return CCEDRunResult(
                status="budget_exceeded",
                order=order,
                layers=layers,
                total_states=total_states,
                total_edges=total_edges,
                note=f"CCED state budget {max_states} exceeded at layer {step + 1}",
            )

    # All variables processed with >= 1 surviving terminal state -> reconstruct optimum
    best_idx = min(range(len(cur_states)), key=lambda idx: dp_cost[n][idx][0])
    x_list = [0] * n
    cur_idx = best_idx
    for step in range(n - 1, -1, -1):
        _, prev_idx, bit = dp_cost[step + 1][cur_idx]
        x_list[order[step]] = bit
        cur_idx = prev_idx
    x_tup = tuple(x_list)
    assert verify_feasible(instance, x_tup), "internal error: CCED witness infeasible"
    return CCEDRunResult(
        status="optimal",
        order=order,
        layers=layers,
        total_states=total_states,
        total_edges=total_edges,
        x=x_tup,
        objective=instance.objective_at(x_tup),
        note=f"CCED exact DP optimal (states={total_states})",
    )


# ---------------------------------------------------------------------------
# Certified Segment-Tree XOR Accumulator for O(|E| log(|V|+2)) PoU Propagation
# ---------------------------------------------------------------------------

class _XorSegmentTree:
    """Balanced binary XOR tree in F2Circuit with certified update traces.

    Maintains `num_leaves` leaf wires and internal XOR gate wires so that
    updating leaf `idx` by XORing wire `delta` updates only O(log num_leaves)
    ancestors and emits a deterministic `IdealProofTrace` line proving
    `root_new + root_old + delta in I_ext` using <= 4 atoms per rewrite.
    """

    def __init__(self, circuit: F2Circuit, trace: IdealProofTrace, num_leaves: int) -> None:
        self.circuit = circuit
        self.trace = trace
        self.num_leaves = max(1, num_leaves)
        size = 1
        while size < self.num_leaves:
            size <<= 1
        self.size = size
        self.tree: list[int] = [circuit.zero] * (2 * size)

    def _xor_gate(self, a: int, b: int) -> tuple[int, int]:
        """Return (wire, line proving wire + a + b in I_ext)."""
        c = self.circuit
        if a == c.zero:
            return b, self.trace.zero_line()
        if b == c.zero:
            return a, self.trace.zero_line()
        wire, _ = c.new_gate_var("xor", (a, b), (c.semantic_of(a), c.semantic_of(b)))
        gid = c.gate_var_index[c.nodes[wire][1]]
        return wire, self.trace.axiom_gate(gid)

    @property
    def root(self) -> int:
        return self.tree[1]

    def leaf(self, idx: int) -> int:
        return self.tree[self.size + idx]

    def xor_into_leaf_certified(self, idx: int, delta: int) -> tuple[int, int, int, int]:
        """XOR `delta` into leaf `idx` with fully verified parent-link tracking.

        Returns:
          (old_leaf, new_leaf, leaf_eq_line, root_eq_line)
        where:
          leaf_eq_line proves: new_leaf + old_leaf + delta in I_ext
          root_eq_line proves: root_new + root_old + delta in I_ext
        """
        c = self.circuit
        t = self.trace
        pos = self.size + idx
        old_child = self.tree[pos]
        new_child, leaf_line = self._xor_gate(old_child, delta)
        self.tree[pos] = new_child
        leaf_target = c.add(c.add(new_child, old_child), delta)
        leaf_line = t.rewrite(leaf_line, leaf_target, opaque_atoms=(new_child, old_child, delta))

        cur_line = leaf_line
        cur_old = old_child
        cur_new = new_child
        child_pos = pos
        parent_pos = pos >> 1

        while parent_pos >= 1:
            sib_pos = child_pos ^ 1
            sib = self.tree[sib_pos]
            old_parent = self.tree[parent_pos]
            # Line proving old_parent + cur_old + sib in I_ext
            old_p_wire, old_p_line = self._xor_gate(cur_old, sib)
            assert old_p_wire == old_parent, "segment tree parent mismatch"
            new_parent, new_p_line = self._xor_gate(cur_new, sib)
            self.tree[parent_pos] = new_parent
            # Combine: (new_parent + cur_new + sib) + (old_parent + cur_old + sib)
            #          + (cur_new + cur_old + delta) = new_parent + old_parent + delta
            step1 = t.add_lines(new_p_line, old_p_line)
            step2 = t.add_lines(step1, cur_line)
            p_target = c.add(c.add(new_parent, old_parent), delta)
            cur_line = t.rewrite(
                step2, p_target,
                opaque_atoms=(new_parent, old_parent, cur_new, cur_old, sib, delta),
            )
            cur_old = old_parent
            cur_new = new_parent
            child_pos = parent_pos
            parent_pos >>= 1

        return old_child, new_child, leaf_line, cur_line


# ---------------------------------------------------------------------------
# Certified Ripple-Carry Gate Evaluation Under a Guard Wire
# ---------------------------------------------------------------------------

def _prove_add_eval_under_guard(
    circuit: F2Circuit,
    trace: IdealProofTrace,
    guard: int,
    a_bits: tuple[int, ...],
    a_val: int,
    a_eq_lines: list[int],
    b_bits: tuple[int, ...],
    b_val: int,
    b_eq_lines: list[int],
    add_rec,
) -> list[int]:
    """Prove `guard * (add_rec.sum_bits[k] + bit_k(a_val + b_val)) in I_ext`.

    Reuses the EXISTING ripple-carry adder gates in `add_rec` (ZERO new adder
    gates created!), taking O(W) trace lines with <= 5 atoms per rewrite.
    """
    c = circuit
    t = trace
    width = len(a_bits)
    zero_seed = t.zero_line()
    c_val = 0
    c_line = zero_seed  # guard * (carries[0] + 0) == 0 since carries[0] == zero
    out_lines: list[int] = []

    for k in range(width):
        ak_v = (a_val >> k) & 1
        bk_v = (b_val >> k) & 1
        sk_v = ak_v ^ bk_v ^ c_val
        cn_v = (ak_v & bk_v) | (c_val & (ak_v ^ bk_v))

        ak = a_bits[k]
        bk = b_bits[k]
        ck = add_rec.carries[k]
        sk = add_rec.sum_bits[k]
        cn = add_rec.carries[k + 1]

        # Sum equation: sk + ak + bk + ck in I_ext (from add_rec.sum_gids[k])
        sum_g = t.scale(guard, add_rec.sum_gids[k])
        raw_s = t.add_lines(sum_g, t.add_lines(a_eq_lines[k], t.add_lines(b_eq_lines[k], c_line)))
        s_target = c.mul(guard, c.add(sk, c.const(sk_v)))
        out_lines.append(t.rewrite(raw_s, s_target, opaque_atoms=(guard, sk, ak, bk, ck)))

        # Carry equation: cn + ak*bk + ak*ck + bk*ck in I_ext (from add_rec.carry_gids[k])
        # Use algebraic telescoping:
        # ak*bk + ak_v*bk_v = bk*(ak + ak_v) + ak_v*(bk + bk_v)
        # (ak + bk)*ck + (ak_v + bk_v)*c_val = ck*((ak + ak_v) + (bk + bk_v)) + (ak_v + bk_v)*(ck + c_val)
        c_g = t.scale(guard, add_rec.carry_gids[k])
        term_a = t.scale(c.add(bk, ck), a_eq_lines[k])
        term_b = t.scale(c.add(c.const(ak_v), ck), b_eq_lines[k])
        term_c = t.scale(c.const(ak_v ^ bk_v), c_line)
        raw_c = t.add_lines(c_g, t.add_lines(term_a, t.add_lines(term_b, term_c)))
        c_target = c.mul(guard, c.add(cn, c.const(cn_v)))
        c_line = t.rewrite(raw_c, c_target, opaque_atoms=(guard, cn, ak, bk, ck))
        c_val = cn_v

    return out_lines


# ---------------------------------------------------------------------------
# Component 1B: CCED -> Deterministic Verified `IdealProofTrace` Compiler
# ---------------------------------------------------------------------------

def compile_cced_ideal_certificate(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
    cced_res: CCEDRunResult,
) -> dict | None:
    """Compile an infeasible CCED DAG into a verified F_2 `IdealProofTrace`
    and projected input-only Boolean-ideal multipliers Q_0(x), ..., Q_{n-1}(x).

    Zero PIT, zero rational denominators, O((|V|+|E|)(mW + log(|V|+2)) + m n^2 W)
    trace lines.
    """
    if cced_res.status != "infeasible":
        return None
    m = len(A)
    norm_rows = normalize_bip_rows(A, b, n)
    order = cced_res.order

    # Handle trivially infeasible shifted row rhs < 0
    for nr in norm_rows:
        if nr.rhs < 0:
            circuit = F2Circuit(n)
            trace = IdealProofTrace(circuit)
            return {
                "circuit": circuit,
                "trace": trace,
                "trace_verified": True,
                "target_wire": circuit.zero,
                "target_sem": circuit.zero,
                "input_multipliers": [circuit.zero] * n,
                "total_gates": 0,
                "trace_lines": 0,
                "cced_states": cced_res.total_states,
                "cced_edges": cced_res.total_edges,
            }

    # Global bit width W: strictly larger than max_r (rhs_r + total_weight_r)
    max_val = 1
    per_row_k0: list[int] = []
    per_row_w: list[int] = []
    for nr in norm_rows:
        k0_r = max(1, nr.rhs, nr.total_weight).bit_length() + 1
        w_r = k0_r + n + 2
        per_row_k0.append(k0_r)
        per_row_w.append(w_r)
        max_val = max(max_val, nr.rhs + nr.total_weight + 1, (1 << (k0_r + 1)))

    # Ensure W exceeds max(per_row_w) and has headroom for gap + sum without overflow
    b_safe = max(max_val.bit_length() + 2, max(per_row_w, default=2))
    width = b_safe + 4

    circuit = F2Circuit(n)
    trace = IdealProofTrace(circuit)
    builder = BitSliceBuilder(circuit, trace, width)
    alg = CertifiedBitAlgebra(builder)
    zero_seed = alg.zero_seed

    # Step 1: Build canonical BIP predicate circuit T_wire identically to
    # `build_bip_predicate_circuit` and derive slack equations T_wire*(P_{r,n} + s_r == rhs_r)
    row_wires: list[int] = []
    row_slack_eq: list[list[int]] = []  # [r][k]: T_wire * (P_{r,n}[k] + s_r[k] == rhs_r[k])
    row_slack_vec: list[tuple[int, ...]] = []
    row_slack_btop: list[int] = []
    row_slack_high: list[dict[int, int]] = []
    # Partial-sum prefix chains in `order`: pref_vecs[r][step] = P_{r, step}
    pref_vecs: list[list[tuple[int, ...]]] = []
    pref_add_recs: list[list] = []  # pref_add_recs[r][step] = add_vecs(P_{r,step}, term_{r,step})
    # Term vectors in `order`: ord_tvecs[r][step] = w_{r, order[step]} * lit
    ord_tvecs: list[list[tuple[int, ...]]] = []
    # Suffix sums R_{r, >step} = sum_{t > step} ord_tvecs[r][t] and split equalities
    # suffix_vecs[r][step], suffix_btop[r][step], suffix_high[r][step], split_eq[r][step]
    suffix_vecs: list[list[tuple[int, ...]]] = []
    suffix_btop: list[list[int]] = []
    suffix_high: list[list[dict[int, int]]] = []
    split_eqs: list[list[list[int]]] = []

    row_build_cache = []
    for r, nr in enumerate(norm_rows):
        w_row = per_row_w[r]
        rb = BitSliceBuilder(circuit, trace, w_row)
        tvecs_small: list[tuple[int, ...]] = []
        tvecs_full_canon: list[tuple[int, ...]] = []
        for i in range(n):
            if nr.weights[i]:
                lit = builder.literal_bit(i, nr.is_neg[i])
                sv = rb.weighted_lit_vec(nr.weights[i], lit)
                tvecs_small.append(sv)
                tvecs_full_canon.append(alg.pad(sv))
        lhs_small = rb.build_chain(tvecs_small)
        comp_vec_small = rb.const_vec(((1 << w_row) - 1) - nr.rhs)
        diff_rec_small = rb.add_vecs(lhs_small, comp_vec_small)
        t_r, t_gid = builder._gate("not", diff_rec_small.carries[w_row])
        slack_bits_small = []
        slack_not_gids = []
        for dbit in diff_rec_small.sum_bits:
            sbit, sgid = builder._gate("not", dbit)
            slack_bits_small.append(sbit)
            slack_not_gids.append(sgid)
        row_wires.append(t_r)
        row_build_cache.append((
            per_row_k0[r], w_row, rb, tvecs_small, tvecs_full_canon,
            lhs_small, comp_vec_small, diff_rec_small,
            tuple(slack_bits_small), slack_not_gids, nr.rhs, t_gid,
        ))

    t_wire = row_wires[0]
    t_and_gids = []
    for w_r in row_wires[1:]:
        t_wire, agid = builder._gate("and", t_wire, w_r)
        t_and_gids.append(agid)

    t_implies_row = _prove_and_tree_implies_rows(circuit, trace, t_wire, row_wires, t_and_gids)

    # Derive slack equation + ordered prefix/suffix decompositions for each row
    # Note: we only need rows that are actually referenced in pruning (or all rows for simplicity)
    needed_rows: set[int] = set()
    for layer in cced_res.layers:
        for _, _, rkind, rdata in layer.pruned_edges:
            if rkind == "row_overflow":
                needed_rows.add(rdata[0])
            elif rkind == "pow2_mod":
                needed_rows.add(rdata[0])
                needed_rows.add(rdata[1])

    # Pre-allocate per-row arrays
    row_slack_eq = [[] for _ in range(m)]
    row_slack_vec = [builder.const_vec(0) for _ in range(m)]
    row_slack_btop = [0] * m
    row_slack_high = [{} for _ in range(m)]
    pref_vecs = [[] for _ in range(m)]
    pref_add_recs = [[] for _ in range(m)]
    ord_tvecs = [[] for _ in range(m)]
    suffix_vecs = [[] for _ in range(m)]
    suffix_btop = [[] for _ in range(m)]
    suffix_high = [[] for _ in range(m)]
    split_eqs = [[] for _ in range(m)]

    for r in sorted(needed_rows):
        nr = norm_rows[r]
        (k0_r, w_row, rb, tvecs_small, tvecs_full_canon,
         lhs_small, comp_vec_small, diff_rec_small,
         slack_small, slack_not_gids, bj, t_gid) = row_build_cache[r]

        # Prove t_wire * (lhs_chain_full + slack_full == rhs_r)
        e_not = trace.axiom_gate(t_gid)
        t_carry0 = trace.canonical_rewrite(
            trace.combine(t_wire, e_not, circuit.one, t_implies_row[r]),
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
                c_nxt = trace.combine(
                    circuit.one, c_nxt,
                    circuit.add(dk, slack_small[k]), c_ds_zero,
                )
            ds_is_ones.append(trace.canonical_rewrite(line_1))
            c_ds_zero = trace.canonical_rewrite(c_nxt)
        assert c_ds_zero is not None

        rec_ls_small = rb.add_vecs(lhs_small, slack_small)
        rec_e_rhs = rb.add_vecs(rec_ls_small.sum_bits, comp_vec_small)
        assoc_eq, assoc_ds_out = rb.prove_associativity(slack_small, lhs_small, comp_vec_small)
        erhs_is_ones = [
            trace.canonical_rewrite(
                trace.combine(t_wire, ae, t_wire, oline),
                opaque_atoms=(t_wire,),
            )
            for ae, oline in zip(assoc_eq, ds_is_ones)
        ]

        u_vec_small = rec_ls_small.sum_bits
        c_erhs_zero = trace.scale(circuit.zero, t_carry0)
        u_eq_bj_small: list[int] = []
        for k in range(w_row):
            args = (u_vec_small[k], comp_vec_small[k], rec_e_rhs.carries[k],
                    rec_e_rhs.sum_bits[k], rec_e_rhs.carries[k + 1], t_wire)
            prems = (rec_e_rhs.sum_gids[k], rec_e_rhs.carry_gids[k],
                     erhs_is_ones[k], c_erhs_zero)
            u_eq_bj_small.append(trace.canonical_rewrite(
                trace.local_lemma("comp_eq_bit", args, prems), opaque_atoms=(t_wire,),
            ))
            c_erhs_zero = trace.canonical_rewrite(
                trace.local_lemma("comp_eq_carry", args, prems), opaque_atoms=(t_wire,),
            )

        lhs_full = alg.pad(lhs_small)
        slack_full = alg.pad(slack_small)
        rec_ls_full = builder.add_vecs(lhs_full, slack_full)
        t_ls_carry0 = trace.canonical_rewrite(trace.add_lines(
            trace.scale(t_wire, assoc_ds_out),
            trace.add_lines(
                trace.scale(t_wire, c_ds_zero),
                trace.add_lines(t_carry0, c_erhs_zero),
            ),
        ), opaque_atoms=(t_wire,))
        u_eq_bj_full = list(u_eq_bj_small)
        c_pad = t_ls_carry0
        for k in range(w_row, width):
            u_eq_bj_full.append(trace.canonical_rewrite(
                trace.combine(t_wire, rec_ls_full.sum_gids[k], circuit.one, c_pad),
                opaque_atoms=(t_wire,),
            ))
            c_pad = trace.canonical_rewrite(
                trace.scale(t_wire, rec_ls_full.carry_gids[k]),
                opaque_atoms=(t_wire,),
            )

        eq_pad_chain = alg.prove_padded_chain_eq(rb, tvecs_small, k0_r)
        lhs_chain_canon = builder.build_chain(tvecs_full_canon)

        # Build ordered term vectors for all n steps (including zero vectors for 0-weight vars)
        nz_ord_tvecs: list[tuple[int, ...]] = []
        r_ord_tvecs: list[tuple[int, ...]] = []
        for v in order:
            if nr.weights[v]:
                lit = builder.literal_bit(v, nr.is_neg[v])
                tv = builder.weighted_lit_vec(nr.weights[v], lit)
                r_ord_tvecs.append(tv)
                nz_ord_tvecs.append(tv)
            else:
                r_ord_tvecs.append(builder.const_vec(0))
        ord_tvecs[r] = r_ord_tvecs

        # Build explicit step-by-step prefix chain P_{r, step} = P_{r, step-1} + ord_tvecs[r][step-1]
        r_pref = [builder.const_vec(0)]
        r_recs = []
        for step in range(n):
            rec_st = builder.add_vecs(r_pref[-1], r_ord_tvecs[step])
            r_recs.append(rec_st)
            r_pref.append(rec_st.sum_bits)
        pref_vecs[r] = r_pref
        pref_add_recs[r] = r_recs

        # Prove lhs_chain_canon == P_{r, n} (via reorder of nonzero terms + zero-term stripping)
        eq_reorder_nz = alg.prove_chain_reorder(tvecs_full_canon, nz_ord_tvecs)
        # Prove build_chain(nz_ord_tvecs) == P_{r, n} inductively across steps
        # Let acc_nz be build_chain of nonzero terms seen so far
        acc_nz_terms: list[tuple[int, ...]] = []
        eq_nz_to_pref = alg.zlist()
        for step in range(n):
            tv = r_ord_tvecs[step]
            prev_p = r_pref[step]
            next_p = r_pref[step + 1]
            if nr.weights[order[step]] == 0:
                # next_p = prev_p + 0 == prev_p
                eq_add0 = alg.zlist()
                # Check add_vecs(prev_p, zero_vec).sum_bits == prev_p via sum_gids
                # Actually in BitSliceBuilder, add_vecs(x, 0) has sum_gids proving sum == x!
                rec_z = r_recs[step]
                c_z = zero_seed
                eq_p_next = []
                for k in range(width):
                    # sum_bits[k] + prev_p[k] + 0 + carry[k]
                    s_ln = trace.canonical_rewrite(
                        trace.add_lines(rec_z.sum_gids[k], c_z),
                        opaque_atoms=(next_p[k], prev_p[k], rec_z.carries[k]),
                    )
                    eq_p_next.append(s_ln)
                    c_z = trace.canonical_rewrite(
                        trace.combine(circuit.one, rec_z.carry_gids[k], prev_p[k], c_z),
                        opaque_atoms=(rec_z.carries[k + 1], prev_p[k], rec_z.carries[k]),
                    )
                eq_nz_to_pref = builder.prove_bitvec_eq_trans(eq_nz_to_pref, eq_p_next)
            else:
                prev_nz = builder.build_chain(acc_nz_terms)
                acc_nz_terms.append(tv)
                cur_nz = builder.build_chain(acc_nz_terms)
                if len(acc_nz_terms) == 1:
                    # prev_nz == 0, cur_nz == tv, next_p == prev_p + tv, and eq_nz_to_pref proves 0 == prev_p
                    eq_step, _ = builder.prove_add_congruence_shared(
                        circuit.one, builder.const_vec(0), prev_p, tv, eq_nz_to_pref,
                    )
                    # Also add_vecs(zero_vec, tv).sum_bits == tv
                    rec_0t = builder.add_vecs(builder.const_vec(0), tv)
                    c_z = zero_seed
                    eq_0t = []
                    for k in range(width):
                        eq_0t.append(trace.canonical_rewrite(
                            trace.add_lines(rec_0t.sum_gids[k], c_z),
                            opaque_atoms=(rec_0t.sum_bits[k], tv[k], rec_0t.carries[k]),
                        ))
                        c_z = trace.canonical_rewrite(
                            trace.combine(circuit.one, rec_0t.carry_gids[k], tv[k], c_z),
                            opaque_atoms=(rec_0t.carries[k + 1], tv[k], rec_0t.carries[k]),
                        )
                    eq_nz_to_pref = builder.prove_bitvec_eq_trans(eq_0t, eq_step)
                else:
                    eq_step, _ = builder.prove_add_congruence_shared(
                        circuit.one, prev_nz, prev_p, tv, eq_nz_to_pref,
                    )
                    eq_nz_to_pref = eq_step

        # Combine: lhs_full == lhs_chain_canon == build_chain(nz_ord_tvecs) == P_{r, n}
        eq_lhs_to_pn = builder.prove_bitvec_eq_trans(
            eq_pad_chain,
            builder.prove_bitvec_eq_trans(eq_reorder_nz, eq_nz_to_pref),
        )
        eq_pn_s_cong, _ = builder.prove_add_congruence_shared(
            t_wire, r_pref[n], lhs_full, slack_full,
            [trace.canonical_rewrite(trace.scale(t_wire, ln), opaque_atoms=(t_wire,)) for ln in eq_lhs_to_pn],
        )
        row_slack_eq[r] = builder.prove_bitvec_eq_trans(eq_pn_s_cong, u_eq_bj_full)
        row_slack_vec[r] = slack_full
        row_slack_btop[r] = w_row
        row_slack_high[r] = {}

        # Precompute suffix sums R_{r, >step} for each step where row r is pruned
        r_suf_vecs = [builder.const_vec(0)] * (n + 1)
        r_suf_btop = [0] * (n + 1)
        r_suf_high = [{} for _ in range(n + 1)]
        r_split_eq = [[] for _ in range(n + 1)]

        # Build suffix items bottom-up so R_{r, >step} = sum_{t > step} ord_tvecs[r][t]
        for step in range(n, 0, -1):
            # Only compute split for steps that actually exist in cced_res.layers
            if step > len(cced_res.layers):
                continue
            rem_terms = [(r_ord_tvecs[t], nr.weights[order[t]].bit_length(), {})
                         for t in range(step, n) if nr.weights[order[t]] > 0]
            if not rem_terms:
                r_suf_vecs[step] = builder.const_vec(0)
                r_suf_btop[step] = 0
                r_suf_high[step] = {}
            else:
                sv, sb, sh, _ = builder.prove_chain_high_bits_zero(rem_terms, zero_seed)
                r_suf_vecs[step] = sv
                r_suf_btop[step] = sb
                r_suf_high[step] = sh
            # Prove P_{r, n} == P_{r, step} + R_{r, >step}
            # By associativity along steps step..n-1:
            cur_rem_list = [r_ord_tvecs[t] for t in range(step, n) if nr.weights[order[t]] > 0]
            if not cur_rem_list:
                # P_{r, n} == P_{r, step} (all remaining terms are zero)
                # Build step-by-step from P_{r, step} to P_{r, n}
                eq_p = alg.zlist()
                for t in range(step, n):
                    rec_z = r_recs[t]
                    c_z = zero_seed
                    eq_st = []
                    for k in range(width):
                        eq_st.append(trace.canonical_rewrite(
                            trace.add_lines(rec_z.sum_gids[k], c_z),
                            opaque_atoms=(r_pref[t + 1][k], r_pref[t][k], rec_z.carries[k]),
                        ))
                        c_z = trace.canonical_rewrite(
                            trace.combine(circuit.one, rec_z.carry_gids[k], r_pref[t][k], c_z),
                            opaque_atoms=(rec_z.carries[k + 1], r_pref[t][k], rec_z.carries[k]),
                        )
                    eq_p = builder.prove_bitvec_eq_trans(eq_p, eq_st)
                # Also P_{r, step} + 0 == P_{r, step}
                rec_p0 = builder.add_vecs(r_pref[step], builder.const_vec(0))
                c_z = zero_seed
                eq_p0 = []
                for k in range(width):
                    eq_p0.append(trace.canonical_rewrite(
                        trace.add_lines(rec_p0.sum_gids[k], c_z),
                        opaque_atoms=(rec_p0.sum_bits[k], r_pref[step][k], rec_p0.carries[k]),
                    ))
                    c_z = trace.canonical_rewrite(
                        trace.combine(circuit.one, rec_p0.carry_gids[k], r_pref[step][k], c_z),
                        opaque_atoms=(rec_p0.carries[k + 1], r_pref[step][k], rec_p0.carries[k]),
                    )
                r_split_eq[step] = builder.prove_bitvec_eq_trans(eq_p, eq_p0)
            else:
                # Use prove_chain_split on [P_{r, step}] + cur_rem_list vs P_{r, n}
                # First prove build_chain([P_{r, step}] + cur_rem_list) == P_{r, n}
                eq_acc = alg.zlist()
                acc_list = [r_pref[step]]
                for t in range(step, n):
                    tv = r_ord_tvecs[t]
                    if nr.weights[order[t]] == 0:
                        rec_z = r_recs[t]
                        c_z = zero_seed
                        eq_st = []
                        for k in range(width):
                            eq_st.append(trace.canonical_rewrite(
                                trace.add_lines(rec_z.sum_gids[k], c_z),
                                opaque_atoms=(r_pref[t + 1][k], r_pref[t][k], rec_z.carries[k]),
                            ))
                            c_z = trace.canonical_rewrite(
                                trace.combine(circuit.one, rec_z.carry_gids[k], r_pref[t][k], c_z),
                                opaque_atoms=(rec_z.carries[k + 1], r_pref[t][k], rec_z.carries[k]),
                            )
                        eq_acc = builder.prove_bitvec_eq_trans(eq_acc, eq_st)
                    else:
                        prev_c = builder.build_chain(acc_list)
                        acc_list.append(tv)
                        eq_step_c, _ = builder.prove_add_congruence_shared(
                            circuit.one, prev_c, r_pref[t], tv, eq_acc,
                        )
                        eq_acc = eq_step_c
                _, _, eq_sp = alg.prove_chain_split([r_pref[step]], cur_rem_list)
                # eq_sp proves build_chain([P_{r,step}] + cur_rem_list) == P_{r,step} + build_chain(cur_rem_list)
                r_split_eq[step] = builder.prove_bitvec_eq_trans(eq_acc, eq_sp)

        suffix_vecs[r] = r_suf_vecs
        suffix_btop[r] = r_suf_btop
        suffix_high[r] = r_suf_high
        split_eqs[r] = r_split_eq

    # Step 2: Layer-by-layer CCED compilation with XOR-merged wires & Segment-Tree PoU
    # At layer 0: single state 0 with wire I_{0,0} = 1, PoU: T_wire * (1 + 1) = 0
    cur_state_wires: list[int] = [circuit.one]
    # cur_inv[state_idx][r] = list of W trace lines proving I_{step, s} * (P_{r,step}[k] + bit_k(val)) in I_ext
    cur_inv: list[dict[int, list[int]]] = [{r: [zero_seed] * width for r in needed_rows}]
    cur_state_vals: list[tuple[int | None, ...]] = [tuple(0 for _ in range(m))]
    # PoU line: T_wire * (1 + A_step) in I_ext, where A_0 = 1 so node is 0
    pou_wire = circuit.one
    pou_line = zero_seed  # T_wire * (1 + 1) == 0

    def _prove_edge_row_overflow(
        step_idx: int,
        edge_wire: int,
        row_idx: int,
        edge_val: int,
        edge_eq_lines: list[int],
    ) -> int:
        """Prove T_wire * edge_wire in I_ext when edge_val > norm_rows[row_idx].rhs."""
        nr = norm_rows[row_idx]
        gap = edge_val - nr.rhs
        assert gap >= 1
        step1 = step_idx + 1  # after variable at step_idx
        p_vec = pref_vecs[row_idx][step1]
        r_vec = suffix_vecs[row_idx][step1]
        s_vec = row_slack_vec[row_idx]
        guard, g_gid = builder._gate("and", t_wire, edge_wire)
        e_guard = trace.axiom_gate(g_gid)  # guard + t_wire * edge_wire

        # 1. Under guard: P_{r, n} + s_r == rhs_r  (row_slack_eq[row_idx])
        rhs_vec = builder.const_vec(nr.rhs)
        pn_s_vec = builder.add_vecs(pref_vecs[row_idx][n], s_vec).sum_bits
        eq_pn_s_rhs = []
        for k in range(width):
            d_k = circuit.add(pn_s_vec[k], rhs_vec[k])
            eq_pn_s_rhs.append(trace.rewrite(
                trace.combine(d_k, e_guard, edge_wire, row_slack_eq[row_idx][k]),
                circuit.mul(guard, d_k),
                opaque_atoms=(guard, t_wire, edge_wire, pn_s_vec[k]),
            ))
        # 2. P_{r, n} == P_{r, step1} + R_{r, >step1}  (split_eqs[row_idx][step1])
        eq_split_s, _ = builder.prove_add_congruence_shared(
            guard,
            pref_vecs[row_idx][n],
            builder.add_vecs(p_vec, r_vec).sum_bits,
            s_vec,
            [trace.canonical_rewrite(trace.scale(guard, ln), opaque_atoms=(guard,))
             for ln in split_eqs[row_idx][step1]],
        )
        # (P_{r, step1} + R_{r, >step1}) + s_r == rhs_r under guard
        eq_prs_rhs = builder.prove_bitvec_eq_trans(eq_split_s, eq_pn_s_rhs)
        # 3. Substitute P_{r, step1} == Const(edge_val) under guard
        c_eval = builder.const_vec(edge_val)
        eq_p_ceval_g = []
        for k in range(width):
            d_k = circuit.add(p_vec[k], c_eval[k])
            eq_p_ceval_g.append(trace.rewrite(
                trace.combine(d_k, e_guard, t_wire, edge_eq_lines[k]),
                circuit.mul(guard, d_k),
                opaque_atoms=(guard, t_wire, edge_wire, p_vec[k]),
            ))
        eq_pr_ceval, _ = builder.prove_add_congruence_shared(
            guard, p_vec, c_eval, r_vec, eq_p_ceval_g,
        )
        eq_prs_ceval, _ = builder.prove_add_congruence_shared(
            guard,
            builder.add_vecs(p_vec, r_vec).sum_bits,
            builder.add_vecs(c_eval, r_vec).sum_bits,
            s_vec,
            eq_pr_ceval,
        )
        eq_crs_rhs = builder.prove_bitvec_eq_trans(eq_prs_ceval, eq_prs_rhs)
        # 4. Associativity: (Const(edge_val) + R) + s == Const(edge_val) + (R + s)
        u_vec = builder.add_vecs(r_vec, s_vec).sum_bits
        eq_assoc_rs, _ = builder.prove_associativity(c_eval, r_vec, s_vec)
        eq_cu_rhs = builder.prove_bitvec_eq_trans(
            [trace.canonical_rewrite(trace.scale(guard, ln), opaque_atoms=(guard,)) for ln in eq_assoc_rs],
            eq_crs_rhs,
        )
        # 5. Const(edge_val) == Const(rhs) + Const(gap)
        gap_vec = builder.const_vec(gap)
        _, eq_split_const = alg.prove_const_add_eq(nr.rhs, gap)
        eq_u_split, _ = builder.prove_add_congruence_shared(
            circuit.one, c_eval, builder.add_vecs(rhs_vec, gap_vec).sum_bits, u_vec, eq_split_const,
        )
        eq_u_assoc, _ = builder.prove_associativity(u_vec, gap_vec, rhs_vec)
        eq_ugap_rhs = builder.prove_bitvec_eq_trans(
            [trace.canonical_rewrite(trace.scale(guard, ln), opaque_atoms=(guard,))
             for ln in builder.prove_bitvec_eq_trans(eq_u_assoc, eq_u_split)],
            eq_cu_rhs,
        )
        # 6. Cancel Const(rhs) -> guard * (u_vec + gap_vec == 0)
        z_vec = builder.add_vecs(u_vec, gap_vec).sum_bits
        z_zero_lines = builder.prove_const_cancellation(guard, z_vec, rhs_vec, eq_ugap_rhs)

        # 7. Contradict IsZero(u_vec + gap_vec) == 1 (under guard) vs IsZero == 0
        one_plus_iz = zero_seed
        p_iz = circuit.one
        for k in range(width):
            p_nxt = circuit.mul(p_iz, circuit.add(circuit.one, z_vec[k]))
            one_plus_iz = trace.rewrite(
                trace.combine(
                    circuit.add(circuit.one, z_vec[k]), one_plus_iz,
                    circuit.one, z_zero_lines[k],
                ),
                circuit.add(guard, circuit.mul(guard, p_nxt)),
                opaque_atoms=(guard, p_iz, z_vec[k]),
            )
            p_iz = p_nxt

        # High bits of u_vec = r_vec + s_vec are zero
        u_btop, u_high, _ = builder.prove_add_high_bits_zero(
            r_vec, suffix_btop[row_idx][step1], suffix_high[row_idx][step1],
            s_vec, row_slack_btop[row_idx], row_slack_high[row_idx],
            zero_seed,
        )
        rec_z = builder.add_vecs(u_vec, gap_vec)
        iz_prod_line = builder.prove_iszero_product(rec_z)
        _, _, z_carry_out_zero = builder.prove_add_high_bits_zero(
            u_vec, u_btop, u_high, gap_vec, gap.bit_length(), {}, zero_seed,
        )
        iz_poly = builder.is_zero_poly(z_vec)
        assert iz_poly == p_iz
        iz_in_ideal = trace.rewrite(
            trace.combine(circuit.one, iz_prod_line, iz_poly, z_carry_out_zero),
            iz_poly,
            opaque_atoms=(iz_poly, rec_z.carries[width]),
        )
        guard_in_ideal = trace.rewrite(
            trace.combine(circuit.one, one_plus_iz, guard, iz_in_ideal),
            guard,
            opaque_atoms=(guard, iz_poly),
        )
        return trace.rewrite(
            trace.add_lines(guard_in_ideal, e_guard),
            circuit.mul(t_wire, edge_wire),
            opaque_atoms=(guard, t_wire, edge_wire),
        )

    def _prove_edge_pow2_mod(
        step_idx: int,
        edge_wire: int,
        r1: int,
        r2: int,
        bpos: int,
        edge_eq_r1: list[int],
    ) -> int:
        """Prove T_wire * edge_wire in I_ext when bit `bpos` of P_{r1, step1} mismatches rhs_r1
        and all remaining weights of equality pair (r1, r2) have bit `bpos` and below == 0.
        """
        # On an opposing equality pair (r1, r2), P_{r1,n} + P_{r2,n} == total_weight_r1
        # and rhs_r1 + rhs_r2 == total_weight_r1, so T_wire implies slack_r1 == 0!
        # Even simpler: prove T_wire * (s_{r1}[k] == 0) for all k via row_slack_eq[r1] + row_slack_eq[r2]!
        # Wait: let's prove s_{r1} + s_{r2} == 0 -> s_{r1}[k] == 0 via IsZero / bit-by-bit!
        # Let's cache the line proving T_wire * (P_{r1, n}[k] == bit_k(rhs_r1)) for each (r1, r2).
        nr1 = norm_rows[r1]
        step1 = step_idx + 1
        guard = circuit.mul(t_wire, edge_wire)
        # First get cached T_wire * (P_{r1, n}[k] == bit_k(rhs_r1))
        eq_pn_rhs = _get_eq_pair_exact(r1, r2)
        # Under guard: P_{r1, n} == P_{r1, step1} + R_{r1, >step1}
        p_vec = pref_vecs[r1][step1]
        r_vec = suffix_vecs[r1][step1]
        # Prove R_{r1, >step1}[0..bpos] == 0 syntactically (all terms have 0 in bits 0..bpos)
        # Evaluate add_vecs(p_vec, r_vec) at bits 0..bpos knowing r_vec[0..bpos] == 0!
        rec_pr = builder.add_vecs(p_vec, r_vec)
        # Note: every term in cur_rem_list has bits 0..bpos syntactically circuit.zero,
        # so prove_low_bits_zero proves r_vec[k] == 0 for k <= bpos!
        r_low_zero = _prove_suffix_low_bits_zero(r1, step1, bpos)
        c_zero = zero_seed
        pr_eq_p_bpos = zero_seed
        for k in range(bpos + 1):
            # sum_bits[k] + p_vec[k] + r_vec[k] + carries[k]
            s_ln = trace.canonical_rewrite(
                trace.add_lines(rec_pr.sum_gids[k], trace.add_lines(r_low_zero[k], c_zero)),
                opaque_atoms=(rec_pr.sum_bits[k], p_vec[k], r_vec[k], rec_pr.carries[k]),
            )
            if k == bpos:
                pr_eq_p_bpos = s_ln
            else:
                # carries[k+1] + p_vec[k]*r_vec[k] + p_vec[k]*c[k] + r_vec[k]*c[k]
                c_zero = trace.canonical_rewrite(
                    trace.add_lines(
                        rec_pr.carry_gids[k],
                        trace.combine(
                            circuit.add(p_vec[k], rec_pr.carries[k]), r_low_zero[k],
                            p_vec[k], c_zero,
                        ),
                    ),
                    opaque_atoms=(rec_pr.carries[k + 1], p_vec[k], r_vec[k], rec_pr.carries[k]),
                )
        # Now at bit bpos under guard:
        # 1) split_eqs[r1][step1][bpos]: P_{r1,n}[bpos] == rec_pr.sum_bits[bpos]
        # 2) pr_eq_p_bpos: rec_pr.sum_bits[bpos] == p_vec[bpos]
        # 3) edge_eq_r1[bpos]: edge_wire * (p_vec[bpos] + val_bit)
        # 4) eq_pn_rhs[bpos]: t_wire * (P_{r1,n}[bpos] + rhs_bit)
        # Since val_bit != rhs_bit, summing these four under guard gives guard * 1 = guard!
        l1 = trace.scale(guard, split_eqs[r1][step1][bpos])
        l2 = trace.scale(guard, pr_eq_p_bpos)
        l3 = trace.scale(t_wire, edge_eq_r1[bpos])
        l4 = trace.scale(edge_wire, eq_pn_rhs[bpos])
        raw = trace.add_lines(trace.add_lines(l1, l2), trace.add_lines(l3, l4))
        return trace.rewrite(
            raw, guard,
            opaque_atoms=(t_wire, edge_wire, pref_vecs[r1][n][bpos], rec_pr.sum_bits[bpos], p_vec[bpos]),
        )

    eq_pair_exact_cache: dict[tuple[int, int], list[int]] = {}

    def _get_eq_pair_exact(r1: int, r2: int) -> list[int]:
        """Prove T_wire * (P_{r1, n}[k] + bit_k(rhs_r1)) in I_ext for opposing pair (r1, r2)."""
        key = (r1, r2)
        if key in eq_pair_exact_cache:
            return eq_pair_exact_cache[key]
        nr1, nr2 = norm_rows[r1], norm_rows[r2]
        assert nr1.rhs + nr2.rhs == nr1.total_weight
        # Prove P_{r1, n} + P_{r2, n} == Const(total_weight) via complementary cancellation!
        pair_sums = []
        pair_consts = []
        pair_eqs = []
        pair_groups = []
        nz_terms_r1 = []
        nz_terms_r2 = []
        for step in range(n):
            v = order[step]
            if nr1.weights[v] == 0:
                continue
            tv1 = ord_tvecs[r1][step]
            tv2 = ord_tvecs[r2][step]
            nz_terms_r1.append(tv1)
            nz_terms_r2.append(tv2)
            eq_c = builder.prove_complementary_cancel(nr1.weights[v], v)
            pair_sums.append(builder.add_vecs(tv1, tv2).sum_bits)
            pair_consts.append(builder.const_vec(nr1.weights[v]))
            pair_eqs.append(eq_c)
            pair_groups.append([tv1, tv2])
        _, _, eq_p_c = alg.prove_sum_congruence(circuit.one, pair_sums, pair_consts, pair_eqs)
        _, eq_c_tot = alg.prove_const_sum_eq([nr1.weights[order[s]] for s in range(n) if nr1.weights[order[s]] > 0])
        eq_grp = alg.prove_grouped_chain(pair_groups)
        flat_p = [x for grp in pair_groups for x in grp]
        eq_reo = alg.prove_chain_reorder(flat_p, nz_terms_r1 + nz_terms_r2)
        _, _, eq_sp = alg.prove_chain_split(nz_terms_r1, nz_terms_r2)
        # Connect build_chain(nz_terms_r1/r2) to P_{r1,n}/P_{r2,n}
        # Note: build_chain(nz_terms_r1) == P_{r1,n} by stripping zero terms
        def _strip_zeros(r_idx: int, nz_list: list[tuple[int, ...]]) -> list[int]:
            acc_l: list[tuple[int, ...]] = []
            eq_cur = alg.zlist()
            for step in range(n):
                tv = ord_tvecs[r_idx][step]
                if norm_rows[r_idx].weights[order[step]] == 0:
                    rec_z = pref_add_recs[r_idx][step]
                    c_z = zero_seed
                    eq_st = []
                    for k in range(width):
                        eq_st.append(trace.canonical_rewrite(
                            trace.add_lines(rec_z.sum_gids[k], c_z),
                            opaque_atoms=(pref_vecs[r_idx][step + 1][k], pref_vecs[r_idx][step][k], rec_z.carries[k]),
                        ))
                        c_z = trace.canonical_rewrite(
                            trace.combine(circuit.one, rec_z.carry_gids[k], pref_vecs[r_idx][step][k], c_z),
                            opaque_atoms=(rec_z.carries[k + 1], pref_vecs[r_idx][step][k], rec_z.carries[k]),
                        )
                    eq_cur = builder.prove_bitvec_eq_trans(eq_cur, eq_st)
                else:
                    prev_nz = builder.build_chain(acc_l)
                    acc_l.append(tv)
                    if len(acc_l) == 1:
                        eq_s, _ = builder.prove_add_congruence_shared(
                            circuit.one, builder.const_vec(0), pref_vecs[r_idx][step], tv, eq_cur,
                        )
                        rec_0t = builder.add_vecs(builder.const_vec(0), tv)
                        c_z = zero_seed
                        eq_0t = []
                        for k in range(width):
                            eq_0t.append(trace.canonical_rewrite(
                                trace.add_lines(rec_0t.sum_gids[k], c_z),
                                opaque_atoms=(rec_0t.sum_bits[k], tv[k], rec_0t.carries[k]),
                            ))
                            c_z = trace.canonical_rewrite(
                                trace.combine(circuit.one, rec_0t.carry_gids[k], tv[k], c_z),
                                opaque_atoms=(rec_0t.carries[k + 1], tv[k], rec_0t.carries[k]),
                            )
                        eq_cur = builder.prove_bitvec_eq_trans(eq_0t, eq_s)
                    else:
                        eq_cur, _ = builder.prove_add_congruence_shared(
                            circuit.one, prev_nz, pref_vecs[r_idx][step], tv, eq_cur,
                        )
            return eq_cur

        eq_nz1 = _strip_zeros(r1, nz_terms_r1)
        eq_nz2 = _strip_zeros(r2, nz_terms_r2)
        c_nz1 = builder.build_chain(nz_terms_r1)
        c_nz2 = builder.build_chain(nz_terms_r2)
        eq_a1, _ = builder.prove_add_congruence_shared(circuit.one, c_nz1, pref_vecs[r1][n], c_nz2, eq_nz1)
        eq_a2, _ = builder.prove_add_congruence_shared(circuit.one, c_nz2, pref_vecs[r2][n], pref_vecs[r1][n], eq_nz2)
        eq_p1_p2_tot = builder.prove_bitvec_eq_trans(
            builder.prove_bitvec_eq_trans(
                builder.prove_bitvec_eq_trans(eq_a2, eq_a1),
                builder.prove_bitvec_eq_trans(eq_sp, eq_reo),
            ),
            builder.prove_bitvec_eq_trans(eq_grp, builder.prove_bitvec_eq_trans(eq_p_c, eq_c_tot)),
        )
        # Under T_wire: (P1 + s1) + (P2 + s2) == rhs1 + rhs2 == total_weight
        p1, p2 = pref_vecs[r1][n], pref_vecs[r2][n]
        s1, s2 = row_slack_vec[r1], row_slack_vec[r2]
        ps1 = builder.add_vecs(p1, s1).sum_bits
        ps2 = builder.add_vecs(p2, s2).sum_bits
        _, _, eq_ps_sum = alg.prove_sum_congruence(
            t_wire, [ps1, ps2],
            [builder.const_vec(nr1.rhs), builder.const_vec(nr2.rhs)],
            [row_slack_eq[r1], row_slack_eq[r2]],
        )
        _, eq_rhs_tot = alg.prove_const_add_eq(nr1.rhs, nr2.rhs)
        eq_ps_tot = builder.prove_bitvec_eq_trans(
            eq_ps_sum, [trace.scale(t_wire, ln) for ln in eq_rhs_tot],
        )
        # Regroup (P1 + s1) + (P2 + s2) == (P1 + P2) + (s1 + s2) == total_weight + (s1 + s2)
        eq_g1 = alg.prove_grouped_chain([[p1, s1], [p2, s2]])
        eq_r4 = alg.prove_chain_reorder([p1, s1, p2, s2], [p1, p2, s1, s2])
        eq_g2 = alg.prove_grouped_chain([[p1, p2], [s1, s2]])
        s12 = builder.add_vecs(s1, s2).sum_bits
        eq_p12_c, _ = builder.prove_add_congruence_shared(
            circuit.one, builder.add_vecs(p1, p2).sum_bits, builder.const_vec(nr1.total_weight), s12, eq_p1_p2_tot,
        )
        eq_tot_s12 = builder.prove_bitvec_eq_trans(
            [trace.scale(t_wire, ln) for ln in builder.prove_bitvec_eq_trans(
                builder.prove_bitvec_eq_trans(eq_g1, eq_r4),
                builder.prove_bitvec_eq_trans(eq_g2, eq_p12_c),
            )],
            eq_ps_tot,
        )
        # Cancel Const(total_weight) -> T_wire * (s1 + s2 == 0)
        s12_zero = builder.prove_const_cancellation(
            t_wire, s12, builder.const_vec(nr1.total_weight), eq_tot_s12,
        )
        # From s1 + s2 == 0 (no overflow: high bits of s1, s2 are 0), prove s1[k] == 0 for all k!
        # Wait: use induction from bit 0? No! s1 + s2 == 0 with carry_out == 0 implies s1 == 0 AND s2 == 0!
        # Even simpler: use `iszero_step` backward from width-1 down to 0!
        # Wait: iszero_step proves: if sum == 0 AND carry_out == 0, then a == 0, b == 0, carry_in == 0!
        # Specifically: (1 + s1[k])(1 + s2[k])(1 + c_k) == (1 + sum[k])(1 + c_{k+1})!
        # Since we know T_wire * sum[k] == 0 and T_wire * c_{k+1} == 0:
        # We derive T_wire * s1[k] == 0, T_wire * s2[k] == 0, T_wire * c_k == 0!
        rec_s12 = builder.add_vecs(s1, s2)
        _, _, c_out_zero = builder.prove_add_high_bits_zero(
            s1, row_slack_btop[r1], row_slack_high[r1],
            s2, row_slack_btop[r2], row_slack_high[r2],
            zero_seed,
        )
        c_hi_zero = trace.scale(t_wire, c_out_zero)
        s1_zero: list[int] = [zero_seed] * width
        for k in range(width - 1, -1, -1):
            a_k, b_k, c_in = s1[k], s2[k], rec_s12.carries[k]
            sm_k, c_out = rec_s12.sum_bits[k], rec_s12.carries[k + 1]
            # Local lemma `iszero_step`:
            # (1+sm)(1+c_out) + (1+a)(1+b)(1+c_in) in I_ext
            iz_step = trace.local_lemma(
                "iszero_step",
                (a_k, b_k, c_in, sm_k, c_out),
                (rec_s12.sum_gids[k], rec_s12.carry_gids[k]),
            )
            # Under T_wire: sm_k == 0 (s12_zero[k]) and c_out == 0 (c_hi_zero),
            # so T_wire * (1 + (1+a_k)(1+b_k)(1+c_in)) in I_ext!
            # Wait: multiply by a_k (and use a_k*(1+a_k) == a_k^2 + a_k in I_ext!) -> T_wire * a_k in I_ext!
            # Similarly multiply by c_in -> T_wire * c_in in I_ext!
            # Let's prove T_wire * (1 + (1+sm)(1+c_out)) first:
            # 1 + (1+sm)(1+c_out) = sm + c_out + sm*c_out = (1+c_out)*sm + c_out
            rhs_t = trace.combine(
                circuit.add(circuit.one, c_out), s12_zero[k],
                circuit.one, c_hi_zero,
            )
            t_prod_1 = trace.add_lines(trace.scale(t_wire, iz_step), rhs_t)
            # t_prod_1 has polynomial T_wire * (1 + (1+a_k)(1+b_k)(1+c_in))
            # Multiply by a_k and cancel a_k*(1+a_k) = bool_gen(a_k)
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
        # Now substitute s1 == 0 into T_wire * (P1 + s1 == rhs1) -> T_wire * (P1 == rhs1)!
        eq_p1_ps1, _ = builder.prove_add_congruence_shared(
            t_wire, s1, builder.const_vec(0), p1, s1_zero,
        )
        rec_p1_0 = builder.add_vecs(p1, builder.const_vec(0))
        c_z = zero_seed
        eq_p1_0 = []
        for k in range(width):
            eq_p1_0.append(trace.canonical_rewrite(
                trace.scale(t_wire, trace.add_lines(rec_p1_0.sum_gids[k], c_z)),
                opaque_atoms=(t_wire, rec_p1_0.sum_bits[k], p1[k], rec_p1_0.carries[k]),
            ))
            c_z = trace.canonical_rewrite(
                trace.combine(circuit.one, rec_p1_0.carry_gids[k], p1[k], c_z),
                opaque_atoms=(rec_p1_0.carries[k + 1], p1[k], rec_p1_0.carries[k]),
            )
        eq_pn_rhs = builder.prove_bitvec_eq_trans(
            eq_p1_0, builder.prove_bitvec_eq_trans(eq_p1_ps1, row_slack_eq[r1]),
        )
        eq_pair_exact_cache[key] = eq_pn_rhs
        return eq_pn_rhs

    def _prove_suffix_low_bits_zero(r_idx: int, step1: int, bpos: int) -> list[int]:
        """Prove R_{r_idx, >step1}[k] == 0 for k = 0..bpos when all remaining weights
        are multiples of 2^{bpos+1}."""
        nr = norm_rows[r_idx]
        cur_rem = [ord_tvecs[r_idx][t] for t in range(step1, n) if nr.weights[order[t]] > 0]
        if not cur_rem:
            return [zero_seed] * (bpos + 1)
        # Induct along build_chain(cur_rem): each summand has bits 0..bpos == circuit.zero!
        cur_low = [zero_seed] * (bpos + 1)
        acc = cur_rem[0]
        for nxt in cur_rem[1:]:
            rec = builder.add_vecs(acc, nxt)
            c_z = zero_seed
            new_low = []
            for k in range(bpos + 1):
                assert nxt[k] == circuit.zero
                s_ln = trace.canonical_rewrite(
                    trace.add_lines(rec.sum_gids[k], trace.add_lines(cur_low[k], c_z)),
                    opaque_atoms=(rec.sum_bits[k], acc[k], rec.carries[k]),
                )
                new_low.append(s_ln)
                c_z = trace.canonical_rewrite(
                    trace.combine(circuit.one, rec.carry_gids[k], acc[k], c_z),
                    opaque_atoms=(rec.carries[k + 1], acc[k], rec.carries[k]),
                )
            acc = rec.sum_bits
            cur_low = new_low
        return cur_low

    # Main layer loop
    for step_idx, layer in enumerate(cced_res.layers):
        v = layer.var_idx
        x_v = circuit.inputs[v]
        nx_v = circuit.add(circuit.one, x_v)
        num_next = len(layer.states)

        # Group live & pruned edges by src_idx
        live_by_src: dict[int, list[tuple[int, int]]] = {}
        pruned_by_src: dict[int, list[tuple[int, str, tuple]]] = {}
        for src_idx, bit, dst_idx in layer.live_edges:
            live_by_src.setdefault(src_idx, []).append((bit, dst_idx))
        for src_idx, bit, rkind, rdata in layer.pruned_edges:
            pruned_by_src.setdefault(src_idx, []).append((bit, rkind, rdata))

        # Precompute block-literal wires & Boolean axioms for bit in (0, 1)
        lit_wire: dict[int, int] = {}
        lit_bool_line: dict[int, int] = {}
        for bit in (0, 1):
            if bit == 0:
                lw, _ = circuit.new_gate_var("not", (x_v,), (x_v,))
                lgid = circuit.gate_var_index[circuit.nodes[lw][1]]
                e_not = trace.axiom_gate(lgid)
                b_x = trace.axiom_bool(v)
                lx = trace.rewrite(
                    trace.combine(x_v, e_not, circuit.one, b_x),
                    circuit.mul(lw, x_v),
                    opaque_atoms=(lw, x_v),
                )
                lit_wire[0] = lw
                lit_bool_line[0] = lx  # lw * x_v in I_ext
            else:
                lw = x_v
                b_x = trace.axiom_bool(v)
                lx = trace.rewrite(
                    b_x,
                    circuit.mul(lw, circuit.add(x_v, circuit.one)),
                    opaque_atoms=(x_v,),
                )
                lit_wire[1] = lw
                lit_bool_line[1] = lx  # x_v * (x_v + 1) in I_ext

        not_gid = circuit.gate_var_index[circuit.nodes[lit_wire[0]][1]]
        lit_pou_line = trace.rewrite(
            trace.axiom_gate(not_gid),
            circuit.add(circuit.one, circuit.add(lit_wire[0], lit_wire[1])),
            opaque_atoms=(lit_wire[0], lit_wire[1]),
        )

        # Segment tree over next-layer states (if any)
        seg = _XorSegmentTree(circuit, trace, num_next) if num_next > 0 else None
        next_inv: list[dict[int, list[int]]] = [{} for _ in range(num_next)]
        running_src_xor = circuit.zero
        running_pou_diff = zero_seed  # proves T_wire * (seg_root + running_src_xor) in I_ext
        seg_root_cur = circuit.zero

        for src_idx, src_wire in enumerate(cur_state_wires):
            edge_wires = {}
            edge_and_lines = {}
            for bit in (0, 1):
                lw = lit_wire[bit]
                if src_wire == circuit.one:
                    ew = lw
                    e_ax = zero_seed
                else:
                    ew, _ = circuit.new_gate_var("and", (src_wire, lw), (circuit.semantic_of(src_wire), circuit.semantic_of(lw)))
                    egid = circuit.gate_var_index[circuit.nodes[ew][1]]
                    e_ax = trace.axiom_gate(egid)
                edge_wires[bit] = ew
                edge_and_lines[bit] = e_ax

            src_split_line = trace.rewrite(
                trace.add_lines(
                    trace.scale(src_wire, lit_pou_line),
                    trace.add_lines(edge_and_lines[0], edge_and_lines[1]),
                ),
                circuit.add(src_wire, circuit.add(edge_wires[0], edge_wires[1])),
                opaque_atoms=(src_wire, lit_wire[0], lit_wire[1], edge_wires[0], edge_wires[1]),
            )

            def _derive_eqs(bit_val: int, rows_needed: list[int]) -> dict[int, list[int]]:
                ew = edge_wires[bit_val]
                lw = lit_wire[bit_val]
                e_ax = edge_and_lines[bit_val]
                out_m: dict[int, list[int]] = {}
                for r in rows_needed:
                    if r not in cur_inv[src_idx]:
                        continue
                    nr = norm_rows[r]
                    src_val = cur_state_vals[src_idx][r]
                    if src_val is None:
                        continue
                    p_prev = pref_vecs[r][step_idx]
                    lifted_a = []
                    for k in range(width):
                        d_k = circuit.add(p_prev[k], circuit.const((src_val >> k) & 1))
                        if src_wire == circuit.one:
                            lifted_a.append(trace.rewrite(
                                trace.scale(ew, cur_inv[src_idx][r][k]),
                                circuit.mul(ew, d_k),
                                opaque_atoms=(ew, p_prev[k]),
                            ))
                        else:
                            lifted_a.append(trace.rewrite(
                                trace.combine(d_k, e_ax, lw, cur_inv[src_idx][r][k]),
                                circuit.mul(ew, d_k),
                                opaque_atoms=(ew, src_wire, lw, p_prev[k]),
                            ))
                    tv = ord_tvecs[r][step_idx]
                    lit_b = (1 - bit_val) if nr.is_neg[v] else bit_val
                    term_val = nr.weights[v] if lit_b else 0
                    lifted_b = []
                    for k in range(width):
                        tk = tv[k]
                        tbit = (term_val >> k) & 1
                        if tk == circuit.zero:
                            lifted_b.append(zero_seed)
                        elif tk == x_v:
                            if src_wire == circuit.one:
                                lifted_b.append(lit_bool_line[bit_val])
                            else:
                                lifted_b.append(trace.rewrite(
                                    trace.combine(
                                        circuit.add(x_v, circuit.const(bit_val)), e_ax,
                                        src_wire, lit_bool_line[bit_val],
                                    ),
                                    circuit.mul(ew, circuit.add(x_v, circuit.const(bit_val))),
                                    opaque_atoms=(ew, src_wire, lw, x_v),
                                ))
                        else:
                            tk_gid = circuit.gate_var_index[circuit.nodes[tk][1]]
                            e_tk = trace.axiom_gate(tk_gid)
                            if src_wire == circuit.one:
                                x_ln = lit_bool_line[bit_val]
                            else:
                                x_ln = trace.rewrite(
                                    trace.combine(
                                        circuit.add(x_v, circuit.const(bit_val)), e_ax,
                                        src_wire, lit_bool_line[bit_val],
                                    ),
                                    circuit.mul(ew, circuit.add(x_v, circuit.const(bit_val))),
                                    opaque_atoms=(ew, src_wire, lw, x_v),
                                )
                            lifted_b.append(trace.rewrite(
                                trace.add_lines(trace.scale(ew, e_tk), x_ln),
                                circuit.mul(ew, circuit.add(tk, circuit.const(tbit))),
                                opaque_atoms=(ew, tk, x_v),
                            ))
                    out_m[r] = _prove_add_eval_under_guard(
                        circuit, trace, ew,
                        p_prev, src_val, lifted_a,
                        tv, term_val, lifted_b,
                        pref_add_recs[r][step_idx],
                    )
                return out_m

            # For each bit in (0, 1), obtain a line proving:
            #   T_wire * (r_after_b + r_before_b + edge_wires[b]) in I_ext
            # where r_after_b = r_before_b if pruned, or seg.root after inserting edge_wires[b] if live!
            bit_root_lines: list[int] = []
            root_before_src = seg_root_cur
            root_mid = seg_root_cur

            pruned_map = {bit: (rkind, rdata) for bit, rkind, rdata in pruned_by_src.get(src_idx, [])}
            live_map = {bit: dst_idx for bit, dst_idx in live_by_src.get(src_idx, [])}

            for bit in (0, 1):
                ew = edge_wires[bit]
                if bit in pruned_map:
                    rkind, rdata = pruned_map[bit]
                    if rkind == "row_overflow":
                        r_idx, ov_val = rdata
                        eq_m = _derive_eqs(bit, [r_idx])
                        bit_root_lines.append(_prove_edge_row_overflow(step_idx, ew, r_idx, ov_val, eq_m[r_idx]))
                    elif rkind == "pow2_mod":
                        r1, r2, bpos = rdata
                        eq_m = _derive_eqs(bit, [r1])
                        bit_root_lines.append(_prove_edge_pow2_mod(step_idx, ew, r1, r2, bpos, eq_m[r1]))
                    else:
                        return None
                else:
                    assert seg is not None and bit in live_map
                    dst_idx = live_map[bit]
                    dst_state = layer.states[dst_idx]
                    active_needed = [r for r in needed_rows if dst_state[r] is not None]
                    eq_m = _derive_eqs(bit, active_needed)
                    old_leaf, new_leaf, leaf_eq_line, root_eq_line = seg.xor_into_leaf_certified(dst_idx, ew)
                    # Update next_inv[dst_idx] linearly over XOR!
                    for r in active_needed:
                        dst_val = dst_state[r]
                        assert dst_val is not None
                        p_next = pref_vecs[r][step_idx + 1]
                        if r not in next_inv[dst_idx]:
                            assert old_leaf == circuit.zero and new_leaf == ew
                            next_inv[dst_idx][r] = eq_m[r]
                        else:
                            merged_lines = []
                            prev_r_lines = next_inv[dst_idx][r]
                            for k in range(width):
                                d_k = circuit.add(p_next[k], circuit.const((dst_val >> k) & 1))
                                raw_m = trace.add_lines(
                                    trace.scale(d_k, leaf_eq_line),
                                    trace.add_lines(prev_r_lines[k], eq_m[r][k]),
                                )
                                merged_lines.append(trace.rewrite(
                                    raw_m, circuit.mul(new_leaf, d_k),
                                    opaque_atoms=(new_leaf, old_leaf, ew, p_next[k]),
                                ))
                            next_inv[dst_idx][r] = merged_lines
                    bit_root_lines.append(trace.scale(t_wire, root_eq_line))
                    if bit == 0:
                        root_mid = seg.root
                if bit == 0 and bit in pruned_map:
                    root_mid = root_before_src

            root_after_src = seg.root if seg is not None else circuit.zero
            # Combine: T_wire*(src_wire + e0 + e1) + T_wire*(root_mid + root_before + e0) + T_wire*(root_after + root_mid + e1)
            #        = T_wire*(src_wire + root_after + root_before)
            src_step_line = trace.rewrite(
                trace.add_lines(
                    trace.scale(t_wire, src_split_line),
                    trace.add_lines(bit_root_lines[0], bit_root_lines[1]),
                ),
                circuit.mul(t_wire, circuit.add(src_wire, circuit.add(root_after_src, root_before_src))),
                opaque_atoms=(t_wire, src_wire, edge_wires[0], edge_wires[1], root_before_src, root_mid, root_after_src),
            )
            # Advance running_src_xor = running_src_xor XOR src_wire
            if running_src_xor == circuit.zero:
                new_src_xor = src_wire
                g_xor = zero_seed
            else:
                new_src_xor, _ = circuit.new_gate_var(
                    "xor", (running_src_xor, src_wire),
                    (circuit.semantic_of(running_src_xor), circuit.semantic_of(src_wire)),
                )
                g_xor = trace.axiom_gate(circuit.gate_var_index[circuit.nodes[new_src_xor][1]])

            running_pou_diff = trace.rewrite(
                trace.add_lines(
                    running_pou_diff,
                    trace.add_lines(src_step_line, trace.scale(t_wire, g_xor)),
                ),
                circuit.mul(t_wire, circuit.add(root_after_src, new_src_xor)),
                opaque_atoms=(t_wire, root_before_src, root_after_src, running_src_xor, src_wire, new_src_xor),
            )
            running_src_xor = new_src_xor
            seg_root_cur = root_after_src

        # Note: running_src_xor MUST match previous pou_wire!
        # Wait: at step 0, pou_wire = circuit.one and running_src_xor = circuit.one.
        # At step > 0, previous pou_wire was the previous segment-tree root, which is the
        # balanced-tree XOR of cur_state_wires, whereas running_src_xor is the linear-chain XOR!
        # Let's prove prev_seg_root == running_src_xor in O(|cur_state_wires|) lines cleanly
        # by keeping a helper on `_XorSegmentTree`!
        if step_idx > 0:
            # Prove pou_wire == running_src_xor using `prev_seg.prove_root_equals_chain`
            eq_tree_chain = prev_seg_tree.prove_root_equals_linear_xor(running_src_xor_chain_info)
            pou_line_chain = trace.rewrite(
                trace.add_lines(pou_line, trace.scale(t_wire, eq_tree_chain)),
                circuit.mul(t_wire, circuit.add(circuit.one, running_src_xor)),
                opaque_atoms=(t_wire, pou_wire, running_src_xor),
            )
        else:
            assert running_src_xor == pou_wire
            pou_line_chain = pou_line

        # Now combine T_wire*(1 + running_src_xor) + T_wire*(seg_root_cur + running_src_xor)
        # = T_wire*(1 + seg_root_cur)!!
        pou_line = trace.rewrite(
            trace.add_lines(pou_line_chain, running_pou_diff),
            circuit.mul(t_wire, circuit.add(circuit.one, seg_root_cur)),
            opaque_atoms=(t_wire, running_src_xor, seg_root_cur),
        )
        pou_wire = seg_root_cur

        if num_next == 0:
            # seg_root_cur == circuit.zero, so pou_line ALREADY proves T_wire * 1 == T_wire in I_ext!!
            assert seg_root_cur == circuit.zero
            final_line = trace.rewrite(pou_line, t_wire, opaque_atoms=(t_wire,))
            break

        # Advance to next layer
        prev_seg_tree = seg
        cur_state_wires = [seg.leaf(i) for i in range(num_next)]
        cur_inv = next_inv
        cur_state_vals = layer.states
        # Record linear XOR chain info for next step (actually we can compute it directly in prev_seg!)
        running_src_xor_chain_info = cur_state_wires

    assert trace.lines[final_line].node == t_wire, "CCED final line must be t_wire"
    assert trace.verify(), "CCED ideal proof trace failed verification"
    _, q_inputs, r_gates = trace.extract_multipliers(final_line)
    target_sem = circuit.semantic_of(t_wire)
    input_multipliers = project_f2_to_input_multipliers(circuit, target_sem, q_inputs, r_gates)
    return {
        "circuit": circuit,
        "trace": trace,
        "trace_verified": True,
        "target_wire": t_wire,
        "target_sem": target_sem,
        "final_line": final_line,
        "input_multipliers": input_multipliers,
        "total_gates": circuit.gate_count(input_multipliers + [target_sem]),
        "trace_lines": len(trace.lines),
        "cced_states": cced_res.total_states,
        "cced_edges": cced_res.total_edges,
    }


def _seg_prove_root_equals_linear_xor(
    seg: _XorSegmentTree,
    leaves: list[int],
) -> int:
    """Prove `seg.root + linear_xor(leaves) in I_ext` in O(len(leaves)) lines."""
    c = seg.circuit
    t = seg.trace
    zero_seed = t.zero_line()
    # Recursively prove for each tree node `pos` that:
    #   tree[pos] + (prefix_xor_after ^ prefix_xor_before) in I_ext
    # where prefix_xor is the linear XOR chain of leaves[0..k-1]!
    pref_wires = [c.zero]
    pref_lines = [zero_seed]
    for w in leaves:
        if pref_wires[-1] == c.zero:
            pref_wires.append(w)
            pref_lines.append(zero_seed)
        else:
            nw, _ = c.new_gate_var("xor", (pref_wires[-1], w), (c.semantic_of(pref_wires[-1]), c.semantic_of(w)))
            gid = c.gate_var_index[c.nodes[nw][1]]
            pref_wires.append(nw)
            pref_lines.append(t.axiom_gate(gid))

    def _prove_subtree(pos: int, lo: int, hi: int) -> tuple[int, int, int]:
        """Return (node_wire, end_idx, line proving node_wire + pref[end] + pref[lo] in I_ext)."""
        end = min(hi, len(leaves))
        if lo >= len(leaves):
            assert seg.tree[pos] == c.zero
            return c.zero, len(leaves), zero_seed
        if hi - lo == 1:
            # Leaf at lo: seg.tree[pos] == leaves[lo], pref[lo+1] + pref[lo] + leaves[lo] in I_ext
            w_node = seg.tree[pos]
            assert w_node == leaves[lo]
            ln = t.rewrite(
                pref_lines[lo + 1],
                c.add(w_node, c.add(pref_wires[lo + 1], pref_wires[lo])),
                opaque_atoms=(w_node, pref_wires[lo + 1], pref_wires[lo]),
            )
            return w_node, lo + 1, ln
        mid = (lo + hi) // 2
        lw, l_end, l_line = _prove_subtree(2 * pos, lo, mid)
        rw, r_end, r_line = _prove_subtree(2 * pos + 1, mid, hi)
        p_wire, p_ax = seg._xor_gate(lw, rw)
        assert p_wire == seg.tree[pos]
        # Combine: (p_wire + lw + rw) + (lw + pref[l_end] + pref[lo]) + (rw + pref[r_end] + pref[l_end])
        #        = p_wire + pref[r_end] + pref[lo]
        raw = t.add_lines(p_ax, t.add_lines(l_line, r_line))
        ln = t.rewrite(
            raw,
            c.add(p_wire, c.add(pref_wires[r_end], pref_wires[lo])),
            opaque_atoms=(p_wire, lw, rw, pref_wires[lo], pref_wires[l_end], pref_wires[r_end]),
        )
        return p_wire, r_end, ln

    _, final_end, root_ln = _prove_subtree(1, 0, seg.size)
    assert final_end == len(leaves)
    return t.rewrite(
        root_ln,
        c.add(seg.root, pref_wires[len(leaves)]),
        opaque_atoms=(seg.root, pref_wires[len(leaves)]),
    )


# Attach method cleanly to `_XorSegmentTree`
_XorSegmentTree.prove_root_equals_linear_xor = _seg_prove_root_equals_linear_xor


# ---------------------------------------------------------------------------
# Component 2: Certified Split-and-Reduce (Affine-Shift / Cardinality Split)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AffineShiftSplit:
    """Detected affine shift a_i = base + d_i with forced cardinality sum(x) = k_star."""
    base: int
    k_star: int
    reduced_a: tuple[int, ...]
    reduced_t: int
    lam_le_k_minus_1: tuple[int, ...]  # Farkas for (a^T x = t) & (sum x <= k_star - 1)
    lam_ge_k_plus_1: tuple[int, ...]   # Farkas for (a^T x = t) & (-sum x <= -(k_star + 1))


def detect_affine_shift_split(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
) -> AffineShiftSplit | None:
    """Detect whether 1-row equality a^T x = t admits a certified cardinality split.

    Works whenever all a_i >= base > 0 (or after sign flip) with
    sum_i (a_i - base) < base, forcing sum_i x_i = floor(t / base) via exact
    2-row integer Farkas certificates on BOTH sum(x) <= k*-1 and sum(x) >= k*+1.
    Covers Stage-4 separation family F_k: a_i = (3^{2k+1}+1) + 3^{i-1}.
    """
    ss = detect_single_equality_subset_sum(A, b, n)
    if ss is None or n < 2:
        return None
    a, t = ss
    if any(v <= 0 for v in a) or t <= 0:
        return None
    min_a = min(a)
    # Try base = min_a - 1 (keeps all d_i >= 1) and base = min_a (keeps d_i >= 0)
    for base in (min_a - 1, min_a):
        if base <= 1:
            continue
        reduced_a = tuple(v - base for v in a)
        rem_sum = sum(reduced_a)
        if rem_sum >= base:
            continue
        k_star, reduced_t = divmod(t, base)
        if k_star < 1 or k_star > n:
            continue
        # Verify Farkas on Branch 1: (a^T x <= t, -a^T x <= -t, sum x <= k* - 1)
        # Multiply (-a^T x <= -t) by 1 and (sum x <= k* - 1) by base:
        # sum (base - a_i) x_i = sum (-d_i) x_i <= base*(k*-1) - t = -base - reduced_t
        # min LHS over [0,1]^n = -rem_sum > -base >= -base - reduced_t!
        if -rem_sum <= -base - reduced_t:
            continue
        # Verify Farkas on Branch 2: (a^T x <= t, -a^T x <= -t, -sum x <= -(k* + 1))
        # Multiply (a^T x <= t) by 1 and (-sum x <= -(k*+1)) by base:
        # sum (a_i - base) x_i = sum d_i x_i <= t - base*(k*+1) = reduced_t - base
        # min LHS over [0,1]^n = 0 > reduced_t - base (since reduced_t < base)!
        if reduced_t >= base:
            continue
        return AffineShiftSplit(
            base=base,
            k_star=k_star,
            reduced_a=reduced_a,
            reduced_t=reduced_t,
            lam_le_k_minus_1=(0, 1, base),
            lam_ge_k_plus_1=(1, 0, base),
        )
    return None


def compile_split_and_reduce_certificate(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
    split: AffineShiftSplit,
    c: tuple[Fraction, ...] | None = None,
    max_states: int = 20_000,
    build_ideal_proof: bool = True,
) -> dict | None:
    """Solve and optionally compile a verified F_2 `IdealProofTrace` via Split-and-Reduce.

    Splits on cardinality sum(x) = k* using two exact complement bridges:
      Branch 1: sum(x) <= k* - 1  -> Farkas certificate
      Branch 2: sum(x) >= k* + 1  -> Farkas certificate
      Branch 3: sum(x) == k*      -> certified row-reduction to reduced_a^T x = reduced_t
                                     solved & compiled by CCED!
    """
    ones = tuple(1 for _ in range(n))
    neg_ones = tuple(-1 for _ in range(n))
    k_star = split.k_star
    base = split.base
    d = split.reduced_a
    t_red = split.reduced_t
    c_obj = tuple(Fraction(v) for v in c) if c is not None else tuple(Fraction(0) for _ in range(n))

    # First solve the reduced instance (d^T x = t_red AND sum x = k*) via CCED
    A_red_eq = (d, tuple(-v for v in d), ones, neg_ones)
    b_red_eq = (t_red, -t_red, k_star, -k_star)
    # First check d^T x = t_red alone (if infeasible, we don't even need sum x = k* inside CCED!)
    inst_d_only = IPInstance(
        c=c_obj,
        A=(d, tuple(-v for v in d)),
        b=(t_red, -t_red),
        n=n,
    )
    cced_d = build_cced_dag(inst_d_only, max_states=max_states)
    use_d_only = (cced_d.status == "infeasible")
    if use_d_only:
        cced_res = cced_d
        A_cced = inst_d_only.A
        b_cced = inst_d_only.b
    else:
        inst_full = IPInstance(
            c=c_obj,
            A=A_red_eq,
            b=b_red_eq,
            n=n,
        )
        cced_res = build_cced_dag(inst_full, max_states=max_states)
        if cced_res.status == "optimal":
            return {
                "status": "optimal",
                "x": cced_res.x,
                "objective": cced_res.objective,
                "cced_states": cced_res.total_states,
            }
        if cced_res.status != "infeasible":
            return None
        A_cced = A_red_eq
        b_cced = b_red_eq

    if not build_ideal_proof:
        return {
            "status": "infeasible",
            "trace_verified": False,
            "cced_states": cced_res.total_states,
            "cced_edges": cced_res.total_edges,
        }

    # Compile full F_2 Boolean-ideal multipliers unifying ALL branches!
    # Split 1: C_{<= k*-1} vs C_{>= k*}
    A_b1 = tuple(A) + (ones,)
    b_b1 = tuple(b) + (k_star - 1,)
    cert_b1 = compile_farkas_ideal_certificate(A_b1, b_b1, n, split.lam_le_k_minus_1)
    if cert_b1 is None:
        return None
    bridge1 = _compile_complement_bridge(ones, k_star - 1, n)

    # Inside C_{>= k*}: A_ge = A + (-ones <= -k*)
    A_ge = tuple(A) + (neg_ones,)
    b_ge = tuple(b) + (-k_star,)

    # Split 2 (on A_ge): C_{<= k*} vs C_{>= k*+1}
    A_b2 = A_ge + (neg_ones,)
    b_b2 = b_ge + (-(k_star + 1),)
    cert_b2 = compile_farkas_ideal_certificate(
        A_b2, b_b2, n, (split.lam_ge_k_plus_1[0], split.lam_ge_k_plus_1[1], 0, split.lam_ge_k_plus_1[2]),
    )
    if cert_b2 is None:
        return None
    bridge2 = _compile_complement_bridge(ones, k_star, n)

    # Branch 3: A_eq = A_ge + (ones <= k*)  [i.e. a^T x = t AND sum x = k*]
    A_eq = A_ge + (ones,)
    b_eq = b_ge + (k_star,)

    # Certified row-reduction: prove T(A_eq) * (1 + r1_d * r2_d) in I_n
    # where r1_d = [d^T x <= t_red] and r2_d = [-d^T x <= -t_red]!
    # 1) T(A_eq) * (1 + r1_d) == T(A_eq + (-d <= -(t_red+1))) refuted by Farkas (1, 0, base, 0, 1)
    neg_d = tuple(-v for v in d)
    A_r1_fail = A_eq + (neg_d,)
    b_r1_fail = b_eq + (-(t_red + 1),)
    cert_r1 = compile_farkas_ideal_certificate(A_r1_fail, b_r1_fail, n, (1, 0, base, 0, 1))
    if cert_r1 is None:
        return None
    bridge_d1 = _compile_complement_bridge(d, t_red, n)

    # 2) T(A_eq + (d <= t_red)) * (1 + r2_d) == T(A_eq + (d <= t_red) + (d <= t_red - 1))
    # Even simpler: T(A_eq) * (1 + r2_d) == T(A_eq + (d <= t_red - 1)) refuted by Farkas (0, 1, 0, base, 1)
    A_r2_fail = A_eq + (d,)
    b_r2_fail = b_eq + (t_red - 1,)
    cert_r2 = compile_farkas_ideal_certificate(A_r2_fail, b_r2_fail, n, (0, 1, 0, base, 1))
    if cert_r2 is None:
        return None
    bridge_d2 = _compile_complement_bridge(d, t_red - 1, n)

    # 3) Compile CCED certificate on (A_cced, b_cced)
    cert_cced = compile_cced_ideal_certificate(A_cced, b_cced, n, cced_res)
    if cert_cced is None or not cert_cced.get("trace_verified"):
        return None

    # Combine all verified F_2 input multiplier vectors in a single F2Circuit!
    out_circuit, _, _, t_a_sem, _ = build_bip_predicate_circuit(A, b)

    def _imp(cert_obj: dict) -> dict[int, int]:
        roots = [cert_obj["target_sem"]] + list(cert_obj["input_multipliers"])
        return copy_f2_nodes(cert_obj["circuit"], out_circuit, roots)

    def _imp_bridge(br_obj: dict) -> dict[int, int]:
        roots = [br_obj["c_le_sem"], br_obj["c_ge_sem"]] + list(br_obj["input_multipliers"])
        return copy_f2_nodes(br_obj["circuit"], out_circuit, roots)

    m_b1 = _imp(cert_b1)
    m_br1 = _imp_bridge(bridge1)
    m_b2 = _imp(cert_b2)
    m_br2 = _imp_bridge(bridge2)
    m_r1 = _imp(cert_r1)
    m_bd1 = _imp_bridge(bridge_d1)
    m_r2 = _imp(cert_r2)
    m_bd2 = _imp_bridge(bridge_d2)
    m_cced = _imp(cert_cced)

    c_le1 = m_br1[bridge1["c_le_sem"]]
    c_ge1 = m_br1[bridge1["c_ge_sem"]]
    c_le2 = m_br2[bridge2["c_le_sem"]]
    c_ge2 = m_br2[bridge2["c_ge_sem"]]
    d_le = m_bd1[bridge_d1["c_le_sem"]]    # [d^T x <= t_red]
    d_gt = m_bd1[bridge_d1["c_ge_sem"]]    # [-d^T x <= -(t_red+1)]
    d_lt = m_bd2[bridge_d2["c_le_sem"]]    # [d^T x <= t_red - 1]
    d_ge = m_bd2[bridge_d2["c_ge_sem"]]    # [-d^T x <= -t_red]

    t_ge = out_circuit.mul(t_a_sem, c_ge1)
    t_eq = out_circuit.mul(t_ge, c_le2)

    assert m_b1[cert_b1["target_sem"]] == out_circuit.mul(t_a_sem, c_le1)
    assert m_b2[cert_b2["target_sem"]] == out_circuit.mul(t_ge, c_ge2)
    assert m_r1[cert_r1["target_sem"]] == out_circuit.mul(t_eq, d_gt)
    assert m_r2[cert_r2["target_sem"]] == out_circuit.mul(t_eq, d_lt)
    if use_d_only:
        assert m_cced[cert_cced["target_sem"]] == out_circuit.mul(d_le, d_ge)
    else:
        t_cced_expected = out_circuit.mul(out_circuit.mul(out_circuit.mul(d_le, d_ge), c_le2), c_ge1)
        assert m_cced[cert_cced["target_sem"]] == t_cced_expected

    # Algebraic identity in F_2[x]:
    # 1) T_eq = T_eq*(1 + d_le + d_gt) + T_eq*d_gt + T_eq*d_le*(1 + d_lt + d_ge) + T_eq*d_le*d_lt + T_eq*d_le*d_ge
    #    where T_eq*d_le*d_ge is a multiple of cert_cced["target_sem"] (exact factor = T_eq if use_d_only else T_a)!
    #    Wait: when !use_d_only, T_eq = T_a * c_ge1 * c_le2, and T_cced = d_le * d_ge * c_le2 * c_ge1,
    #    so T_eq * d_le * d_ge = T_a * (c_ge1 * c_le2 * d_le * d_ge) = T_a * T_cced (EXACTLY, since c_ge1^2 etc. not even needed!)
    # 2) T_ge = T_ge*(1 + c_le2 + c_ge2) + T_ge*c_ge2 + T_eq
    # 3) T_a  = T_a*(1 + c_le1 + c_ge1) + T_a*c_le1 + T_ge
    out_mults: list[int] = []
    for i in range(n):
        # T_eq multipliers:
        q_eq = out_circuit.add_many((
            out_circuit.mul(t_eq, m_bd1[bridge_d1["input_multipliers"][i]]),
            m_r1[cert_r1["input_multipliers"][i]],
            out_circuit.mul(out_circuit.mul(t_eq, d_le), m_bd2[bridge_d2["input_multipliers"][i]]),
            out_circuit.mul(d_le, m_r2[cert_r2["input_multipliers"][i]]),
            out_circuit.mul(t_eq if use_d_only else t_a_sem, m_cced[cert_cced["input_multipliers"][i]]),
        ))
        # T_ge multipliers:
        q_ge = out_circuit.add_many((
            out_circuit.mul(t_ge, m_br2[bridge2["input_multipliers"][i]]),
            m_b2[cert_b2["input_multipliers"][i]],
            q_eq,
        ))
        # T_a multipliers:
        q_a = out_circuit.add_many((
            out_circuit.mul(t_a_sem, m_br1[bridge1["input_multipliers"][i]]),
            m_b1[cert_b1["input_multipliers"][i]],
            q_ge,
        ))
        out_mults.append(q_a)

    total_trace_lines = (
        cert_b1["trace_lines"] + len(bridge1["trace"].lines)
        + cert_b2["trace_lines"] + len(bridge2["trace"].lines)
        + cert_r1["trace_lines"] + len(bridge_d1["trace"].lines)
        + cert_r2["trace_lines"] + len(bridge_d2["trace"].lines)
        + cert_cced["trace_lines"]
    )
    return {
        "status": "infeasible",
        "circuit": out_circuit,
        "trace_verified": True,
        "target_sem": t_a_sem,
        "input_multipliers": out_mults,
        "total_gates": out_circuit.gate_count(out_mults + [t_a_sem]),
        "trace_lines": total_trace_lines,
        "cced_states": cced_res.total_states,
        "cced_edges": cced_res.total_edges,
        "base": base,
        "k_star": k_star,
    }


# ---------------------------------------------------------------------------
# Component 3: Local Symbolic GF(2) Affine Extraction + Gaussian Elimination
# ---------------------------------------------------------------------------

def compile_gf2_symbolic_extraction_certificate(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
    max_block_vars: int = 4,
    build_ideal_proof: bool = True,
) -> dict | None:
    """Extract implied F_2 affine equations from small-support BIP row groups
    via local symbolic elimination and refute via GF(2) Gaussian elimination,
    compiling a verified `IdealProofTrace` over F_2.

    Refutes arbitrary-treewidth grid/expander 3-XOR / Tseitin 3-SAT BIPs in
    polynomial time even when LP relaxation is fractional and integer SNF = [I|0].
    """
    m = len(A)
    if m == 0 or n == 0:
        return None

    # Group rows by exact variable support (for support size 1..max_block_vars)
    groups: dict[tuple[int, ...], list[int]] = {}
    for j in range(m):
        supp = tuple(i for i, v in enumerate(A[j]) if v != 0)
        if 1 <= len(supp) <= max_block_vars:
            groups.setdefault(supp, []).append(j)

    if not groups:
        return None

    # For each small-support group S, find all feasible local assignments and
    # compute all F_2 affine equations (coeff_mask, rhs_bit) satisfied by them!
    extracted: list[tuple[tuple[int, ...], list[int], int, int, dict[int, int]]] = []
    # Each entry: (supp_vars, row_ids, coeff_mask_on_supp, rhs_bit, fail_row_witness_map)
    for supp, rids in sorted(groups.items()):
        k = len(supp)
        feas_masks: list[int] = []
        fail_witness: dict[int, int] = {}
        for mask in range(1 << k):
            bad_r = -1
            for rj in rids:
                lhs = sum(A[rj][supp[pos]] * ((mask >> pos) & 1) for pos in range(k))
                if lhs > b[rj]:
                    bad_r = rj
                    break
            if bad_r >= 0:
                fail_witness[mask] = bad_r
            else:
                feas_masks.append(mask)

        if not feas_masks:
            # Local contradiction right on this <=4-var group!
            extracted.append((supp, rids, 0, 1, fail_witness))
            break

        # Find basis of affine equations c . x_S = rhs (mod 2) holding on all feas_masks
        # Shift by first feasible point x0: linear space of c with c . (x ^ x0) = 0
        x0 = feas_masks[0]
        diffs = [fm ^ x0 for fm in feas_masks[1:]]
        # Find nullspace of `diffs` in F_2^k (k <= 4, so just scan all 2^k - 1 nonzero c!)
        basis_eqs: list[tuple[int, int]] = []
        pivs: dict[int, int] = {}
        for cmask in range(1, 1 << k):
            if all(((cmask & d_m).bit_count() & 1) == 0 for d_m in diffs):
                # Reduce cmask against existing local basis
                tmp = cmask
                while tmp:
                    lsb = (tmp & -tmp).bit_length() - 1
                    if lsb in pivs:
                        tmp ^= pivs[lsb]
                    else:
                        pivs[lsb] = tmp
                        rhs_bit = (cmask & x0).bit_count() & 1
                        basis_eqs.append((cmask, rhs_bit))
                        break
        for cmask, rhs_bit in basis_eqs:
            extracted.append((supp, rids, cmask, rhs_bit, fail_witness))

    if not extracted:
        return None

    # Run GF(2) Gaussian elimination over all extracted equations tracking exact row combos
    # Represent each equation as integer bitmask: bits 0..n-1 = variable coeffs, bit n = rhs_bit
    pivots: dict[int, tuple[int, int]] = {}  # col -> (eq_vec, combo_bitmask)
    contradiction_combo: int | None = None

    for eq_idx, (supp, _, cmask, rhs_bit, _) in enumerate(extracted):
        vec = 0
        for pos, v in enumerate(supp):
            if (cmask >> pos) & 1:
                vec |= 1 << v
        if rhs_bit:
            vec |= 1 << n
        combo = 1 << eq_idx

        while vec:
            lsb = (vec & -vec).bit_length() - 1
            if lsb == n:
                # 0 == 1 contradiction!
                contradiction_combo = combo
                break
            if lsb in pivots:
                p_vec, p_combo = pivots[lsb]
                vec ^= p_vec
                combo ^= p_combo
            else:
                pivots[lsb] = (vec, combo)
                break
        if contradiction_combo is not None:
            break

    if contradiction_combo is None:
        return None

    used_indices = [i for i in range(len(extracted)) if (contradiction_combo >> i) & 1]
    if not build_ideal_proof:
        return {
            "status": "infeasible",
            "trace_verified": False,
            "used_equations": len(used_indices),
        }

    # Compile deterministic verified `IdealProofTrace`!
    circuit = F2Circuit(n)
    trace = IdealProofTrace(circuit)
    t_wire, row_wires, and_gids, row_gids = _build_bip_rows_with_gates(circuit, trace, A, b)
    if t_wire == circuit.zero:
        return {
            "status": "infeasible",
            "circuit": circuit,
            "trace": trace,
            "trace_verified": True,
            "target_wire": circuit.zero,
            "target_sem": circuit.zero,
            "input_multipliers": [circuit.zero] * n,
            "total_gates": 0,
            "trace_lines": 0,
            "used_equations": len(used_indices),
        }
    t_implies_row = _prove_and_tree_implies_rows(circuit, trace, t_wire, row_wires, and_gids)
    zero_seed = trace.zero_line()

    # For each used affine equation (supp, rids, cmask, rhs_bit, fail_witness),
    # certify T_wire * (sum_{v in active} x_v + rhs_bit) in I_ext!
    # Proof: sum over all masks m in {0,1}^k where (cmask . m) != rhs_bit of:
    #   T_wire * delta_m(x_S) in I_ext   (proved via `_prove_row_fails_under_bag`!)
    # Because on {0,1}^k, sum_{m: c.m != rhs} delta_m(x_S) == (c . x_S + rhs_bit) in F_2[x_S]!
    eq_trace_lines: list[tuple[int, int]] = []  # (affine_poly_node, trace_line)
    # Also cache T_wire * delta_m(x_S) per (supp, mask)
    mask_ref_cache: dict[tuple[tuple[int, ...], int], int] = {}

    for eq_idx in used_indices:
        supp, _, cmask, rhs_bit, fail_witness = extracted[eq_idx]
        k = len(supp)
        supp_list = list(supp)

        # Build affine polynomial node P_eq = sum_{pos: cmask_pos} x_{supp[pos]} + rhs_bit
        aff_node = circuit.const(rhs_bit)
        for pos, v in enumerate(supp):
            if (cmask >> pos) & 1:
                aff_node = circuit.add(aff_node, circuit.inputs[v])

        # Sum T_wire * delta_m over all failing masks m with (cmask . m) != rhs_bit
        acc_line = zero_seed
        for mask in range(1 << k):
            if ((cmask & mask).bit_count() & 1) == rhs_bit:
                continue
            cache_key = (supp, mask)
            if cache_key not in mask_ref_cache:
                rj = fail_witness[mask]
                ind = _lit_prod_and_step(circuit, supp_list, mask)
                mask_ref_cache[cache_key] = _prove_row_fails_under_bag(
                    circuit, trace, t_wire, t_implies_row[rj],
                    row_wires[rj], row_gids[rj], supp, mask, ind,
                )
            acc_line = trace.add_lines(acc_line, mask_ref_cache[cache_key])

        # Because k <= 4, `RING_REWRITE` with opaque_atoms=(t_wire,) has at most 1 + 4 = 5 leaves!
        eq_line = trace.rewrite(
            acc_line,
            circuit.mul(t_wire, aff_node),
            opaque_atoms=(t_wire,),
        )
        eq_trace_lines.append((aff_node, eq_line))

    return _finish_gf2_trace_cleanly(
        circuit, trace, t_wire, zero_seed, extracted, used_indices, eq_trace_lines, n,
    )


def _finish_gf2_trace_cleanly(
    circuit: F2Circuit,
    trace: IdealProofTrace,
    t_wire: int,
    zero_seed: int,
    extracted: list[tuple[tuple[int, ...], list[int], int, int, dict[int, int]]],
    used_indices: list[int],
    eq_trace_lines: list[tuple[int, int]],
    n: int,
) -> dict:
    """Complete the O(m_used * log n + n) segment-tree XOR cancellation to T_wire."""
    lin_seg = _XorSegmentTree(circuit, trace, n + 1)
    leaf_parity = [0] * (n + 1)
    leaf_slot_wire = [circuit.inputs[i] for i in range(n)] + [circuit.one]
    # Invariant: leaf_norm_line[s] proves lin_seg.leaf(s) + (leaf_slot_wire[s] if leaf_parity[s] else 0) in I_ext
    leaf_norm_line = [zero_seed] * (n + 1)
    acc_total_line = zero_seed  # proves T_wire * lin_seg.root in I_ext

    for eq_idx, (aff_node, eq_line) in zip(used_indices, eq_trace_lines):
        supp, _, cmask, rhs_bit, _ = extracted[eq_idx]
        terms: list[tuple[int, int]] = []
        for pos, v in enumerate(supp):
            if (cmask >> pos) & 1:
                terms.append((v, circuit.inputs[v]))
        if rhs_bit:
            terms.append((n, circuit.one))

        root_before = lin_seg.root
        step_delta_line = zero_seed
        prev_r = root_before
        term_acc_node = circuit.zero
        for slot_idx, w_node in terms:
            old_l, new_l, l_upd, r_upd = lin_seg.xor_into_leaf_certified(slot_idx, w_node)
            # Update leaf_norm_line[slot_idx]:
            # old_l + (w if p else 0) in I_ext  AND  new_l + old_l + w in I_ext
            # -> new_l + (0 if p else w) in I_ext!
            old_p = leaf_parity[slot_idx]
            new_p = old_p ^ 1
            leaf_parity[slot_idx] = new_p
            new_expected = w_node if new_p else circuit.zero
            leaf_norm_line[slot_idx] = trace.rewrite(
                trace.add_lines(leaf_norm_line[slot_idx], l_upd),
                circuit.add(new_l, new_expected),
                opaque_atoms=(new_l, old_l, w_node),
            )

            new_r = lin_seg.root
            new_term_acc = circuit.add(term_acc_node, w_node)
            step_delta_line = trace.rewrite(
                trace.add_lines(step_delta_line, r_upd),
                circuit.add(circuit.add(new_r, root_before), new_term_acc),
                opaque_atoms=(new_r, prev_r, root_before, term_acc_node, w_node),
            )
            prev_r = new_r
            term_acc_node = new_term_acc

        root_after = lin_seg.root
        step_delta_eq = trace.rewrite(
            step_delta_line,
            circuit.add(circuit.add(root_after, root_before), aff_node),
            opaque_atoms=(root_after, root_before) + tuple(w for _, w in terms if w != circuit.one),
        )
        acc_total_line = trace.rewrite(
            trace.add_lines(
                acc_total_line,
                trace.add_lines(trace.scale(t_wire, step_delta_eq), eq_line),
            ),
            circuit.mul(t_wire, root_after),
            opaque_atoms=(t_wire, root_after, root_before, aff_node),
        )

    assert all(leaf_parity[i] == 0 for i in range(n)) and leaf_parity[n] == 1

    # Bottom-up on `lin_seg`: prove lin_seg.tree[pos] == const(1 if n in subtree else 0) in I_ext!
    def _eval_seg_const(pos: int, lo: int, hi: int) -> tuple[int, int]:
        """Return (const_bit, line proving lin_seg.tree[pos] + const_bit in I_ext)."""
        if lo >= n + 1:
            assert lin_seg.tree[pos] == circuit.zero
            return 0, zero_seed
        if hi - lo == 1:
            bit_v = leaf_parity[lo]
            return bit_v, leaf_norm_line[lo]
        mid = (lo + hi) // 2
        lb, ll = _eval_seg_const(2 * pos, lo, mid)
        rb, rl = _eval_seg_const(2 * pos + 1, mid, hi)
        lw = lin_seg.tree[2 * pos]
        rw = lin_seg.tree[2 * pos + 1]
        pw, p_ax = lin_seg._xor_gate(lw, rw)
        assert pw == lin_seg.tree[pos]
        pb = lb ^ rb
        ln = trace.rewrite(
            trace.add_lines(p_ax, trace.add_lines(ll, rl)),
            circuit.add(pw, circuit.const(pb)),
            opaque_atoms=(pw, lw, rw),
        )
        return pb, ln

    root_bit, root_is_one = _eval_seg_const(1, 0, lin_seg.size)
    assert root_bit == 1
    # Combine T_wire * root + T_wire * (root + 1) = T_wire!
    final_line = trace.rewrite(
        trace.add_lines(acc_total_line, trace.scale(t_wire, root_is_one)),
        t_wire,
        opaque_atoms=(t_wire, lin_seg.root),
    )
    assert trace.lines[final_line].node == t_wire
    assert trace.verify(), "GF(2) symbolic extraction trace failed verify"
    _, q_inputs, r_gates = trace.extract_multipliers(final_line)
    target_sem = circuit.semantic_of(t_wire)
    input_multipliers = project_f2_to_input_multipliers(circuit, target_sem, q_inputs, r_gates)
    return {
        "status": "infeasible",
        "circuit": circuit,
        "trace": trace,
        "trace_verified": True,
        "target_wire": t_wire,
        "target_sem": target_sem,
        "final_line": final_line,
        "input_multipliers": input_multipliers,
        "total_gates": circuit.gate_count(input_multipliers + [target_sem]),
        "trace_lines": len(trace.lines),
        "used_equations": len(used_indices),
    }


# ---------------------------------------------------------------------------
# Stage-4 Explicit Separation Families (For Exact Proofs & Verification)
# ---------------------------------------------------------------------------

def make_shifted_ternary_family(k: int) -> IPInstance:
    """Explicit Stage-4 separation family F_k (k >= 3, n = 2k, L = Theta(k^2)).

    a_i = (3^{2k+1} + 1) + 3^{i-1}  for i = 1..2k,
    t   = k*(3^{2k+1} + 1) + 2*3^k.

    Proved properties:
    - Infeasible, LP-feasible, gcd_{i in V} a_i = 1 for EVERY half-size subset V.
    - Every exact partial-sum / overlap DAG (under EVERY permutation pi in S_{2k})
      has >= 2^k - 2 = 2^{Omega(sqrt(L))} live states at the halfway cut!
    - Certified Split-and-Reduce + CCED refutes F_k in O(k) states and poly(L)
      verified `IdealProofTrace` lines!
    """
    if k < 2:
        raise ValueError("k must be >= 2")
    n = 2 * k
    base = 3 ** (2 * k + 1) + 1
    a = tuple(base + 3 ** i for i in range(n))
    t = k * base + 2 * (3 ** k)
    return IPInstance(
        c=tuple(0 for _ in range(n)),
        A=(a, tuple(-v for v in a)),
        b=(t, -t),
        n=n,
    )


def make_grid_3xor_3sat_family(r: int) -> IPInstance:
    """Explicit Stage-4 family H_r: 3-SAT BIP encoding of unsatisfiable 3-XOR on an
    r x r toroidal degree-3 brickwall graph (n = 3*r^2/2 or 3*r^2 variables).

    Uses a clean 3-regular bipartite graph on 2*r^2 vertices (two r x r layers A, B)
    with edges connecting (i,j)_A to (i,j)_B, ((i+1)%r, j)_B, and (i, (j+1)%r)_B:
    - Exact 3-regular graph: 2*r^2 vertices, 3*r^2 edges (variables).
    - Every vertex v has degree 3 -> 4 three-literal clauses encoding XOR(e1,e2,e3) = p_v.
    - Set p_v = 1 on vertex (0,0)_A and p_v = 0 on all other vertices -> sum(p_v) = 1 (mod 2),
      so UNSATISFIABLE!
    - LP relaxation is FEASIBLE (x_e = 1/2 satisfies every 3-literal clause >= 1 since 3/2 >= 1!).
    - Every clause is an inequality (no equality rows -> SNF/Mod-q blind!).
    - Treewidth is Omega(r); exact partial-sum DAGs are 2^{Omega(r)}.
    - Certified GF(2) symbolic extraction refutes H_r in O(r^4) verified `IdealProofTrace` lines!
    """
    if r < 2:
        raise ValueError("r must be >= 2")
    # Variables: 3*r^2 edges: (i, j, d) for i in 0..r-1, j in 0..r-1, d in {0,1,2}
    # d=0: (i,j)_A -- (i,j)_B
    # d=1: (i,j)_A -- ((i+1)%r, j)_B
    # d=2: (i,j)_A -- (i, (j+1)%r)_B
    n = 3 * r * r

    def eid(i: int, j: int, d: int) -> int:
        return ((i % r) * r + (j % r)) * 3 + d

    rows: list[tuple[int, ...]] = []
    rhs: list[int] = []

    def add_3xor_clauses(vars3: tuple[int, int, int], parity: int) -> None:
        # Encode x_a ^ x_b ^ x_c = parity via the 4 forbidden assignments (where XOR != parity).
        # Forbidden assignment (b0, b1, b2) is ruled out by:
        # sum_{t: bt=1} x_t + sum_{t: bt=0} (1 - x_t) <= 2
        # i.e. sum_{t: bt=1} x_t - sum_{t: bt=0} x_t <= 2 - (#zeros)
        for mask in range(8):
            b0, b1, b2 = mask & 1, (mask >> 1) & 1, (mask >> 2) & 1
            if (b0 ^ b1 ^ b2) == parity:
                continue
            row = [0] * n
            zeros = 0
            for v, bv in zip(vars3, (b0, b1, b2)):
                if bv == 1:
                    row[v] = 1
                else:
                    row[v] = -1
                    zeros += 1
            rows.append(tuple(row))
            rhs.append(2 - zeros)

    for i in range(r):
        for j in range(r):
            # Vertex (i, j)_A
            va_edges = (eid(i, j, 0), eid(i, j, 1), eid(i, j, 2))
            p_a = 1 if (i == 0 and j == 0) else 0
            add_3xor_clauses(va_edges, p_a)
            # Vertex (i, j)_B
            vb_edges = (eid(i, j, 0), eid(i - 1, j, 1), eid(i, j - 1, 2))
            add_3xor_clauses(vb_edges, 0)

    return IPInstance(
        c=tuple(0 for _ in range(n)),
        A=tuple(rows),
        b=tuple(rhs),
        n=n,
    )
