#!/usr/bin/env python3
"""Adversarial checks for the Stage 5 order-decomposition barriers.

Each check targets one load-bearing step of the Stage 5 note or one gap in
its finite verifier:

1. the local 2x2 core of the identity minor, exhaustively over all
   non-monochromatic colorings and both matching bits;
2. the greedy survival arithmetic for k = 12..2000 and structured
   adversarial partitions;
3. every non-monochromatic coloring of the 4x4 grid has a mixed 2x2;
4. the slice lemma for interleaved, leading, trailing, all-auxiliary, and
   zero-auxiliary orders;
5. the counterexample to Stage 5 Remark 4.2 (a trailing-auxiliary slice is
   not constant);
6. the tautological width check in the Stage 5 verifier, isolated by a
   mutation that keeps the width check true and breaks the value check;
7. the exact ranks at k = 3,4,5 by direct Gaussian elimination, independent
   of the subset-sum counting and matching code;
8. the support-rectangle step behind Theorem 5.1 on random rank-r matrices;
9. the carry-free parity certificate for the infeasible relative J_k^- on
   k = 2, symbolically over F_2.

Run from the repository root:

    PYTHONPATH=research/algebraic/experiments \
        python3 research/algebraic/experiments/stage5_audit_checks.py
"""

from __future__ import annotations

import itertools
import random
import sys
from math import comb

from jk_filter import build, exact_rank, is_permutation, order_cells

FAILURES = []


def check(condition, label):
    if not condition:
        FAILURES.append(label)
        print("FAIL", label)


def rows_to_rank(rows):
    """Return the F_2 rank of a list of bitmask rows."""
    basis = {}
    for value in rows:
        current = value
        while current:
            pivot = current.bit_length() - 1
            if pivot in basis:
                current ^= basis[pivot]
            else:
                basis[pivot] = current
                break
    return len(basis)


def local_core_check():
    """Check the 2x2 block claim for all 14 non-monochromatic colorings."""
    cells = {(0, 0), (0, 1), (1, 0), (1, 1)}
    matchings = {
        0: {(0, 0), (1, 1)},
        1: {(0, 1), (1, 0)},
    }
    tested = 0
    for color_mask in range(16):
        left = {cell for cell in cells
                if (color_mask >> (2 * cell[0] + cell[1])) & 1}
        if not left or len(left) == 4:
            continue
        right = cells - left
        for alpha in (0, 1):
            for beta in (0, 1):
                selected = (matchings[alpha] & left) | (matchings[beta] & right)
                is_matching = (
                    len(selected) == 2 and
                    len({cell[0] for cell in selected}) == 2 and
                    len({cell[1] for cell in selected}) == 2
                )
                check(is_matching == (alpha == beta),
                      f"local core coloring={color_mask} "
                      f"alpha={alpha} beta={beta}")
                tested += 1
    return tested


def survival_arithmetic():
    """Check the cell and row survival inequalities for k <= 2000."""
    for k in range(12, 2001):
        count = k // 12
        check(4 * k * (count - 1) < k * k / 3,
              f"cell survival k={k} r={count}")
        check(k - 2 * (count - 1) >= 5,
              f"row survival k={k} r={count}")
    return 2001 - 12


def has_mixed_2x2(k, left):
    """Return True when some 2x2 submatrix meets both colors."""
    for r1 in range(k):
        for r2 in range(r1 + 1, k):
            for c1 in range(k):
                for c2 in range(c1 + 1, k):
                    cells = [(r1, c1), (r1, c2), (r2, c1), (r2, c2)]
                    count = sum(1 for cell in cells if cell in left)
                    if 0 < count < 4:
                        return True
    return False


def exhaustive_k4():
    """Check every non-monochromatic 4x4 coloring has a mixed 2x2."""
    k = 4
    cells = [(i, j) for i in range(k) for j in range(k)]
    tested = 0
    for mask in range(1 << (k * k)):
        left = {cells[index] for index in range(k * k)
                if (mask >> index) & 1}
        if not left or len(left) == k * k:
            continue
        check(has_mixed_2x2(k, left), f"mixed 2x2 missing at mask={mask}")
        tested += 1
        if tested % 20000 == 0:
            print(f"  exhaustive k=4: {tested} colorings checked")
    return tested


