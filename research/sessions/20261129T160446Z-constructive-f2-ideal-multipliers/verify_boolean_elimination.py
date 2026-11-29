#!/usr/bin/env python3
"""Exact small checks for one-variable Boolean-ideal circuit elimination.

The proof is in the session note. This checker expands small circuits over
F_2, validates every accumulated quotient identity, and checks that the final
remainder is multilinear and agrees with the original truth table.
"""

from __future__ import annotations

import random
from collections import defaultdict


class Circuit:
    def __init__(self, variables: int) -> None:
        self.nodes: list[tuple] = []
        self._constants: dict[int, int] = {}
        self._variables = [self._push(("var", i)) for i in range(variables)]

    def _push(self, node: tuple) -> int:
        self.nodes.append(node)
        return len(self.nodes) - 1

    def const(self, value: int) -> int:
        value &= 1
        if value not in self._constants:
            self._constants[value] = self._push(("const", value))
        return self._constants[value]

    def var(self, index: int) -> int:
        return self._variables[index]

    def add(self, left: int, right: int) -> int:
        if left == self.const(0):
            return right
        if right == self.const(0):
            return left
        if left == right:
            return self.const(0)
        return self._push(("add", left, right))

    def mul(self, left: int, right: int) -> int:
        if left == self.const(0) or right == self.const(0):
            return self.const(0)
        if left == self.const(1):
            return right
        if right == self.const(1):
            return left
        return self._push(("mul", left, right))

    def reachable(self, root: int) -> list[int]:
        seen: set[int] = set()
        order: list[int] = []

        def visit(node_id: int) -> None:
            if node_id in seen:
                return
            seen.add(node_id)
            node = self.nodes[node_id]
            if node[0] in ("add", "mul"):
                visit(node[1])
                visit(node[2])
            order.append(node_id)

        visit(root)
        return order

    def gate_count(self, roots: list[int]) -> int:
        seen: set[int] = set()
        for root in roots:
            seen.update(self.reachable(root))
        return sum(self.nodes[i][0] in ("add", "mul") for i in seen)

    def polynomial(self, root: int, variables: int) -> dict[tuple[int, ...], int]:
        zero_exp = (0,) * variables
        cache: dict[int, dict[tuple[int, ...], int]] = {}

        def add_poly(
            left: dict[tuple[int, ...], int],
            right: dict[tuple[int, ...], int],
        ) -> dict[tuple[int, ...], int]:
            result = left.copy()
            for exponent, coefficient in right.items():
                result[exponent] = result.get(exponent, 0) ^ coefficient
                if result[exponent] == 0:
                    del result[exponent]
            return result

        def multiply_poly(
            left: dict[tuple[int, ...], int],
            right: dict[tuple[int, ...], int],
        ) -> dict[tuple[int, ...], int]:
            result: dict[tuple[int, ...], int] = {}
            for e_left, c_left in left.items():
                for e_right, c_right in right.items():
                    exponent = tuple(a + b for a, b in zip(e_left, e_right))
                    result[exponent] = result.get(exponent, 0) ^ (c_left & c_right)
                    if result[exponent] == 0:
                        del result[exponent]
            return result

        def build(node_id: int) -> dict[tuple[int, ...], int]:
            if node_id in cache:
                return cache[node_id]
            node = self.nodes[node_id]
            if node[0] == "const":
                result = {} if node[1] == 0 else {zero_exp: 1}
            elif node[0] == "var":
                exponent = [0] * variables
                exponent[node[1]] = 1
                result = {tuple(exponent): 1}
            elif node[0] == "add":
                result = add_poly(build(node[1]), build(node[2]))
            else:
                result = multiply_poly(build(node[1]), build(node[2]))
            cache[node_id] = result
            return result

        return build(root)


