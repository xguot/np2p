#!/usr/bin/env python3
"""Finite checks for the Stage 5 order-decomposition limits.

Exercises the slice lemma, the improved mixed-block constant, the exact
balanced-cut ranks, the state-count inequality, the assignment reduction, and
the rectangle-support step of the auxiliary tradeoff. The universal statements
are proved in ``stage5-order-decomposition-limits.md``; this script only
checks the constructions and the counting code on small exact inputs.
"""

from __future__ import annotations

import random

FAILURES = []
MEASUREMENTS = {}


def check(condition, label):
    if not condition:
        FAILURES.append(label)
        print("FAIL", label)


def record(key, value):
    MEASUREMENTS[key] = value


def row_times_matrix(row, matrix):
    out = 0
    index = 0
    x = row
    while x:
        if x & 1:
            out ^= matrix[index]
        x >>= 1
        index += 1
    return out


def matrix_multiply(left, right):
    return [row_times_matrix(row, right) for row in left]


def dot(left, right):
    return (left & right).bit_count() & 1


def truth(program, nvars, order, fixed):
    _, initial, matrices, terminal = program
    table = 0
    for assignment in range(1 << nvars):
        if any(((assignment >> var) & 1) != bit for var, bit in fixed.items()):
            continue
        state = initial
        for position, var in enumerate(order):
            state = row_times_matrix(state, matrices[position][(assignment >> var) & 1])
        if dot(state, terminal):
            table |= 1 << assignment
    return table


def slice_program(program, order, fixed):
    widths, initial, matrices, terminal = program
    prefix = initial
    blocks = []
    for position, var in enumerate(order):
        if var in fixed:
            constant = matrices[position][fixed[var]]
            if blocks:
                blocks[-1] = [matrix_multiply(block, constant) for block in blocks[-1]]
            else:
                prefix = row_times_matrix(prefix, constant)
        else:
            blocks.append([matrices[position][0], matrices[position][1]])
    return ([widths[0]] * (len(blocks) + 1), prefix, blocks, terminal)


def random_program(npositions, width, rng):
    initial = rng.getrandbits(width) or 1
    matrices = [
        [[rng.getrandbits(width) for _ in range(width)] for _ in (0, 1)]
        for _ in range(npositions)
    ]
    terminal = rng.getrandbits(width) or 1
    return ([width] * (npositions + 1), initial, matrices, terminal)


def test_slice_lemma(rng):
    checked = 0
    for nvars in range(2, 6):
        for aux in (1, 2):
            npositions = nvars + aux
            for width in (1, 2, 3):
                for seed in range(25):
                    rng.seed(seed * 131 + nvars * 17 + aux * 5 + width)
                    order = list(range(npositions))
                    rng.shuffle(order)
                    program = random_program(npositions, width, rng)
                    aux_vars = list(range(nvars, npositions))
                    aux_values = {var: rng.getrandbits(1) for var in aux_vars}
                    consistent = 0
                    for assignment in range(1 << npositions):
                        if all(((assignment >> var) & 1) == bit
                               for var, bit in aux_values.items()):
                            consistent |= 1 << assignment
                    full = truth(program, npositions, order, {})
                    sliced = slice_program(program, order, aux_values)
                    free_order = [var for var in order if var not in aux_values]
                    got = truth(sliced, npositions, free_order, aux_values)
                    check(got == (full & consistent),
                          f"slice value nvars={nvars} aux={aux} width={width} seed={seed}")
                    check(max(sliced[0]) <= width,
                          f"slice width nvars={nvars} aux={aux} width={width} seed={seed}")
                    checked += 1
    return checked


def make_partition(k, kind, rng):
    cells = [(i, j) for i in range(k) for j in range(k)]
    half = len(cells) // 2
    if kind == "rowmajor":
        return set(cells[:half])
    if kind == "colmajor":
        return set(sorted(cells, key=lambda c: (c[1], c[0]))[:half])
    if kind == "checker":
        return {c for c in cells if (c[0] + c[1]) % 2 == 0}
    rng.shuffle(cells)
    return set(cells[:half])


def greedy_blocks(k, left, count):
    cells = [(i, j) for i in range(k) for j in range(k)]
    available_rows = set(range(k))
    available_columns = set(range(k))
    deleted = set()
    blocks = []
    for _ in range(count):
        left_cells = [c for c in cells if c in left and c not in deleted
                      and c[0] in available_rows and c[1] in available_columns]
        right_cells = [c for c in cells if c not in left and c not in deleted
                       and c[0] in available_rows and c[1] in available_columns]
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