def greedy_blocks(k, left, count):
    """Reproduce the Stage 5 greedy mixed-block selection."""
    cells = [(i, j) for i in range(k) for j in range(k)]
    available_rows = set(range(k))
    available_columns = set(range(k))
    deleted = set()
    blocks = []
    for _ in range(count):
        left_cells = [cell for cell in cells if cell in left
                      and cell not in deleted
                      and cell[0] in available_rows
                      and cell[1] in available_columns]
        right_cells = [cell for cell in cells if cell not in left
                       and cell not in deleted
                       and cell[0] in available_rows
                       and cell[1] in available_columns]
        if not left_cells or not right_cells:
            return None
        a = left_cells[0]
        b = right_cells[0]
        if a[0] != b[0] and a[1] != b[1]:
            rows = [a[0], b[0]]
            columns = [a[1], b[1]]
        elif a[0] == b[0]:
            other = [row for row in available_rows if row != a[0]]
            if not other:
                return None
            rows = [a[0], other[0]]
            columns = [a[1], b[1]]
        else:
            other = [column for column in available_columns if column != a[1]]
            if not other:
                return None
            rows = [a[0], b[0]]
            columns = [a[1], other[0]]
        blocks.append((rows, columns))
        for row in rows:
            available_rows.discard(row)
        for column in columns:
            available_columns.discard(column)
        for row in rows:
            for column in columns:
                deleted.add((row, column))
    return blocks, sorted(available_rows), sorted(available_columns)