def eliminate_one(circuit: Circuit, root: int, variable: int) -> tuple[int, int]:
    """Return q,r with root = q*(x^2+x)+r and deg_x(r) < 2."""
    x = circuit.var(variable)
    g = circuit.add(circuit.mul(x, x), x)
    zero = circuit.const(0)
    one = circuit.const(1)
    state: dict[int, tuple[int, int, int]] = {}

    for node_id in circuit.reachable(root):
        node = circuit.nodes[node_id]
        if node[0] == "const":
            q = zero
            a = circuit.const(node[1])
            b = zero
        elif node[0] == "var":
            q = zero
            if node[1] == variable:
                a, b = zero, one
            else:
                a, b = node_id, zero
        elif node[0] == "add":
            ql, al, bl = state[node[1]]
            qr, ar, br = state[node[2]]
            q = circuit.add(ql, qr)
            a = circuit.add(al, ar)
            b = circuit.add(bl, br)
        else:
            ql, al, bl = state[node[1]]
            qr, ar, br = state[node[2]]
            rl = circuit.add(al, circuit.mul(bl, x))
            rr = circuit.add(ar, circuit.mul(br, x))
            bb = circuit.mul(bl, br)
            q = circuit.add(
                circuit.add(
                    circuit.add(circuit.mul(circuit.mul(ql, qr), g), circuit.mul(ql, rr)),
                    circuit.mul(qr, rl),
                ),
                bb,
            )
            a = circuit.mul(al, ar)
            b = circuit.add(
                circuit.add(circuit.mul(al, br), circuit.mul(bl, ar)),
                bb,
            )
        state[node_id] = (q, a, b)

    q, a, b = state[root]
    remainder = circuit.add(a, circuit.mul(b, x))
    return q, remainder


def random_circuit(rng: random.Random, circuit: Circuit, gates: int) -> int:
    pool = [circuit.var(i) for i in range(len(circuit._variables))]
    pool.extend((circuit.const(0), circuit.const(1)))
    for _ in range(gates):
        left = rng.choice(pool)
        right = rng.choice(pool)
        gate = circuit.add(left, right) if rng.randrange(2) else circuit.mul(left, right)
        pool.append(gate)
    return pool[-1]


def add_polynomials(
    polynomials: list[dict[tuple[int, ...], int]],
) -> dict[tuple[int, ...], int]:
    result: dict[tuple[int, ...], int] = {}
    for polynomial in polynomials:
        for exponent, coefficient in polynomial.items():
            result[exponent] = result.get(exponent, 0) ^ coefficient
            if result[exponent] == 0:
                del result[exponent]
    return result


def check_root(circuit: Circuit, source: int, variables: int) -> int:
    original = circuit.polynomial(source, variables)
    current = source
    quotient_roots: list[int] = []
    for variable in range(variables):
        quotient, current = eliminate_one(circuit, current, variable)
        quotient_roots.append(quotient)

    terms = []
    for variable, quotient in enumerate(quotient_roots):
        x = circuit.var(variable)
        generator = circuit.add(circuit.mul(x, x), x)
        terms.append(circuit.polynomial(circuit.mul(quotient, generator), variables))
    terms.append(circuit.polynomial(current, variables))
    reconstructed = add_polynomials(terms)
    assert reconstructed == original

    remainder = circuit.polynomial(current, variables)
    assert all(max(exponent, default=0) <= 1 for exponent in remainder)
    for assignment in range(1 << variables):
        value_original = 0
        value_remainder = 0
        for exponent in original:
            term = 1
            for i, power in enumerate(exponent):
                if power and not (assignment >> i) & 1:
                    term = 0
                    break
            value_original ^= term
        for exponent in remainder:
            term = 1
            for i, power in enumerate(exponent):
                if power and not (assignment >> i) & 1:
                    term = 0
                    break
            value_remainder ^= term
        assert value_original == value_remainder
    return circuit.gate_count(quotient_roots + [current])


def check_case(variables: int, gates: int, seed: int) -> int:
    rng = random.Random(seed)
    circuit = Circuit(variables)
    source = random_circuit(rng, circuit, gates)
    return check_root(circuit, source, variables)


def check_idempotence_boundary() -> None:
    circuit = Circuit(1)
    x = circuit.var(0)
    g = circuit.add(circuit.mul(x, x), x)
    assert circuit.polynomial(circuit.add(circuit.mul(x, x), x), 1) == circuit.polynomial(g, 1)
    assert circuit.polynomial(x, 1) != {}
    assert circuit.polynomial(circuit.add(x, circuit.const(1)), 1) != {}
    assert circuit.polynomial(circuit.add(x, circuit.const(1)), 1)[(0,)] == 1