def permutation_predicate(selected, k):
    rows = [0] * k
    columns = [0] * k
    for row, column in selected:
        rows[row] += 1
        columns[column] += 1
    return all(value == 1 for value in rows) and all(value == 1 for value in columns)


def orientation(block, bit):
    rows, columns = block
    if bit == 0:
        return {(rows[0], columns[0]), (rows[1], columns[1])}
    return {(rows[0], columns[1]), (rows[1], columns[0])}


def verify_minor(k, left, blocks, outside):
    count = len(blocks)
    for alpha in range(1 << count):
        for beta in range(1 << count):
            selected = set(outside)
            for index, block in enumerate(blocks):
                left_cells = orientation(block, (alpha >> index) & 1)
                right_cells = orientation(block, (beta >> index) & 1)
                if ((alpha >> index) & 1) == ((beta >> index) & 1):
                    selected |= left_cells
                else:
                    selected |= {c for c in left_cells if c in left}
                    selected |= {c for c in right_cells if c not in left}
            if permutation_predicate(selected, k) != (alpha == beta):
                return False
    return True


def test_improved_constant(rng):
    checked = 0
    for k in list(range(12, 41)) + [48, 64, 80, 96, 128]:
        count = k // 12
        for kind in ("rowmajor", "colmajor", "checker", "random"):
            left = make_partition(k, kind, rng)
            result = greedy_blocks(k, left, count)
            check(result is not None, f"greedy k={k} kind={kind} r={count}")
            if result is None:
                continue
            blocks, remaining_rows, remaining_columns = result
            check(len(blocks) == count, f"block count k={k} kind={kind}")
            for block in blocks:
                rows, columns = block
                cells = [(row, column) for row in rows for column in columns]
                check(any(cell in left for cell in cells), f"block meets left k={k} kind={kind}")
                check(any(cell not in left for cell in cells), f"block meets right k={k} kind={kind}")
            if k <= 40:
                outside = set(zip(remaining_rows, remaining_columns))
                check(verify_minor(k, left, blocks, outside),
                      f"identity minor k={k} kind={kind}")
            checked += 1
    return checked


def digit_weights(k):
    radix = 1 << (k + 1).bit_length()
    weights = [[radix ** i + radix ** (k + j) for j in range(k)] for i in range(k)]
    target = sum(radix ** u for u in range(2 * k))
    return weights, target


def test_no_carry(rng):
    checked = 0
    for k in (2, 3, 4):
        weights, target = digit_weights(k)
        feasible = 0
        for mask in range(1 << (k * k)):
            total = 0
            selected = []
            for index in range(k * k):
                if (mask >> index) & 1:
                    row, column = divmod(index, k)
                    total += weights[row][column]
                    selected.append((row, column))
            ok = permutation_predicate(selected, k)
            check((total == target) == ok, f"no carry k={k} mask={mask}")
            if ok:
                feasible += 1
        factorial = 1
        for value in range(1, k + 1):
            factorial *= value
        check(feasible == factorial, f"permutation count k={k}")
        checked += 1
    del rng
    return checked