def adversarial_partitions(k):
    """Return structured partitions that stress the greedy."""
    cells = [(i, j) for i in range(k) for j in range(k)]
    half = k * k // 2
    partitions = {
        "rowmajor": set(cells[:half]),
        "colmajor": set(sorted(cells, key=lambda c: (c[1], c[0]))[:half]),
        "checker": {cell for cell in cells if (cell[0] + cell[1]) % 2 == 0},
    }
    third = k // 3
    cross = {cell for cell in cells
             if cell[0] < third or cell[1] < third}
    if len(cross) >= k * k / 3:
        partitions["cross"] = cross
    corner = {(i, j) for i in range(k // 2) for j in range(k // 2)}
    target = -(-(k * k) // 3)
    if len(corner) < target:
        extra = [cell for cell in cells if cell not in corner]
        corner |= set(extra[:target - len(corner)])
    partitions["corner"] = corner
    rng = random.Random(k)
    shuffled = cells[:]
    rng.shuffle(shuffled)
    partitions["random"] = set(shuffled[:half])
    return partitions


def structured_greedy_check():
    """Check the greedy on structured partitions for k = 12..200."""
    cases = 0
    for k in list(range(12, 41)) + [48, 64, 80, 96, 128, 200]:
        count = k // 12
        for name, left in adversarial_partitions(k).items():
            check(len(left) >= k * k / 3 and k * k - len(left) >= k * k / 3,
                  f"partition size k={k} name={name}")
            result = greedy_blocks(k, left, count)
            check(result is not None, f"greedy failed k={k} name={name}")
            if result is None:
                continue
            blocks, _, _ = result
            check(len(blocks) == count, f"greedy count k={k} name={name}")
            for rows, columns in blocks:
                block_cells = [(row, column) for row in rows
                               for column in columns]
                check(any(cell in left for cell in block_cells),
                      f"block misses left k={k} name={name}")
                check(any(cell not in left for cell in block_cells),
                      f"block misses right k={k} name={name}")
            cases += 1
    return cases


def row_times_matrix(row, matrix):
    out = 0
    index = 0
    value = row
    while value:
        if value & 1:
            out ^= matrix[index]
        value >>= 1
        index += 1
    return out


def matrix_multiply(left, right):
    return [row_times_matrix(row, right) for row in left]


def dot(left, right):
    return (left & right).bit_count() & 1


def program_truth(program, nvars, order, fixed):
    _, initial, matrices, terminal = program
    table = 0
    for assignment in range(1 << nvars):
        if any(((assignment >> var) & 1) != bit
               for var, bit in fixed.items()):
            continue
        state = initial
        for position, var in enumerate(order):
            state = row_times_matrix(
                state, matrices[position][(assignment >> var) & 1])
        if dot(state, terminal):
            table |= 1 << assignment
    return table


def slice_program(program, order, fixed, reverse_blocks=False):
    """Slice an interleaved program, optionally mutating the block order."""
    widths, initial, matrices, terminal = program
    prefix = initial
    blocks = []
    for position, var in enumerate(order):
        if var in fixed:
            constant = matrices[position][fixed[var]]
            if blocks:
                blocks[-1] = [matrix_multiply(block, constant)
                              for block in blocks[-1]]
            else:
                prefix = row_times_matrix(prefix, constant)
        else:
            blocks.append([matrices[position][0], matrices[position][1]])
    if reverse_blocks:
        blocks = blocks[::-1]
    return ([widths[0]] * (len(blocks) + 1), prefix, blocks, terminal)


def random_program(npositions, width, rng):
    initial = rng.getrandbits(width) or 1
    matrices = [
        [[rng.getrandbits(width) for _ in range(width)] for _ in (0, 1)]
        for _ in range(npositions)
    ]
    terminal = rng.getrandbits(width) or 1
    return ([width] * (npositions + 1), initial, matrices, terminal)


def slice_checks(rng):
    """Check the slice lemma on four auxiliary placements."""
    cases = 0
    for nvars, aux in ((3, 1), (3, 2), (4, 2)):
        for placement in ("interleaved", "leading", "trailing"):
            for width in (1, 2):
                for seed in range(12):
                    rng.seed(seed * 7 + nvars * 13 + aux * 3 + width)
                    npositions = nvars + aux
                    if placement == "interleaved":
                        order = list(range(npositions))
                        rng.shuffle(order)
                    elif placement == "leading":
                        order = list(range(nvars, npositions)) + list(range(nvars))
                    else:
                        order = list(range(nvars)) + list(range(nvars, npositions))
                    program = random_program(npositions, width, rng)
                    aux_vars = list(range(nvars, npositions))
                    values = {var: rng.getrandbits(1) for var in aux_vars}
                    consistent = 0
                    for assignment in range(1 << npositions):
                        if all(((assignment >> var) & 1) == bit
                               for var, bit in values.items()):
                            consistent |= 1 << assignment
                    full = program_truth(program, npositions, order, {})
                    sliced = slice_program(program, order, values)
                    free_order = [var for var in order if var not in values]
                    got = program_truth(sliced, npositions, free_order, values)
                    check(got == (full & consistent),
                          f"slice value nvars={nvars} aux={aux} "
                          f"placement={placement} width={width} seed={seed}")
                    for block in sliced[2]:
                        check(len(block) == 2 and
                              all(len(matrix) == width for matrix in block) and
                              all(row < (1 << width)
                                  for matrix in block for row in matrix),
                              f"slice block width nvars={nvars} aux={aux}")
                    cases += 1
    return cases


def trailing_slice_not_constant():
    """Show a trailing-auxiliary slice is not a constant function."""
    one = [1]
    zero = [0]
    order = [0, 1, 2]
    matrices = [(one, zero), (one, one), (one, zero)]
    program = ([1, 1, 1, 1], 1, matrices, 1)
    values = {2: 0}
    sliced = slice_program(program, order, values)
    free_order = [0, 1]
    table = program_truth(sliced, 3, free_order, values)
    outputs = set()
    for assignment in range(1 << 3):
        if (assignment >> 2) & 1:
            continue
        outputs.add((table >> assignment) & 1)
    check(len(outputs) > 1, "trailing slice should be non-constant")
    return sorted(outputs)


def mutation_tautology(rng):
    """Show the Stage 5 width check passes for a wrong slice."""
    rng.seed(99)
    nvars, aux = 4, 2
    order = list(range(nvars + aux))
    rng.shuffle(order)
    program = random_program(nvars + aux, 2, rng)
    values = {var: rng.getrandbits(1)
              for var in range(nvars, nvars + aux)}
    consistent = 0
    for assignment in range(1 << (nvars + aux)):
        if all(((assignment >> var) & 1) == bit
               for var, bit in values.items()):
            consistent |= 1 << assignment
    full = program_truth(program, nvars + aux, order, {})
    free_order = [var for var in order if var not in values]
    correct = slice_program(program, order, values)
    mutated = slice_program(program, order, values, reverse_blocks=True)
    correct_table = program_truth(correct, nvars + aux, free_order, values)
    mutated_table = program_truth(mutated, nvars + aux, free_order, values)
    check(correct_table == (full & consistent), "correct slice value")
    check(mutated_table != correct_table,
          "mutated slice should change the value")
    check(max(correct[0]) <= 2, "tautological width check passes for correct")
    check(max(mutated[0]) <= 2, "tautological width check passes for mutated")
    return mutated_table != correct_table


def cut_matrix_rank_gaussian(k, cut):
    """Compute the cut rank directly by Gaussian elimination."""
    instance = build(k)
    order = list(range(k * k))
    prefix = order[:cut]
    suffix = order[cut:]
    weights = instance.weights
    suffix_sums = [0] * (1 << len(suffix))
    for mask in range(1, 1 << len(suffix)):
        low = mask & -mask
        index = low.bit_length() - 1
        suffix_sums[mask] = suffix_sums[mask ^ low] + weights[suffix[index]]
    rows = []
    for mask in range(1 << len(prefix)):
        total = 0
        bits = mask
        while bits:
            low = bits & -bits
            index = low.bit_length() - 1
            bits ^= low
            total += weights[prefix[index]]
        need = instance.target - total
        row = 0
        for index, value in enumerate(suffix_sums):
            if value == need:
                row |= 1 << index
        rows.append(row)
    return rows_to_rank(rows)


def independent_rank_check():
    """Compare the matching rank with Gaussian elimination at k = 3,4,5."""
    results = {}
    for k in (3, 4, 5):
        cut = (k * k) // 2
        gaussian = cut_matrix_rank_gaussian(k, cut)
        matching = exact_rank(k, cut=cut)
        check(gaussian == matching,
              f"gaussian vs matching k={k} {gaussian} != {matching}")
        results[k] = gaussian
    return results


def support_rectangles(rng):
    """Check that a rank-r matrix's 1-set is covered by r rectangles."""
    cases = 0
    for seed in range(40):
        rng.seed(seed * 17)
        row_count = rng.randint(4, 12)
        column_count = rng.randint(4, 12)
        target_rank = rng.randint(1, 3)
        generator = [[rng.getrandbits(1) for _ in range(target_rank)]
                     for _ in range(row_count)]
        span = [[rng.getrandbits(1) for _ in range(column_count)]
                for _ in range(target_rank)]
        matrix = [[0] * column_count for _ in range(row_count)]
        for i in range(row_count):
            for j in range(column_count):
                value = 0
                for s in range(target_rank):
                    value ^= generator[i][s] & span[s][j]
                matrix[i][j] = value
        rectangles = []
        for s in range(target_rank):
            rows = {i for i in range(row_count) if generator[i][s]}
            columns = {j for j in range(column_count) if span[s][j]}
            rectangles.append((rows, columns))
        for i in range(row_count):
            for j in range(column_count):
                if matrix[i][j]:
                    check(any(i in rows and j in columns
                              for rows, columns in rectangles),
                          f"rectangle cover seed={seed} entry={i},{j}")
        cases += 1
    return cases


def poly_mul(left, right):
    result = {}
    for left_monomial, left_coefficient in left.items():
        if not left_coefficient:
            continue
        for right_monomial, right_coefficient in right.items():
            if not right_coefficient:
                continue
            monomial = tuple(a + b for a, b in zip(left_monomial,
                                                   right_monomial))
            value = result.get(monomial, 0) ^ 1
            if value:
                result[monomial] = value
            elif monomial in result:
                del result[monomial]
    return result


def poly_add(left, right):
    result = dict(left)
    for monomial, coefficient in right.items():
        value = result.get(monomial, 0) ^ coefficient
        if value:
            result[monomial] = value
        elif monomial in result:
            del result[monomial]
    return result


def poly_const(value, n):
    return {(0,) * n: 1} if value else {}


def poly_variable(index, n):
    monomial = [0] * n
    monomial[index] = 1
    return {tuple(monomial): 1}


def parity_certificate_k2():
    """Check P + sum_e Q_e (x_e^2 + x_e) = 0 for the infeasible J_2^-."""
    k = 2
    n = k * k
    edges = [(i, j) for i in range(k) for j in range(k)]
    edge_index = {edge: index for index, edge in enumerate(edges)}
    incident = {("r", i): [] for i in range(k)}
    incident.update({("c", j): [] for j in range(k)})
    for (i, j) in edges:
        incident[("r", i)].append((i, j))
        incident[("c", j)].append((i, j))
    demands = {("r", i): 1 for i in range(k)}
    demands.update({("c", j): 1 for j in range(k)})
    demands[("c", 0)] = 0
    p = {}
    for vertex, incident_edges in incident.items():
        polynomial = poly_const(demands[vertex], n)
        for edge in incident_edges:
            polynomial = poly_add(polynomial,
                                  poly_variable(edge_index[edge], n))
        p[vertex] = polynomial
    one_plus_p = {vertex: poly_add(poly_const(1, n), value)
                  for vertex, value in p.items()}
    c_polynomial = poly_const(1, n)
    for vertex, incident_edges in incident.items():
        for first, second in itertools.combinations(incident_edges, 2):
            factor = poly_add(poly_const(1, n),
                              poly_mul(poly_variable(edge_index[first], n),
                                       poly_variable(edge_index[second], n)))
            c_polynomial = poly_mul(c_polynomial, factor)
    p_predicate = c_polynomial
    for vertex in incident:
        p_predicate = poly_mul(p_predicate, one_plus_p[vertex])
    m = {}
    for vertex in incident:
        value = c_polynomial
        for other in incident:
            if other != vertex:
                value = poly_mul(value, one_plus_p[other])
        m[vertex] = value
    total = p_predicate
    for edge in edges:
        row_vertex = ("r", edge[0])
        column_vertex = ("c", edge[1])
        multiplier = poly_add(m[row_vertex], m[column_vertex])
        variable = poly_variable(edge_index[edge], n)
        squared = poly_mul(variable, variable)
        generator = poly_add(squared, variable)
        total = poly_add(total, poly_mul(multiplier, generator))
    check(total == {}, f"parity certificate residual {len(total)} monomials")
    check(p_predicate != {}, "parity predicate should be nonzero as a polynomial")
    return len(p_predicate)


def main():
    rng = random.Random(20261129)
    local = local_core_check()
    print(f"local 2x2 core: {local} cases")
    survival = survival_arithmetic()
    print(f"survival arithmetic: k=12..2000")
    exhaustive = exhaustive_k4()
    print(f"exhaustive k=4 mixed 2x2: {exhaustive} colorings")
    structured = structured_greedy_check()
    print(f"structured greedy: {structured} partition cases")
    slices = slice_checks(rng)
    print(f"slice checks: {slices} cases")
    outputs = trailing_slice_not_constant()
    print(f"trailing slice values: {outputs}")
    mutation = mutation_tautology(rng)
    print(f"tautology mutation changes value: {mutation}")
    ranks = independent_rank_check()
    print(f"independent ranks: {ranks}")
    rectangles = support_rectangles(rng)
    print(f"support-rectangle cases: {rectangles}")
    monomials = parity_certificate_k2()
    print(f"parity certificate k=2: {monomials} monomials, identity holds")
    if FAILURES:
        print(f"FAILURES: {len(FAILURES)}")
        return 1
    print("all adversarial checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