def check_gate_composition() -> None:
    """Check a local gate-equation proof of y_out + T(x)."""
    input_count = 2
    gates = [
        ("not", ("input", 0)),
        ("and", ("input", 0), ("input", 1)),
        ("xor", ("gate", 0), ("gate", 1)),
        ("and", ("gate", 1), ("gate", 2)),
        ("not", ("gate", 3)),
    ]
    circuit = Circuit(input_count + len(gates))
    zero = circuit.const(0)
    one = circuit.const(1)
    actual_gates: list[int] = []
    semantic_gates: list[int] = []
    errors: list[list[int]] = []
    equations: list[int] = []

    def actual(wire: tuple[str, int]) -> int:
        kind, index = wire
        return circuit.var(index) if kind == "input" else circuit.var(input_count + index)

    def semantic(wire: tuple[str, int]) -> int:
        kind, index = wire
        return circuit.var(index) if kind == "input" else semantic_gates[index]

    def error_vector(wire: tuple[str, int], length: int) -> list[int]:
        kind, index = wire
        if kind == "input":
            return [zero] * length
        return errors[index] + [zero] * (length - len(errors[index]))

    for index, (op, *parents) in enumerate(gates):
        actual_parents = [actual(wire) for wire in parents]
        semantic_parents = [semantic(wire) for wire in parents]
        output_wire = circuit.var(input_count + index)
        if op == "not":
            actual_value = circuit.add(one, actual_parents[0])
            semantic_value = circuit.add(one, semantic_parents[0])
        elif op == "xor":
            actual_value = circuit.add(actual_parents[0], actual_parents[1])
            semantic_value = circuit.add(semantic_parents[0], semantic_parents[1])
        else:
            actual_value = circuit.mul(actual_parents[0], actual_parents[1])
            semantic_value = circuit.mul(semantic_parents[0], semantic_parents[1])
        equations.append(circuit.add(output_wire, actual_value))
        semantic_gates.append(semantic_value)
        actual_gates.append(output_wire)
        d = circuit.add(output_wire, semantic_value)

        current = [zero] * (index + 1)
        if op == "not":
            parent_vector = error_vector(parents[0], index)
            current[:index] = parent_vector
            current[index] = one
        elif op == "xor":
            left = error_vector(parents[0], index)
            right = error_vector(parents[1], index)
            current[:index] = [circuit.add(a, b) for a, b in zip(left, right)]
            current[index] = one
        else:
            left = error_vector(parents[0], index)
            right = error_vector(parents[1], index)
            current[:index] = [
                circuit.add(
                    circuit.mul(left[k], actual_parents[1]),
                    circuit.mul(semantic_parents[0], right[k]),
                )
                for k in range(index)
            ]
            current[index] = one
        errors.append(current)

        rhs_terms = [circuit.mul(multiplier, equations[k]) for k, multiplier in enumerate(current)]
        rhs = zero
        for term in rhs_terms:
            rhs = circuit.add(rhs, term)
        assert circuit.polynomial(d, input_count + len(gates)) == circuit.polynomial(
            rhs, input_count + len(gates)
        )


def main() -> None:
    check_idempotence_boundary()
    check_gate_composition()
    cases = [(1, 4, 11), (2, 3, 23), (2, 4, 29), (3, 2, 31), (3, 3, 37)]
    total_gates = 0
    for variables, gates, seed in cases:
        total_gates += check_case(variables, gates, seed)
    power_circuit = Circuit(1)
    x = power_circuit.var(0)
    x_squared = power_circuit.mul(x, x)
    x_fourth = power_circuit.mul(x_squared, x_squared)
    total_gates += check_root(power_circuit, x_fourth, 1)
    circuit = Circuit(3)
    x0, x1, x2 = (circuit.var(i) for i in range(3))
    one = circuit.const(1)
    left = circuit.mul(x0, x1)
    right = circuit.add(circuit.mul(x1, x2), x0)
    source = circuit.mul(circuit.add(left, right), circuit.add(x0, one))
    total_gates += check_root(circuit, source, 3)
    print(f"exact quotient telescoping: {len(cases) + 2} circuits, all identities passed")
    print(f"final remainders: multilinear and truth-table equivalent in each case")
    print(f"generated certificate/remainder gates across checks: {total_gates}")
    print("gate-variable composition: exact semantic-difference identity passed")
    print("F_2 idempotence boundary: T=x has T^2+T=x^2+x but T is not zero")


if __name__ == "__main__":
    main()