def cut_rank_by_counting(k, order, cut):
    weights, target = digit_weights(k)
    suffix = [order[position] for position in range(cut, k * k)]
    prefix = [order[position] for position in range(cut)]
    suffix_sums = {0}
    for var in suffix:
        weight = weights[var // k][var % k]
        suffix_sums |= {value + weight for value in suffix_sums}
    live = 0
    seen = set()
    for mask in range(1 << len(prefix)):
        total = 0
        bits = mask
        while bits:
            low = bits & -bits
            index = low.bit_length() - 1
            bits ^= low
            var = prefix[index]
            total += weights[var // k][var % k]
        if total in seen:
            continue
        seen.add(total)
        if (target - total) in suffix_sums:
            live += 1
    return live


def test_exact_ranks():
    expected = {3: 5, 4: 6, 5: 19, 6: 20}
    for k in (3, 4, 5, 6):
        order = list(range(k * k))
        rank = cut_rank_by_counting(k, order, (k * k) // 2)
        check(rank == expected[k], f"balanced rank k={k}")
        record(f"balanced_cut_rank_k{k}", rank)
        check(rank >= (1 << (k // 12)), f"rank above proved bound k={k}")
    return len(expected)


def test_state_count(rng):
    checked = 0
    for k in (3, 4):
        weights, target = digit_weights(k)
        n = k * k
        table = 0
        for mask in range(1 << n):
            total = 0
            bits = mask
            while bits:
                low = bits & -bits
                index = low.bit_length() - 1
                bits ^= low
                total += weights[index // k][index % k]
            if total == target:
                table |= 1 << mask
        for cut in range(n + 1):
            rows = []
            for prefix in range(1 << cut):
                row = 0
                for suffix in range(1 << (n - cut)):
                    assignment = (suffix << cut) | prefix
                    if (table >> assignment) & 1:
                        row |= 1 << suffix
                rows.append(row)
            distinct = len(set(rows))
            distinct_nonzero = len({row for row in rows if row})
            basis = {}
            for row in rows:
                value = row
                while value:
                    pivot = value.bit_length() - 1
                    if pivot in basis:
                        value ^= basis[pivot]
                    else:
                        basis[pivot] = value
                        break
            check(len(basis) <= distinct, f"rank under distinct rows k={k} cut={cut}")
            check(len(basis) <= distinct_nonzero,
                  f"rank under distinct nonzero rows k={k} cut={cut}")
            if cut == n // 2:
                check(len(basis) == distinct_nonzero,
                      f"rank equals distinct nonzero rows k={k} cut={cut}")
            checked += 1
    del rng
    return checked


def test_assignment(rng):
    checked = 0
    for k in (2, 3, 4):
        for seed in range(20):
            rng.seed(seed * 37 + k)
            costs = [[rng.randint(-9, 9) for _ in range(k)] for _ in range(k)]
            best = None
            for perm in permutations_of(k):
                total = sum(costs[row][perm[row]] for row in range(k))
                if best is None or total < best:
                    best = total
            ground = None
            for mask in range(1 << (k * k)):
                selected = []
                total = 0
                for index in range(k * k):
                    if (mask >> index) & 1:
                        row, column = divmod(index, k)
                        selected.append((row, column))
                        total += costs[row][column]
                if permutation_predicate(selected, k):
                    if ground is None or total < ground:
                        ground = total
            check(best == ground, f"assignment equals brute force k={k} seed={seed}")
            checked += 1
    return checked


def permutations_of(k):
    items = list(range(k))
    from itertools import permutations
    return list(permutations(items))


def test_support_rectangles(rng):
    checked = 0
    for seed in range(60):
        rng.seed(seed * 11)
        rows = rng.randint(1, 6)
        columns = rng.randint(1, 6)
        width = rng.randint(1, 3)
        left = [rng.getrandbits(width) for _ in range(rows)]
        right = [rng.getrandbits(width) for _ in range(columns)]
        product = [[0] * columns for _ in range(rows)]
        rectangles = []
        for s in range(width):
            support_rows = [i for i in range(rows) if (left[i] >> s) & 1]
            support_columns = [j for j in range(columns) if (right[j] >> s) & 1]
            rectangles.append((set(support_rows), set(support_columns)))
            for i in support_rows:
                for j in support_columns:
                    product[i][j] ^= 1
        for i in range(rows):
            for j in range(columns):
                if product[i][j]:
                    check(any(i in rs and j in cs for rs, cs in rectangles),
                          f"rectangle support seed={seed} entry={i},{j}")
        checked += 1
    return checked


def main():
    rng = random.Random(20261129)
    totals = {
        "slice lemma": test_slice_lemma(rng),
        "improved constant": test_improved_constant(rng),
        "no-carry digits": test_no_carry(rng),
        "exact ranks": test_exact_ranks(),
        "state count": test_state_count(rng),
        "assignment": test_assignment(rng),
        "support rectangles": test_support_rectangles(rng),
    }
    print("checks:")
    for name, count in totals.items():
        print(f"  {name}: {count}")
    print("measurements:")
    for key in sorted(MEASUREMENTS):
        print(f"  {key}: {MEASUREMENTS[key]}")
    if FAILURES:
        print(f"FAILURES: {len(FAILURES)}")
        raise SystemExit(1)
    print("all finite checks passed")


if __name__ == "__main__":
    main()
