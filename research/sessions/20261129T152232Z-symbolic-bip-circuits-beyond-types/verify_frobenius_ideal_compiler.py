#!/usr/bin/env python3
"""Exact small-instance checks for the Frobenius-to-Boolean-ideal compiler."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Node:
    op: str
    a: int = -1
    b: int = -1
    value: int = 0


class Circuit:
    def __init__(self, p: int):
        self.p = p
        self.nodes: list[Node] = []
        self.constants: dict[int, int] = {}
        self.variables: dict[int, int] = {}

    def const(self, value: int) -> int:
        value %= self.p
        if value not in self.constants:
            self.constants[value] = len(self.nodes)
            self.nodes.append(Node("const", value=value))
        return self.constants[value]

    def var(self, index: int) -> int:
        if index not in self.variables:
            self.variables[index] = len(self.nodes)
            self.nodes.append(Node("var", value=index))
        return self.variables[index]

    def add(self, a: int, b: int) -> int:
        self.nodes.append(Node("add", a=a, b=b))
        return len(self.nodes) - 1

    def mul(self, a: int, b: int) -> int:
        self.nodes.append(Node("mul", a=a, b=b))
        return len(self.nodes) - 1

    def neg(self, a: int) -> int:
        return self.mul(self.const(-1), a)

    def power(self, a: int, exponent: int) -> int:
        result = self.const(1)
        base = a
        while exponent:
            if exponent & 1:
                result = self.mul(result, base)
            exponent >>= 1
            if exponent:
                base = self.mul(base, base)
        return result

    def power_and_geometric_sum(self, a: int, length: int) -> tuple[int, int]:
        """Return (a**length, sum(a**j for j in range(length))) in O(log length)."""
        if length == 0:
            return self.const(1), self.const(0)
        if length == 1:
            return a, self.const(1)
        half_power, half_sum = self.power_and_geometric_sum(a, length // 2)
        even_power = self.mul(half_power, half_power)
        even_sum = self.mul(
            half_sum, self.add(self.const(1), half_power)
        )
        if length % 2 == 0:
            return even_power, even_sum
        return self.mul(even_power, a), self.add(even_sum, even_power)

    def evaluate(self, root: int, point: tuple[int, ...]) -> int:
        values: list[int] = []
        for node in self.nodes[: root + 1]:
            if node.op == "const":
                value = node.value
            elif node.op == "var":
                value = point[node.value]
            elif node.op == "add":
                value = values[node.a] + values[node.b]
            elif node.op == "mul":
                value = values[node.a] * values[node.b]
            else:
                raise AssertionError(node.op)
            values.append(value % self.p)
        return values[root]

    def expand(self, root: int, nvars: int) -> dict[tuple[int, ...], int]:
        cache: list[dict[tuple[int, ...], int]] = []
        zero = (0,) * nvars
        for node in self.nodes[: root + 1]:
            if node.op == "const":
                poly = {} if node.value % self.p == 0 else {zero: node.value % self.p}
            elif node.op == "var":
                exp = [0] * nvars
                exp[node.value] = 1
                poly = {tuple(exp): 1}
            elif node.op == "add":
                poly = dict(cache[node.a])
                for monomial, coeff in cache[node.b].items():
                    poly[monomial] = (poly.get(monomial, 0) + coeff) % self.p
                poly = {m: c for m, c in poly.items() if c}
            elif node.op == "mul":
                poly = {}
                for ea, ca in cache[node.a].items():
                    for eb, cb in cache[node.b].items():
                        exponent = tuple(x + y for x, y in zip(ea, eb))
                        poly[exponent] = (poly.get(exponent, 0) + ca * cb) % self.p
                poly = {m: c for m, c in poly.items() if c}
            else:
                raise AssertionError(node.op)
            cache.append(poly)
        return cache[root]


def compile_frobenius_identity(
    circuit: Circuit, root: int, nvars: int
) -> tuple[int, list[int], int]:
    """Build C**p-C and q_i with C**p-C=sum_i q_i(x_i**2-x_i)."""
    p = circuit.p
    source_count = len(circuit.nodes)
    frob: dict[int, int] = {}
    quotient: dict[int, list[int]] = {}
    variable_powers = {
        i: circuit.power(circuit.var(i), p) for i in range(nvars)
    }
    geometric = {
        i: circuit.power_and_geometric_sum(circuit.var(i), p - 1)[1]
        for i in range(nvars)
    }
    zero = circuit.const(0)

    for index in range(source_count):
        node = circuit.nodes[index]
        if node.op == "const":
            frob[index] = index  # c**p=c in F_p
            quotient[index] = [zero] * nvars
        elif node.op == "var":
            frob[index] = variable_powers[node.value]
            quotient[index] = [
                geometric[i] if i == node.value else zero
                for i in range(nvars)
            ]
        elif node.op == "add":
            frob[index] = circuit.add(frob[node.a], frob[node.b])
            quotient[index] = [
                circuit.add(quotient[node.a][i], quotient[node.b][i])
                for i in range(nvars)
            ]
        elif node.op == "mul":
            frob[index] = circuit.mul(frob[node.a], frob[node.b])
            quotient[index] = [
                circuit.add(
                    circuit.mul(quotient[node.a][i], frob[node.b]),
                    circuit.mul(node.a, quotient[node.b][i]),
                )
                for i in range(nvars)
            ]
        else:
            raise AssertionError(node.op)

    left = circuit.add(frob[root], circuit.neg(root))
    right = zero
    for i in range(nvars):
        x = circuit.var(i)
        boolean_axiom = circuit.add(circuit.mul(x, x), circuit.neg(x))
        right = circuit.add(
            right, circuit.mul(quotient[root][i], boolean_axiom)
        )
    return left, quotient[root], right


def make_examples(p: int) -> list[tuple[Circuit, int, int]]:
    c = Circuit(p)
    x0, x1 = c.var(0), c.var(1)
    c0 = c.const(2)
    c1 = c.const(1)
    examples = [ (c, x0, 2) ]

    c = Circuit(p)
    x0, x1 = c.var(0), c.var(1)
    examples.append((c, c.add(x0, x1), 2))

    c = Circuit(p)
    x0, x1 = c.var(0), c.var(1)
    a = c.add(x0, c.const(2))
    b = c.add(x1, c.const(1))
    examples.append((c, c.mul(a, b), 2))

    c = Circuit(p)
    x0, x1 = c.var(0), c.var(1)
    square = c.mul(x0, x0)
    mixed = c.mul(x1, c.add(x0, c.const(1)))
    examples.append((c, c.add(square, mixed), 2))
    return examples


def check_frobenius(p: int) -> tuple[int, int]:
    case_count = 0
    max_gates = 0
    for circuit, root, nvars in make_examples(p):
        left, _, right = compile_frobenius_identity(circuit, root, nvars)
        lhs = circuit.expand(left, nvars)
        rhs = circuit.expand(right, nvars)
        assert lhs == rhs, (p, circuit.nodes, lhs, rhs)
        case_count += 1
        max_gates = max(max_gates, len(circuit.nodes))
    return case_count, max_gates


def check_digit_carry_counterexample() -> None:
    coefficients = (1, 1)
    target = 2
    assignment = (1, 1)
    assert sum(a * x for a, x in zip(coefficients, assignment)) == target
    digit_residuals = []
    for bit in range(2):
        lhs = sum(((a >> bit) & 1) * x for a, x in zip(coefficients, assignment))
        rhs = (target >> bit) & 1
        digit_residuals.append(lhs - rhs)
    assert digit_residuals == [2, -1]
    assert any(digit_residuals)


def check_no_cancellation_boundary() -> None:
    for p in (2, 3, 5):
        c = Circuit(p)
        x = c.var(0)
        frobenius_difference = c.add(c.power(x, p), c.neg(x))
        boolean_axiom = c.add(c.mul(x, x), c.neg(x))
        # For C=x, C**p-C is exactly the Boolean axiom times a geometric sum.
        geometric = c.power_and_geometric_sum(x, p - 1)[1]
        rhs = c.mul(geometric, boolean_axiom)
        assert c.expand(frobenius_difference, 1) == c.expand(rhs, 1)
        # Yet C**(p-1)-1 evaluates to -1 at x=0, so it is not in the ideal.
        inverse_test = c.add(c.power(x, p - 1), c.const(-1))
        assert c.evaluate(inverse_test, (0,)) == (-1) % p


if __name__ == "__main__":
    total = 0
    for prime in (2, 3, 5):
        cases, max_gates = check_frobenius(prime)
        total += cases
        print(f"p={prime}: {cases} exact formal circuit identities; max nodes={max_gates}")
    check_digit_carry_counterexample()
    print("digitwise no-carry encoding: 1+1=2 counterexample reproduced")
    check_no_cancellation_boundary()
    print("Frobenius cancellation boundary: C=x gives C^(p-1)-1 != 0 at x=0")
    print(f"all exact checks passed ({total} circuit identities)")
