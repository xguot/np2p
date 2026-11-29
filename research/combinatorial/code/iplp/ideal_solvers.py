"""Compositional Boolean-ideal compilers for equality, treewidth, and carry-ideal BIPs.

Each compiler constructs deterministic proofs checked by `IdealProofTrace.verify()`
and/or exact arithmetic certificates over finite-bit integer/Boolean structures:

1. Exact equality contradiction extraction (`extract_equality_system`,
   `find_mod_q_equality_contradiction`) via finite-field Gaussian elimination
   and integer Smith Normal Form row-multiplier extraction, compiled into verified
   input-only `F2Circuit` Boolean-ideal multipliers via a 1-bit comparator
   dichotomy (`compile_mod_q_equality_certificate`).
2. Greedy min-fill tree decomposition, exact DP solver, and compositional bag-by-bag
   `IdealProofTrace` refutation compiler (`compile_treewidth_bip`).
3. Deterministic tiny-prime carry-ideal reduction over `F_p` for `2N < p < 4N`
   (`TinyPrimeCarryIdeal`), converting arbitrary-bit equality systems into an
   equivalent system over an `O(log n)`-bit prime field.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import gcd, isqrt

from .ideal_circuits import (
    BitSliceBuilder,
    CertifiedBitAlgebra,
    F2Circuit,
    IdealProofTrace,
    _prove_and_tree_implies_rows,
    build_bip_predicate_circuit,
    compile_farkas_ideal_certificate,
    project_f2_to_input_multipliers,
)
from .model import IPInstance
from .verifier import verify_feasible


# ---------------------------------------------------------------------------
# Shared DAG Helpers
# ---------------------------------------------------------------------------

def copy_f2_nodes(
    src: F2Circuit,
    dst: F2Circuit,
    roots: list[int],
    node_map: dict[int, int] | None = None,
) -> dict[int, int]:
    """Copy reachable input-only nodes from `src` into `dst` preserving DAG sharing."""
    if src.num_inputs != dst.num_inputs:
        raise ValueError("input counts must match when copying F2Circuit DAGs")
    if node_map is None:
        node_map = {
            src.zero: dst.zero,
            src.one: dst.one,
        }
        for i in range(src.num_inputs):
            node_map[src.inputs[i]] = dst.inputs[i]
    for nid in src.reachable(roots):
        if nid in node_map:
            continue
        spec = src.nodes[nid]
        kind = spec[0]
        if kind == "const":
            node_map[nid] = dst.const(spec[1])
        elif kind == "var":
            if spec[1] >= src.num_inputs:
                raise ValueError("copy_f2_nodes only supports input-only circuits")
            node_map[nid] = dst.inputs[spec[1]]
        elif kind == "add":
            node_map[nid] = dst.add(node_map[spec[1]], node_map[spec[2]])
        else:
            node_map[nid] = dst.mul(node_map[spec[1]], node_map[spec[2]])
    return node_map


# ---------------------------------------------------------------------------
# Equality Extraction and Mod-q Contradiction Finder
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EqualityRow:
    """Certified equality E_r x = d_r backed by opposing BIP inequality rows."""
    coeffs: tuple[int, ...]
    rhs: int
    pos_row: int
    pos_mult: int
    neg_row: int
    neg_mult: int


@dataclass(frozen=True)
class ModQContradiction:
    """Certified integer combination y^T E = q*w, y^T d = q*Q* + rem (1 <= rem < q)."""
    lam_le: tuple[int, ...]
    lam_ge: tuple[int, ...]
    w: tuple[int, ...]
    q: int
    q_star: int
    rem: int


def extract_equality_system(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
) -> list[EqualityRow]:
    """Extract explicit opposing-pair equalities from Ax <= b."""
    m = len(A)
    if m == 0:
        return []
    n = len(A[0])

    # Group normalized directions ignoring overall sign
    groups: dict[tuple[tuple[int, ...], int], list[tuple[int, int, int]]] = {}
    for j in range(m):
        row = A[j]
        rhs = int(b[j])
        first_nz = -1
        for i, v in enumerate(row):
            if v != 0:
                first_nz = i
                break
        if first_nz < 0:
            continue
        sign = 1 if row[first_nz] > 0 else -1
        g = abs(rhs)
        for v in row:
            g = gcd(g, abs(v))
        if g == 0:
            g = 1
        norm_vec = tuple((sign * int(v)) // g for v in row)
        norm_rhs = (sign * rhs) // g
        key = (norm_vec, norm_rhs)
        groups.setdefault(key, []).append((j, sign, g))

    eq_rows: list[EqualityRow] = []
    for (norm_vec, norm_rhs), entries in groups.items():
        pos_list = [(j, mult) for j, sign, mult in entries if sign > 0]
        neg_list = [(j, mult) for j, sign, mult in entries if sign < 0]
        if not pos_list or not neg_list:
            continue
        j_pos, g_pos = pos_list[0]
        j_neg, g_neg = neg_list[0]
        d = gcd(g_pos, g_neg)
        mult_pos = g_neg // d
        mult_neg = g_pos // d
        coeffs = tuple(mult_pos * int(v) for v in A[j_pos])
        rhs = mult_pos * int(b[j_pos])
        assert len(coeffs) == n
        eq_rows.append(EqualityRow(
            coeffs=coeffs,
            rhs=rhs,
            pos_row=j_pos,
            pos_mult=mult_pos,
            neg_row=j_neg,
            neg_mult=mult_neg,
        ))
    return eq_rows


def _center_mod_p(val: int, p: int) -> int:
    v = val % p
    if v > p // 2:
        v -= p
    return v


def _find_gf_p_contradiction(
    E: list[list[int]],
    d: list[int],
    p: int,
) -> tuple[list[int], list[int], int, int, int] | None:
    """Return integer multipliers y with y^T E == p*w and p nmid y^T d, if one exists."""
    k = len(E)
    if k == 0:
        return None
    n = len(E[0])
    mat = [[val % p for val in row] for row in E]
    rhs = [val % p for val in d]
    u_mat = [[1 if r == c else 0 for c in range(k)] for r in range(k)]

    piv_row = 0
    for col in range(n):
        if piv_row >= k:
            break
        hit = -1
        for r in range(piv_row, k):
            if mat[r][col] % p != 0:
                hit = r
                break
        if hit < 0:
            continue
        if hit != piv_row:
            mat[piv_row], mat[hit] = mat[hit], mat[piv_row]
            rhs[piv_row], rhs[hit] = rhs[hit], rhs[piv_row]
            u_mat[piv_row], u_mat[hit] = u_mat[hit], u_mat[piv_row]
        inv_p = pow(mat[piv_row][col], p - 2, p)
        mat[piv_row] = [(v * inv_p) % p for v in mat[piv_row]]
        rhs[piv_row] = (rhs[piv_row] * inv_p) % p
        u_mat[piv_row] = [(v * inv_p) % p for v in u_mat[piv_row]]
        for r in range(k):
            if r == piv_row or mat[r][col] == 0:
                continue
            fac = mat[r][col]
            mat[r] = [(a - fac * b) % p for a, b in zip(mat[r], mat[piv_row])]
            rhs[r] = (rhs[r] - fac * rhs[piv_row]) % p
            u_mat[r] = [(a - fac * b) % p for a, b in zip(u_mat[r], u_mat[piv_row])]
        piv_row += 1

    for r in range(k):
        if any(v % p != 0 for v in mat[r]) or (rhs[r] % p) == 0:
            continue
        y = [_center_mod_p(v, p) for v in u_mat[r]]
        col_sum = [sum(y[row_i] * E[row_i][col] for row_i in range(k)) for col in range(n)]
        rhs_sum = sum(y[row_i] * d[row_i] for row_i in range(k))
        if all(cs % p == 0 for cs in col_sum) and (rhs_sum % p) != 0:
            w = [cs // p for cs in col_sum]
            q_star, rem = divmod(rhs_sum, p)
            return y, w, p, q_star, rem
    return None


def _find_snf_contradiction(
    E: list[list[int]],
    d: list[int],
    max_entry_bits: int = 4096,
) -> tuple[list[int], list[int], int, int, int] | None:
    """Compute bounded exact Smith Normal Form on E to detect arbitrary modulus q >= 2."""
    k = len(E)
    if k == 0:
        return None
    n = len(E[0])
    R = [list(row) for row in E]
    U = [[1 if r == c else 0 for c in range(k)] for r in range(k)]
    d_cur = list(d)

    def exceeds_bound() -> bool:
        for row in R:
            for v in row:
                if v.bit_length() > max_entry_bits:
                    return True
        for row in U:
            for v in row:
                if v.bit_length() > max_entry_bits:
                    return True
        return False

    t = 0
    while t < k and t < n:
        # Find smallest nonzero pivot in R[t:, t:]
        best_val = None
        best_pos = None
        for i in range(t, k):
            for j in range(t, n):
                v = abs(R[i][j])
                if v != 0 and (best_val is None or v < best_val):
                    best_val = v
                    best_pos = (i, j)
        if best_pos is None:
            break
        pi, pj = best_pos
        if pi != t:
            R[t], R[pi] = R[pi], R[t]
            U[t], U[pi] = U[pi], U[t]
            d_cur[t], d_cur[pi] = d_cur[pi], d_cur[t]
        if pj != t:
            for i in range(k):
                R[i][t], R[i][pj] = R[i][pj], R[i][t]
        if R[t][t] < 0:
            R[t] = [-v for v in R[t]]
            U[t] = [-v for v in U[t]]
            d_cur[t] = -d_cur[t]

        piv = R[t][t]
        # Eliminate column t below row t
        changed = False
        for i in range(t + 1, k):
            if R[i][t] != 0:
                q_div = R[i][t] // piv
                if R[i][t] < 0 and R[i][t] % piv != 0:
                    q_div = -(abs(R[i][t]) // piv)
                R[i] = [a - q_div * b for a, b in zip(R[i], R[t])]
                U[i] = [a - q_div * b for a, b in zip(U[i], U[t])]
                d_cur[i] -= q_div * d_cur[t]
                changed = True
        # Eliminate row t right of column t
        for j in range(t + 1, n):
            if R[t][j] != 0:
                q_div = R[t][j] // piv
                if R[t][j] < 0 and R[t][j] % piv != 0:
                    q_div = -(abs(R[t][j]) // piv)
                for i in range(t, k):
                    R[i][j] -= q_div * R[i][t]
                changed = True
        if exceeds_bound():
            return None
        if changed:
            continue

        # Check if piv divides all remaining submatrix entries
        bad_row = -1
        for i in range(t + 1, k):
            for j in range(t + 1, n):
                if R[i][j] % piv != 0:
                    bad_row = i
                    break
            if bad_row >= 0:
                break
        if bad_row >= 0:
            R[t] = [a + b for a, b in zip(R[t], R[bad_row])]
            U[t] = [a + b for a, b in zip(U[t], U[bad_row])]
            d_cur[t] += d_cur[bad_row]
            continue

        t += 1

    # Inspect U rows against E and d
    for r in range(k):
        y = U[r]
        col_sum = [sum(y[row_i] * E[row_i][col] for row_i in range(k)) for col in range(n)]
        rhs_sum = sum(y[row_i] * d[row_i] for row_i in range(k))
        if all(v == 0 for v in col_sum):
            if rhs_sum != 0:
                if rhs_sum > 0:
                    y = [-v for v in y]
                    rhs_sum = -rhs_sum
                return y, [0] * n, 0, rhs_sum, 0
            continue
        q = abs(R[r][r]) if r < n and R[r][r] != 0 else 0
        if q >= 2 and all(cs % q == 0 for cs in col_sum) and (rhs_sum % q) != 0:
            w = [cs // q for cs in col_sum]
            q_star, rem = divmod(rhs_sum, q)
            return y, w, q, q_star, rem
    return None


def find_mod_q_equality_contradiction(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    small_primes: tuple[int, ...] = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31),
) -> ModQContradiction | None:
    """Find certified Farkas row combinations proving y^T E = q*w, y^T d != 0 (mod q)."""
    eq_rows = extract_equality_system(A, b)
    if not eq_rows:
        return None
    m = len(A)
    E = [list(er.coeffs) for er in eq_rows]
    d = [int(er.rhs) for er in eq_rows]

    found = None
    for p in small_primes:
        found = _find_gf_p_contradiction(E, d, p)
        if found is not None:
            break
    if found is None:
        found = _find_snf_contradiction(E, d)
    if found is None:
        return None

    y, w, q, q_star, rem = found
    lam_le = [0] * m
    lam_ge = [0] * m
    for yr, er in zip(y, eq_rows):
        if yr > 0:
            lam_le[er.pos_row] += yr * er.pos_mult
            lam_ge[er.neg_row] += yr * er.neg_mult
        elif yr < 0:
            lam_le[er.neg_row] += (-yr) * er.neg_mult
            lam_ge[er.pos_row] += (-yr) * er.pos_mult
    return ModQContradiction(
        lam_le=tuple(lam_le),
        lam_ge=tuple(lam_ge),
        w=tuple(w),
        q=q,
        q_star=q_star,
        rem=rem,
    )


def _compile_complement_bridge(
    w: tuple[int, ...],
    q_star: int,
    n: int,
) -> dict:
    """Prove 1 + C_le(x) + C_ge(x) in I_n where C_le=(wx<=q*), C_ge=(-wx<=-(q*+1))."""
    weights = [abs(v) for v in w]
    is_neg_le = [v < 0 for v in w]
    is_neg_ge = [v > 0 for v in w]
    w_tot = sum(weights)
    bj_le = q_star + sum(-v for v in w if v < 0)
    bj_ge = w_tot - 1 - bj_le
    if not (0 <= bj_le < w_tot and 0 <= bj_ge < w_tot):
        raise ValueError("complement bridge requires non-trivial threshold 0 <= bj_le < sum|w|")

    k0_row = max(1, w_tot).bit_length() + 1
    w_row = k0_row + n + 2
    width = w_row + 3

    circuit = F2Circuit(n)
    trace = IdealProofTrace(circuit)
    rb = BitSliceBuilder(circuit, trace, w_row)
    builder = BitSliceBuilder(circuit, trace, width)
    alg = CertifiedBitAlgebra(builder)

    active = [i for i in range(n) if weights[i] > 0]
    tvecs_le_s = [rb.weighted_lit_vec(weights[i], rb.literal_bit(i, is_neg_le[i])) for i in active]
    tvecs_ge_s = [rb.weighted_lit_vec(weights[i], rb.literal_bit(i, is_neg_ge[i])) for i in active]
    tvecs_le_f = [alg.pad(v) for v in tvecs_le_s]
    tvecs_ge_f = [alg.pad(v) for v in tvecs_ge_s]

    lhs_le_s = rb.build_chain(tvecs_le_s)
    comp_le_val = ((1 << w_row) - 1) - bj_le
    comp_le_s = rb.const_vec(comp_le_val)
    diff_le_s = rb.add_vecs(lhs_le_s, comp_le_s)
    c_le_wire, c_le_gid = rb._gate("not", diff_le_s.carries[w_row])

    lhs_ge_s = rb.build_chain(tvecs_ge_s)
    comp_ge_val = ((1 << w_row) - 1) - bj_ge
    comp_ge_s = rb.const_vec(comp_ge_val)
    diff_ge_s = rb.add_vecs(lhs_ge_s, comp_ge_s)
    c_ge_wire, c_ge_gid = rb._gate("not", diff_ge_s.carries[w_row])

    lhs_le_f = alg.pad(lhs_le_s)
    comp_le_f = alg.pad(comp_le_s)
    rec_le_f = builder.add_vecs(lhs_le_f, comp_le_f)
    assert rec_le_f.sum_bits[:w_row] == diff_le_s.sum_bits
    assert rec_le_f.carries[w_row] == diff_le_s.carries[w_row]

    lhs_ge_f = alg.pad(lhs_ge_s)
    comp_ge_f = alg.pad(comp_ge_s)
    rec_ge_f = builder.add_vecs(lhs_ge_f, comp_ge_f)
    assert rec_ge_f.sum_bits[:w_row] == diff_ge_s.sum_bits
    assert rec_ge_f.carries[w_row] == diff_ge_s.carries[w_row]

    # 1. Prove pad(lhs_le) == chain(tvecs_le_f), same for ge
    eq_pad_le = alg.prove_padded_chain_eq(rb, tvecs_le_s, k0_row)
    eq_pad_ge = alg.prove_padded_chain_eq(rb, tvecs_ge_s, k0_row)

    # 2. Prove chain(tvecs_le_f) + chain(tvecs_ge_f) == Const(w_tot)
    pair_sums = []
    pair_consts = []
    pair_eqs = []
    pair_flat_groups = []
    pair_const_vecs = []
    for idx_t, i in enumerate(active):
        vl = tvecs_le_f[idx_t]
        vg = tvecs_ge_f[idx_t]
        wi = weights[i]
        eq_ci = builder.prove_complementary_cancel(wi, i)
        pair_sums.append(builder.add_vecs(vl, vg).sum_bits)
        cvec = builder.const_vec(wi)
        pair_consts.append(cvec)
        pair_eqs.append(eq_ci)
        pair_flat_groups.append([vl, vg])
        pair_const_vecs.append(cvec)

    _, _, eq_pairs_to_c = alg.prove_sum_congruence(circuit.one, pair_sums, pair_consts, pair_eqs)
    _, eq_c_tot = alg.prove_const_sum_eq([weights[i] for i in active])
    eq_pairs_const = builder.prove_bitvec_eq_trans(eq_pairs_to_c, eq_c_tot)

    eq_grp_pairs = alg.prove_grouped_chain(pair_flat_groups)
    flat_pairs = [v for grp in pair_flat_groups for v in grp]
    eq_reorder = alg.prove_chain_reorder(flat_pairs, tvecs_le_f + tvecs_ge_f)
    _, _, eq_split = alg.prove_chain_split(tvecs_le_f, tvecs_ge_f)
    lhs_le_chain = builder.build_chain(tvecs_le_f)
    lhs_ge_chain = builder.build_chain(tvecs_ge_f)
    eq_c1, _ = builder.prove_add_congruence_shared(
        circuit.one, lhs_le_chain, lhs_le_f, lhs_ge_chain, eq_pad_le,
    )
    eq_c2, _ = builder.prove_add_congruence_shared(
        circuit.one, lhs_ge_chain, lhs_ge_f, lhs_le_f, eq_pad_ge,
    )
    eq_lhs_sum = builder.prove_bitvec_eq_trans(
        builder.prove_bitvec_eq_trans(
            builder.prove_bitvec_eq_trans(eq_grp_pairs, eq_pairs_const),
            builder.prove_bitvec_eq_trans(eq_reorder, eq_split),
        ),
        builder.prove_bitvec_eq_trans(eq_c1, eq_c2),
    )

    # 3. Combine (lhs_le + comp_le) + (lhs_ge + comp_ge) == (lhs_le + lhs_ge) + (comp_le + comp_ge)
    #    == Const(w_tot) + Const(comp_le + comp_ge) == Const((1 << (w_row + 1)) - 1)
    ab_s = builder.add_vecs(lhs_le_f, lhs_ge_f).sum_bits
    d4_src = [lhs_le_f, comp_le_f, lhs_ge_f, comp_ge_f]
    d4_dst = [lhs_le_f, lhs_ge_f, comp_le_f, comp_ge_f]
    eq_g_src = alg.prove_grouped_chain([[lhs_le_f, comp_le_f], [lhs_ge_f, comp_ge_f]])
    eq_r_4 = alg.prove_chain_reorder(d4_src, d4_dst)
    eq_g_dst = alg.prove_grouped_chain([[lhs_le_f, lhs_ge_f], [comp_le_f, comp_ge_f]])

    comp_le_ge_s = builder.add_vecs(comp_le_f, comp_ge_f).sum_bits
    eq_lhs_c1, _ = builder.prove_add_congruence_shared(
        circuit.one, ab_s, builder.const_vec(w_tot), comp_le_ge_s, eq_lhs_sum,
    )
    comp_sum_val = comp_le_val + comp_ge_val
    _, eq_comp_const = alg.prove_const_add_eq(comp_le_val, comp_ge_val)
    eq_lhs_c2, _ = builder.prove_add_congruence_shared(
        circuit.one, comp_le_ge_s, builder.const_vec(comp_sum_val), builder.const_vec(w_tot), eq_comp_const,
    )
    all_ones_val = (1 << (w_row + 1)) - 1
    _, eq_fin_const = alg.prove_const_add_eq(w_tot, comp_sum_val)
    assert w_tot + comp_sum_val == all_ones_val

    eq_diff_sum_all = builder.prove_bitvec_eq_trans(
        builder.prove_bitvec_eq_trans(
            builder.prove_bitvec_eq_trans(eq_g_src, eq_r_4),
            builder.prove_bitvec_eq_trans(eq_g_dst, eq_lhs_c1),
        ),
        builder.prove_bitvec_eq_trans(eq_lhs_c2, eq_fin_const),
    )

    # 4. At bits 0..w_row-1: eq_diff_sum_all[k] proves rec_diff.sum_bits[k] == 1 in I_ext!
    #    Use comp_eq_carry inductively to prove carry_{w_row} of (rec_le + rec_ge) == 0 in I_ext!
    d_le_sum = rec_le_f.sum_bits
    d_ge_sum = rec_ge_f.sum_bits
    rec_sum_all = builder.add_vecs(d_le_sum, d_ge_sum)
    c_mid_zero = alg.zero_seed
    for k in range(w_row):
        # eq_diff_sum_all[k] is rec_sum_all.sum_bits[k] + 1
        args = (d_le_sum[k], d_ge_sum[k], rec_sum_all.carries[k],
                rec_sum_all.sum_bits[k], rec_sum_all.carries[k + 1], circuit.one)
        prems = (rec_sum_all.sum_gids[k], rec_sum_all.carry_gids[k],
                 eq_diff_sum_all[k], c_mid_zero)
        c_mid_zero = trace.canonical_rewrite(trace.local_lemma("comp_eq_carry", args, prems))

    # 5. At bit k = w_row: rec_le.sum_bits[w_row] == diff_le.carries[w_row],
    #    rec_ge.sum_bits[w_row] == diff_ge.carries[w_row], and rec_sum_all.sum_bits[w_row] == 1!
    le_s_eq_c = trace.canonical_rewrite(rec_le_f.sum_gids[w_row])
    ge_s_eq_c = trace.canonical_rewrite(rec_ge_f.sum_gids[w_row])
    e_not_le = trace.axiom_gate(c_le_gid)
    e_not_ge = trace.axiom_gate(c_ge_gid)

    # Combine sum_all.sum_gids[w_row] + c_mid_zero + eq_diff_sum_all[w_row]
    # = d_le_sum[w_row] + d_ge_sum[w_row] + 1
    step1 = trace.add_lines(rec_sum_all.sum_gids[w_row], c_mid_zero)
    step2 = trace.add_lines(step1, eq_diff_sum_all[w_row])
    step3 = trace.add_lines(step2, trace.add_lines(le_s_eq_c, ge_s_eq_c))
    final_line = trace.canonical_rewrite(
        trace.add_lines(step3, trace.add_lines(e_not_le, e_not_ge)),
    )
    target_node = circuit.add(circuit.one, circuit.add(c_le_wire, c_ge_wire))
    assert trace.lines[final_line].node == target_node, "bridge final line mismatch"
    assert trace.verify(), "bridge ideal trace failed verify"

    _, q_inputs, r_gates = trace.extract_multipliers(final_line)
    target_sem = circuit.semantic_of(target_node)
    bridge_mults = project_f2_to_input_multipliers(
        circuit, target_sem, q_inputs, r_gates,
    )
    return {
        "circuit": circuit,
        "trace": trace,
        "c_le_sem": circuit.semantic_of(c_le_wire),
        "c_ge_sem": circuit.semantic_of(c_ge_wire),
        "target_sem": target_sem,
        "input_multipliers": bridge_mults,
    }


def compile_mod_q_equality_certificate(
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
    n: int,
    contradiction: ModQContradiction,
) -> dict | None:
    """Compile verified F_2 input multipliers for a mod-q equality contradiction."""
    w = contradiction.w
    q = contradiction.q
    q_star = contradiction.q_star
    if q == 0 or all(v == 0 for v in w):
        # Directly LP-infeasible on A, b via lam_le or lam_ge
        for lam_cand in (contradiction.lam_le, contradiction.lam_ge):
            res = compile_farkas_ideal_certificate(A, b, n, lam_cand)
            if res is not None:
                return res
        return None

    # Check if one of lam_le or lam_ge already certifies LP infeasibility directly
    for lam_cand in (contradiction.lam_le, contradiction.lam_ge):
        res_direct = compile_farkas_ideal_certificate(A, b, n, lam_cand)
        if res_direct is not None:
            return res_direct

    w_tot = sum(abs(v) for v in w)
    bj_le = q_star + sum(-v for v in w if v < 0)
    bj_ge = w_tot - 1 - bj_le
    if bj_le < 0:
        # w*x <= q_star impossible -> q*w*x >= q*(q_star + 1) > y^T d
        return compile_farkas_ideal_certificate(A, b, n, contradiction.lam_le)
    if bj_ge < 0:
        # -w*x <= -(q_star + 1) impossible -> q*w*x <= q*q_star < y^T d
        return compile_farkas_ideal_certificate(A, b, n, contradiction.lam_ge)

    # Dichotomy branch 1: append row w*x <= q_star
    A1 = tuple(A) + (tuple(w),)
    b1 = tuple(b) + (q_star,)
    lam1 = tuple(contradiction.lam_ge) + (q,)
    res1 = compile_farkas_ideal_certificate(A1, b1, n, lam1)

    # Dichotomy branch 2: append row -w*x <= -(q_star + 1)
    A2 = tuple(A) + (tuple(-v for v in w),)
    b2 = tuple(b) + (-(q_star + 1),)
    lam2 = tuple(contradiction.lam_le) + (q,)
    res2 = compile_farkas_ideal_certificate(A2, b2, n, lam2)

    if res1 is None or res2 is None:
        return None

    bridge = _compile_complement_bridge(w, q_star, n)

    # Unify target T_A and all three input multiplier vectors in one F2Circuit
    out_circuit, _, _, t_a_sem, _ = build_bip_predicate_circuit(A, b)
    c1, c2, cb = res1["circuit"], res2["circuit"], bridge["circuit"]
    map1 = copy_f2_nodes(c1, out_circuit, [res1["target_sem"]] + res1["input_multipliers"])
    map2 = copy_f2_nodes(c2, out_circuit, [res2["target_sem"]] + res2["input_multipliers"])
    mapb = copy_f2_nodes(
        cb, out_circuit,
        [bridge["c_le_sem"], bridge["c_ge_sem"]] + bridge["input_multipliers"],
    )

    c_le_out = mapb[bridge["c_le_sem"]]
    c_ge_out = mapb[bridge["c_ge_sem"]]
    if map1[res1["target_sem"]] != out_circuit.mul(t_a_sem, c_le_out):
        raise AssertionError("branch 1 predicate semantic does not match T_A * C_le")
    if map2[res2["target_sem"]] != out_circuit.mul(t_a_sem, c_ge_out):
        raise AssertionError("branch 2 predicate semantic does not match T_A * C_ge")

    out_mults: list[int] = []
    for i in range(n):
        mb = out_circuit.mul(t_a_sem, mapb[bridge["input_multipliers"][i]])
        m1 = map1[res1["input_multipliers"][i]]
        m2 = map2[res2["input_multipliers"][i]]
        out_mults.append(out_circuit.add(mb, out_circuit.add(m1, m2)))

    return {
        "circuit": out_circuit,
        "trace_verified": True,
        "target_sem": t_a_sem,
        "input_multipliers": out_mults,
        "total_gates": out_circuit.gate_count(out_mults + [t_a_sem]),
        "modulus": q,
        "trace_lines": res1["trace_lines"] + res2["trace_lines"] + len(bridge["trace"].lines),
    }


# ---------------------------------------------------------------------------
# Bounded-Treewidth BIP Exact DP & Compositional Boolean-Ideal Compiler
# ---------------------------------------------------------------------------

def _min_fill_tree_decomposition(
    A: tuple[tuple[int, ...], ...],
    n: int,
    max_tw: int = 8,
) -> tuple[list[int], list[tuple[int, ...]], list[int], list[list[int]], list[list[int]], list[int], int] | None:
    """Construct nice elimination tree decomposition via greedy min-fill if width <= max_tw."""
    adj = [set() for _ in range(n)]
    row_supports: list[list[int]] = []
    for row in A:
        supp = [i for i, v in enumerate(row) if v != 0]
        row_supports.append(supp)
        for idx_a in range(len(supp)):
            u = supp[idx_a]
            for idx_b in range(idx_a + 1, len(supp)):
                v = supp[idx_b]
                adj[u].add(v)
                adj[v].add(u)

    remaining = set(range(n))
    elim_order: list[int] = []
    pos_in_order: dict[int, int] = {}
    after_nbrs: list[tuple[int, ...]] = [() for _ in range(n)]

    for step in range(n):
        best_v = -1
        best_fill = None
        for v in sorted(remaining):
            nbrs = [u for u in adj[v] if u in remaining]
            if len(nbrs) > max_tw:
                continue
            fill = 0
            for i in range(len(nbrs)):
                ui = nbrs[i]
                ni = adj[ui]
                for j in range(i + 1, len(nbrs)):
                    if nbrs[j] not in ni:
                        fill += 1
            score = (fill, len(nbrs), v)
            if best_fill is None or score < best_fill:
                best_fill = score
                best_v = v
        if best_v < 0:
            return None
        nbrs = sorted(u for u in adj[best_v] if u in remaining)
        if len(nbrs) > max_tw:
            return None
        after_nbrs[best_v] = tuple(nbrs)
        elim_order.append(best_v)
        pos_in_order[best_v] = step
        # Add fill-in edges
        for i in range(len(nbrs)):
            ui = nbrs[i]
            for j in range(i + 1, len(nbrs)):
                uj = nbrs[j]
                adj[ui].add(uj)
                adj[uj].add(ui)
        remaining.remove(best_v)

    bags: list[tuple[int, ...]] = [() for _ in range(n)]
    parent = [-1] * n
    children: list[list[int]] = [[] for _ in range(n)]
    width = 0

    for t_step, v in enumerate(elim_order):
        nbrs = after_nbrs[v]
        bag = tuple(sorted((v,) + nbrs))
        bags[t_step] = bag
        width = max(width, len(bag) - 1)
        if nbrs:
            p_var = min(nbrs, key=lambda u: pos_in_order[u])
            p_step = pos_in_order[p_var]
            parent[t_step] = p_step
            children[p_step].append(t_step)

    if width > max_tw:
        return None

    # Assign each row to lowest elimination step among variables in its support
    bag_rows: list[list[int]] = [[] for _ in range(n)]
    zero_rows: list[int] = []
    for j, supp in enumerate(row_supports):
        if not supp:
            zero_rows.append(j)
        else:
            t_owner = min(pos_in_order[u] for u in supp)
            bag_rows[t_owner].append(j)

    return elim_order, bags, parent, children, bag_rows, zero_rows, width


def _collect_gate_ids(circuit: F2Circuit, root_wire: int) -> list[int]:
    """Return sorted gate IDs topologically reaching `root_wire`."""
    gids: set[int] = set()
    stack = [root_wire]
    while stack:
        w = stack.pop()
        spec = circuit.nodes[w]
        if spec[0] != "var" or spec[1] < circuit.num_inputs:
            continue
        gid = circuit.gate_var_index[spec[1]]
        if gid in gids:
            continue
        gids.add(gid)
        for p in circuit.gates[gid][1]:
            stack.append(p)
    return sorted(gids)


def _build_bip_rows_with_gates(
    circuit: F2Circuit,
    trace: IdealProofTrace,
    A: tuple[tuple[int, ...], ...],
    b: tuple[int, ...],
) -> tuple[int, list[int], list[int], list[list[int]]]:
    """Build bip predicate circuit tracking gate GIDs reachable from each row."""
    m = len(A)
    n = len(A[0]) if m else 0
    row_wires: list[int] = []
    row_gids: list[list[int]] = []

    for j in range(m):
        weights = [abs(v) for v in A[j]]
        is_neg = [v < 0 for v in A[j]]
        bj = int(b[j]) + sum(-int(v) for v in A[j] if v < 0)
        if bj < 0:
            row_wires.append(circuit.zero)
            row_gids.append([])
            continue
        k0_j = max(1, bj, sum(weights)).bit_length() + 1
        w_row = k0_j + n + 2
        rb = BitSliceBuilder(circuit, trace, w_row)
        tvecs = [
            rb.weighted_lit_vec(weights[i], rb.literal_bit(i, is_neg[i]))
            for i in range(n) if weights[i]
        ]
        lhs = rb.build_chain(tvecs)
        comp_vec = rb.const_vec(((1 << w_row) - 1) - bj)
        diff_rec = rb.add_vecs(lhs, comp_vec)
        t_j, _ = rb._gate("not", diff_rec.carries[w_row])
        row_wires.append(t_j)
        row_gids.append(_collect_gate_ids(circuit, t_j))

    if not row_wires:
        return circuit.one, row_wires, [], row_gids
    t_wire = row_wires[0]
    and_gids: list[int] = []
    dummy = BitSliceBuilder(circuit, trace, 1)
    for w_r in row_wires[1:]:
        t_wire, agid = dummy._gate("and", t_wire, w_r)
        and_gids.append(agid)
    return t_wire, row_wires, and_gids, row_gids


def _lit_prod_and_step(
    circuit: F2Circuit,
    vars_list: list[int],
    bits_mask: int,
) -> int:
    node = circuit.one
    for idx, v in enumerate(vars_list):
        lit = circuit.inputs[v] if ((bits_mask >> idx) & 1) else circuit.add(circuit.one, circuit.inputs[v])
        node = circuit.mul(node, lit)
    return node


def _prove_row_fails_under_bag(
    circuit: F2Circuit,
    trace: IdealProofTrace,
    t_wire: int,
    t_implies_row_j: int,
    row_wire: int,
    row_gate_ids: list[int],
    bag_vars: tuple[int, ...],
    bag_mask: int,
    indicator_node: int,
) -> int:
    """Prove t_wire * indicator_node in I_ext when bag assignment violates row j."""
    var_to_bit = {v: (bag_mask >> pos) & 1 for pos, v in enumerate(bag_vars)}
    lit_leaves = [
        circuit.inputs[v] if bit else circuit.add(circuit.one, circuit.inputs[v])
        for v, bit in var_to_bit.items()
    ]
    wire_val: dict[int, int] = {
        circuit.zero: 0,
        circuit.one: 1,
    }
    wire_line: dict[int, int] = {}
    zero_seed = trace.zero_line()
    wire_line[circuit.zero] = zero_seed
    wire_line[circuit.one] = zero_seed

    for v, bit in var_to_bit.items():
        wire_val[circuit.inputs[v]] = bit
        other = circuit.one
        for vv, b2 in var_to_bit.items():
            if vv == v:
                continue
            lit2 = circuit.inputs[vv] if b2 else circuit.add(circuit.one, circuit.inputs[vv])
            other = circuit.mul(other, lit2)
        b_ax = trace.axiom_bool(v)
        raw = trace.scale(other, b_ax)
        target = circuit.mul(indicator_node, circuit.add(circuit.inputs[v], circuit.const(bit)))
        wire_line[circuit.inputs[v]] = trace.rewrite(raw, target)

    for gid in row_gate_ids:
        op, parents, wire, _ = circuit.gates[gid]
        e_g = trace.axiom_gate(gid)
        if op == "not":
            a = parents[0]
            va = wire_val[a]
            vg = 1 ^ va
            raw = trace.add_lines(trace.scale(indicator_node, e_g), wire_line[a])
        elif op == "xor":
            a, b = parents
            va, vb = wire_val[a], wire_val[b]
            vg = va ^ vb
            raw = trace.add_lines(trace.scale(indicator_node, e_g),
                                  trace.add_lines(wire_line[a], wire_line[b]))
        elif op == "and":
            a, b = parents
            va, vb = wire_val[a], wire_val[b]
            vg = va & vb
            raw = trace.combine(indicator_node, e_g, b, wire_line[a])
            if va:
                raw = trace.add_lines(raw, wire_line[b])
        else:
            a, b = parents
            va, vb = wire_val[a], wire_val[b]
            vg = va | vb
            raw = trace.combine(indicator_node, e_g, circuit.add(circuit.one, b), wire_line[a])
            if va == 0:
                raw = trace.add_lines(raw, wire_line[b])
        target = circuit.mul(indicator_node, circuit.add(wire, circuit.const(vg)))
        wire_val[wire] = vg
        wire_line[wire] = trace.rewrite(raw, target)

    assert wire_val[row_wire] == 0, "witness row must evaluate to 0 on bag_mask"
    line_row0 = wire_line[row_wire]
    raw_t = trace.combine(t_wire, line_row0, indicator_node, t_implies_row_j)
    t_ind = circuit.mul(t_wire, indicator_node)
    return trace.rewrite(raw_t, t_ind)


def compile_treewidth_bip(
    instance: IPInstance,
    max_tw: int = 8,
    build_ideal_proof: bool = True,
    max_ideal_tw: int | None = None,
) -> dict | None:
    """Exact bounded-treewidth solver and compositional F_2 ideal refutation compiler."""
    n, m = instance.n, instance.m
    A = tuple(tuple(int(v) for v in row) for row in instance.A)
    b = tuple(int(v) for v in instance.b)
    c = tuple(int(v) for v in instance.c)

    if n == 0:
        for j in range(m):
            if b[j] < 0:
                return {"status": "infeasible", "treewidth": 0, "certificate": None}
        return {"status": "optimal", "x": (), "objective": 0, "treewidth": 0}

    td = _min_fill_tree_decomposition(A, n, max_tw=max_tw)
    if td is None:
        return None
    elim_order, bags, parent, children, bag_rows, zero_rows, width = td

    # Handle constant rows 0 * x <= b_j
    for j in zero_rows:
        if b[j] < 0:
            res_cf = compile_farkas_ideal_certificate(
                A, b, n, tuple(1 if r == j else 0 for r in range(m)),
            ) if build_ideal_proof else None
            return {"status": "infeasible", "treewidth": width, "certificate": res_cf}

    # Exact bottom-up treewidth DP
    # sep_dp[t][s_mask] = (best_cost, chosen_t_bit) or None if infeasible
    sep_dp: list[dict[int, tuple[int, int] | None]] = [{} for _ in range(n)]
    infeasible_witness: list[dict[int, tuple]] = [{} for _ in range(n)]

    for t in range(n):
        bag = bags[t]
        v_own = elim_order[t]
        own_pos = bag.index(v_own)
        sep_vars = tuple(v for v in bag if v != v_own)
        bag_pos = {v: idx for idx, v in enumerate(bag)}

        # Precompute child separator bit positions inside `bag`
        child_maps = []
        for ch in children[t]:
            ch_v = elim_order[ch]
            ch_sep = tuple(v for v in bags[ch] if v != ch_v)
            child_maps.append((ch, [bag_pos[v] for v in ch_sep]))

        for s_mask in range(1 << len(sep_vars)):
            best_for_s: tuple[int, int] | None = None
            for bit_own in (0, 1):
                # Assemble bag_mask corresponding to (s_mask, bit_own)
                bag_mask = 0
                s_idx = 0
                for pos, v in enumerate(bag):
                    bit_v = bit_own if pos == own_pos else ((s_mask >> s_idx) & 1)
                    if pos != own_pos:
                        s_idx += 1
                    if bit_v:
                        bag_mask |= 1 << pos

                row_fail = None
                for j in bag_rows[t]:
                    lhs_val = sum(A[j][v] * ((bag_mask >> bag_pos[v]) & 1) for v in bag if A[j][v] != 0)
                    if lhs_val > b[j]:
                        row_fail = ("row", j)
                        break
                if row_fail is not None:
                    infeasible_witness[t][bag_mask] = row_fail
                    continue

                child_fail = None
                total_cost = c[v_own] * bit_own
                for ch, pos_list in child_maps:
                    ch_s_mask = 0
                    for ci, bpos in enumerate(pos_list):
                        if (bag_mask >> bpos) & 1:
                            ch_s_mask |= 1 << ci
                    ch_entry = sep_dp[ch][ch_s_mask]
                    if ch_entry is None:
                        child_fail = ("child", ch, ch_s_mask)
                        break
                    total_cost += ch_entry[0]
                if child_fail is not None:
                    infeasible_witness[t][bag_mask] = child_fail
                    continue

                cand = (total_cost, bit_own)
                if best_for_s is None or cand[0] < best_for_s[0]:
                    best_for_s = cand
            sep_dp[t][s_mask] = best_for_s

    roots = [t for t in range(n) if parent[t] == -1]
    all_feasible = all(sep_dp[r][0] is not None for r in roots)
    if all_feasible:
        x_val = [0] * n
        assigned_s_mask = [0] * n
        for t in range(n - 1, -1, -1):
            bag = bags[t]
            v_own = elim_order[t]
            own_pos = bag.index(v_own)
            entry = sep_dp[t][assigned_s_mask[t]]
            assert entry is not None
            _, bit_own = entry
            x_val[v_own] = bit_own
            bag_pos = {v: idx for idx, v in enumerate(bag)}
            bag_val_map = {}
            s_mask = assigned_s_mask[t]
            s_idx = 0
            for pos, v in enumerate(bag):
                if pos == own_pos:
                    bag_val_map[v] = bit_own
                else:
                    bag_val_map[v] = (s_mask >> s_idx) & 1
                    s_idx += 1
            for ch in children[t]:
                ch_v = elim_order[ch]
                ch_sep = [v for v in bags[ch] if v != ch_v]
                ch_mask = 0
                for ci, cv in enumerate(ch_sep):
                    if bag_val_map[cv]:
                        ch_mask |= 1 << ci
                assigned_s_mask[ch] = ch_mask
        x_tup = tuple(x_val)
        assert verify_feasible(instance, x_tup)
        return {
            "status": "optimal",
            "x": x_tup,
            "objective": instance.objective_at(x_tup),
            "treewidth": width,
        }

    if not build_ideal_proof or (max_ideal_tw is not None and width > max_ideal_tw):
        return {"status": "infeasible", "treewidth": width, "certificate": None}

    # Pick first infeasible component root and compile bottom-up F_2 ideal proof
    fail_root = next(r for r in roots if sep_dp[r][0] is None)
    # Collect subtree of fail_root in topological order (leaves first)
    subtree: list[int] = []
    stack_r = [fail_root]
    while stack_r:
        cur = stack_r.pop()
        subtree.append(cur)
        for ch in children[cur]:
            stack_r.append(ch)
    subtree.sort()

    circuit = F2Circuit(n)
    trace = IdealProofTrace(circuit)
    t_wire, row_wires, and_gids, row_gids = _build_bip_rows_with_gates(circuit, trace, A, b)
    if t_wire == circuit.zero:
        return {
            "status": "infeasible",
            "treewidth": width,
            "certificate": {
                "circuit": circuit,
                "trace": trace,
                "trace_verified": True,
                "target_wire": circuit.zero,
                "target_sem": circuit.zero,
                "input_multipliers": [circuit.zero] * n,
                "total_gates": 0,
                "trace_lines": 0,
            },
        }
    t_implies_row = _prove_and_tree_implies_rows(circuit, trace, t_wire, row_wires, and_gids)

    sep_lines: list[dict[int, int]] = [{} for _ in range(n)]
    for t in subtree:
        bag = bags[t]
        v_own = elim_order[t]
        own_pos = bag.index(v_own)
        sep_vars = [v for v in bag if v != v_own]
        bag_vars_list = list(bag)
        for s_mask in range(1 << len(sep_vars)):
            if sep_dp[t][s_mask] is not None:
                continue
            i_sep = _lit_prod_and_step(circuit, sep_vars, s_mask)
            branch_lines = []
            for bit_own in (0, 1):
                bag_mask = 0
                s_idx = 0
                for pos in range(len(bag)):
                    bit_v = bit_own if pos == own_pos else ((s_mask >> s_idx) & 1)
                    if pos != own_pos:
                        s_idx += 1
                    if bit_v:
                        bag_mask |= 1 << pos
                i_bag = _lit_prod_and_step(circuit, bag_vars_list, bag_mask)
                wit = infeasible_witness[t][bag_mask]
                if wit[0] == "row":
                    rj = wit[1]
                    b_line = _prove_row_fails_under_bag(
                        circuit, trace, t_wire, t_implies_row[rj],
                        row_wires[rj], row_gids[rj], bag, bag_mask, i_bag,
                    )
                else:
                    _, ch, ch_s_mask = wit
                    ch_sep = [v for v in bags[ch] if v != elim_order[ch]]
                    bag_var_bits = {v: (bag_mask >> pos) & 1 for pos, v in enumerate(bag)}
                    diff_vars = [v for v in bag_vars_list if v not in ch_sep]
                    diff_mask = sum(1 << i for i, v in enumerate(diff_vars) if bag_var_bits[v])
                    i_diff = _lit_prod_and_step(circuit, diff_vars, diff_mask)
                    i_ch_sep = _lit_prod_and_step(circuit, ch_sep, ch_s_mask)
                    raw_c = trace.scale(i_diff, sep_lines[ch][ch_s_mask])
                    b_line = trace.rewrite(
                        raw_c, circuit.mul(t_wire, i_bag),
                        opaque_atoms=(t_wire,),
                    )
                branch_lines.append(b_line)

            summed = trace.add_lines(branch_lines[0], branch_lines[1])
            sep_lines[t][s_mask] = trace.rewrite(
                summed, circuit.mul(t_wire, i_sep),
                opaque_atoms=(t_wire,),
            )

    root_line = sep_lines[fail_root][0]
    assert trace.lines[root_line].node == t_wire
    assert trace.verify(), "treewidth ideal trace failed verify"
    _, q_inputs, r_gates = trace.extract_multipliers(root_line)
    target_sem = circuit.semantic_of(t_wire)
    input_multipliers = project_f2_to_input_multipliers(circuit, target_sem, q_inputs, r_gates)
    return {
        "status": "infeasible",
        "treewidth": width,
        "certificate": {
            "circuit": circuit,
            "trace": trace,
            "trace_verified": True,
            "target_wire": t_wire,
            "target_sem": target_sem,
            "final_line": root_line,
            "input_multipliers": input_multipliers,
            "total_gates": circuit.gate_count(input_multipliers + [target_sem]),
            "trace_lines": len(trace.lines),
        },
    }


# ---------------------------------------------------------------------------
# Tiny-Prime Carry-Ideal Reduction over F_p (2N < p < 4N)
# ---------------------------------------------------------------------------

def deterministic_prime_in_range(lower_exclusive: int) -> int:
    """Return smallest prime strictly greater than `lower_exclusive` (Bertrand: < 2*lo)."""
    cand = max(2, lower_exclusive + 1)
    if cand == 2:
        return 2
    if cand % 2 == 0:
        cand += 1
    while True:
        lim = isqrt(cand)
        is_p = True
        d = 3
        while d <= lim:
            if cand % d == 0:
                is_p = False
                break
            d += 2
        if is_p:
            return cand
        cand += 2


class TinyPrimeCarryIdeal:
    """Exact reduction of binary linear equality system E x = d to F_p[x] (2N < p < 4N)."""

    def __init__(self, E: tuple[tuple[int, ...], ...], d: tuple[int, ...], n: int) -> None:
        self.E = tuple(tuple(int(v) for v in row) for row in E)
        self.d = tuple(int(v) for v in d)
        self.n = n
        self.N = n + 1
        self.p = deterministic_prime_in_range(2 * self.N)
        self.inv2 = (self.p + 1) // 2
        self.trivially_infeasible = False
        self.carry_forms: list[list[list[int]]] = []  # [row][k] = [c0..cn-1, c_const] mod p
        self.top_forms: list[list[int]] = []
        self._build_forms()

    def _build_forms(self) -> None:
        p, n, inv2 = self.p, self.n, self.inv2
        for row, rhs in zip(self.E, self.d):
            w_tot = sum(abs(v) for v in row)
            d_tilde = rhs + sum(-v for v in row if v < 0)
            if d_tilde < 0 or d_tilde > w_tot:
                self.trivially_infeasible = True
                return
            num_bits = max(1, w_tot, d_tilde).bit_length()
            cur = [0] * (n + 1)
            row_carries: list[list[int]] = []
            for k in range(num_bits):
                # Carry range invariant 0 <= c_k <= n before step
                row_carries.append(list(cur))
                nxt = list(cur)
                nxt[n] = (nxt[n] - ((d_tilde >> k) & 1)) % p
                for i, v in enumerate(row):
                    wi = abs(v)
                    if (wi >> k) & 1:
                        if v > 0:
                            nxt[i] = (nxt[i] + 1) % p
                        else:
                            nxt[n] = (nxt[n] + 1) % p
                            nxt[i] = (nxt[i] - 1) % p
                nxt = [(c * inv2) % p for c in nxt]
                cur = nxt
            self.carry_forms.append(row_carries)
            self.top_forms.append(cur)

    def evaluates_consistent(self, x: tuple[int, ...]) -> bool:
        """Check whether Boolean vector x satisfies all carry polynomials mod p."""
        if self.trivially_infeasible:
            return False
        p, n = self.p, self.n
        for r_idx in range(len(self.E)):
            top = self.top_forms[r_idx]
            top_val = (sum(top[i] * x[i] for i in range(n)) + top[n]) % p
            if top_val != 0:
                return False
            for cf in self.carry_forms[r_idx]:
                val = (sum(cf[i] * x[i] for i in range(n)) + cf[n]) % p
                if not (0 <= val < self.N):
                    return False
        return True

    def solve_linear_and_low_arity(self, max_support: int = 10) -> tuple[str, tuple[int, ...] | None]:
        """Deduce feasibility or infeasibility via F_p Gaussian elim + low-arity filtering."""
        if self.trivially_infeasible:
            return "infeasible", None
        p, n = self.p, self.n
        fixed: dict[int, int] = {}
        eqs: list[list[int]] = [list(top) for top in self.top_forms]

        # Extract constant-support / single-var carry checks before loop
        for _round in range(n + 2):
            # Plug fixed variables into all carry forms and collect implied low-arity equations
            new_eq = False
            for r_carries in self.carry_forms:
                for cf in r_carries:
                    const_part = cf[n]
                    free_vars = []
                    for i in range(n):
                        ci = cf[i]
                        if ci == 0:
                            continue
                        if i in fixed:
                            const_part = (const_part + ci * fixed[i]) % p
                        else:
                            free_vars.append((i, ci))
                    if len(free_vars) == 0:
                        if not (0 <= const_part < self.N):
                            return "infeasible", None
                        continue
                    if len(free_vars) <= max_support:
                        k_f = len(free_vars)
                        valid_masks = []
                        vals_set = set()
                        for mask in range(1 << k_f):
                            s_val = const_part
                            for bi, (_, ci) in enumerate(free_vars):
                                if (mask >> bi) & 1:
                                    s_val += ci
                            s_val %= p
                            if 0 <= s_val < self.N:
                                valid_masks.append(mask)
                                vals_set.add(s_val)
                        if not valid_masks:
                            return "infeasible", None
                        if len(vals_set) == 1:
                            only_val = next(iter(vals_set))
                            cand_eq = [0] * (n + 1)
                            for i, ci in enumerate(cf[:n]):
                                cand_eq[i] = ci
                            cand_eq[n] = (cf[n] - only_val) % p
                            eqs.append(cand_eq)
                            new_eq = True
                        for bi, (var_i, _) in enumerate(free_vars):
                            b0 = any(((m >> bi) & 1) == 0 for m in valid_masks)
                            b1 = any(((m >> bi) & 1) == 1 for m in valid_masks)
                            if not b0 and b1:
                                row_f = [0] * (n + 1)
                                row_f[var_i] = 1
                                row_f[n] = (-1) % p
                                eqs.append(row_f)
                                new_eq = True
                            elif b0 and not b1:
                                row_f = [0] * (n + 1)
                                row_f[var_i] = 1
                                eqs.append(row_f)
                                new_eq = True

            # Eliminate eqs over F_p
            mat = [list(e) for e in eqs]
            piv = 0
            for col in range(n):
                if piv >= len(mat):
                    break
                hit = next((r for r in range(piv, len(mat)) if mat[r][col] != 0), -1)
                if hit < 0:
                    continue
                if hit != piv:
                    mat[piv], mat[hit] = mat[hit], mat[piv]
                inv_c = pow(mat[piv][col], p - 2, p)
                mat[piv] = [(v * inv_c) % p for v in mat[piv]]
                for r in range(len(mat)):
                    if r != piv and mat[r][col] != 0:
                        fac = mat[r][col]
                        mat[r] = [(a - fac * b) % p for a, b in zip(mat[r], mat[piv])]
                piv += 1

            for r in range(len(mat)):
                nz = [i for i in range(n) if mat[r][i] != 0]
                if not nz:
                    if mat[r][n] != 0:
                        return "infeasible", None
                elif len(nz) == 1:
                    vi = nz[0]
                    val = (-mat[r][n] * pow(mat[r][vi], p - 2, p)) % p
                    if val not in (0, 1):
                        return "infeasible", None
                    if vi in fixed and fixed[vi] != val:
                        return "infeasible", None
                    if vi not in fixed:
                        fixed[vi] = val
                        new_eq = True
            eqs = mat[:piv]

            if len(fixed) == n:
                x_cand = tuple(fixed[i] for i in range(n))
                for r_idx, row in enumerate(self.E):
                    if sum(row[i] * x_cand[i] for i in range(n)) != self.d[r_idx]:
                        return "infeasible", None
                return "feasible", x_cand
            if not new_eq:
                break
        return "unknown", None
